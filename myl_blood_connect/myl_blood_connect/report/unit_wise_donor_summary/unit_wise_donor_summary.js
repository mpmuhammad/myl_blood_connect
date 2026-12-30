// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.query_reports["Unit Wise Donor Summary"] = {
	filters: [{ fieldname: "unit", label: __("Unit"), fieldtype: "Link", options: "Unit" }],
};
