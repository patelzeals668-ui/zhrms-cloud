from datetime import datetime, timedelta
from hashlib import sha256

STALE_REMINDER_WINDOW = timedelta(minutes=5)
MAX_PUSH_ATTEMPTS = 3
PUSH_RETRY_INTERVAL = timedelta(minutes=1)


def get_reminder_events(
	shift_start: datetime,
	shift_end: datetime,
	check_in_opens_at: datetime,
	check_out_closes_at: datetime,
) -> list[tuple[str, datetime]]:
	events = [
		("before_shift_start", shift_start - timedelta(minutes=5)),
		("missed_punch_in", shift_start + timedelta(minutes=15)),
		("shift_end", shift_end),
		("missed_punch_out", shift_end + timedelta(minutes=15)),
	]
	return [
		(kind, scheduled_at)
		for kind, scheduled_at in events
		if check_in_opens_at <= scheduled_at <= check_out_closes_at
	]


def get_punch_status(logs: list[dict], check_in_out_type: str) -> tuple[bool, bool]:
	if check_in_out_type == "Alternating entries as IN and OUT during the same shift":
		has_punched_in = bool(logs)
		has_punched_out = len(logs) >= 2 and len(logs) % 2 == 0
		return has_punched_in, has_punched_out

	has_punched_in = False
	has_punched_out = False
	for log in logs:
		if log.get("log_type") == "IN":
			has_punched_in = True
			has_punched_out = False
		elif log.get("log_type") == "OUT" and has_punched_in:
			has_punched_out = True

	return has_punched_in, has_punched_out


def should_send_for_punch_state(reminder_type: str, has_punched_in: bool, has_punched_out: bool) -> bool:
	if reminder_type in ("before_shift_start", "missed_punch_in"):
		return not has_punched_in
	if reminder_type in ("shift_end", "missed_punch_out"):
		return has_punched_in and not has_punched_out
	return False


def should_skip_for_schedule(
	is_holiday: bool,
	mark_attendance_on_holidays: bool,
	full_day_leave: bool,
	half_day_leave: bool,
) -> bool:
	return full_day_leave or half_day_leave or (is_holiday and not mark_attendance_on_holidays)


def is_reminder_due(scheduled_at: datetime, now: datetime) -> bool:
	return scheduled_at <= now <= scheduled_at + STALE_REMINDER_WINDOW


def should_attempt_push(
	status: str,
	attempts: int,
	last_attempt: datetime | None,
	expires_at: datetime,
	now: datetime,
) -> bool:
	if status not in ("Pending", "Unavailable", "Failed") or attempts >= MAX_PUSH_ATTEMPTS:
		return False
	if now > expires_at:
		return False
	return not (
		attempts
		and last_attempt
		and last_attempt + PUSH_RETRY_INTERVAL > now
	)


def should_expire_reminder(status: str, expires_at: datetime, now: datetime) -> bool:
	return status in ("Pending", "Unavailable", "Failed") and now > expires_at


def get_reminder_key(employee: str, shift_type: str, shift_start: datetime, reminder_type: str) -> str:
	identity = "|".join((employee, shift_type, shift_start.isoformat(), reminder_type))
	return sha256(identity.encode("utf-8")).hexdigest()


def get_attendance_notification_route() -> str:
	return "/dashboard/attendance"


def get_push_submission_status(relay_accepted: bool) -> str:
	return "Submitted" if relay_accepted else "Failed"
