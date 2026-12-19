import base64
import binascii
import io
import math
import uuid
from datetime import datetime, timezone

import frappe
from frappe import _
from frappe.utils import cint, now_datetime


@frappe.whitelist()
def get_punch_settings() -> dict:
	_require_login()
	require_photo = bool(frappe.conf.get("smart_attendance_require_photo", 1))
	return {
		"require_geolocation": bool(frappe.db.get_single_value("HR Settings", "allow_geolocation_tracking")),
		"capture_photo": require_photo or bool(frappe.conf.get("smart_attendance_capture_photo", 1)),
		"require_photo": require_photo,
		"max_accuracy_m": _max_accuracy(),
		"face_verification_enabled": False,
		"liveness_enabled": False,
	}


@frappe.whitelist()
def get_my_checkins(start: int = 0, page_length: int = 20, filters=None) -> list[dict]:
	employee = _get_active_employee()
	start = cint(start)
	page_length = cint(page_length) or 20
	if start < 0:
		frappe.throw(_("The check-in list offset cannot be negative."))
	page_length = min(max(page_length, 1), 100)

	if isinstance(filters, str):
		filters = frappe.parse_json(filters)
	if filters is None:
		filters = []
	if not isinstance(filters, list):
		frappe.throw(_("Check-in filters must be a list."))

	query_filters = {"employee": employee.name}
	for item in filters:
		if not isinstance(item, list | tuple) or len(item) != 4:
			frappe.throw(_("Invalid check-in filter."))
		doctype, fieldname, operator, value = item
		if doctype != "Employee Checkin" or fieldname not in ("log_type", "shift") or operator != "=":
			frappe.throw(_("Unsupported check-in filter."))
		if fieldname == "log_type" and value not in ("IN", "OUT"):
			frappe.throw(_("Log type filter must be IN or OUT."))
		query_filters[fieldname] = value

	return frappe.get_all(
		"Employee Checkin",
		filters=query_filters,
		fields=[
			"name",
			"employee",
			"employee_name",
			"log_type",
			"time",
			"latitude",
			"longitude",
			"geolocation",
			"shift",
			"custom_gps_accuracy_m",
			"custom_gps_captured_at",
			"custom_punch_photo",
			"custom_location_map_url",
			"custom_face_verification_status",
			"custom_liveness_status",
		],
		order_by="time desc",
		limit_start=start,
		limit_page_length=page_length,
	)


@frappe.whitelist(methods=["POST"])
def record_punch(
	log_type: str,
	latitude: str | float,
	longitude: str | float,
	gps_accuracy_m: str | float,
	gps_captured_at: str,
	client_request_id: str,
	photo_data: str | None = None,
) -> dict:
	employee = _get_active_employee()

	if log_type not in ("IN", "OUT"):
		frappe.throw(_("Log type must be IN or OUT."))
	if not frappe.db.get_single_value("HR Settings", "allow_geolocation_tracking"):
		frappe.throw(_("GPS attendance is not enabled. Contact HR."))

	latitude, longitude, accuracy = _validate_gps(latitude, longitude, gps_accuracy_m)
	try:
		uuid.UUID(client_request_id)
	except (ValueError, TypeError, AttributeError):
		frappe.throw(_("A valid unique request ID is required."))
	# Serialize this employee's state transitions across workers and request retries.
	frappe.db.get_value("Employee", employee.name, "name", for_update=True)
	existing = frappe.db.get_value(
		"Employee Checkin",
		{"custom_client_request_id": client_request_id},
		[
			"name",
			"employee",
			"log_type",
			"time",
			"latitude",
			"longitude",
			"custom_gps_accuracy_m",
			"custom_punch_photo",
			"custom_location_map_url",
		],
		as_dict=True,
		for_update=True,
	)
	if existing:
		if existing.employee != employee.name or existing.log_type != log_type:
			frappe.throw(_("This request ID has already been used."))
		return {
			"name": existing.name,
			"time": existing.time,
			"latitude": existing.latitude,
			"longitude": existing.longitude,
			"gps_accuracy_m": existing.custom_gps_accuracy_m,
			"photo": existing.custom_punch_photo,
			"map_url": existing.custom_location_map_url,
			"face_verification_status": "Disabled",
			"liveness_status": "Disabled",
		}

	captured_at = _parse_gps_captured_at(gps_captured_at)
	server_time = now_datetime()
	if not -5 <= (server_time - captured_at).total_seconds() <= 60:
		frappe.throw(_("GPS data must be captured immediately before the check-in."))

	last_log_type = frappe.db.get_value(
		"Employee Checkin",
		{"employee": employee.name, "log_type": ["in", ["IN", "OUT"]]},
		"log_type",
		order_by="time desc, creation desc",
		for_update=True,
	)
	if last_log_type == log_type:
		frappe.throw(_("The next check-in must be {0}.").format("OUT" if log_type == "IN" else "IN"))

	require_photo = bool(frappe.conf.get("smart_attendance_require_photo", 1))
	if require_photo and not photo_data:
		frappe.throw(_("A camera photo is required for this check-in."))
	photo = _decode_photo(photo_data) if photo_data else None

	doc = frappe.get_doc(
		{
			"doctype": "Employee Checkin",
			"employee": employee.name,
			"employee_name": employee.employee_name,
			"log_type": log_type,
			"time": server_time,
			"latitude": latitude,
			"longitude": longitude,
			"custom_gps_accuracy_m": accuracy,
			"custom_gps_captured_at": captured_at,
			"custom_client_request_id": client_request_id,
			"custom_face_verification_status": "Disabled",
			"custom_liveness_status": "Disabled",
			"custom_location_map_url": (
				f"https://www.openstreetmap.org/?mlat={latitude}&mlon={longitude}#map=17/{latitude}/{longitude}"
			),
		}
	)

	previous_flag = frappe.flags.get("smart_attendance_punch")
	frappe.flags.smart_attendance_punch = True
	try:
		doc.insert(ignore_permissions=True)
	finally:
		frappe.flags.smart_attendance_punch = previous_flag

	if photo:
		file_doc = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": f"checkin-{doc.name}.jpg",
				"content": photo,
				"attached_to_doctype": "Employee Checkin",
				"attached_to_name": doc.name,
				"attached_to_field": "custom_punch_photo",
				"is_private": 1,
			}
		).insert(ignore_permissions=True)
		doc.db_set("custom_punch_photo", file_doc.file_url, update_modified=False)

	return {
		"name": doc.name,
		"time": doc.time,
		"latitude": doc.latitude,
		"longitude": doc.longitude,
		"gps_accuracy_m": accuracy,
		"photo": doc.custom_punch_photo,
		"map_url": doc.custom_location_map_url,
		"face_verification_status": "Disabled",
		"liveness_status": "Disabled",
	}


