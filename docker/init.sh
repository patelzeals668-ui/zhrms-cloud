#!bin/bash

FRAPPE_BENCH_DIR="${FRAPPE_BENCH_DIR:-/home/frappe/frappe-bench}"

if [ -d "$FRAPPE_BENCH_DIR/apps/frappe" ]; then
    cd "$FRAPPE_BENCH_DIR"
    exec bench start
fi

echo "Error: Frappe app not found in bench directory: $FRAPPE_BENCH_DIR" >&2
exit 1