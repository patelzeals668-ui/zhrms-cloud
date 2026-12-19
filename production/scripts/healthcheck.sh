#!/usr/bin/env bash
set -Eeuo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

sites="$("$SCRIPT_DIR/list-sites.sh")"
[[ -n "$sites" ]]

while IFS= read -r site; do
    [[ -n "$site" ]] || continue

    BASE_URL="https://$site"

    echo "===== Checking $site ====="

    response="$(curl --fail --silent --show-error \
        --retry 5 --retry-delay 5 --max-time 30 \
        "$BASE_URL/api/method/ping")"

    [[ "$response" == *pong* ]]

    for path in /login /desk /hrms; do
        curl --fail --silent --show-error \
            --location --max-time 30 \
            "$BASE_URL$path" >/dev/null

        echo "PASS: $BASE_URL$path"
    done

    curl --fail --silent --show-error --max-time 30 \
        "$BASE_URL/socket.io/?EIO=4&transport=polling" \
        >/dev/null

    echo "PASS: Socket.IO $site"

done <<< "$sites"
