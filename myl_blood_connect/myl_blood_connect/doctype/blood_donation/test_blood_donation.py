# Copyright (c) 2026, Zoul Technologies Pvt Ltd and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, today

IGNORE_TEST_RECORD_DEPENDENCIES = ["Unit", "Blood Donor", "Blood Request"]


class IntegrationTestBloodDonation(IntegrationTestCase):
	def setUp(self):
		if not frappe.db.exists("Unit", "_Test Blood Unit"):
			frappe.get_doc(doctype="Unit", unit_name="_Test Blood Unit").insert()
		self.set_interval(4)
		self.donor = frappe.get_doc(
			doctype="Blood Donor",
			full_name="Donating Donor",
			house_name="House",
			unit="_Test Blood Unit",
			blood_group="O+",
			mobile_number="9844400004",
		).insert()

	def tearDown(self):
		frappe.db.rollback()
		frappe.clear_document_cache("Blood Connect Settings", "Blood Connect Settings")

	def set_interval(self, months):
		settings = frappe.get_doc("Blood Connect Settings")
		settings.donation_interval_months = months
		settings.save()

	def donate(self, date):
		return frappe.get_doc(doctype="Blood Donation", donor=self.donor.name, donation_date=date).insert()

	def assertDonorDates(self, last, following):
		self.donor.reload()
		self.assertEqual(self.donor.last_donation_date, last and getdate(last))
		self.assertEqual(self.donor.next_donation_date, following and getdate(following))

	def test_default_interval_is_four_months(self):
		frappe.db.delete("Singles", {"doctype": "Blood Connect Settings"})
		frappe.clear_document_cache("Blood Connect Settings", "Blood Connect Settings")
		self.donate("2026-01-31")
		self.assertDonorDates("2026-01-31", "2026-05-31")

	def test_donor_follows_latest_donation(self):
		latest = self.donate("2026-06-10")
		self.donate("2026-01-10")
		self.assertDonorDates("2026-06-10", "2026-10-10")

		latest.delete()
		self.assertDonorDates("2026-01-10", "2026-05-10")

	def test_changing_interval_updates_donors(self):
		self.donate("2026-06-10")
		self.set_interval(3)
		self.assertDonorDates("2026-06-10", "2026-09-10")

		with self.assertRaises(frappe.ValidationError):
			self.set_interval(0)

	def test_future_donation_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			self.donate(add_days(today(), 1))
