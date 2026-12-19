#!/usr/bin/env bash
set -Eeuo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

compose run --rm -T --no-deps \
  --entrypoint bash backend -ec '
set -Eeuo pipefail
shopt -s nullglob

configs=(sites/*/site_config.json)

if ((${#configs[@]} == 0)); then
    echo "No registered sites found" >&2
    exit 1
fi

for config in "${configs[@]}"; do
    site="${config#sites/}"
    site="${site%/site_config.json}"

    echo "===== Migrating $site ====="
    bench --site "$site" migrate
    echo "===== Migration successful: $site ====="
done
'
