from datetime import datetime, time
from unittest.mock import patch

import frappe
from frappe.utils import getdate

from erpnext.setup.doctype.employee.test_employee import make_employee

from hrms.controllers.attendance_reminders import expire_stale_reminders, run_attendance_reminders
from hrms.controllers.attendance_reminder_rules import get_reminder_key
from hrms.hr.doctype.shift_type.test_shift_type import setup_shift_type
from hrms.tests.utils import HRMSTestSuite, make_user


class TestAttendanceReminders(HRMSTestSuite):
	def setUp(self):
		self.employee = make_employee("attendance.reminder.test@example.com", company="_Test Company")
		self.user = make_user("attendance.reminder.test@example.com", role="Employee")
		frappe.db.set_value("Employee", self.employee, "user_id", self.user)

		self.shift = setup_shift_type(
			shift_type="_Test Attendance Reminder Shift",
			start_time="09:00:00",
			end_time="18:00:00",
			begin_check_in_before_shift_start_time=5,
			allow_check_out_after_shift_end_time=15,
			determine_check_in_and_check_out="Strictly based on Log Type in Employee Checkin",
			mark_auto_attendance_on_holidays=0,
		)
		frappe.db.set_value("Employee", self.employee, "default_shift", self.shift.name)
		self.attendance_date = getdate()

	def test_expired_failed_reminder_log_is_marked_expired(self):
		shift_start = datetime.combine(self.attendance_date, time(9, 0))
		expires_at = datetime.combine(self.attendance_date, time(9, 0))
		key = get_reminder_key(self.employee, self.shift.name, shift_start, "before_shift_start")
		reminder = frappe.get_doc(
			{
				"doctype": "Attendance Reminder Log",
				"reminder_key": key,
				"employee": self.employee,
				"employee_user": self.user,
				"shift_type": self.shift.name,
				"shift_start": shift_start,
				"reminder_type": "before_shift_start",
				"status": "Failed",
				"push_attempts": 3,
				"expires_at": expires_at,
			}
		).insert(ignore_permissions=True)

		expire_stale_reminders(datetime.combine(self.attendance_date, time(9, 1)))

		self.assertEqual(
			frappe.db.get_value("Attendance Reminder Log", reminder.name, "status"),
			"Expired",
		)

	def test_missed_punch_in_creates_one_notification_across_duplicate_scheduler_runs(self):
		current_datetime = datetime.combine(self.attendance_date, time(9, 15))

		with patch("hrms.controllers.attendance_reminders.now_datetime", return_value=current_datetime):
			run_attendance_reminders()
			run_attendance_reminders()

		self.assertEqual(
			frappe.db.count(
				"PWA Notification",
				{"to_user": self.user, "reference_document_type": "Attendance"},
			),
			1,
		)
		self.assertEqual(
			frappe.db.count(
				"Attendance Reminder Log",
				{
					"employee": self.employee,
					"shift_start": current_datetime.replace(hour=9, minute=0),
					"reminder_type": "missed_punch_in",
				},
			),
			1,
		)

	def test_existing_punch_in_suppresses_missed_punch_in_notification(self):
		from hrms.hr.doctype.employee_checkin.test_employee_checkin import make_checkin

		current_datetime = datetime.combine(self.attendance_date, time(9, 15))
		make_checkin(
			self.employee,
			time=datetime.combine(self.attendance_date, time(9, 0)),
			log_type="IN",
		)

		with patch("hrms.controllers.attendance_reminders.now_datetime", return_value=current_datetime):
			run_attendance_reminders()

		self.assertEqual(
			frappe.db.count(
				"PWA Notification",
				{"to_user": self.user, "reference_document_type": "Attendance"},
			),
			0,
		)
		self.assertEqual(
			frappe.db.get_value(
				"Attendance Reminder Log",
				{
					"employee": self.employee,
					"shift_start": current_datetime.replace(hour=9, minute=0),
					"reminder_type": "missed_punch_in",
				},
				"status",
			),
			"Skipped",
		)
