#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

IMAGE_TAG=""
BUILD_LOCAL=1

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

exec 9>"$PRODUCTION_DIR/.deploy.lock"
if ! flock -n 9; then
	printf 'Another production deployment is already running.\n' >&2
	exit 1
fi

for key in DB_ROOT_PASSWORD ADMIN_PASSWORD RESTIC_REPOSITORY RESTIC_PASSWORD; do
	require_production_secret "$key"
done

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

if [[ "$(read_env_value SITE_NAME)" != "hrms.zautomation.tech" ]]; then
	printf 'SITE_NAME must be hrms.zautomation.tech for this production deployment.\n' >&2
	exit 1
fi
if [[ "$(read_env_value DOMAIN)" != "hrms.zautomation.tech" ]]; then
	printf 'DOMAIN must be hrms.zautomation.tech for this production deployment.\n' >&2
	exit 1
fi

export CUSTOM_TAG="$IMAGE_TAG"
compose config --quiet

if (( BUILD_LOCAL )); then
	compose build backend
else
	compose pull backend
fi

# Check access as the actual image user before touching the running site.
compose run --rm -T --no-deps --entrypoint sh queue-short -ec \'test -s "$GOOGLE_APPLICATION_CREDENTIALS" && test -r "$GOOGLE_APPLICATION_CREDENTIALS"\'

compose up -d db redis-cache redis-queue
wait_for_healthy db 240
wait_for_healthy redis-cache 60
wait_for_healthy redis-queue 60
compose run --rm -T --no-deps configurator

site_status="$(compose run --rm -T --no-deps --entrypoint bash backend -ec '
	if [[ -f "sites/$SITE_NAME/site_config.json" ]]; then
		printf site-present
	else
		printf site-absent
	fi
')"

PREVIOUS_TAG=""
PRE_DEPLOY_SNAPSHOT=""
if [[ "$site_status" == *site-present* ]]; then
	PREVIOUS_TAG="$(cat "$PRODUCTION_DIR/.deployment-image-tag" 2>/dev/null || read_env_value CUSTOM_TAG)"
	if [[ ! "$PREVIOUS_TAG" =~ ^[0-9a-f]{40}$ ]]; then
		printf 'Existing site found but no previous immutable image tag is recorded; refusing migration.\n' >&2
		exit 1
	fi
	if [[ "$PREVIOUS_TAG" != "$IMAGE_TAG" ]]; then
		PRE_DEPLOY_SNAPSHOT="$("$SCRIPT_DIR/backup.sh" "predeploy-$IMAGE_TAG")"
		if [[ ! "$PRE_DEPLOY_SNAPSHOT" =~ ^[[:xdigit:]]{8,64}$ ]]; then
			printf 'Pre-deployment backup did not return a valid Restic snapshot ID.\n' >&2
			exit 1
		fi
	fi
fi

rollback_on_error() {
	local status="$?"
	trap - ERR
	if [[ -n "$PRE_DEPLOY_SNAPSHOT" && -n "$PREVIOUS_TAG" ]]; then
		printf 'Deployment failed; restoring snapshot %s and image %s.\n' "$PRE_DEPLOY_SNAPSHOT" "$PREVIOUS_TAG" >&2
		export CUSTOM_TAG="$PREVIOUS_TAG"
		if compose pull backend \
			&& # Check access as the actual image user before touching the running site.
compose run --rm -T --no-deps --entrypoint sh queue-short -ec \'test -s "$GOOGLE_APPLICATION_CREDENTIALS" && test -r "$GOOGLE_APPLICATION_CREDENTIALS"\'

compose up -d db redis-cache redis-queue configurator backend \
			&& "$SCRIPT_DIR/restore.sh" --snapshot "$PRE_DEPLOY_SNAPSHOT" --rollback; then
			printf 'Database, files and image were rolled back to the pre-deployment state.\n' >&2
		else
			printf 'Automatic rollback did not complete. Keep the site in maintenance mode and use DEPLOYMENT.md recovery steps.\n' >&2
		fi
	else
		printf 'Deployment failed before a recoverable existing-site deployment was active; no database was deleted.\n' >&2
	fi
	exit "$status"
}
trap rollback_on_error ERR

if [[ "$site_status" == *site-absent* ]]; then
	compose run --rm -T --no-deps create-site
else
	compose run --rm -T --no-deps --entrypoint bash backend -ec \
		'bench --site "$SITE_NAME" set-maintenance-mode on'
	compose stop frontend websocket scheduler queue-short queue-long
	compose up -d backend
	compose run --rm -T --no-deps backend bench --site "$SITE_NAME" migrate
fi

compose up -d
if [[ "$site_status" == *site-present* ]]; then
	compose exec -T backend bench --site "$SITE_NAME" set-maintenance-mode off
fi
"$SCRIPT_DIR/healthcheck.sh"

printf '%s\n' "$IMAGE_TAG" > "$PRODUCTION_DIR/.deployment-image-tag"
write_env_value CUSTOM_TAG "$IMAGE_TAG"

if command -v crontab >/dev/null 2>&1; then
	cron_file="$(mktemp)"
	trap 'rm -f -- "$cron_file"' EXIT
	(crontab -l 2>/dev/null || true) | grep -Fv '# zhrms-cloud-backup' > "$cron_file" || true
	printf '%s /bin/bash %q >> %q 2>&1 # zhrms-cloud-backup\n' \
		"${BACKUP_CRON_SCHEDULE:-20 2 * * *}" \
		"$SCRIPT_DIR/backup.sh" \
		"$PRODUCTION_DIR/backup.log" >> "$cron_file"
	crontab "$cron_file"
	rm -f -- "$cron_file"
	trap - EXIT
else
	printf 'crontab is unavailable; configure the daily backup schedule as documented in DEPLOYMENT.md.\n' >&2
	exit 1
fi

trap - ERR
printf 'Deployment successful: https://hrms.zautomation.tech\n'
