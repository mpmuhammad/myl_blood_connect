# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class BloodRequest(Document):
	def validate(self):
		if self.units_needed < 1:
			frappe.throw(_("Units needed must be at least 1"))
		if self.is_new() and getdate(self.required_date) < getdate(today()):
			frappe.throw(_("Required date can't be in the past"))
