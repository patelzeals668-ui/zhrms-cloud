# Copyright (c) 2023, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt

import frappe

from hrms.tests.utils import HRMSTestSuite


class TestPWANotification(HRMSTestSuite):
	def test_attendance_notifications_link_to_employee_attendance(self):
		notification = frappe.get_doc(
			{"doctype": "PWA Notification", "reference_document_type": "Attendance"}
		)

		self.assertTrue(notification.get_notification_link().endswith("/hrms/dashboard/attendance"))
