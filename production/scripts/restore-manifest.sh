#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"
acquire_deploy_lock

VERIFY_ONLY=0
if [[ "${1:-}" == "--verify-only" ]]; then
	VERIFY_ONLY=1
	shift
fi
MANIFEST="${1:?Usage: restore-manifest.sh [--verify-only] MANIFEST.tsv}"
[[ $# == 1 ]] || { printf 'Usage: restore-manifest.sh [--verify-only] MANIFEST.tsv\n' >&2; exit 2; }

for key in RESTIC_REPOSITORY RESTIC_PASSWORD DB_ROOT_PASSWORD; do
	require_production_secret "$key"
done

sites="$("$SCRIPT_DIR/list-sites.sh")"
[[ -n "$sites" ]] || {
	printf 'No registered tenants are available for recovery\n' >&2
	exit 1
}

manifest_rows="$(python3 - "$MANIFEST" "$sites" <<'PY'
import re
import sys
from pathlib import Path

manifest = Path(sys.argv[1])
expected = set(sys.argv[2].splitlines())
rows = []
seen_sites = set()
seen_snapshots = set()

for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
    fields = line.split("\t")
    if len(fields) != 2:
        raise SystemExit(f"Invalid manifest row {number}")
    site, snapshot = fields
    if site not in expected or site in seen_sites:
        raise SystemExit(f"Unexpected or duplicate tenant on manifest row {number}: {site}")
    if not re.fullmatch(r"[0-9a-fA-F]{8,64}", snapshot):
        raise SystemExit(f"Invalid snapshot ID on manifest row {number}")
    if snapshot in seen_snapshots:
        raise SystemExit(f"Snapshot is reused across tenants on manifest row {number}")
    seen_sites.add(site)
    seen_snapshots.add(snapshot)
    rows.append((site, snapshot))

if seen_sites != expected:
    missing = ", ".join(sorted(expected - seen_sites))
    extra = ", ".join(sorted(seen_sites - expected))
    raise SystemExit(f"Manifest tenant set does not match registered tenants; missing={missing}; extra={extra}")

for site, snapshot in sorted(rows):
    print(f"{site}\t{snapshot}")
PY
)"

snapshots_json="$(compose run --rm -T --no-deps backup snapshots --json)"
python3 - "$snapshots_json" "$manifest_rows" <<'PY'
import json
import sys

snapshots = json.loads(sys.argv[1])
expected = [line.split("\t", 1) for line in sys.argv[2].splitlines()]
by_id = {entry.get("id"): entry for entry in snapshots}

for site, snapshot_id in expected:
    entry = by_id.get(snapshot_id)
    expected_path = f"/data/sites/{site}/private/backups"
    if entry is None or expected_path not in entry.get("paths", []):
        raise SystemExit(f"Snapshot {snapshot_id} is not verified for tenant {site}")
PY

if (( VERIFY_ONLY )); then
	printf 'Verified tenant snapshot manifest: %s\n' "$MANIFEST" >&2
	exit 0
fi

export DB_ROOT_PASSWORD
DB_ROOT_PASSWORD="$(read_env_value DB_ROOT_PASSWORD)"

while IFS=$'\t' read -r site snapshot_id; do
	[[ -n "$site" ]] || continue
	printf 'Restoring tenant %s from verified snapshot %s\n' "$site" "$snapshot_id" >&2
	compose run --rm -T --no-deps restore-stage-cleaner
	compose run --rm -T --no-deps backup restore "$snapshot_id" \
		--target /data/restore \
		--include "/data/sites/$site/private/backups"
	backup_files="$(compose run --rm -T --no-deps \
		-e SITE_NAME="$site" -e DB_ROOT_PASSWORD \
		--entrypoint bash backend -ec '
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
database = files.get("-database.sql.gz", files.get("-database.sql"))
print(database)
print(files["-files.tar"])
print(files["-private-files.tar"])
PY
		')"
	mapfile -t files <<< "$backup_files"
	((${#files[@]} == 3)) || {
		printf 'Incomplete backup archive set for tenant %s\n' "$site" >&2
		exit 1
	}
	compose run --rm -T --no-deps \
		-e SITE_NAME="$site" -e DB_ROOT_PASSWORD \
		--entrypoint bash backend -ec '
		bench --site "$SITE_NAME" restore "$1" \
			--with-public-files "$2" \
			--with-private-files "$3" \
			--db-root-password "$DB_ROOT_PASSWORD" \
			--force
	' _ "${files[0]}" "${files[1]}" "${files[2]}"
done <<< "$manifest_rows"
