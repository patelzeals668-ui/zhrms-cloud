#!/usr/bin/env bash
set -Eeuo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

SITE="${1:?Usage: provision-tenant.sh tenant.example.com}"
validate_tenant_domain "$SITE" || {
    printf 'Tenant must be an exact DNS hostname: %s\n' "$SITE" >&2
    exit 2
}
case "${SITE%%.*}" in
    admin|www|api|mail)
        echo "Reserved tenant hostname" >&2
        exit 1
        ;;
esac

acquire_deploy_lock

read -rsp "New tenant administrator password: " TENANT_ADMIN_PASSWORD
echo

if ((${#TENANT_ADMIN_PASSWORD} < 12)); then
    echo "Password must contain at least 12 characters" >&2
    exit 1
fi

export TENANT_ADMIN_PASSWORD
trap 'unset TENANT_ADMIN_PASSWORD' EXIT
SITE_NAME="$SITE"
export SITE_NAME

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

register_tenant_domain "$SITE"
