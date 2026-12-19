from datetime import date, datetime, timedelta

import frappe
from frappe.utils import escape_html, getdate, now_datetime

from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee
from erpnext.setup.doctype.holiday_list.holiday_list import is_holiday

from hrms.controllers.attendance_reminder_rules import (
	get_punch_status,
	get_reminder_events,
	get_reminder_key,
	is_reminder_due,
	should_attempt_push,
	should_expire_reminder,
	should_send_for_punch_state,
	should_skip_for_schedule,
)
from hrms.hr.doctype.shift_assignment.shift_assignment import (
	get_employee_shift,
	get_employee_shift_timings,
)

EMPLOYEE_BATCH_SIZE = 200


def run_attendance_reminders() -> None:
	"""Queue eligible, shift-relative attendance reminders for linked active employees."""
	if frappe.conf.get("disable_attendance_reminders"):
		return

	current_datetime = now_datetime()
	try:
		expire_stale_reminders(current_datetime)
	except Exception:
		frappe.log_error(
			title="Attendance reminder expiry cleanup failed",
			message=frappe.get_traceback(),
		)

	offset = 0
	while True:
		employees = frappe.get_all(
			"Employee",
			filters={"status": "Active", "user_id": ("is", "set")},
			fields=["name", "employee_name", "user_id"],
			order_by="name",
			limit_start=offset,
			limit_page_length=EMPLOYEE_BATCH_SIZE,
		)
		if not employees:
			break

		enabled_users = set(
			frappe.get_all(
				"User",
				filters={"name": ["in", [employee.user_id for employee in employees]], "enabled": 1},
				pluck="name",
			)
		)
		for employee in employees:
			if employee.user_id not in enabled_users:
				continue
			try:
				process_employee_reminders(employee, current_datetime)
			except Exception:
				frappe.log_error(
					title=f"Attendance reminder processing failed for {employee.name}",
					message=frappe.get_traceback(),
				)

		offset += EMPLOYEE_BATCH_SIZE


def process_employee_reminders(employee: dict, current_datetime: datetime) -> None:
	shifts = get_employee_shift_timings(employee.name, current_datetime, consider_default_shift=True)
	seen_shift_instances = set()
	for shift in shifts:
		if not shift:
			continue
		shift_type = shift.shift_type
		shift_start = shift.start_datetime
		instance = (shift_type.name, shift_start)
		if instance in seen_shift_instances:
			continue
		seen_shift_instances.add(instance)

		events = get_reminder_events(
			shift_start,
			shift.end_datetime,
			shift.actual_start,
			shift.actual_end,
		)
		for reminder_type, scheduled_at in events:
			if is_reminder_due(scheduled_at, current_datetime):
				process_reminder(employee, shift, reminder_type, scheduled_at, current_datetime)


def expire_stale_reminders(current_datetime: datetime) -> None:
	stale_reminders = frappe.get_all(
		"Attendance Reminder Log",
		filters={
			"status": ["in", ["Pending", "Unavailable", "Failed"]],
			"expires_at": ["<", current_datetime],
		},
		fields=["name", "status", "expires_at"],
		order_by="expires_at asc",
		limit_page_length=EMPLOYEE_BATCH_SIZE,
	)
	for reminder in stale_reminders:
		if should_expire_reminder(reminder.status, reminder.expires_at, current_datetime):
			frappe.db.set_value(
				"Attendance Reminder Log", reminder.name, "status", "Expired", update_modified=False
			)


