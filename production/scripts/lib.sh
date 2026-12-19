#!/usr/bin/env bash

set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PRODUCTION_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
REPO_ROOT="$(cd -- "$PRODUCTION_DIR/.." && pwd)"
ENV_FILE="${ENV_FILE:-$PRODUCTION_DIR/.env}"
COMPOSE_FILE="$PRODUCTION_DIR/compose.yml"

if [[ ! -f "$ENV_FILE" ]]; then
	printf 'Missing production environment file: %s\n' "$ENV_FILE" >&2
	exit 1
fi

compose() {
	docker compose --project-name "${COMPOSE_PROJECT_NAME:-zhrms-production}" --env-file "$ENV_FILE" --project-directory "$PRODUCTION_DIR" -f "$COMPOSE_FILE" "$@"
}

read_env_value() {
	local key="$1"
	awk -v key="$key" 'index($0, key "=") == 1 { sub(/^[^=]*=/, ""); print; exit }' "$ENV_FILE"
}

init_site_name() {
	if [[ -z "${SITE_NAME:-}" ]]; then
		SITE_NAME="$(read_env_value SITE_NAME)"
	fi
	if [[ -z "$SITE_NAME" ]]; then
		printf 'SITE_NAME is not configured in %s\n' "$ENV_FILE" >&2
		return 1
	fi
	export SITE_NAME
}

