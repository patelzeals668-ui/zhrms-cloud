#!/usr/bin/env bash

set -euo pipefail

FRAPPE_BENCH_DIR="${FRAPPE_BENCH_DIR:-/home/frappe/frappe-bench}"

if [ -d "$FRAPPE_BENCH_DIR/apps/frappe" ]; then
	cd "$FRAPPE_BENCH_DIR"
	mkdir -p sites
	printf '%s\n' frappe erpnext india_payroll hrms smart_attendance > sites/apps.txt
	bench set-config -g db_host "${DB_HOST:-mariadb}"
	bench set-config -gp db_port "${DB_PORT:-3306}"
	bench set-config -g redis_cache "${REDIS_CACHE:-redis://redis:6379}"
	bench set-config -g redis_queue "${REDIS_QUEUE:-redis://redis:6379}"
	bench set-config -g redis_socketio "${REDIS_QUEUE:-redis://redis:6379}"
	bench set-config -gp socketio_port 9000
	exec bench start
fi

echo "Error: Frappe app not found in bench directory: $FRAPPE_BENCH_DIR" >&2
exit 1