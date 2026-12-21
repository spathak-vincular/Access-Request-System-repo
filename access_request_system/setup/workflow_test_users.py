"""Create explicitly requested local workflow testing accounts."""

import frappe
from frappe.utils.password import check_password


def run(password):
    frappe.only_for("System Manager")
    accounts = [
        ("requestor", "Application Access Requestor"),
        ("lead", "Functional Lead"),
        ("head", "Functional Head"),
        ("reviewer", "IT Reviewer"),
        ("configurator", "IT Configurator"),
    ]
    result = []
    try:
        for short_name, role in accounts:
            email = f"workflow.{short_name}@example.com"
            if frappe.db.exists("User", email):
                frappe.throw(f"Test account already exists: {email}; existing passwords were not changed.")
            user = frappe.get_doc({
                "doctype": "User", "email": email,
                "first_name": f"Test {short_name.title()}",
                "enabled": 1, "user_type": "System User",
                "send_welcome_email": 0, "new_password": password,
                "roles": [{"role": role}],
            })
            # The caller explicitly requested easy passwords for these demo accounts.
            user.flags.ignore_password_policy = True
            user.insert(ignore_permissions=True)
            check_password(email, password)
            result.append({"user": email, "role": role, "password_verified": True})

        departments = frappe.get_all("Department", filters={"is_group": 0}, pluck="name")
        for department in departments:
            for short_name, role in (("lead", "Lead"), ("head", "Head")):
                frappe.get_doc({
                    "doctype": "Functional Approver",
                    "approver": f"workflow.{short_name}@example.com",
                    "department": department, "role": role,
                }).insert(ignore_permissions=True)
        frappe.get_doc({
            "doctype": "IT Approver", "approver": "workflow.reviewer@example.com",
        }).insert(ignore_permissions=True)
        for system in frappe.get_all("Access System list", pluck="name"):
            frappe.get_doc({
                "doctype": "IT Configurator", "configurator": "workflow.configurator@example.com",
                "system__application": system,
            }).insert(ignore_permissions=True)
        frappe.db.commit()
    except Exception:
        frappe.db.rollback()
        raise
    return {"accounts": result, "departments_mapped": departments}


def verify():
    """Check each test user's forward action without changing any request."""
    from frappe.model.workflow import get_transitions

    frappe.only_for("System Manager")
    original_user = frappe.session.user
    name = frappe.db.get_value("Access Request", {"employee_id": "DEMO-AR-001"}, "name")
    doc = frappe.get_doc("Access Request", name)
    checks = [
        ("requestor", "Draft", "Send for Approval"),
        ("lead", "Pending Functional Lead Review", "Approve"),
        ("head", "Pending Functional Head Review", "Approve"),
        ("reviewer", "Pending IT Review", "Approve"),
        ("configurator", "Approved", "Mark job as 'In Progress'"),
        ("configurator", "Work In Progress", "Mark Complete"),
    ]
    results = []
    try:
        for short_name, state, action in checks:
            frappe.set_user(f"workflow.{short_name}@example.com")
            doc.workflow_state = state
            actions = [row.action for row in get_transitions(doc)]
            if action not in actions:
                frappe.throw(f"Missing action {action} for {short_name} in {state}")
            results.append({"user": short_name, "state": state, "action": action})
    finally:
        frappe.set_user(original_user)
    return results
