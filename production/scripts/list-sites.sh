#!/usr/bin/env bash
set -Eeuo pipefail

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

sites="$(
	compose run --rm -T --no-deps \
		--entrypoint bash backend -ec '
		shopt -s nullglob
		configs=(sites/*/site_config.json)
		((${#configs[@]})) || exit 0
		for config in "${configs[@]}"; do
			site="${config#sites/}"
			printf "%s\n" "${site%/site_config.json}"
		done
	'
)"
registry="$(tenant_registry_path)"
if [[ ! -f "$registry" ]]; then
	printf 'Tenant domain registry is missing: %s\n' "$registry" >&2
	exit 1
fi

declare -A registered=()
while IFS= read -r domain || [[ -n "$domain" ]]; do
	domain="${domain%%#*}"
	domain="${domain#${domain%%[![:space:]]*}}"
	domain="${domain%${domain##*[![:space:]]}}"
	[[ -n "$domain" ]] || continue
	validate_tenant_domain "$domain" || {
		printf 'Invalid hostname in tenant registry: %s\n' "$domain" >&2
		exit 1
	}
	[[ -z "${registered[$domain]+x}" ]] || {
		printf 'Duplicate hostname in tenant registry: %s\n' "$domain" >&2
		exit 1
	}
	registered["$domain"]=1
done < "$registry"

declare -A configured=()
while IFS= read -r site || [[ -n "$site" ]]; do
	[[ -n "$site" ]] || continue
	validate_tenant_domain "$site" || {
		printf 'Invalid Frappe site hostname: %s\n' "$site" >&2
		exit 1
	}
	configured["$site"]=1
done <<< "$sites"

for domain in "${!registered[@]}"; do
	[[ -n "${configured[$domain]+x}" ]] || {
		printf 'Registered tenant has no Frappe site: %s\n' "$domain" >&2
		exit 1
	}
done
for site in "${!configured[@]}"; do
	[[ -n "${registered[$site]+x}" ]] || {
		printf 'Frappe site is not registered for routing: %s\n' "$site" >&2
		exit 1
	}
done

printf '%s\n' "${!registered[@]}" | LC_ALL=C sort
