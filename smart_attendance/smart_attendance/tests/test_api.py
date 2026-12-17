import base64
import io
from datetime import datetime
from unittest.mock import patch

import frappe
from frappe.tests import UnitTestCase
from PIL import Image

from smart_attendance.api import (
	_decode_photo,
	_get_active_employee,
	_parse_gps_captured_at,
	_validate_gps,
	get_my_checkins,
	get_punch_settings,
)


class TestSmartAttendanceInputValidation(UnitTestCase):
	def test_accepts_valid_gps_values(self):
		self.assertEqual(_validate_gps(0, -73.98, 8.5), (0.0, -73.98, 8.5))

	def test_rejects_out_of_range_coordinates(self):
		with self.assertRaises(frappe.ValidationError):
			_validate_gps(91, 0, 5)

	def test_rejects_non_finite_accuracy(self):
		with self.assertRaises(frappe.ValidationError):
			_validate_gps(45, 10, "NaN")

	def test_converts_utc_gps_timestamp_to_site_timezone(self):
		with patch("smart_attendance.api.frappe.utils.get_system_timezone", return_value="Asia/Kolkata"):
			captured_at = _parse_gps_captured_at("2026-12-10T18:30:00.000Z")

		self.assertEqual(captured_at, datetime(2026, 12, 11, 0, 0))

	def test_preserves_naive_site_local_gps_timestamp(self):
		with patch("smart_attendance.api.frappe.utils.get_system_timezone", return_value="Asia/Kolkata"):
			captured_at = _parse_gps_captured_at("2026-12-11 00:00:00")

		self.assertEqual(captured_at, datetime(2026, 12, 11, 0, 0))

	def test_photo_is_sanitized_to_jpeg(self):
		image_data = io.BytesIO()
		Image.new("RGB", (4, 4), "teal").save(image_data, format="PNG")
		encoded = base64.b64encode(image_data.getvalue()).decode()

		result = _decode_photo(f"data:image/png;base64,{encoded}")

		with Image.open(io.BytesIO(result)) as image:
			self.assertEqual(image.format, "JPEG")

	def test_rejects_malformed_photo(self):
		with self.assertRaises(frappe.ValidationError):
			_decode_photo("data:image/jpeg;base64,not-valid-base64")

	def test_checkin_history_is_scoped_to_the_linked_employee(self):
		with (
			patch("smart_attendance.api._get_active_employee", return_value=frappe._dict(name="HR-EMP-001")),
			patch("smart_attendance.api.frappe.get_all", return_value=[]) as get_all,
		):
			result = get_my_checkins(
				start=4,
				page_length=250,
				filters=[["Employee Checkin", "log_type", "=", "IN"]],
			)

		self.assertEqual(result, [])
		self.assertEqual(
			get_all.call_args.kwargs["filters"],
			{"employee": "HR-EMP-001", "log_type": "IN"},
		)
		self.assertEqual(get_all.call_args.kwargs["limit_start"], 4)
		self.assertEqual(get_all.call_args.kwargs["limit_page_length"], 100)

	def test_checkin_history_rejects_employee_filter_override(self):
		with patch("smart_attendance.api._get_active_employee", return_value=frappe._dict(name="HR-EMP-001")):
			with self.assertRaises(frappe.ValidationError):
				get_my_checkins(
					filters=[["Employee Checkin", "employee", "=", "HR-EMP-OTHER"]]
				)

	def test_checkin_history_requires_one_active_employee(self):
		with (
			patch("smart_attendance.api._require_login"),
			patch("smart_attendance.api.frappe.get_all", return_value=[]),
		):
			with self.assertRaises(frappe.PermissionError):
				_get_active_employee()

	def test_required_photo_always_enables_camera_capture(self):
		config = {
			"smart_attendance_require_photo": 1,
			"smart_attendance_capture_photo": 0,
			"smart_attendance_max_accuracy_m": 75,
		}
		with (
			patch("smart_attendance.api._require_login"),
			patch("smart_attendance.api.frappe.db.get_single_value", return_value=1),
			patch("smart_attendance.api.frappe.conf", config),
		):
			settings = get_punch_settings()

		self.assertTrue(settings["require_photo"])
		self.assertTrue(settings["capture_photo"])
		self.assertEqual(settings["max_accuracy_m"], 75)
