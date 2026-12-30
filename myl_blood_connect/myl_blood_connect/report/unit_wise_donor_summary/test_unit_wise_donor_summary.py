# Copyright (c) 2026, Zoul Technologies Pvt Ltd and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from myl_blood_connect.myl_blood_connect.report.unit_wise_donor_summary.unit_wise_donor_summary import (
	execute,
)

UNITS = ("_Test Summary Unit A", "_Test Summary Unit B")


class IntegrationTestUnitWiseDonorSummary(IntegrationTestCase):
	def setUp(self):
		for unit in UNITS:
			frappe.get_doc(doctype="Unit", unit_name=unit).insert()
		for i, group in enumerate(("O+", "O+", "A\u2212")):
			donor = frappe.get_doc(
				doctype="Blood Donor",
				full_name=f"Donor {i}",
				house_name="House",
				unit=UNITS[0],
				blood_group=group,
				mobile_number=f"986660000{i}",
			).insert()
		donor.db_set("next_donation_date", add_days(today(), 1))

	def tearDown(self):
		frappe.db.rollback()

	def test_counts_for_each_unit(self):
		columns, data = execute()
		fields = {column["label"]: column["fieldname"] for column in columns}
		rows = {row["unit"]: row for row in data}

		full = rows[UNITS[0]]
		self.assertEqual((full[fields["O+"]], full[fields["A\u2212"]], full[fields["B+"]]), (2, 1, 0))
		self.assertEqual((full["total"], full["can_donate_now"]), (3, 2))
		self.assertEqual(rows[UNITS[1]]["total"], 0)

	def test_unit_filter(self):
		self.assertEqual([row["unit"] for row in execute({"unit": UNITS[0]})[1]], [UNITS[0]])
