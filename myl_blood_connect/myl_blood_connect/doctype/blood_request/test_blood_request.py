# Copyright (c) 2026, Zoul Technologies Pvt Ltd and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from myl_blood_connect import api

IGNORE_TEST_RECORD_DEPENDENCIES = ["Unit", "Blood Donor"]

HOSPITAL = "_Test Hospital"
MOBILE = "9811100001"


class IntegrationTestBloodRequest(IntegrationTestCase):
	def setUp(self):
		if not frappe.db.exists("Unit", "_Test Blood Unit"):
			frappe.get_doc(doctype="Unit", unit_name="_Test Blood Unit").insert()
		self.donor = frappe.get_doc(
			doctype="Blood Donor",
			full_name="Ready Donor",
			house_name="House",
			unit="_Test Blood Unit",
			blood_group="O+",
			mobile_number=MOBILE,
		).insert()

	def tearDown(self):
		frappe.db.rollback()

	def create(self, status="Approved", **values):
		values = {
			"blood_group": "O-",
			"required_date": add_days(today(), 2),
			"hospital": HOSPITAL,
			"bystander_name": "Bystander",
			"bystander_mobile": "9822200002",
			**values,
		}
		with self.set_user("Guest"):
			api.create_blood_request(**values)
		doc = frappe.get_last_doc("Blood Request", {"hospital": HOSPITAL})
		self.assertEqual(doc.status, "Pending Approval")
		doc.status = status
		return doc.save()

	def public_requests(self):
		with self.set_user("Guest"):
			return [r for r in api.get_blood_requests() if r.hospital == HOSPITAL]

	def mark_ready(self, request, mobile=MOBILE):
		with self.set_user("Guest"):
			return api.mark_ready(request.name, mobile)

	def test_only_approved_requests_are_public(self):
		request = self.create(status="Pending Approval")
		self.assertEqual(self.public_requests(), [])

		request.status = "Approved"
		request.save()
		self.assertEqual(len(self.public_requests()), 1)

		request.db_set("required_date", add_days(today(), -1))
		self.assertEqual(self.public_requests(), [])

	def test_most_pressing_request_comes_first(self):
		self.create(priority="Normal", required_date=today())
		self.create(priority="Emergency")
		self.assertEqual([r.priority for r in self.public_requests()], ["Emergency", "Normal"])

	def test_invalid_requests_are_rejected(self):
		for values in (
			{"required_date": add_days(today(), -1)},
			{"bystander_mobile": "123"},
			{"bystander_mobile": ""},
			{"units_needed": 0},
			{"priority": "Whenever"},
			{"hospital": " "},
		):
			with self.subTest(values), self.assertRaises(frappe.ValidationError):
				self.create(**values)

	def test_donor_marks_ready_once_with_mobile_number(self):
		request = self.create()
		self.assertEqual(self.mark_ready(request, "+91 98111 00001"), {"ready_count": 1})
		request.reload()
		self.assertEqual(request.ready_donors[0].donor, self.donor.name)
		self.assertEqual(request.ready_donors[0].full_name, "Ready Donor")
		self.assertEqual(self.public_requests()[0].ready_count, 1)

		with self.assertRaises(frappe.ValidationError):
			self.mark_ready(request)

	def test_who_cannot_mark_ready(self):
		with self.assertRaises(frappe.DoesNotExistError):
			self.mark_ready(self.create(), "9833300003")
		with self.assertRaises(frappe.ValidationError):
			self.mark_ready(self.create(status="Pending Approval"))

		frappe.get_doc(doctype="Blood Donation", donor=self.donor.name, donation_date=today()).insert()
		with self.assertRaisesRegex(frappe.ValidationError, "donate again from"):
			self.mark_ready(self.create())

	def test_new_request_alerts_system_managers(self):
		manager = frappe.get_doc(
			doctype="User",
			email="blood-manager@example.com",
			first_name="Manager",
			send_welcome_email=0,
			roles=[{"role": "System Manager"}],
		).insert(ignore_if_duplicate=True)
		path = "myl_blood_connect.myl_blood_connect.doctype.blood_request.blood_request"

		with patch(f"{path}.EmailAccount.find_outgoing", return_value=True), patch("frappe.sendmail") as mail:
			request = self.create(hospital=HOSPITAL, priority="Emergency")

		for user in (manager.name, "Administrator"):
			subject = frappe.db.get_value(
				"Notification Log", {"document_name": request.name, "for_user": user}, "subject"
			)
			self.assertIn("Emergency", subject)
		self.assertEqual(mail.call_count, 1)
		self.assertIn(manager.email, mail.call_args.kwargs["recipients"])
		html = frappe.get_template("templates/emails/new_blood_request.html").render(
			mail.call_args.kwargs["args"]
		)
		self.assertIn("9822200002", html)
		self.assertIn(request.name, html)

	def test_request_is_saved_without_an_email_account(self):
		path = "myl_blood_connect.myl_blood_connect.doctype.blood_request.blood_request"
		with patch(f"{path}.EmailAccount.find_outgoing", return_value=None), patch("frappe.sendmail") as mail:
			self.create()
		mail.assert_not_called()
