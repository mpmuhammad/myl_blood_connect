import frappe

from myl_blood_connect.utils import get_mobile_id


def execute():
	for donor in frappe.get_all("Blood Donor", fields=["name", "mobile_number"]):
		frappe.db.set_value(
			"Blood Donor",
			donor.name,
			"mobile_id",
			get_mobile_id(donor.mobile_number),
			update_modified=False,
		)
