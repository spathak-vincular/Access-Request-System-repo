"""Optional demo records: bench --site frappe.localhost execute access_request_system.setup.sample_data.run"""

import frappe
from frappe.utils import add_days, today

from access_request_system.setup.create_access_request import create_master_records


def run():
    """Add fictional draft requests; repeated runs preserve existing records."""
    frappe.only_for("System Manager")
    samples = [
        ("DEMO-AR-001", "Aarav Sharma", "Joiner", "High", "Frappe CRM", "Sales User", 1),
        ("DEMO-AR-002", "Meera Patel", "Joiner", "Medium", "Zoho Expense", "Submitter", 3),
        ("DEMO-AR-003", "Rohan Das", "Joiner", "Low", "Zoho Analytics", "User (Individual User Login)", 7),
        ("DEMO-AR-004", "Ananya Rao", "Joiner", "High", "Frappe CRM", "Sales Manager", 2),
        ("DEMO-AR-005", "Kabir Singh", "Leaver", "High", "Zoho Expense", "Submitter", 0),
        ("DEMO-AR-006", "Isha Nair", "Joiner", "Medium", "Zoho Analytics", "Workspace Admin", 5),
        ("DEMO-AR-007", "Dev Kapoor", "Leaver", "Medium", "Frappe CRM", "Sales User", 4),
        ("DEMO-AR-008", "Tara Joshi", "Joiner", "Low", "Zoho Expense", "AP Lead", 10),
    ]
    created, skipped = [], []
    try:
        create_master_records()
        for employee_id, employee_name, request_type, priority, system, role, days in samples:
            existing = frappe.db.get_value("Access Request", {"employee_id": employee_id}, "name")
            if existing:
                skipped.append(existing)
                continue
            system_id = frappe.db.get_value("Access System list", {"system_name": system}, "name")
            role_id = frappe.db.get_value("Access Role list", {"system": system_id, "roles": role}, "name")
            if not system_id or not role_id:
                frappe.throw(f"Missing application or role: {system} / {role}")
            email = employee_name.lower().replace(" ", ".") + "@example.com"
            doc = frappe.get_doc({
                "doctype": "Access Request",
                "employee_id": employee_id,
                "employee_name": employee_name,
                "personal_email": email,
                "request_type": request_type,
                "priority": priority,
                "requested_on": today(),
                "effective_date": add_days(today(), days),
                "created_by": frappe.session.user,
                "require_email_configuration": int(request_type == "Joiner"),
                "workflow_state": "Draft",
                "remarks": "Sample data — fictional employee for application demonstration. "
                + ("Grant access for onboarding." if request_type == "Joiner" else "Revoke access for offboarding."),
                "access_permissions": [{"system": system_id, "requested_role": role_id}],
            })
            doc.insert()
            created.append(doc.name)
        frappe.db.commit()
    except Exception:
        frappe.db.rollback()
        raise
    return {"created": created, "skipped": skipped}


def populate_dashboard():
    """Stage only our fictional drafts for a dashboard demo, without sending approvals."""
    frappe.only_for("System Manager")
    run()
    states = {
        "DEMO-AR-002": "Pending Functional Lead Review",
        "DEMO-AR-003": "Pending Functional Head Review",
        "DEMO-AR-004": "Pending IT Review",
        "DEMO-AR-005": "Approved",
        "DEMO-AR-006": "Work In Progress",
        "DEMO-AR-007": "Completed",
        "DEMO-AR-008": "Completed",
    }
    updated = []
    try:
        for employee_id, state in states.items():
            name = frappe.db.get_value("Access Request", {"employee_id": employee_id}, "name")
            doc = frappe.get_doc("Access Request", name)
            if not (doc.remarks or "").startswith("Sample data — fictional employee"):
                continue
            if doc.workflow_state != "Draft":
                continue
            if not frappe.db.exists("Workflow State", state):
                frappe.throw(f"Missing workflow state: {state}")
            # Demo snapshots only: no workflow actions, notifications, or real provisioning.
            doc.db_set("workflow_state", state)
            updated.append({"name": name, "state": state})
        frappe.db.commit()
    except Exception:
        frappe.db.rollback()
        raise
    return {"updated": updated}
