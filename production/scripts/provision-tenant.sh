#!/usr/bin/env bash
set -Eeuo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

TENANT="${1:?Usage: provision-tenant.sh company-slug}"

if [[ ! "$TENANT" =~ ^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$ ]]; then
    echo "Invalid tenant name" >&2
    exit 1
fi

case "$TENANT" in
    admin|www|api|mail)
        echo "Reserved tenant name" >&2
        exit 1
        ;;
esac

SITE="$TENANT.hrms.zautomation.tech"

exec 9>"${DEPLOY_LOCK_FILE:-$PRODUCTION_DIR/.deploy.lock}"
flock -n 9 || {
    echo "Another deployment or provisioning is running"
    exit 1
}

read -rsp "New tenant administrator password: " TENANT_ADMIN_PASSWORD
echo

if ((${#TENANT_ADMIN_PASSWORD} < 12)); then
    echo "Password must contain at least 12 characters" >&2
    exit 1
fi

export TENANT_ADMIN_PASSWORD
trap 'unset TENANT_ADMIN_PASSWORD' EXIT

compose run --rm --no-deps \
    -e TENANT_ADMIN_PASSWORD -e SITE_NAME="$SITE" \
    --entrypoint bash create-site -ec '
set -Eeuo pipefail

if [[ -e "sites/$SITE_NAME" ]]; then
    echo "Site already exists. Refusing overwrite."
    exit 1
fi

bench new-site "$SITE_NAME" \
    --db-host db \
    --mariadb-root-username root \
    --mariadb-root-password "$DB_ROOT_PASSWORD" \
    --mariadb-user-host-login-scope "%" \
    --admin-password "$TENANT_ADMIN_PASSWORD"

for app in erpnext india_payroll hrms smart_attendance; do
    bench --site "$SITE_NAME" install-app "$app"
done

bench --site "$SITE_NAME" set-config host_name "https://$SITE_NAME"
bench --site "$SITE_NAME" set-config cookie_secure true --parse
bench --site "$SITE_NAME" migrate
bench --site "$SITE_NAME" enable-scheduler
bench --site "$SITE_NAME" list-apps

echo "Tenant provisioned: $SITE_NAME"
'
