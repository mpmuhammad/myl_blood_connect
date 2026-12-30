# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

"""Public endpoints used by the Blood Connect page (see /frontend)."""

import re

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import cint

PAGE_LENGTH = 24


def get_blood_groups() -> list[str]:
	options = frappe.get_meta("Blood Donor").get_field("blood_group").options or ""
	return [group for group in options.split("\n") if group]


def clean_blood_group(blood_group: str) -> str:
	"""Return the group as the DocType spells it.

	The DocType writes negative groups with a minus sign (U+2212), while keyboards type a hyphen.
	"""
	blood_group = str(blood_group).strip().replace("-", "\u2212")
	if blood_group not in get_blood_groups():
		frappe.throw(_("Invalid blood group"))
	return blood_group


def clean_phone(value: str | None, label: str) -> str:
	phone = re.sub(r"[\s().-]", "", str(value or ""))
	if phone and not re.fullmatch(r"\+?[0-9]{10,15}", phone):
		frappe.throw(_("{0} must have at least 10 digits").format(label))
	return phone


@frappe.whitelist(allow_guest=True)
def get_options() -> dict:
	return {
		"blood_groups": get_blood_groups(),
		"units": frappe.get_all("Unit", pluck="name", order_by="name asc"),
	}


@frappe.whitelist(allow_guest=True)
def search_donors(blood_group: str | None = None, unit: str | None = None, start: int = 0) -> dict:
	filters = {}
	if blood_group:
		filters["blood_group"] = clean_blood_group(blood_group)
	if unit:
		filters["unit"] = str(unit)

	return {
		"donors": frappe.get_all(
			"Blood Donor",
			filters=filters,
			fields=["name", "full_name", "house_name", "unit", "blood_group", "mobile_number"],
			order_by="full_name asc, name asc",
			offset=max(cint(start), 0),
			limit=PAGE_LENGTH,
		),
		"total": frappe.db.count("Blood Donor", filters),
	}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=10, seconds=60)
def register_donor(
	full_name: str,
	house_name: str,
	unit: str,
	blood_group: str,
	mobile_number: str,
	alternative_number: str | None = None,
	whats_app_number: str | None = None,
	present_location: str | None = None,
) -> None:
	donor = frappe.new_doc("Blood Donor")
	donor.update(
		{
			"full_name": full_name.strip(),
			"house_name": house_name.strip(),
			"unit": unit,
			"blood_group": clean_blood_group(blood_group),
			"mobile_number": clean_phone(mobile_number, _("Mobile number")),
			"alternative_number": clean_phone(alternative_number, _("Alternative number")),
			"whats_app_number": clean_phone(whats_app_number, _("WhatsApp number")),
			"present_location": (present_location or "").strip(),
		}
	)
	# Guests have no role on Blood Donor; only the fields above can be set.
	donor.insert(ignore_permissions=True)
