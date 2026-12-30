# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

"""Public endpoints used by the Blood Connect page (see /frontend)."""

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import cint, formatdate, getdate, now_datetime, today

from myl_blood_connect.utils import clean_phone, get_mobile_id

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


@frappe.whitelist(allow_guest=True)
def get_options() -> dict:
	return {
		"blood_groups": get_blood_groups(),
		"units": frappe.get_all("Unit", pluck="name", order_by="name asc"),
		"priorities": frappe.get_meta("Blood Request").get_field("priority").options.split("\n"),
		"today": today(),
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
			fields=[
				"name",
				"full_name",
				"house_name",
				"unit",
				"blood_group",
				"mobile_number",
				"next_donation_date",
			],
			# Donors who have to wait longest come last; those who never donated come first.
			order_by="next_donation_date asc, full_name asc, name asc",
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


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=60)
def create_blood_request(
	blood_group: str,
	required_date: str,
	hospital: str,
	bystander_name: str,
	bystander_mobile: str,
	units_needed: int = 1,
	priority: str = "Normal",
	unit: str | None = None,
) -> None:
	request = frappe.new_doc("Blood Request")
	request.update(
		{
			"blood_group": clean_blood_group(blood_group),
			"required_date": getdate(required_date),
			"hospital": hospital.strip(),
			"bystander_name": bystander_name.strip(),
			"bystander_mobile": clean_phone(bystander_mobile, _("Bystander's mobile number")),
			"units_needed": cint(units_needed),
			"priority": priority,
			"unit": unit,
			"status": "Pending Approval",
		}
	)
	# Guests have no role on Blood Request; only the fields above can be set.
	request.insert(ignore_permissions=True)


@frappe.whitelist(allow_guest=True)
def get_blood_requests() -> list[dict]:
	"""Return approved requests that are still needed, most pressing first."""
	requests = frappe.get_all(
		"Blood Request",
		filters={"status": "Approved", "required_date": [">=", today()]},
		fields=[
			"name",
			"blood_group",
			"units_needed",
			"required_date",
			"priority",
			"hospital",
			"unit",
			"bystander_name",
			"bystander_mobile",
		],
		order_by="required_date asc, creation asc",
	)
	ready = frappe.get_all(
		"Blood Request Donor",
		filters={"parenttype": "Blood Request", "parent": ["in", [r.name for r in requests]]},
		pluck="parent",
	)
	for request in requests:
		request.ready_count = ready.count(request.name)

	rank = {"Emergency": 0, "Urgent": 1}
	return sorted(requests, key=lambda r: rank.get(r.priority, 2))


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=10, seconds=60)
def mark_ready(request: str, mobile_number: str) -> dict:
	"""Add the donor registered with this mobile number to an approved request."""
	mobile_id = get_mobile_id(clean_phone(mobile_number, _("Mobile number")))
	donor = mobile_id and frappe.db.get_value(
		"Blood Donor", {"mobile_id": mobile_id}, ["name", "next_donation_date"], as_dict=True
	)
	if not donor:
		frappe.throw(_("No donor is registered with this mobile number"), frappe.DoesNotExistError)

	# Locked, so two donors answering together are both kept.
	if not frappe.db.exists("Blood Request", request):
		frappe.throw(_("This request is no longer open"))
	doc = frappe.get_doc("Blood Request", request, for_update=True)
	if doc.status != "Approved" or getdate(doc.required_date) < getdate(today()):
		frappe.throw(_("This request is no longer open"))
	if any(row.donor == donor.name for row in doc.ready_donors):
		frappe.throw(_("You have already marked yourself ready for this request"))
	if donor.next_donation_date and donor.next_donation_date > getdate(doc.required_date):
		frappe.throw(_("You can donate again from {0}").format(formatdate(donor.next_donation_date)))

	doc.append("ready_donors", {"donor": donor.name, "marked_on": now_datetime()})
	doc.save(ignore_permissions=True)
	return {"ready_count": len(doc.ready_donors)}
