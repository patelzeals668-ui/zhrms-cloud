from pathlib import Path

import frappe


def apply_branding():
	logo = _get_public_file("the-after-hrms.svg")
	favicon = _get_public_file("the-after-icon.svg")

	settings = frappe.get_single("Website Settings")
	settings.app_name = "THE AFTER HRMS"
	settings.app_logo = logo
	settings.favicon = favicon
	settings.save(ignore_permissions=True)


def _get_public_file(file_name: str) -> str:
	existing = frappe.db.get_value("File", {"file_name": file_name, "is_private": 0}, "file_url")
	if existing:
		return existing

	path = Path(frappe.get_app_path("smart_attendance", "public", "images", file_name))
	file_doc = frappe.get_doc(
		{
			"doctype": "File",
			"file_name": file_name,
			"folder": "Home",
			"content": path.read_bytes(),
			"is_private": 0,
		}
	).insert(ignore_permissions=True)
	return file_doc.file_url
