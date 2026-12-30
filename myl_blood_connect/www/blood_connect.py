import frappe

no_cache = 1


def get_context(context):
	csrf_token = frappe.sessions.get_csrf_token()
	frappe.db.commit()  # nosemgrep: a new token must be saved before the page uses it
	context.boot = {"csrf_token": csrf_token}
	return context
