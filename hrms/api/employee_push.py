"""Site-local employee web push. Device tokens never leave the worker/API boundary."""

from datetime import timedelta
from hashlib import sha256

import frappe
from frappe.utils import now_datetime, strip_html

from hrms.controllers.attendance_reminder_rules import MAX_PUSH_ATTEMPTS

DEVICE = "Employee Push Device"
SUBMISSION = "Push Submission"
REMINDER = "Attendance Reminder Log"
PWA = "PWA Notification"


def web_config():
	config = frappe.conf.get("firebase_web_config") or {}
	fields = ("projectId", "appId", "messagingSenderId", "apiKey")
	key = frappe.conf.get("firebase_vapid_public_key")
	if key and all(config.get(field) for field in fields):
		return {"config": {field: config[field] for field in fields}, "vapid": key}


def device_key(token):
	if not isinstance(token, str) or not 20 <= len(token) <= 4096 or any(c.isspace() for c in token):
		frappe.throw(frappe._("Invalid device registration token."))
	return sha256(token.encode()).hexdigest()


@frappe.whitelist(methods=["POST"])
def register(token: str, previous: str | None = None):
	user = frappe.session.user
	if not web_config() or not frappe.db.exists("Employee", {"user_id": user, "status": "Active"}):
		frappe.throw(frappe._("Active employee push registration required."), frappe.PermissionError)
	name = device_key(token)
	owner = frappe.db.get_value(DEVICE, name, "employee_user", for_update=True)
	if owner and owner != user:
		frappe.throw(frappe._("Device is registered to another account."), frappe.PermissionError)
	if not owner:
		frappe.get_doc(
			{
				"doctype": DEVICE,
				"device_key": name,
				"employee_user": user,
				"token": token,
			}
		).insert(ignore_permissions=True)
	if previous and previous != token:
		remove(previous)
	frappe.local.cookie_manager.set_cookie("hrms_push_device", name, httponly=True, secure=True)
	return name