def process_reminder(
	employee: dict,
	shift: dict,
	reminder_type: str,
	scheduled_at: datetime,
	current_datetime: datetime,
) -> None:
	shift_type = frappe.get_cached_doc("Shift Type", shift.shift_type.name)
	shift_start = shift.start_datetime
	key = get_reminder_key(employee.name, shift_type.name, shift_start, reminder_type)
	reminder = get_or_create_reminder(
		key,
		employee,
		shift_type.name,
		shift_start,
		reminder_type,
		scheduled_at + timedelta(minutes=5),
	)
	if not reminder:
		return

	if reminder.status in ("Submitted", "Skipped", "Expired"):
		return
	if reminder.expires_at < current_datetime:
		reminder.db_set("status", "Expired", update_modified=False)
		return
	if not should_attempt_push(
		reminder.status,
		reminder.push_attempts,
		reminder.last_attempt,
		reminder.expires_at,
		current_datetime,
	):
		return

	current_employee = frappe.db.get_value("Employee", employee.name, ["status", "user_id"], as_dict=True)
	if (
		not current_employee
		or current_employee.status != "Active"
		or current_employee.user_id != employee.user_id
		or not frappe.db.get_value("User", employee.user_id, "enabled")
	):
		reminder.db_set("status", "Skipped", update_modified=False)
		return

	current_shift = get_employee_shift(employee.name, current_datetime, consider_default_shift=True)
	if (
		not current_shift
		or current_shift.shift_type.name != shift_type.name
		or current_shift.start_datetime != shift_start
	):
		reminder.db_set("status", "Skipped", update_modified=False)
		return

	attendance_date = getdate(shift_start)
	holiday_list = shift_type.holiday_list or get_holiday_list_for_employee(
		employee.name, raise_exception=False, as_on=attendance_date
	)
	holiday = bool(holiday_list and is_holiday(holiday_list, attendance_date))
	full_day_leave, half_day_leave = get_leave_status(employee.name, attendance_date)
	if should_skip_for_schedule(
		holiday,
		bool(shift_type.mark_auto_attendance_on_holidays),
		full_day_leave,
		half_day_leave,
	):
		reminder.db_set("status", "Skipped", update_modified=False)
		return

	checkins = frappe.get_all(
		"Employee Checkin",
		filters={
			"employee": employee.name,
			"shift": shift_type.name,
			"time": ["between", [shift.actual_start, shift.actual_end]],
			"offshift": 0,
		},
		fields=["time", "log_type"],
		order_by="time asc",
	)
	has_punched_in, has_punched_out = get_punch_status(checkins, shift_type.determine_check_in_and_check_out)
	if not should_send_for_punch_state(reminder_type, has_punched_in, has_punched_out):
		reminder.db_set("status", "Skipped", update_modified=False)
		return

	try:
		checkins = frappe.get_all(
			"Employee Checkin",
			filters={
				"employee": employee.name,
				"shift": shift_type.name,
				"time": ["between", [shift.actual_start, shift.actual_end]],
				"offshift": 0,
			},
			fields=["time", "log_type"],
			order_by="time asc",
		)
		has_punched_in, has_punched_out = get_punch_status(
			checkins, shift_type.determine_check_in_and_check_out
		)
		if not should_send_for_punch_state(reminder_type, has_punched_in, has_punched_out):
			reminder.db_set("status", "Skipped", update_modified=False)
			return

		reminder.db_set(
			{
				"push_attempts": reminder.push_attempts + 1,
				"last_attempt": current_datetime,
				"status": "Pending",
				"last_error": "",
			},
			update_modified=False,
		)
		notification = create_or_retry_notification(reminder, employee, shift_type, reminder_type)
		reminder.db_set(
			{
				"pwa_notification": notification.name,
				"push_submission_status": notification.push_submission_status,
				"status": "Pending"
				if notification.push_submission_status == "Not Attempted"
				else notification.push_submission_status,
				"last_error": notification.push_error or "",
			},
			update_modified=False,
		)
	except Exception:
		reminder.db_set(
			{
				"status": "Failed",
				"last_error": frappe.get_traceback(),
			},
			update_modified=False,
		)
		frappe.log_error(
			title=f"Attendance reminder delivery failed for {employee.name}",
			message=frappe.get_traceback(),
		)


def get_or_create_reminder(
	key: str,
	employee: dict,
	shift_type: str,
	shift_start: datetime,
	reminder_type: str,
	expires_at: datetime,
):
	reminder_log = frappe.qb.DocType("Attendance Reminder Log")
	locked = (
		frappe.qb.from_(reminder_log)
		.select(reminder_log.name)
		.where(reminder_log.name == key)
		.for_update()
		.run(as_dict=True)
	)
	if locked:
		return frappe.get_doc("Attendance Reminder Log", locked[0].name)

	reminder = frappe.get_doc(
		{
			"doctype": "Attendance Reminder Log",
			"reminder_key": key,
			"employee": employee.name,
			"employee_user": employee.user_id,
			"shift_type": shift_type,
			"shift_start": shift_start,
			"reminder_type": reminder_type,
			"status": "Pending",
			"push_attempts": 0,
			"expires_at": expires_at,
		}
	)
	try:
		reminder.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		return None
	return reminder


def get_leave_status(employee: str, attendance_date: date) -> tuple[bool, bool]:
	leaves = frappe.get_all(
		"Leave Application",
		filters={
			"employee": employee,
			"docstatus": 1,
			"status": "Approved",
			"from_date": ("<=", attendance_date),
			"to_date": (">=", attendance_date),
		},
		fields=["half_day", "half_day_date"],
	)
	full_day_leave = False
	half_day_leave = False
	for leave in leaves:
		if not leave.half_day:
			full_day_leave = True
		elif leave.half_day_date and getdate(leave.half_day_date) == attendance_date:
			half_day_leave = True
	return full_day_leave, half_day_leave


def create_or_retry_notification(reminder, employee, shift_type, reminder_type):
	if reminder.pwa_notification:
		notification = frappe.get_doc("PWA Notification", reminder.pwa_notification)
		notification.send_push_notification()
		return notification

	title, body = get_notification_content(employee.employee_name, shift_type.name, reminder_type)
	notification = frappe.get_doc(
		{
			"doctype": "PWA Notification",
			"to_user": employee.user_id,
			"notification_title": title,
			"message": body,
			"reference_document_type": "Attendance",
			"reference_document_name": reminder.shift_start.date().isoformat(),
		}
	)
	notification.insert(ignore_permissions=True)
	return notification


def get_notification_content(employee_name: str, shift_name: str, reminder_type: str) -> tuple[str, str]:
	name = escape_html(employee_name or "")
	shift = escape_html(shift_name)
	if reminder_type == "before_shift_start":
		return (
			frappe._("Time to Punch In"),
			frappe._(
				"Good morning, {0}. Your {1} shift starts in 5 minutes. Please mark your attendance."
			).format(name, shift),
		)
	if reminder_type == "missed_punch_in":
		return (
			frappe._("Attendance Reminder"),
			frappe._(
				"{0}, your {1} shift has started, but your punch-in is pending. Open the application to mark your attendance."
			).format(name, shift),
		)
	if reminder_type == "shift_end":
		return (
			frappe._("Time to Punch Out"),
			frappe._("Your {0} shift has ended. Please complete your check-out.").format(shift),
		)
	return (
		frappe._("Attendance Reminder"),
		frappe._(
			"{0}, your punch-out for the {1} shift is still pending. Please mark your attendance."
		).format(name, shift),
	)