discover_site_names() {
	compose run --rm -T --no-deps \
		--entrypoint bash backend -ec '
		shopt -s nullglob
		configs=(sites/*/site_config.json)
		for config in "${configs[@]}"; do
			site="${config#sites/}"
			printf "%s\n" "${site%/site_config.json}"
		done
	'
}

tenant_registry_path() {
	printf '%s\n' "$PRODUCTION_DIR/tenant-registry/tenant-domains.txt"
}

validate_tenant_domain() {
	local domain="$1"
	[[ "$domain" =~ ^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+$ ]]
}

ensure_tenant_registry() {
	local registry lock_file current_site temporary_file discovered_sites
	local -a current_sites=()
	registry="$(tenant_registry_path)"
	[[ ! -e "$registry" || -f "$registry" ]] || {
		printf 'Tenant domain registry is not a regular file: %s\n' "$registry" >&2
		return 1
	}
	[[ ! -s "$registry" ]] || return 0

	validate_tenant_domain "$SITE_NAME" || {
		printf 'SITE_NAME is not a valid tenant hostname: %s\n' "$SITE_NAME" >&2
		return 1
	}

	mkdir -p -- "$(dirname -- "$registry")"
	lock_file="${registry}.lock"
	exec 8>"$lock_file"
	flock -x 8
	[[ ! -s "$registry" ]] || return 0

	discovered_sites="$(discover_site_names)" || return 1
	while IFS= read -r current_site; do
		[[ -n "$current_site" ]] && current_sites+=("$current_site")
	done <<< "$discovered_sites"
	if ((${#current_sites[@]} > 1)); then
		printf 'Refusing to initialize an empty tenant registry for multiple existing sites.\n' >&2
		return 1
	fi
	if ((${#current_sites[@]} == 1)) && [[ "${current_sites[0]}" != "$SITE_NAME" ]]; then
		printf 'Existing site %s does not match configured SITE_NAME %s; refusing registry initialization.\n' \
			"${current_sites[0]}" "$SITE_NAME" >&2
		return 1
	fi

	temporary_file="$(mktemp "${registry}.XXXXXX")"
	printf '%s\n' "$SITE_NAME" > "$temporary_file"
	chmod 600 "$temporary_file"
	mv -- "$temporary_file" "$registry"
	printf 'Initialized tenant registry for configured site %s.\n' "$SITE_NAME" >&2
}

acquire_deploy_lock() {
	local lock_file expected current
	lock_file="${DEPLOY_LOCK_FILE:-$PRODUCTION_DIR/tenant-registry/.deploy.lock}"
	expected="$(readlink -m -- "$lock_file")"
	mkdir -p -- "$(dirname -- "$lock_file")"
	if [[ "${DEPLOY_LOCK_HELD:-0}" == 1 && -e "/proc/$$/fd/9" ]]; then
		current="$(readlink -f -- "/proc/$$/fd/9" 2>/dev/null || true)"
		if [[ "$current" == "$expected" ]] && flock -n 9; then
			return 0
		fi
	fi
	exec 9>"$lock_file"
	if ! flock -n 9; then
		printf 'Another production maintenance operation is already running.\n' >&2
		return 1
	fi
	DEPLOY_LOCK_HELD=1
	export DEPLOY_LOCK_HELD
}

register_tenant_domain() {
	local domain="$1"
	local registry lock_file temporary_file
	validate_tenant_domain "$domain" || {
		printf 'Invalid tenant hostname: %s\n' "$domain" >&2
		return 1
	}
	registry="$(tenant_registry_path)"
	[[ -f "$registry" ]] || {
		printf 'Tenant domain registry is missing: %s\n' "$registry" >&2
		return 1
	}
	lock_file="${registry}.lock"
	exec 8>"$lock_file"
	flock -x 8
	if python3 - "$registry" "$domain" <<'PY'
from pathlib import Path
import sys

candidate = sys.argv[2]
for raw_line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    registered = raw_line.split("#", 1)[0].strip()
    if registered == candidate:
        raise SystemExit(0)
raise SystemExit(1)
PY
	then
		printf 'Tenant domain is already registered: %s\n' "$domain" >&2
		return 1
	fi
	temporary_file="$(mktemp "${registry}.XXXXXX")"
	cat -- "$registry" > "$temporary_file"
	printf '%s\n' "$domain" >> "$temporary_file"
	chmod 600 "$temporary_file"
	mv -- "$temporary_file" "$registry"
}

write_env_value() {
	local key="$1"
	local value="$2"
	local temporary_file

	temporary_file="$(mktemp "${ENV_FILE}.XXXXXX")"
	awk -v key="$key" -v value="$value" '
		index($0, key "=") == 1 {
			print key "=" value
			found = 1
			next
		}
		{ print }
		END {
			if (!found) {
				print key "=" value
			}
		}
	' "$ENV_FILE" > "$temporary_file"
	chmod 600 "$temporary_file"
	mv -- "$temporary_file" "$ENV_FILE"
}

require_production_secret() {
	local key="$1"
	local value

	value="$(read_env_value "$key")"
	if [[ -z "$value" || "$value" == *replace-with-* || "$value" == *example.invalid* ]]; then
		printf 'Set a real value for %s in %s\n' "$key" "$ENV_FILE" >&2
		exit 1
	fi
}

wait_for_healthy() {
	local service="$1"
	local timeout_seconds="${2:-180}"
	local container_id
	local state
	local elapsed=0

	container_id="$(compose ps -q "$service")"
	if [[ -z "$container_id" ]]; then
		printf 'Compose did not create the %s container.\n' "$service" >&2
		return 1
	fi

	while (( elapsed < timeout_seconds )); do
		state="$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$container_id")"
		case "$state" in
			healthy|running)
				return 0
				;;
			unhealthy|exited|dead)
				printf '%s container entered state %s.\n' "$service" "$state" >&2
				compose logs --no-color "$service" >&2
				return 1
				;;
		esac
		sleep 3
		elapsed=$((elapsed + 3))
	done

	printf 'Timed out waiting for %s to become healthy.\n' "$service" >&2
	compose logs --no-color "$service" >&2
	return 1
}

wait_for_completed() {
	local service="$1"
	local timeout_seconds="${2:-120}"
	local container_id
	local status
	local exit_code
	local elapsed=0

	container_id="$(compose ps -aq "$service")"
	if [[ -z "$container_id" ]]; then
		printf 'Compose did not create the %s container.\n' "$service" >&2
		return 1
	fi

	while (( elapsed < timeout_seconds )); do
		status="$(docker inspect --format '{{.State.Status}}' "$container_id")"
		if [[ "$status" == "exited" ]]; then
			exit_code="$(docker inspect --format '{{.State.ExitCode}}' "$container_id")"
			if [[ "$exit_code" == "0" ]]; then
				return 0
			fi
			printf '%s exited with status %s.\n' "$service" "$exit_code" >&2
			compose logs --no-color "$service" >&2
			return 1
		fi
		sleep 2
		elapsed=$((elapsed + 2))
	done

	printf 'Timed out waiting for %s to finish.\n' "$service" >&2
	compose logs --no-color "$service" >&2
	return 1
}