def on_logout(login_manager=None):
	device = frappe.request.cookies.get("hrms_push_device") if frappe.request else None
	if (
		device
		and frappe.db.get_value(DEVICE, device, "employee_user", for_update=True) == frappe.session.user
	):
		frappe.delete_doc(DEVICE, device, ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def remove(token: str):
	name = device_key(token)
	if frappe.db.get_value(DEVICE, name, "employee_user", for_update=True) == frappe.session.user:
		frappe.delete_doc(DEVICE, name, ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def test_device(device: str):
	frappe.only_for("System Manager")
	user = frappe.db.get_value(DEVICE, device, "employee_user")
	if not user or not frappe.db.exists("Employee", {"user_id": user, "status": "Active"}):
		frappe.throw(frappe._("Select an active employee device."))
	doc = frappe.get_doc(
		{
			"doctype": PWA,
			"to_user": user,
			"notification_title": "Attendance push test",
			"message": "Your attendance notification test reached this device.",
		}
	)
	doc.flags.test_device = device
	doc.insert(ignore_permissions=True)
	return doc.name


def queue_notification(doc, selected=None):
	devices = (
		frappe.get_all(DEVICE, filters={"employee_user": doc.to_user}, pluck="name") if web_config() else []
	)
	if selected:
		devices = [device for device in devices if device == selected]
	if not devices:
		doc.set_push_submission_status("Unavailable", "No enabled device or Firebase configuration.")
		return
	for device in devices:
		key = f"{doc.name}-{device}"
		if not frappe.db.exists(SUBMISSION, key):
			frappe.get_doc(
				{
					"doctype": SUBMISSION,
					"delivery_key": key,
					"notification": doc.name,
					"device": device,
					"status": "Pending",
					"attempts": 0,
					"next_attempt": now_datetime(),
				}
			).insert(ignore_permissions=True)
		enqueue(key)


def enqueue(key):
	frappe.enqueue(
		deliver, queue="short", key=key, job_id=f"push-{key}", deduplicate=True, enqueue_after_commit=True
	)


def retry_submissions():
	for key in frappe.get_all(
		SUBMISSION,
		filters={"status": ["in", ["Pending", "Sending"]], "next_attempt": ["<=", now_datetime()]},
		pluck="name",
		order_by="next_attempt",
		limit_page_length=1000,
	):
		enqueue(key)


def send(doc, token, ttl):
	import firebase_admin
	from firebase_admin import messaging

	project = web_config()["config"]["projectId"]
	try:
		app = firebase_admin.get_app(project)
	except ValueError:
		app = firebase_admin.initialize_app(options={"projectId": project, "httpTimeout": 10}, name=project)
	message = messaging.Message(
		token=token,
		data={
			"title": doc.notification_title or doc.reference_document_type or "HRMS",
			"body": strip_html(doc.message or "")[:700],
			"click_action": doc.get_notification_link(),
			"tag": f"hrms-{doc.name}",
		},
		webpush=messaging.WebpushConfig(headers={"TTL": str(ttl), "Urgency": "high"}),
	)
	return messaging.send(message, app=app)


def deliver(key):
	from firebase_admin import exceptions, messaging

	row = frappe.get_doc(SUBMISSION, key, for_update=True)
	now = now_datetime()
	if row.status not in ("Pending", "Sending") or row.next_attempt > now:
		return
	if row.status == "Sending":
		# The worker disappeared after claiming. Replaying could duplicate an accepted submission.
		finish(row, "Unknown", detail="Worker interrupted during submission")
		return
	row.db_set(
		{"status": "Sending", "attempts": row.attempts + 1, "next_attempt": now + timedelta(minutes=3)}
	)
	frappe.db.commit()  # durable claim before external side effect
	doc = frappe.get_doc(PWA, row.notification)
	reminder = frappe.db.get_value(
		REMINDER,
		{"pwa_notification": doc.name},
		["status", "employee", "employee_user", "expires_at"],
		as_dict=True,
	)
	ttl = 300
	if reminder:
		ttl = int((reminder.expires_at - now_datetime()).total_seconds())
		if (
			ttl <= 0
			or reminder.status in ("Expired", "Skipped")
			or not frappe.db.exists(
				"Employee", {"name": reminder.employee, "user_id": doc.to_user, "status": "Active"}
			)
		):
			finish(row, "Skipped", detail="Reminder expired or ineligible")
			return
	if (
		not web_config()
		or not frappe.db.get_value("User", doc.to_user, "enabled")
		or frappe.db.get_value(DEVICE, row.device, "employee_user", for_update=True) != doc.to_user
	):
		finish(row, "Skipped", detail="Device or account no longer enabled")
		return
	try:
		token = frappe.get_doc(DEVICE, row.device).get_password("token")
		receipt = send(doc, token, ttl)
	except messaging.UnregisteredError:
		frappe.delete_doc(DEVICE, row.device, ignore_permissions=True)
		finish(row, "Failed", detail="Device unregistered")
	except (exceptions.ResourceExhaustedError, exceptions.UnavailableError) as error:
		status = "Pending" if row.attempts < MAX_PUSH_ATTEMPTS else "Failed"
		row.db_set("next_attempt", now_datetime() + timedelta(minutes=row.attempts))
		finish(row, status, detail=type(error).__name__)
	except Exception as error:
		finish(row, "Failed", detail=type(error).__name__)
	else:
		finish(row, "Submitted", receipt=receipt)


def finish(row, status, detail="", receipt=""):
	row.db_set({"status": status, "detail": detail, "receipt": receipt})
	frappe.db.commit()  # release device lock before updating the shared notification
	sync_status(row.notification)


def sync_status(notification):
	reminder = frappe.db.get_value(REMINDER, {"pwa_notification": notification}, "name", for_update=True)
	frappe.db.get_value(PWA, notification, "name", for_update=True)
	states = frappe.get_all(SUBMISSION, filters={"notification": notification}, pluck="status")
	if "Sending" in states or "Pending" in states:
		status = "Not Attempted"
	elif "Submitted" in states:
		status = "Submitted"
	else:
		status = "Failed"
	error = (
		"See Push Submission for device results."
		if any(s in ("Failed", "Unknown", "Skipped") for s in states)
		else ""
	)
	frappe.db.set_value(PWA, notification, {"push_submission_status": status, "push_error": error})
	if reminder and frappe.db.get_value(REMINDER, reminder, "status") not in ("Skipped", "Expired"):
		frappe.db.set_value(
			REMINDER,
			reminder,
			{
				"status": "Pending" if status == "Not Attempted" else status,
				"push_submission_status": status,
				"last_error": error,
			},
		)
