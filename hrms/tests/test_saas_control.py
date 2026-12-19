import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from hrms.api.saas_control import _normalize_workspace
from hrms.api.saas_provisioning import _claim_site, _extract_reset_url, _register_domain


class TestSaaSControlHelpers(FrappeTestCase):
	def test_workspace_normalization_and_hostile_values(self):
		self.assertEqual(_normalize_workspace("  Acme-HR  "), "acme-hr")
		for value in ("admin", "acme--hr", "-acme", "acme.", "acme.example.test", "a" * 33):
			with self.subTest(value=value), self.assertRaises(frappe.ValidationError):
				_normalize_workspace(value)

	def test_reset_link_must_belong_to_the_provisioned_tenant(self):
		link = "https://acme.zautomation.tech/update-password?key=one-time-token"
		self.assertEqual(
			_extract_reset_url(f"{{'reset_url': '{link}'}}", "acme.zautomation.tech"),
			link,
		)
		with self.assertRaises(frappe.ValidationError):
			_extract_reset_url(
				"https://attacker.example/update-password?key=one-time-token",
				"acme.zautomation.tech",
			)

	def test_provisioning_claim_refuses_site_and_claim_symlinks(self):
		with tempfile.TemporaryDirectory(prefix="saas-site-claim-") as directory:
			bench_path = Path(directory)
			sites = bench_path / "sites"
			sites.mkdir()
			existing_site = sites / "existing-site"
			existing_site.mkdir()
			tenant_site = sites / "tenant.example.test"
			tenant_site.symlink_to(existing_site, target_is_directory=True)
			with self.assertRaises(frappe.ValidationError):
				_claim_site(bench_path, tenant_site.name, "tenant-a")

			tenant_site.unlink()
			claims = sites / ".saas-provisioning-claims"
			claims.mkdir()
			(claims / "existing-claim.json").write_text('{"tenant": "tenant-a"}', encoding="utf-8")
			(claims / "tenant.example.test.json").symlink_to(claims / "existing-claim.json")
			tenant_site.mkdir()
			with self.assertRaises(frappe.ValidationError):
				_claim_site(bench_path, tenant_site.name, "tenant-a")

	def test_domain_registration_is_atomic_and_preserves_existing_sites(self):
		with tempfile.TemporaryDirectory(prefix="saas-domain-registry-") as directory:
			registry = Path(directory) / "tenant-domains.txt"
			registry.write_text("existing.zautomation.tech\n", encoding="utf-8")
			with patch.dict(os.environ, {"TENANT_REGISTRY_FILE": str(registry)}):
				_register_domain("new.zautomation.tech")

			self.assertEqual(
				registry.read_text(encoding="utf-8"),
				"existing.zautomation.tech\nnew.zautomation.tech\n",
			)
			self.assertEqual(registry.stat().st_mode & 0o777, 0o644)


if __name__ == "__main__":
	unittest.main()
