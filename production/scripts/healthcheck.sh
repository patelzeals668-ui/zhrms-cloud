#!/usr/bin/env bash

set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

DOMAIN="${DOMAIN:-$(read_env_value DOMAIN)}"
if [[ -z "$DOMAIN" ]]; then
	printf 'DOMAIN is not configured in %s\n' "$ENV_FILE" >&2
	exit 1
fi

BASE_URL="https://$DOMAIN"
CURL=(curl --fail --silent --show-error --location --max-time 20)

check_url() {
	local path="$1"
	"${CURL[@]}" "$BASE_URL$path" >/dev/null
	printf 'OK %s%s\n' "$BASE_URL" "$path"
}

ping_response="$("${CURL[@]}" "$BASE_URL/api/method/ping")"
if [[ "$ping_response" != *pong* ]]; then
	printf 'Frappe ping returned an unexpected response.\n' >&2
	exit 1
fi
printf 'OK %s/api/method/ping\n' "$BASE_URL"

check_url /desk
check_url /hrms
"${CURL[@]}" "$BASE_URL/socket.io/?EIO=4&transport=polling" >/dev/null
printf 'OK %s/socket.io/ (polling handshake)\n' "$BASE_URL"
