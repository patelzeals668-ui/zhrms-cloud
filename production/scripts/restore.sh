#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

SNAPSHOT_ID=""
CONFIRMED=0
ROLLBACK=0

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
		--rollback)
			CONFIRMED=1
			ROLLBACK=1
			shift
			;;
		*)
			printf 'Unknown restore option: %s\n' "$1" >&2
			exit 2
			;;
	esac
done

if [[ ! "$SNAPSHOT_ID" =~ ^[[:xdigit:]]{8,64}$ ]]; then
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

SITE_NAME="${SITE_NAME:-$(read_env_value SITE_NAME)}"
if [[ -z "$SITE_NAME" ]]; then
	printf 'SITE_NAME is not configured in %s\n' "$ENV_FILE" >&2
	exit 1
fi

if (( ! ROLLBACK )); then
	"$SCRIPT_DIR/backup.sh" pre-restore >/dev/null
fi

compose run --rm -T --no-deps restore-stage-cleaner
compose run --rm -T --no-deps backup restore "$SNAPSHOT_ID" --target /data/restore

if (( ! ROLLBACK )); then
	compose run --rm -T --no-deps --entrypoint bash backend -ec \
		'bench --site "$1" set-maintenance-mode on' _ "$SITE_NAME"
fi
compose stop frontend websocket scheduler queue-short queue-long
compose stop backend

export DB_ROOT_PASSWORD
DB_ROOT_PASSWORD="$(read_env_value DB_ROOT_PASSWORD)"
compose run --rm -T --no-deps -e DB_ROOT_PASSWORD -e SITE_NAME="$SITE_NAME" backend bash -ec '
	set -euo pipefail
	backup_dir="/restore/data/sites/$SITE_NAME/private/backups"
	db_file="$(find "$backup_dir" -maxdepth 1 -type f \( -name "*-database.sql" -o -name "*-database.sql.gz" \) | sort | tail -n 1)"
	public_files="$(find "$backup_dir" -maxdepth 1 -type f -name "*-files.tar" ! -name "*-private-files.tar" ! -name "*-private-files.tar" ! -name "*-private-files.tar" ! -name "*-private-files.tar" | sort | tail -n 1)"
	private_files="$(find "$backup_dir" -maxdepth 1 -type f -name "*-private-files.tar" | sort | tail -n 1)"
	test -n "$db_file"
	test -n "$public_files"
	test -n "$private_files"
	bench --site "$SITE_NAME" restore "$db_file" \
		--with-public-files "$public_files" \
		--with-private-files "$private_files" \
		--db-root-password "$DB_ROOT_PASSWORD" \
		--force
'

compose run --rm -T --no-deps backend bench --site "$SITE_NAME" migrate
compose run --rm -T --no-deps backend bench --site "$SITE_NAME" set-maintenance-mode off
compose up -d
"$SCRIPT_DIR/healthcheck.sh"
