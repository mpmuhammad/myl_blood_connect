// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Blood Request", {
	refresh(frm) {
		if (frm.is_new()) return;

		const set_status = (status) => frm.set_value("status", status).then(() => frm.save());

		if (frm.doc.status === "Pending Approval") {
			frm.add_custom_button(__("Reject"), () => set_status("Rejected"));
			frm.add_custom_button(__("Approve"), () => set_status("Approved")).addClass(
				"btn-primary"
			);
		} else if (frm.doc.status === "Approved") {
			frm.add_custom_button(__("Mark as Fulfilled"), () => set_status("Fulfilled"));
		}
	},
});
