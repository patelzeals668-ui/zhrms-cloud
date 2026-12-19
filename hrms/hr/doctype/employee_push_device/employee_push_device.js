frappe.ui.form.on("Employee Push Device", {
	refresh(frm) {
		if (frm.is_new() || !frappe.user.has_role("System Manager")) return;
		frm.add_custom_button(__("Send test notification"), async () => {
			const response = await frappe.call("hrms.api.employee_push.test_device", {
				device: frm.doc.name,
			});
			frappe.msgprint(__("Test notification {0} queued.", [response.message]));
		});
	},
});
