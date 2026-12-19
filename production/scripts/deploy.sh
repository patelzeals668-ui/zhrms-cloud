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

exec 9>"${DEPLOY_LOCK_FILE:-$PRODUCTION_DIR/.deploy.lock}"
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

verify_firebase_credentials() {
	compose run --rm -T --no-deps --entrypoint sh queue-short -ec \
		'test -s "$GOOGLE_APPLICATION_CREDENTIALS" && test -r "$GOOGLE_APPLICATION_CREDENTIALS"'
}

# Check access as the actual image user before touching the running site.
verify_firebase_credentials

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
PRE_DEPLOY_MANIFEST=""

tenant_command() {
    local site="$1"
    shift
    compose run --rm -T --no-deps backend \
        bench --site "$site" "$@"
}

deployment_failed() {
    local status="$?"
    trap - ERR

    compose stop proxy frontend websocket scheduler queue-short queue-long backend || true

    printf 'Deployment failed. Application services stopped for safe recovery.\n' >&2
    printf 'Previous image: %s\n' "$PREVIOUS_TAG" >&2
    printf 'Recovery manifest: %s\n' "$PRE_DEPLOY_MANIFEST" >&2
    exit "$status"
}

if [[ "$site_status" == *site-present* ]]; then
    PREVIOUS_TAG="$(cat "$PRODUCTION_DIR/.deployment-image-tag" 2>/dev/null || read_env_value CUSTOM_TAG)"

    [[ "$PREVIOUS_TAG" =~ ^[0-9a-f]{40}$ ]]

    sites="$("$SCRIPT_DIR/list-sites.sh")"
    [[ -n "$sites" ]]

    trap deployment_failed ERR

    while IFS= read -r site; do
        [[ -n "$site" ]] || continue
        tenant_command "$site" set-maintenance-mode on
    done <<< "$sites"

    compose stop proxy frontend websocket scheduler queue-short queue-long backend

    PRE_DEPLOY_MANIFEST="$(CUSTOM_TAG="$PREVIOUS_TAG" "$SCRIPT_DIR/backup-all-sites.sh" "predeploy-$IMAGE_TAG")"
    test -s "$PRE_DEPLOY_MANIFEST"

    "$SCRIPT_DIR/migrate-all-sites.sh"

    while IFS= read -r site; do
        [[ -n "$site" ]] || continue
        tenant_command "$site" set-maintenance-mode off
    done <<< "$sites"
else
    trap deployment_failed ERR
    compose run --rm -T --no-deps create-site
fi

compose up -d
wait_for_healthy backend 300
"$SCRIPT_DIR/healthcheck.sh"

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

trap - ERR
printf 'Deployment successful: https://hrms.zautomation.tech\n'
