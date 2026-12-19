#!/usr/bin/env bash
set -Eeuo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

compose run --rm -T --no-deps \
  --entrypoint bash backend -ec '
shopt -s nullglob

for config in sites/*/site_config.json; do
    site="${config#sites/}"
    site="${site%/site_config.json}"
    printf "%s\n" "$site"
done
'
