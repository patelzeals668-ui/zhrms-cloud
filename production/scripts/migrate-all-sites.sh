#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
acquire_deploy_lock

sites="$("$SCRIPT_DIR/list-sites.sh")"
[[ -n "$sites" ]] || {
	printf 'No registered tenants found to migrate\n' >&2
	exit 1
}

while IFS= read -r site; do
	[[ -n "$site" ]] || continue
	printf '===== Migrating %s =====\n' "$site" >&2
	compose run --rm -T --no-deps backend bench --site "$site" migrate
	printf '===== Migration successful: %s =====\n' "$site" >&2
done <<< "$sites"
