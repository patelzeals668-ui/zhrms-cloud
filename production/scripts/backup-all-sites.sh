#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

BACKUP_TAG="${1:-scheduled}"
MANIFEST_DIR="$PRODUCTION_DIR/backup-manifests"

mkdir -p "$MANIFEST_DIR"

MANIFEST="$(mktemp "$MANIFEST_DIR/backup-$(date -u +%Y%m%d-%H%M%S)-XXXXXX")"

sites="$("$SCRIPT_DIR/list-sites.sh")"

if [[ -z "$sites" ]]; then
    echo "No registered sites found" >&2
    exit 1
fi

while IFS= read -r site; do
    [[ -n "$site" ]] || continue

    echo "Backing up tenant: $site" >&2

    snapshot="$(
        SITE_NAME="$site" \
        "$SCRIPT_DIR/backup.sh" "$BACKUP_TAG"
    )"

    if [[ ! "$snapshot" =~ ^[[:xdigit:]]{8,64}$ ]]; then
        echo "Invalid snapshot for $site" >&2
        exit 1
    fi

    printf '%s\t%s\n' "$site" "$snapshot" >> "$MANIFEST"

    echo "Backup successful: $site" >&2

done <<< "$sites"

printf '%s\n' "$MANIFEST"
