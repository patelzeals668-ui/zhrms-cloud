#!/usr/bin/env bash

set -Eeuo pipefail
umask 077

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
acquire_deploy_lock

BACKUP_TAG="scheduled"
MANIFEST=""
if (($#)) && [[ "$1" != --* ]]; then
	BACKUP_TAG="$1"
	shift
fi
while (($#)); do
	case "$1" in
		--manifest)
			(($# >= 2)) || { printf 'Missing value for --manifest\n' >&2; exit 2; }
			MANIFEST="$2"
			shift 2
			;;
		*)
			printf 'Unknown backup option: %s\n' "$1" >&2
			exit 2
			;;
	esac
done

manifest_dir="$PRODUCTION_DIR/backup-manifests"
mkdir -p "$manifest_dir"
if [[ -z "$MANIFEST" ]]; then
	MANIFEST="$manifest_dir/backup-$(date -u +%Y%m%d-%H%M%S)-$$.tsv"
else
	manifest_parent="$(realpath -m -- "$(dirname -- "$MANIFEST")")"
	manifest_name="$(basename -- "$MANIFEST")"
	if [[ "$manifest_parent" != "$(realpath -m -- "$manifest_dir")" ||
		! "$manifest_name" =~ ^[A-Za-z0-9._-]+$ || "$manifest_name" == "." || "$manifest_name" == ".." ]]; then
		printf 'Backup manifests must be stored under %s\n' "$manifest_dir" >&2
		exit 2
	fi
	MANIFEST="$manifest_dir/$manifest_name"
fi

sites="$("$SCRIPT_DIR/list-sites.sh")"
if [[ -z "$sites" ]]; then
	printf 'No registered sites found\n' >&2
	exit 1
fi

temporary_manifest="$(mktemp "$manifest_dir/.manifest-XXXXXX")"
temporary_ids="$(mktemp "$manifest_dir/.snapshot-ids-XXXXXX")"
trap 'rm -f -- "$temporary_manifest" "$temporary_ids"' EXIT

while IFS= read -r site; do
	[[ -n "$site" ]] || continue
	printf 'Backing up tenant: %s\n' "$site" >&2
	snapshot="$(SITE_NAME="$site" "$SCRIPT_DIR/backup.sh" "$BACKUP_TAG")"
	if [[ ! "$snapshot" =~ ^[[:xdigit:]]{8,64}$ ]]; then
		printf 'Invalid Restic snapshot ID for %s\n' "$site" >&2
		exit 1
	fi
	printf '%s\t%s\n' "$site" "$snapshot" >> "$temporary_manifest"
	printf '%s\n' "$snapshot" >> "$temporary_ids"
done <<< "$sites"

[[ -s "$temporary_manifest" ]] || {
	printf 'No tenant snapshots were written to the manifest\n' >&2
	exit 1
}
chmod 600 "$temporary_manifest"
mv -- "$temporary_manifest" "$MANIFEST"
cat -- "$temporary_ids"
rm -f -- "$temporary_ids"
trap - EXIT
printf 'Tenant backup manifest: %s\n' "$MANIFEST" >&2
