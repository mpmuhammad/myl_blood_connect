# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate, today

from myl_blood_connect.api import get_blood_groups


def execute(filters=None):
	unit = (filters or {}).get("unit")
	# "A+" can't be a fieldname, so each blood group gets a numbered column.
	group_fields = {group: f"group_{i}" for i, group in enumerate(get_blood_groups())}

	return get_columns(group_fields), get_data(unit, group_fields)


def get_columns(group_fields):
	return [
		{"fieldname": "unit", "label": _("Unit"), "fieldtype": "Link", "options": "Unit", "width": 200},
		*(
			{"fieldname": fieldname, "label": group, "fieldtype": "Int", "width": 75}
			for group, fieldname in group_fields.items()
		),
		{"fieldname": "total", "label": _("Total Donors"), "fieldtype": "Int", "width": 120},
		{"fieldname": "can_donate_now", "label": _("Can Donate Now"), "fieldtype": "Int", "width": 140},
	]


def get_data(unit, group_fields):
	units = frappe.get_list(
		"Unit", filters={"name": unit} if unit else {}, pluck="name", order_by="name asc", limit=0
	)
	# Every unit gets a row, so units without donors stand out.
	count_fields = [*group_fields.values(), "total", "can_donate_now"]
	rows = {name: {"unit": name, **dict.fromkeys(count_fields, 0)} for name in units}

	donors = frappe.get_list(
		"Blood Donor",
		filters={"unit": unit} if unit else {},
		fields=["unit", "blood_group", "next_donation_date"],
		limit=0,
	)
	for donor in donors:
		row = rows.get(donor.unit)
		if not row:
			continue
		row["total"] += 1
		if donor.blood_group in group_fields:
			row[group_fields[donor.blood_group]] += 1
		if not donor.next_donation_date or donor.next_donation_date <= getdate(today()):
			row["can_donate_now"] += 1

	return list(rows.values())
