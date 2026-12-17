# Copyright (c) 2023, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt
import frappe
from frappe.model.document import Document

import hrms
from hrms.controllers.attendance_reminder_rules import (
	get_attendance_notification_route,
	get_push_submission_status,
)


class PWANotification(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from_user: DF.Link | None
		device_delivery_status: DF.Data | None
		message: DF.TextEditor | None
		name: DF.Int | None
		notification_title: DF.Data | None
		push_error: DF.SmallText | None
		push_submission_status: DF.Literal["Not Attempted", "Unavailable", "Submitted", "Failed"]
		read: DF.Check
		reference_document_name: DF.Data | None
		reference_document_type: DF.Link | None
		to_user: DF.Link | None
	# end: auto-generated types

	def on_update(self):
		hrms.refetch_resource("hrms:notifications", self.to_user)

	def after_insert(self):
		self.send_push_notification()

	def send_push_notification(self):
		try:
			from frappe.push_notification import PushNotification

			push_notification = PushNotification("hrms")
			if not push_notification.is_enabled():
				self.set_push_submission_status("Unavailable")
				return

			relay_accepted = push_notification.send_notification_to_user(
				self.to_user,
				self.notification_title or self.reference_document_type,
				self.message,
				link=self.get_notification_link(),
				icon=f"{frappe.utils.get_url()}/assets/hrms/manifest/favicon-196.png",
			)
			status = get_push_submission_status(relay_accepted)
			error = None if relay_accepted else "Push notification relay did not accept the request."
			self.set_push_submission_status(status, error)
			if not relay_accepted:
				self.log_error(f"Push notification relay rejected notification: {self.name}")
		except ImportError:
			self.set_push_submission_status("Unavailable")
		except frappe.DoesNotExistError:
			self.set_push_submission_status("Unavailable")
		except Exception as error:
			self.set_push_submission_status("Failed", str(error))
			self.log_error(f"Error sending push notification: {self.name}")

	def set_push_submission_status(self, status: str, error: str | None = None) -> None:
		frappe.db.set_value(
			"PWA Notification",
			self.name,
			{"push_submission_status": status, "push_error": error},
			update_modified=False,
		)
		self.push_submission_status = status
		self.push_error = error

	def get_notification_link(self):
		base_url = f"{frappe.utils.get_url()}/hrms"

		if self.reference_document_type == "Attendance":
			return f"{base_url}{get_attendance_notification_route()}"
		if self.reference_document_type == "Leave Application":
			return f"{base_url}/leave-applications/{self.reference_document_name}"
		elif self.reference_document_type == "Expense Claim":
			return f"{base_url}/expense-claims/{self.reference_document_name}"

		return base_url
