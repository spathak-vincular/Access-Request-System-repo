// Copyright (c) 2026, Vincular and contributors
// For license information, please see license.txt

frappe.ui.form.on("Employee Equipment Request", {
	status(frm) {
		if (frm.doc.status === "Approved") {
			if (!frm.doc.approved_by) {
				frm.set_value("approved_by", frappe.session.user);
			}
			if (!frm.doc.approval_date) {
				frm.set_value("approval_date", frappe.datetime.get_today());
			}
		}
	},
});
