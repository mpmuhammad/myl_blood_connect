# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months

from myl_blood_connect.utils import update_donor_dates


class BloodConnectSettings(Document):
	def validate(self):
		if self.donation_interval_months < 1:
			frappe.throw(_("Months between donations must be at least 1"))

	def on_update(self):
		donations = frappe.get_all("Blood Donation", fields=["name", "donor", "donation_date"])
		for donation in donations:
			next_date = add_months(donation.donation_date, self.donation_interval_months)
			frappe.db.set_value("Blood Donation", donation.name, "next_donation_date", next_date)
		for donor in {donation.donor for donation in donations}:
			update_donor_dates(donor)
