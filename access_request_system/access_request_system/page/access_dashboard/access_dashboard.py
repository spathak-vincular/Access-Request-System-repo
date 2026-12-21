import frappe
from frappe import _


SHORTCUTS = (
	("Access System list", "Applications", "Browse business applications"),
	("Access Role list", "Access roles", "Explore available application roles"),
	("Sub Function", "Sub functions", "Manage organizational sub functions"),
	("Functional Approver", "Functional approvers", "Manage lead and head approvers"),
	("IT Approver", "IT approvers", "Manage IT reviewers"),
	("IT Configurator", "IT configurators", "Manage application provisioning owners"),
)


@frappe.whitelist()
def get_dashboard(search=None, state=None, request_type=None, mine=False, bucket=None):
	"""Return only records visible through the current user's DocType permissions."""
	frappe.has_permission("Access Request", "read", throw=True)
	filters = {}
	if frappe.utils.cint(mine):
		filters["created_by"] = frappe.session.user
	if request_type:
		if request_type not in ("Joiner", "Leaver"):
			frappe.throw(_("Invalid request type"))
		filters["request_type"] = request_type

	# Totals follow the scope/type, while the table also follows search and state.
	counts = frappe.get_list(
		"Access Request", filters=filters,
		fields=["workflow_state", {"COUNT": "name", "as": "total"}],
		group_by="workflow_state", order_by="workflow_state", limit_page_length=0,
	)
	if state:
		filters["workflow_state"] = state
	elif bucket == "review":
		filters["workflow_state"] = ["in", [
			"Pending Functional Lead Review", "Pending Functional Head Review", "Pending IT Review"
		]]
	elif bucket == "provisioning":
		filters["workflow_state"] = ["in", ["Approved", "Work In Progress"]]
	or_filters = None
	if search:
		term = f"%{str(search).strip()[:100]}%"
		or_filters = [["Access Request", field, "like", term]
			for field in ("name", "employee_name", "department")]
	requests = frappe.get_list(
		"Access Request", filters=filters, or_filters=or_filters,
		fields=["name", "employee_name", "department", "request_type", "priority",
			"workflow_state", "effective_date", "modified"],
		order_by="modified desc", limit_page_length=20,
	)
	return {
		"counts": counts,
		"requests": requests,
		"can_create": bool(frappe.has_permission("Access Request", "create")),
		"shortcuts": [
			{"doctype": doctype, "title": _(title), "description": _(description)}
			for doctype, title, description in SHORTCUTS
			if frappe.has_permission(doctype, "read")
		],
	}


def has_app_permission():
	return frappe.has_permission("Access Request", "read")
