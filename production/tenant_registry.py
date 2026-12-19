#!/usr/bin/env python3

import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

REGISTRY = Path(os.environ.get("TENANT_REGISTRY_FILE", "/etc/zhrms/tenant-domains.txt"))
LANDING_DOMAIN = os.environ.get("LANDING_DOMAIN", "").strip().lower()
DOMAIN_RE = re.compile(
	r"(?=.{1,253}\Z)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z"
)


def registered_domains():
	domains = set()
	for raw_line in REGISTRY.read_text(encoding="utf-8").splitlines():
		domain = raw_line.strip().lower()
		if not domain or domain.startswith("#"):
			continue
		if not DOMAIN_RE.fullmatch(domain):
			raise ValueError(f"Invalid tenant domain in {REGISTRY}: {domain!r}")
		domains.add(domain)
	return domains


def authorized_domains():
	domains = registered_domains()
	if LANDING_DOMAIN:
		if not DOMAIN_RE.fullmatch(LANDING_DOMAIN):
			raise ValueError("Invalid landing domain configuration")
		domains.add(LANDING_DOMAIN)
	return domains


class Handler(BaseHTTPRequestHandler):
	def do_GET(self):
		parsed = urlparse(self.path)
		if parsed.path != "/authorize":
			self.send_error(404)
			return
		domain = parse_qs(parsed.query).get("domain", [""])[0].lower().rstrip(".")
		try:
			allowed = domain in authorized_domains()
		except (OSError, ValueError):
			self.send_error(503)
			return
		if not allowed:
			self.send_error(403)
			return
		self.send_response(204)
		self.end_headers()

	def log_message(self, _format, *_args):
		return


if __name__ == "__main__":
	ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
