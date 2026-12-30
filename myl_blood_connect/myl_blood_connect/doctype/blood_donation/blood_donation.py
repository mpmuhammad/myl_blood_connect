# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today

from myl_blood_connect.utils import get_next_donation_date, update_donor_dates


class BloodDonation(Document):
	def validate(self):
		if getdate(self.donation_date) > getdate(today()):
			frappe.throw(_("Donation date can't be in the future"))
		self.next_donation_date = get_next_donation_date(self.donation_date)

	def on_update(self):
		update_donor_dates(self.donor)
		before = self.get_doc_before_save()
		if before and before.donor != self.donor:
			update_donor_dates(before.donor)

	def after_delete(self):
		update_donor_dates(self.donor)
