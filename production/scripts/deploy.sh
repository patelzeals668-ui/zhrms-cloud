#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

IMAGE_TAG=""
BUILD_LOCAL=1
PREVIOUS_TAG=""
PRE_DEPLOY_MANIFEST=""
SITES=""
MIGRATION_STARTED=0
MAINTENANCE_ENABLED=0

while (($#)); do
	case "$1" in
		--image-tag)
			(($# >= 2)) || { printf 'Missing value for --image-tag\n' >&2; exit 2; }
			IMAGE_TAG="$2"
			BUILD_LOCAL=0
			shift 2
			;;
		--build)
			BUILD_LOCAL=1
			shift
			;;
		*)
			printf 'Unknown deployment option: %s\n' "$1" >&2
			exit 2
			;;
	esac
done

acquire_deploy_lock

for key in DB_ROOT_PASSWORD ADMIN_PASSWORD RESTIC_REPOSITORY RESTIC_PASSWORD; do
	require_production_secret "$key"
done
SITE_NAME="$(read_env_value SITE_NAME)"
init_site_name
chmod 600 "$ENV_FILE"

if (( BUILD_LOCAL )); then
	if [[ -n "$(git -C "$REPO_ROOT" status --porcelain --untracked-files=all)" ]]; then
		printf 'Refusing to build an uncommitted production tree.\n' >&2
		exit 1
	fi
	IMAGE_TAG="$(git -C "$REPO_ROOT" rev-parse HEAD)"
else
	if [[ ! "$IMAGE_TAG" =~ ^[0-9a-f]{40}$ ]]; then
		printf 'Production image tag must be a full 40-character commit SHA.\n' >&2
		exit 2
	fi
fi

export CUSTOM_TAG="$IMAGE_TAG"
compose config --quiet

if (( BUILD_LOCAL )); then
	compose build backend
else
	compose pull backend
fi

verify_firebase_credentials() {
	compose run --rm -T --no-deps --entrypoint sh queue-short -ec \
		'test -s "$GOOGLE_APPLICATION_CREDENTIALS" && test -r "$GOOGLE_APPLICATION_CREDENTIALS"'
}

verify_firebase_credentials
compose up -d db redis-cache redis-queue
wait_for_healthy db 240
wait_for_healthy redis-cache 60
wait_for_healthy redis-queue 60
compose run --rm -T --no-deps configurator

site_status="$(compose run --rm -T --no-deps --entrypoint bash backend -ec '
	shopt -s nullglob
	configs=(sites/*/site_config.json)
	if ((${#configs[@]})); then
		printf site-present
	else
		printf site-absent
	fi
')"
ensure_tenant_registry

tenant_command() {
	local site="$1"
	shift
	compose run --rm -T --no-deps backend bench --site "$site" "$@"
}

deployment_failed() {
	local status="$?"
	local rollback_ok=1
	trap - ERR
	set +e

	if ! compose stop proxy frontend websocket scheduler queue-short queue-long backend; then
		printf 'Unable to confirm that application services stopped.\n' >&2
		rollback_ok=0
	fi

	if [[ "$PREVIOUS_TAG" =~ ^[0-9a-f]{40}$ ]]; then
		export CUSTOM_TAG="$PREVIOUS_TAG"
		if (( rollback_ok )); then
			compose pull backend || rollback_ok=0
		fi

		if (( rollback_ok && MIGRATION_STARTED )); then
			if [[ -z "$PRE_DEPLOY_MANIFEST" || ! -s "$PRE_DEPLOY_MANIFEST" ]]; then
				printf 'Rollback cannot proceed: verified tenant backup manifest is missing.\n' >&2
				rollback_ok=0
			elif ! "$SCRIPT_DIR/restore-manifest.sh" "$PRE_DEPLOY_MANIFEST"; then
				printf 'Tenant recovery failed; application services remain stopped.\n' >&2
				rollback_ok=0
			fi
		fi

		if (( rollback_ok && MAINTENANCE_ENABLED )); then
			while IFS= read -r site; do
				[[ -n "$site" ]] || continue
				tenant_command "$site" set-maintenance-mode off || rollback_ok=0
			done <<< "$SITES"
		fi

		if (( rollback_ok )); then
			compose up -d || rollback_ok=0
			"$SCRIPT_DIR/healthcheck.sh" || rollback_ok=0
		fi
	else
		printf 'No previous immutable image is recorded; services remain stopped for manual recovery.\n' >&2
		rollback_ok=0
	fi

	if (( rollback_ok )); then
		if (( MIGRATION_STARTED )); then
			printf 'Deployment failed; all tenants were restored and the previous image is healthy.\n' >&2
		else
			printf 'Deployment failed before migration; the previous image is healthy.\n' >&2
		fi
	else
		compose stop proxy frontend websocket scheduler queue-short queue-long backend >/dev/null 2>&1 || true
		printf 'Deployment failed and automatic recovery did not complete; application services remain stopped.\n' >&2
		printf 'Previous image: %s\n' "$PREVIOUS_TAG" >&2
		printf 'Recovery manifest: %s\n' "$PRE_DEPLOY_MANIFEST" >&2
	fi
	exit "$status"
}

PREVIOUS_TAG="$(cat "$PRODUCTION_DIR/.deployment-image-tag" 2>/dev/null || read_env_value CUSTOM_TAG)"
if [[ "$site_status" == *site-present* ]]; then
	if [[ ! "$PREVIOUS_TAG" =~ ^[0-9a-f]{40}$ ]]; then
		printf 'Existing site has no recorded previous immutable image; refusing migration.\n' >&2
		exit 1
	fi
	SITES="$("$SCRIPT_DIR/list-sites.sh")"
	[[ -n "$SITES" ]]
	grep -Fxq -- "$SITE_NAME" <<< "$SITES" || {
		printf 'SITE_NAME is not a registered existing tenant: %s\n' "$SITE_NAME" >&2
		exit 1
	}
	trap deployment_failed ERR

	MAINTENANCE_ENABLED=1
	while IFS= read -r site; do
		[[ -n "$site" ]] || continue
		tenant_command "$site" set-maintenance-mode on
	done <<< "$SITES"

	compose stop proxy frontend websocket scheduler queue-short queue-long backend
	PRE_DEPLOY_MANIFEST="$PRODUCTION_DIR/backup-manifests/predeploy-$IMAGE_TAG-$(date -u +%Y%m%dT%H%M%SZ)-$$.tsv"
	"$SCRIPT_DIR/backup-all-sites.sh" "predeploy-$IMAGE_TAG" \
		--manifest "$PRE_DEPLOY_MANIFEST" >/dev/null
	"$SCRIPT_DIR/restore-manifest.sh" --verify-only "$PRE_DEPLOY_MANIFEST"

	MIGRATION_STARTED=1
	"$SCRIPT_DIR/migrate-all-sites.sh"

	while IFS= read -r site; do
		[[ -n "$site" ]] || continue
		tenant_command "$site" set-maintenance-mode off
	done <<< "$SITES"
	MAINTENANCE_ENABLED=0
else
	trap deployment_failed ERR
	registry="$(tenant_registry_path)"
	grep -Fxq -- "$SITE_NAME" "$registry" || {
		printf 'Initial SITE_NAME must be registered in %s before site creation.\n' "$registry" >&2
		exit 1
	}
	compose run --rm -T --no-deps create-site
fi

compose up -d
wait_for_healthy backend 300
"$SCRIPT_DIR/healthcheck.sh"
trap - ERR

printf '%s\n' "$IMAGE_TAG" > "$PRODUCTION_DIR/.deployment-image-tag"
write_env_value CUSTOM_TAG "$IMAGE_TAG"

if command -v crontab >/dev/null 2>&1; then
	cron_file="$(mktemp)"
	trap 'rm -f -- "$cron_file"' EXIT
	(crontab -l 2>/dev/null || true) | grep -Fv '# zhrms-cloud-backup' > "$cron_file" || true
	printf '%s /bin/bash %q >> %q 2>&1 # zhrms-cloud-backup\n' \
		"${BACKUP_CRON_SCHEDULE:-20 2 * * *}" \
		"$SCRIPT_DIR/backup-all-sites.sh" \
		"$PRODUCTION_DIR/backup.log" >> "$cron_file"
	crontab "$cron_file"
	rm -f -- "$cron_file"
	trap - EXIT
else
	printf 'crontab is unavailable; configure the daily backup schedule as documented in DEPLOYMENT.md.\n' >&2
	exit 1
fi

printf 'Deployment successful for all registered tenants.\n'
