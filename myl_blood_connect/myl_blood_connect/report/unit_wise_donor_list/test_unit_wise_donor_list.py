# Copyright (c) 2026, Zoul Technologies Pvt Ltd and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from myl_blood_connect.myl_blood_connect.report.unit_wise_donor_list.unit_wise_donor_list import execute

UNITS = ("_Test Report Unit A", "_Test Report Unit B")


class IntegrationTestUnitWiseDonorList(IntegrationTestCase):
	def setUp(self):
		for unit in UNITS:
			frappe.get_doc(doctype="Unit", unit_name=unit).insert()
		self.add_donor("Zara", UNITS[0], "O+", "9855500001")
		self.add_donor("Anas", UNITS[1], "O+", "9855500002")
		self.add_donor("Basil", UNITS[0], "A+", "9855500003")

	def tearDown(self):
		frappe.db.rollback()

	def add_donor(self, full_name, unit, blood_group, mobile_number):
		frappe.get_doc(
			doctype="Blood Donor",
			full_name=full_name,
			house_name="House",
			unit=unit,
			blood_group=blood_group,
			mobile_number=mobile_number,
		).insert()

	def names(self, **filters):
		return [row.full_name for row in execute(filters)[1] if row.unit in UNITS]

	def test_donors_are_listed_by_unit_then_name(self):
		self.assertEqual(self.names(), ["Basil", "Zara", "Anas"])

	def test_filters(self):
		self.assertEqual(self.names(unit=UNITS[0]), ["Basil", "Zara"])
		self.assertEqual(self.names(unit=UNITS[0], blood_group="O+"), ["Zara"])

		frappe.db.set_value(
			"Blood Donor", {"mobile_number": "9855500001"}, "next_donation_date", add_days(today(), 1)
		)
		frappe.db.set_value("Blood Donor", {"mobile_number": "9855500003"}, "next_donation_date", today())
		self.assertEqual(self.names(unit=UNITS[0], can_donate_now=1), ["Basil"])

	def test_counts_for_each_unit(self):
		chart, summary = execute({"unit": UNITS[0]})[3:5]
		self.assertEqual(chart["data"]["labels"], [UNITS[0]])
		self.assertEqual(chart["data"]["datasets"][0]["values"], [2])
		self.assertEqual([card["value"] for card in summary], [2, 1])

	def test_no_donors(self):
		self.assertEqual(execute({"unit": "_No Such Unit"})[1], [])
