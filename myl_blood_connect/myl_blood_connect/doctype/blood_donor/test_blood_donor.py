# Copyright (c) 2026, Zoul Technologies Pvt Ltd and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase

from myl_blood_connect import api

# On IntegrationTestCase, the doctype test records and all
# link-field test record dependencies are recursively loaded
# Use these module variables to add/remove to/from that list
EXTRA_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]
IGNORE_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]

UNIT = "_Test Blood Unit"
MINUS = "\u2212"


class IntegrationTestBloodDonor(IntegrationTestCase):
	def setUp(self):
		if not frappe.db.exists("Unit", UNIT):
			frappe.get_doc(doctype="Unit", unit_name=UNIT).insert()
		frappe.db.delete("Blood Donor", {"unit": UNIT})

	def register(self, **values):
		values = {
			"full_name": "Test Donor",
			"house_name": "Test House",
			"unit": UNIT,
			"blood_group": "O+",
			"mobile_number": "9876543210",
			**values,
		}
		with self.set_user("Guest"):
			api.register_donor(**values)

	def test_guest_can_register_and_find_a_donor(self):
		self.register(mobile_number="+91 98765-43210", present_location="Dubai")

		with self.set_user("Guest"):
			result = api.search_donors(blood_group="O+", unit=UNIT)

		self.assertEqual(result["total"], 1)
		self.assertEqual(result["donors"][0].mobile_number, "+919876543210")
		self.assertNotIn("present_location", result["donors"][0])

	def test_negative_group_matches_hyphen_and_minus_sign(self):
		self.register(blood_group="A-")

		for group in ("A-", f"A{MINUS}"):
			self.assertEqual(api.search_donors(blood_group=group, unit=UNIT)["total"], 1)
		self.assertEqual(api.search_donors(blood_group="A+", unit=UNIT)["total"], 0)

	def test_invalid_values_are_rejected(self):
		for values in (
			{"blood_group": "C+"},
			{"mobile_number": "12345"},
			{"mobile_number": ""},
			{"alternative_number": "not a number"},
			{"full_name": "  "},
			{"unit": "_No Such Unit"},
		):
			with self.subTest(values), self.assertRaises(frappe.ValidationError):
				self.register(**values)

		with self.assertRaises(frappe.ValidationError):
			api.search_donors(blood_group="C+")

	def test_results_are_paged(self):
		for i in range(api.PAGE_LENGTH + 1):
			self.register(full_name=f"Donor {i:02}", mobile_number=f"98000000{i:02}")

		first = api.search_donors(unit=UNIT)
		second = api.search_donors(unit=UNIT, start=api.PAGE_LENGTH)

		self.assertEqual(first["total"], api.PAGE_LENGTH + 1)
		self.assertEqual(len(first["donors"]), api.PAGE_LENGTH)
		self.assertEqual([d.full_name for d in second["donors"]], [f"Donor {api.PAGE_LENGTH:02}"])

	def test_mobile_number_registers_once(self):
		self.register(mobile_number="9876543210")

		for same_number in ("98765 43210", "+91 98765 43210", "09876543210"):
			with self.subTest(same_number), self.assertRaises(frappe.DuplicateEntryError):
				self.register(full_name="Someone Else", mobile_number=same_number)

		donor = frappe.get_doc("Blood Donor", {"unit": UNIT})
		donor.house_name = "New House"
		donor.save()
