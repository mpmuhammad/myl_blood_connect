# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from myl_blood_connect.utils import get_mobile_id


class BloodDonor(Document):
	def validate(self):
		self.mobile_id = get_mobile_id(self.mobile_number)
		# Donors saved before this check may share a number; they must stay editable.
		if self.is_new() or self.has_value_changed("mobile_number"):
			self.validate_duplicate_mobile()

	def validate_duplicate_mobile(self):
		if self.mobile_id and frappe.db.exists(
			"Blood Donor", {"mobile_id": self.mobile_id, "name": ["!=", self.name or ""]}
		):
			frappe.throw(
				_("A donor is already registered with this mobile number"),
				frappe.DuplicateEntryError,
			)
