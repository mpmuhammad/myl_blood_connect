# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification
from frappe.desk.doctype.notification_settings.notification_settings import is_email_notifications_enabled
from frappe.email.doctype.email_account.email_account import EmailAccount
from frappe.model.document import Document
from frappe.utils import escape_html, formatdate, get_url_to_form, getdate, today
from frappe.utils.user import get_users_with_role


class BloodRequest(Document):
	def validate(self):
		if self.units_needed < 1:
			frappe.throw(_("Units needed must be at least 1"))
		if self.is_new() and getdate(self.required_date) < getdate(today()):
			frappe.throw(_("Required date can't be in the past"))

	def after_insert(self):
		if self.status == "Pending Approval":
			# In the background, so an email problem can't stop someone from requesting blood.
			frappe.enqueue(
				alert_system_managers,
				request=self.name,
				enqueue_after_commit=True,
				now=frappe.in_test,
			)


def alert_system_managers(request: str):
	"""Tell every System Manager, in Desk and by email, that a request is waiting for approval."""
	doc = frappe.get_doc("Blood Request", request)
	managers = get_users_with_role("System Manager")
	subject = _("{0}: {1} blood needed at {2}").format(_(doc.priority), doc.blood_group, doc.hospital)

	enqueue_create_notification(
		[*managers, "Administrator"],
		{
			"type": "Alert",
			"document_type": doc.doctype,
			"document_name": doc.name,
			"subject": escape_html(subject),
			"from_user": doc.owner,
		},
	)

	emails = [
		frappe.db.get_value("User", user, "email")
		for user in managers
		if is_email_notifications_enabled(user)
	]
	if not emails or not EmailAccount.find_outgoing():
		return

	details = [
		(_("Units needed"), doc.units_needed),
		(_("Date needed"), formatdate(doc.required_date)),
		(_("Bystander"), f"{doc.bystander_name}, {doc.bystander_mobile}"),
		(_("Unit"), doc.unit),
	]
	frappe.sendmail(
		recipients=emails,
		subject=subject,
		template="new_blood_request",
		args={
			"summary": subject,
			"details": [(label, value) for label, value in details if value],
			"link": get_url_to_form(doc.doctype, doc.name),
		},
		reference_doctype=doc.doctype,
		reference_name=doc.name,
	)
