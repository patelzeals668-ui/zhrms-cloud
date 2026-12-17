import math

import frappe
from frappe import _


def validate_employee_checkin(doc, method=None):
	user = frappe.session.user
	if user == "Guest":
		return

	if {"System Manager", "HR Manager"}.intersection(frappe.get_roles(user)):
		return

	own_employee = frappe.db.get_value("Employee", {"user_id": user}, "name")
	if not own_employee:
		return
	if doc.employee != own_employee:
		frappe.throw(_("Employees may only record their own check-ins."), frappe.PermissionError)

	if not frappe.flags.get("smart_attendance_punch"):
		frappe.throw(_("Use the employee check-in screen to record attendance."), frappe.PermissionError)

	if not doc.custom_client_request_id:
		frappe.throw(_("A unique check-in request ID is required."))

	accuracy = doc.custom_gps_accuracy_m
	if accuracy is None or not math.isfinite(float(accuracy)) or accuracy <= 0:
		frappe.throw(_("A valid GPS accuracy measurement is required."))

	max_accuracy = float(frappe.conf.get("smart_attendance_max_accuracy_m", 100))
	if accuracy > max_accuracy:
		frappe.throw(_("GPS accuracy must be {0} meters or better.").format(f"{max_accuracy:g}"))

	if doc.latitude is None or doc.longitude is None:
		frappe.throw(_("GPS coordinates are required for employee check-ins."))
