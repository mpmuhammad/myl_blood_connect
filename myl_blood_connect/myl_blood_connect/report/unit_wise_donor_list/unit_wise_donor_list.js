// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.query_reports["Unit Wise Donor List"] = {
	filters: [
		{ fieldname: "unit", label: __("Unit"), fieldtype: "Link", options: "Unit" },
		{ fieldname: "blood_group", label: __("Blood Group"), fieldtype: "Select" },
		{ fieldname: "can_donate_now", label: __("Can Donate Now"), fieldtype: "Check" },
	],
	onload(report) {
		// Take the groups from the DocType, so the two lists can't differ.
		frappe.model.with_doctype("Blood Donor", () => {
			const filter = report.get_filter("blood_group");
			filter.df.options = frappe.meta.get_docfield("Blood Donor", "blood_group").options;
			filter.refresh();
		});
	},
};