def _require_login():
	if frappe.session.user == "Guest":
		frappe.throw(_("Please sign in to record attendance."), frappe.PermissionError)


def _get_active_employee() -> dict:
	_require_login()
	employees = frappe.get_all(
		"Employee",
		filters={"user_id": frappe.session.user, "status": "Active"},
		fields=["name", "employee_name"],
		limit_page_length=2,
	)
	if len(employees) != 1:
		frappe.throw(
			_("Exactly one active employee record linked to your account is required."),
			frappe.PermissionError,
		)
	return frappe._dict(employees[0])


def _finite_number(value, label) -> float:
	try:
		number = float(value)
	except (TypeError, ValueError):
		frappe.throw(_("{0} must be a number.").format(label))
	if not math.isfinite(number):
		frappe.throw(_("{0} must be a finite number.").format(label))
	return number


def _validate_gps(latitude, longitude, accuracy) -> tuple[float, float, float]:
	latitude = _finite_number(latitude, _("Latitude"))
	longitude = _finite_number(longitude, _("Longitude"))
	accuracy = _finite_number(accuracy, _("GPS accuracy"))
	if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
		frappe.throw(_("GPS coordinates are out of range."))
	if accuracy <= 0 or accuracy > _max_accuracy():
		frappe.throw(
			_("GPS accuracy must be {0} meters or better.").format(frappe.format_value(_max_accuracy()))
		)
	return latitude, longitude, accuracy


def _parse_gps_captured_at(value: str):
	if not isinstance(value, str) or not value.strip():
		frappe.throw(_("A valid GPS capture timestamp is required."))
	try:
		captured_at = datetime.fromisoformat(value.replace("Z", "+00:00"))
	except (TypeError, ValueError):
		frappe.throw(_("A valid GPS capture timestamp is required."))
	if captured_at.tzinfo:
		captured_at = frappe.utils.convert_utc_to_system_timezone(
			captured_at.astimezone(timezone.utc)
		).replace(tzinfo=None)
	return captured_at


def _max_accuracy() -> float:
	max_accuracy = _finite_number(
		frappe.conf.get("smart_attendance_max_accuracy_m", 100), _("Maximum GPS accuracy")
	)
	if max_accuracy <= 0:
		frappe.throw(_("Maximum GPS accuracy must be greater than zero."))
	return max_accuracy


def _decode_photo(photo_data: str) -> bytes:
	if not isinstance(photo_data, str) or len(photo_data) > 4_000_000:
		frappe.throw(_("Camera photo is too large."))
	header, separator, encoded = photo_data.partition(",")
	if not separator or header not in ("data:image/jpeg;base64", "data:image/png;base64"):
		frappe.throw(_("Camera photo must be JPEG or PNG data."))
	try:
		content = base64.b64decode(encoded, validate=True)
	except (binascii.Error, ValueError):
		frappe.throw(_("Camera photo data is invalid."))
	if not content or len(content) > 2_500_000:
		frappe.throw(_("Camera photo must not exceed 2.5 MB."))

	try:
		from PIL import Image, ImageOps

		with Image.open(io.BytesIO(content)) as image:
			if image.format not in ("JPEG", "PNG") or image.width * image.height > 8_000_000:
				frappe.throw(_("Camera photo format or dimensions are not supported."))
			clean_image = ImageOps.exif_transpose(image).convert("RGB")
			sanitized = io.BytesIO()
			clean_image.save(sanitized, format="JPEG", quality=85, optimize=True)
	except (ImportError, OSError):
		frappe.throw(_("Camera photo could not be decoded."))
	return sanitized.getvalue()
