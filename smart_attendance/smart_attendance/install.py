import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def after_install():
	create_attendance_fields()


def after_migrate():
	if frappe.db.exists("DocType", "Employee Checkin"):
		create_attendance_fields()


def create_attendance_fields():
	create_custom_fields(
		{
			"Employee Checkin": [
				{
					"fieldname": "custom_gps_accuracy_m",
					"label": "GPS Accuracy (m)",
					"fieldtype": "Float",
					"insert_after": "longitude",
					"read_only": 1,
					"precision": "2",
				},
				{
					"fieldname": "custom_gps_captured_at",
					"label": "GPS Captured At",
					"fieldtype": "Datetime",
					"insert_after": "custom_gps_accuracy_m",
					"read_only": 1,
				},
				{
					"fieldname": "custom_punch_photo",
					"label": "Punch Photo",
					"fieldtype": "Attach Image",
					"insert_after": "custom_gps_captured_at",
					"read_only": 1,
				},
				{
					"fieldname": "custom_location_map_url",
					"label": "Punch Location Map",
					"fieldtype": "Data",
					"options": "URL",
					"insert_after": "custom_punch_photo",
					"read_only": 1,
				},
				{
					"fieldname": "custom_client_request_id",
					"label": "Client Request ID",
					"fieldtype": "Data",
					"insert_after": "custom_location_map_url",
					"read_only": 1,
					"hidden": 1,
					"unique": 1,
				},
				{
					"fieldname": "custom_face_verification_status",
					"label": "Face Verification",
					"fieldtype": "Select",
					"options": "Disabled\nNot Verified",
					"default": "Disabled",
					"insert_after": "custom_client_request_id",
					"read_only": 1,
				},
				{
					"fieldname": "custom_liveness_status",
					"label": "Liveness Verification",
					"fieldtype": "Select",
					"options": "Disabled\nNot Verified",
					"default": "Disabled",
					"insert_after": "custom_face_verification_status",
					"read_only": 1,
				},
			]
		},
		update=True,
		ignore_validate=True,
	)
