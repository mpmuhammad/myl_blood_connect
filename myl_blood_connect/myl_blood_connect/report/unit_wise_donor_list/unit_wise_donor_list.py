# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

from collections import Counter

import frappe
from frappe import _
from frappe.utils import today


def execute(filters=None):
	filters = frappe._dict(filters)
	donors = get_donors(filters)
	donors_per_unit = Counter(donor.unit for donor in donors)

	return get_columns(), donors, None, get_chart(donors_per_unit), get_summary(donors, donors_per_unit)


def get_columns():
	return [
		{"fieldname": "unit", "label": _("Unit"), "fieldtype": "Link", "options": "Unit", "width": 170},
		{"fieldname": "full_name", "label": _("Full Name"), "fieldtype": "Data", "width": 180},
		{"fieldname": "house_name", "label": _("House Name"), "fieldtype": "Data", "width": 160},
		{"fieldname": "blood_group", "label": _("Blood Group"), "fieldtype": "Data", "width": 110},
		{
			"fieldname": "mobile_number",
			"label": _("Mobile Number"),
			"fieldtype": "Data",
			"align": "left",
			"width": 140,
		},
		{
			"fieldname": "whats_app_number",
			"label": _("WhatsApp Number"),
			"fieldtype": "Data",
			"align": "left",
			"width": 150,
		},
		{"fieldname": "present_location", "label": _("Present Location"), "fieldtype": "Data", "width": 150},
		{"fieldname": "last_donation_date", "label": _("Last Donation"), "fieldtype": "Date", "width": 120},
		{"fieldname": "next_donation_date", "label": _("Next Donation"), "fieldtype": "Date", "width": 120},
		{
			"fieldname": "name",
			"label": _("Donor ID"),
			"fieldtype": "Link",
			"options": "Blood Donor",
			"width": 110,
		},
	]


def get_donors(filters):
	conditions = {field: filters[field] for field in ("unit", "blood_group") if filters.get(field)}
	or_conditions = []
	if filters.can_donate_now:
		or_conditions = [["next_donation_date", "is", "not set"], ["next_donation_date", "<=", today()]]

	return frappe.get_list(
		"Blood Donor",
		filters=conditions,
		or_filters=or_conditions,
		fields=[column["fieldname"] for column in get_columns()],
		order_by="unit asc, full_name asc, name asc",
		limit=0,
	)


def get_chart(donors_per_unit):
	if not donors_per_unit:
		return None
	return {
		"data": {
			"labels": list(donors_per_unit),
			"datasets": [{"name": _("Donors"), "values": list(donors_per_unit.values())}],
		},
		"type": "bar",
		"colors": ["#c81e2b"],
	}


def get_summary(donors, donors_per_unit):
	return [
		{"label": _("Donors"), "value": len(donors), "datatype": "Int"},
		{"label": _("Units"), "value": len(donors_per_unit), "datatype": "Int"},
	]
