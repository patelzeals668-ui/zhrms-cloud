import importlib
import importlib.util
import unittest
from datetime import datetime


MODULE = "hrms.controllers.attendance_reminder_rules"


class TestAttendanceReminderRules(unittest.TestCase):
	def setUp(self):
		self.assertIsNotNone(
			importlib.util.find_spec(MODULE),
			"Attendance reminder rules module must be added before these tests can run.",
		)
		self.rules = importlib.import_module(MODULE)

	def test_resolves_shift_relative_reminders_within_punch_windows(self):
		shift_start = datetime(2026, 12, 17, 9)
		shift_end = datetime(2026, 12, 17, 18)

		reminders = self.rules.get_reminder_events(
			shift_start,
			shift_end,
			check_in_opens_at=datetime(2026, 12, 17, 8, 55),
			check_out_closes_at=datetime(2026, 12, 17, 18, 15),
		)
		self.assertEqual(
			reminders,
			[
				("before_shift_start", datetime(2026, 12, 17, 8, 55)),
				("missed_punch_in", datetime(2026, 12, 17, 9, 15)),
				("shift_end", datetime(2026, 12, 17, 18)),
				("missed_punch_out", datetime(2026, 12, 17, 18, 15)),
			],
		)

	def test_resolves_overnight_reminders_on_the_correct_calendar_day(self):
		shift_start = datetime(2026, 12, 17, 22)
		shift_end = datetime(2026, 12, 18, 6)

		reminders = self.rules.get_reminder_events(
			shift_start,
			shift_end,
			check_in_opens_at=datetime(2026, 12, 17, 21),
			check_out_closes_at=datetime(2026, 12, 18, 6, 15),
		)

		self.assertEqual(
			reminders,
			[
				("before_shift_start", datetime(2026, 12, 17, 21, 55)),
				("missed_punch_in", datetime(2026, 12, 17, 22, 15)),
				("shift_end", datetime(2026, 12, 18, 6)),
				("missed_punch_out", datetime(2026, 12, 18, 6, 15)),
			],
		)

	def test_omits_reminders_outside_configured_checkin_and_checkout_windows(self):
		shift_start = datetime(2026, 12, 17, 9)
		shift_end = datetime(2026, 12, 17, 18)

		reminders = self.rules.get_reminder_events(
			shift_start,
			shift_end,
			check_in_opens_at=shift_start,
			check_out_closes_at=datetime(2026, 12, 17, 18, 10),
		)

		self.assertEqual([kind for kind, _ in reminders], ["missed_punch_in", "shift_end"])

	def test_punch_state_supports_alternating_and_explicit_log_modes(self):
		alternating = "Alternating entries as IN and OUT during the same shift"
		explicit = "Strictly based on Log Type in Employee Checkin"

		self.assertEqual(
			self.rules.get_punch_status([{"log_type": ""}], alternating),
			(True, False),
		)
		self.assertEqual(
			self.rules.get_punch_status([{"log_type": ""}, {"log_type": ""}], alternating),
			(True, True),
		)
		self.assertEqual(
			self.rules.get_punch_status(
				[{"log_type": "IN"}, {"log_type": "OUT"}],
				explicit,
			),
			(True, True),
		)
		self.assertEqual(
			self.rules.get_punch_status([{"log_type": "IN"}], explicit),
			(True, False),
		)

	def test_stale_reminders_expire_instead_of_sending_after_downtime(self):
		scheduled_at = datetime(2026, 12, 17, 9, 15)

		self.assertTrue(
			self.rules.is_reminder_due(scheduled_at, datetime(2026, 12, 17, 9, 17))
		)
		self.assertFalse(
			self.rules.is_reminder_due(scheduled_at, datetime(2026, 12, 17, 9, 21))
		)

	def test_punch_reminders_are_suppressed_after_the_corresponding_punch(self):
		should_send = getattr(self.rules, "should_send_for_punch_state", None)
		self.assertTrue(callable(should_send), "Punch-state filtering must be implemented.")
		self.assertFalse(should_send("before_shift_start", True, False))
		self.assertFalse(should_send("missed_punch_in", True, False))
		self.assertTrue(should_send("missed_punch_in", False, False))
		self.assertFalse(should_send("shift_end", False, False))
		self.assertTrue(should_send("shift_end", True, False))
		self.assertFalse(should_send("missed_punch_out", True, True))

	def test_leave_and_holidays_suppress_reminders_unless_shift_attendance_on_holidays_is_enabled(self):
		should_skip = getattr(self.rules, "should_skip_for_schedule", None)
		self.assertTrue(callable(should_skip), "Leave and holiday filtering must be implemented.")
		self.assertTrue(should_skip(False, False, full_day_leave=True, half_day_leave=False))
		self.assertTrue(should_skip(False, False, full_day_leave=False, half_day_leave=True))
		self.assertTrue(should_skip(True, False, full_day_leave=False, half_day_leave=False))
		self.assertFalse(should_skip(True, True, full_day_leave=False, half_day_leave=False))
		self.assertFalse(should_skip(False, False, full_day_leave=False, half_day_leave=False))

	def test_push_retries_are_bounded_and_expire_after_the_short_delivery_window(self):
		should_attempt = getattr(self.rules, "should_attempt_push", None)
		self.assertTrue(callable(should_attempt), "Push retry limits must be implemented.")
		now = datetime(2026, 12, 17, 9, 15)
		expires_at = datetime(2026, 12, 17, 9, 20)
		last_attempt = datetime(2026, 12, 17, 9, 14)

		self.assertTrue(should_attempt("Pending", 0, None, expires_at, now))
		self.assertFalse(should_attempt("Submitted", 1, last_attempt, expires_at, now))
		self.assertFalse(should_attempt("Failed", 1, now, expires_at, now))
		self.assertTrue(should_attempt("Unavailable", 1, last_attempt, expires_at, now))
		self.assertFalse(should_attempt("Failed", 3, last_attempt, expires_at, now))
		self.assertFalse(
			should_attempt(
				"Failed",
				1,
				last_attempt,
				expires_at,
				datetime(2026, 12, 17, 9, 21),
			)
		)

	def test_expired_unsubmitted_reminders_are_expirable_but_terminal_states_are_not(self):
		should_expire = getattr(self.rules, "should_expire_reminder", None)
		self.assertTrue(callable(should_expire), "Stale reminder logs must be expirable.")
		expires_at = datetime(2026, 12, 17, 9, 20)
		now = datetime(2026, 12, 17, 9, 21)

		self.assertTrue(should_expire("Pending", expires_at, now))
		self.assertTrue(should_expire("Unavailable", expires_at, now))
		self.assertTrue(should_expire("Failed", expires_at, now))
		self.assertFalse(should_expire("Submitted", expires_at, now))
		self.assertFalse(should_expire("Skipped", expires_at, now))
		self.assertFalse(should_expire("Failed", expires_at, expires_at))

	def test_push_submission_status_reflects_the_relay_result(self):
		get_status = getattr(self.rules, "get_push_submission_status", None)
		self.assertTrue(callable(get_status), "Push relay submission results must be recorded.")
		self.assertEqual(get_status(True), "Submitted")
		self.assertEqual(get_status(False), "Failed")

	def test_reminder_identity_is_stable_and_scoped_to_shift_instance(self):
		shift_start = datetime(2026, 12, 17, 9)

		first = self.rules.get_reminder_key("EMP-1", "Day Shift", shift_start, "shift_end")
		retry = self.rules.get_reminder_key("EMP-1", "Day Shift", shift_start, "shift_end")
		other_shift = self.rules.get_reminder_key(
			"EMP-1", "Day Shift", datetime(2026, 12, 18, 9), "shift_end"
		)

		self.assertEqual(first, retry)
		self.assertNotEqual(first, other_shift)

	def test_attendance_notification_route_matches_the_employee_app_route(self):
		get_route = getattr(self.rules, "get_attendance_notification_route", None)
		self.assertTrue(callable(get_route), "Attendance notification deep links must be defined.")
		self.assertEqual(get_route(), "/dashboard/attendance")
