#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
acquire_deploy_lock

SNAPSHOT_ID=""
CONFIRMED=0

while (($#)); do
	case "$1" in
		--snapshot)
			(($# >= 2)) || { printf 'Missing value for --snapshot\n' >&2; exit 2; }
			SNAPSHOT_ID="$2"
			shift 2
			;;
		--confirm)
			CONFIRMED=1
			shift
			;;
		*)
			printf 'Unknown restore option: %s\n' "$1" >&2
			exit 2
			;;
	esac
done

if [[ ! "$SNAPSHOT_ID" =~ ^[[:xdigit:]]{64}$ ]]; then
	printf 'Provide an exact Restic snapshot ID using --snapshot.\n' >&2
	exit 2
fi
if (( ! CONFIRMED )); then
	printf 'Restore replaces the site database and files. Re-run with --confirm after verifying the snapshot.\n' >&2
	exit 2
fi

for key in RESTIC_REPOSITORY RESTIC_PASSWORD DB_ROOT_PASSWORD; do
	require_production_secret "$key"
done

init_site_name
sites="$("$SCRIPT_DIR/list-sites.sh")"
grep -Fxq -- "$SITE_NAME" <<< "$sites" || {
	printf 'SITE_NAME is not a registered tenant: %s\n' "$SITE_NAME" >&2
	exit 1
}

"$SCRIPT_DIR/backup.sh" pre-restore >/dev/null

snapshots_json="$(compose run --rm -T --no-deps backup snapshots --json)"
python3 - "$snapshots_json" "$SNAPSHOT_ID" "$SITE_NAME" <<'PY'
import json
import sys

snapshots = json.loads(sys.argv[1])
snapshot_id, site = sys.argv[2:]
expected_path = f"/data/sites/{site}/private/backups"
if not any(entry.get("id") == snapshot_id and expected_path in entry.get("paths", []) for entry in snapshots):
    raise SystemExit(f"Snapshot is not verified for tenant {site}")
PY

compose run --rm -T --no-deps restore-stage-cleaner
compose run --rm -T --no-deps backup restore "$SNAPSHOT_ID" \
	--target /data/restore \
	--include "/data/sites/$SITE_NAME/private/backups"

compose run --rm -T --no-deps --entrypoint bash backend -ec \
	'bench --site "$1" set-maintenance-mode on' _ "$SITE_NAME"
compose stop frontend websocket scheduler queue-short queue-long
compose stop backend

export DB_ROOT_PASSWORD
DB_ROOT_PASSWORD="$(read_env_value DB_ROOT_PASSWORD)"
backup_files="$(compose run --rm -T --no-deps \
	-e SITE_NAME="$SITE_NAME" --entrypoint bash backend -ec '
	python3 - "$SITE_NAME" <<'"'"'PY'"'"'
from pathlib import Path
import sys

backup_dir = Path("/restore/data/sites") / sys.argv[1] / "private" / "backups"
groups = {}
for path in backup_dir.iterdir():
    if not path.is_file() or path.stat().st_size == 0:
        continue
    for suffix in ("-database.sql.gz", "-database.sql", "-files.tar", "-private-files.tar"):
        if path.name.endswith(suffix):
            groups.setdefault(path.name[:-len(suffix)], {})[suffix] = path
            break
complete = [
    files for files in groups.values()
    if any(suffix in files for suffix in ("-database.sql.gz", "-database.sql"))
    and "-files.tar" in files
    and "-private-files.tar" in files
]
if not complete:
    raise SystemExit(f"No complete database/public/private backup set for {sys.argv[1]}")
files = max(complete, key=lambda group: max(path.stat().st_mtime for path in group.values()))
print(files.get("-database.sql.gz", files.get("-database.sql")))
print(files["-files.tar"])
print(files["-private-files.tar"])
PY
')"
mapfile -t backup_files_array <<< "$backup_files"
((${#backup_files_array[@]} == 3)) || {
	printf 'Incomplete backup archive set for tenant %s\n' "$SITE_NAME" >&2
	exit 1
}
compose run --rm -T --no-deps \
	-e DB_ROOT_PASSWORD -e SITE_NAME="$SITE_NAME" --entrypoint bash backend -ec '
	bench --site "$SITE_NAME" restore "$1" \
		--with-public-files "$2" \
		--with-private-files "$3" \
		--db-root-password "$DB_ROOT_PASSWORD" \
		--force
' _ "${backup_files_array[0]}" "${backup_files_array[1]}" "${backup_files_array[2]}"

compose run --rm -T --no-deps backend bench --site "$SITE_NAME" migrate
compose run --rm -T --no-deps backend bench --site "$SITE_NAME" set-maintenance-mode off
compose up -d
"$SCRIPT_DIR/healthcheck.sh"
