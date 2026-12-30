# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import re

import frappe
from frappe import _
from frappe.utils import add_months, cint


def clean_phone(value: str | None, label: str) -> str:
	phone = re.sub(r"[\s().-]", "", str(value or ""))
	if phone and not re.fullmatch(r"\+?[0-9]{10,15}", phone):
		frappe.throw(_("{0} must have at least 10 digits").format(label))
	return phone


def get_mobile_id(value: str | None) -> str:
	"""Return the last 10 digits, so 98765 43210, 098765 43210 and +91 98765 43210 are one number."""
	return re.sub(r"[^0-9]", "", str(value or ""))[-10:]


def get_next_donation_date(donation_date):
	months = cint(frappe.get_cached_doc("Blood Connect Settings").donation_interval_months)
	return add_months(donation_date, months)


def update_donor_dates(donor: str):
	"""Set the donor's last and next donation dates from their donations."""
	last = frappe.db.get_value(
		"Blood Donation",
		{"donor": donor},
		["donation_date", "next_donation_date"],
		order_by="donation_date desc",
	)
	last_date, next_date = last or (None, None)
	frappe.db.set_value(
		"Blood Donor", donor, {"last_donation_date": last_date, "next_donation_date": next_date}
	)


def has_app_permission() -> bool:
	"""Whether the user sees the app's icon in Desk."""
	return bool(frappe.has_permission("Blood Request", "read"))
