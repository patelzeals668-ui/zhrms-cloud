#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

exec 3>&1
exec 1>&2

BACKUP_TAG="${1:-scheduled}"

for key in RESTIC_REPOSITORY RESTIC_PASSWORD; do
	require_production_secret "$key"
done
if [[ "$(read_env_value RESTIC_REPOSITORY)" == s3:* ]]; then
	for key in AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY; do
		require_production_secret "$key"
	done
fi

SITE_NAME="${SITE_NAME:-$(read_env_value SITE_NAME)}"
if [[ -z "$SITE_NAME" ]]; then
	printf 'SITE_NAME is not configured in %s\n' "$ENV_FILE" >&2
	exit 1
fi

compose run --rm -T --no-deps backend bench --site "$SITE_NAME" backup --with-files

if ! compose run --rm -T --no-deps backup snapshots --json >/dev/null 2>&1; then
	printf 'Initializing the configured encrypted Restic repository.\n' >&2
	compose run --rm -T --no-deps backup init
fi

summary_file="$(mktemp)"
trap 'rm -f -- "$summary_file"' EXIT

if ! compose run --rm -T --no-deps backup backup \
	--json \
	--host zhrms-production \
	--tag "$BACKUP_TAG" \
	"/data/sites/$SITE_NAME/private/backups" > "$summary_file"; then
	printf 'Encrypted backup upload failed; local Frappe backup files were retained.\n' >&2
	exit 1
fi

snapshot_id="$(python3 - "$summary_file" <<'PY'
import json
import sys

for line in reversed(open(sys.argv[1], encoding="utf-8").read().splitlines()):
	try:
		entry = json.loads(line)
	except json.JSONDecodeError:
		continue
	if entry.get("message_type") == "summary" and entry.get("snapshot_id"):
		print(entry["snapshot_id"])
		break
else:
	raise SystemExit("Restic did not report a snapshot ID")
PY
)"

compose run --rm -T --no-deps backup forget \
        --host zhrms-production \
        --path "/data/sites/$SITE_NAME/private/backups" \
	--keep-daily "${BACKUP_KEEP_DAILY:-7}" \
	--keep-weekly "${BACKUP_KEEP_WEEKLY:-4}" \
	--keep-monthly "${BACKUP_KEEP_MONTHLY:-12}" \
	--prune

compose run --rm -T --no-deps backend python3 - "$SITE_NAME" <<'PY'
from pathlib import Path
import sys

backup_dir = Path("sites") / sys.argv[1] / "private" / "backups"
suffixes = (
	"-database.sql.gz",
	"-database.sql",
	"-files.tar",
	"-private-files.tar",
)
groups = {}
for path in backup_dir.iterdir():
	if not path.is_file():
		continue
	for suffix in suffixes:
		if path.name.endswith(suffix):
			groups.setdefault(path.name[: -len(suffix)], []).append(path)
			break

ordered = sorted(
	groups.values(),
	key=lambda files: max(path.stat().st_mtime for path in files),
	reverse=True,
)
removed = 0
for files in ordered[2:]:
	for path in files:
		path.unlink()
		removed += 1
print(f"Removed {removed} older local backup files after encrypted upload.")
PY

printf '%s\n' "$snapshot_id" >&3
