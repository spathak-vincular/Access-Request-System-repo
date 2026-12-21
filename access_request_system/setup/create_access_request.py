
import frappe

APP_MODULE = "Access Request System"

def field(label, fieldtype, fieldname, options=None, **kwargs):
    result = {
        "label": label,
        "fieldtype": fieldtype,
        "fieldname": fieldname,
    }
    if options is not None:
        result["options"] = options
    result.update(kwargs)
    return result


def create_doctype(name, fields, child=False):
    if frappe.db.exists("DocType", name):
        print(f"Already exists: {name}")
        return

    permissions = []
    if not child:
        permissions = [
            {
                "role": "System Manager",
                "read": 1, "write": 1, "create": 1,
                "delete": 1, "report": 1, "export": 1,
                "share": 1
            },
            {
                "role": "Application Access Requestor",
                "read": 1, "write": 1, "create": 1
            },
            {
                "role": "Functional Lead",
                "read": 1, "write": 1
            },
            {
                "role": "Functional Head",
                "read": 1, "write": 1
            },
            {
                "role": "IT Reviewer",
                "read": 1, "write": 1
            },
            {
                "role": "IT Configurator",
                "read": 1, "write": 1
            },
        ]

    doc = frappe.get_doc({
        "doctype": "DocType",
        "name": name,
        "module": APP_MODULE,
        "custom": 0,
        "istable": int(child),
        "track_changes": 0 if child else 1,
        "fields": fields,
        "permissions": permissions
    })
    doc.insert(ignore_permissions=True)
    print(f"Created: {name}")


def create_roles():
    roles = [
        "Application Access Requestor",
        "Functional Lead",
        "Functional Head",
        "IT Reviewer",
        "IT Configurator",
    ]

    for role in roles:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({
                "doctype": "Role",
                "role_name": role,
                "desk_access": 1
            }).insert(ignore_permissions=True)


def create_master_doctypes():

    # 1. Access System list
    create_doctype("Access System list", [
        field("System Name", "Data", "system_name", reqd=1),
        field("Description", "Small Text", "description"),
    ])

    # 2. Access Role list
    create_doctype("Access Role list", [
        field("System", "Link", "system", "Access System list", reqd=1),
        field("Roles", "Data", "roles", reqd=1),
        field("Description", "Text", "description"),
    ])

    # 3. Sub Function
    create_doctype("Sub Function", [
        field("Sub Function Name", "Data", "sub_function_name", reqd=1),
        field("Department", "Link", "department", "Department"),
    ])


def create_child_tables():
    create_doctype("Access Permissions", [
        field("System", "Link", "system", "Access System list"),
        field("Role Requested", "Link", "requested_role", "Access Role list"),
        field("Exceptions", "Small Text", "description"),
    ], child=True)

    create_doctype("AR_Rejection log", [
        field("Rejected By", "Link", "rejected_by", "User"),
        field("Rejection Reason", "Small Text", "rejection_reason"),
        field("Rejected From State", "Link", "rejected_from_state", "Workflow State"),
        field("Date", "Datetime", "date"),
    ], child=True)

    create_doctype("Business Applications Access", [
        field("User ID", "Data", "user_id"),
        field("System", "Link", "system", "Access System list"),
        field("Role", "Link", "role", "Access Role list"),
        field("Action", "Select", "action", "Grant\nRevoke"),
        field("Approved By", "Link", "approved_by", "User"),
        field("Completed On", "Date", "completed_on"),
        field("Completed By", "Link", "completed_by", "User"),
        field("Remarks", "Small Text", "remarks"),
    ], child=True)

def create_access_request():
    fields = [
        field("", "Section Break", "section_break_lcsy"),
        field("Request Details", "Column Break", "request_details_column"),
        field("Amended From", "Link", "amended_from", "Access Request",
              read_only=1, no_copy=1),
        field("Request Type", "Select", "request_type",
              "\nJoiner\nLeaver", reqd=1),
        field("Priority", "Select", "priority",
              "\nHigh\nMedium\nLow", reqd=1),
        field("Effective Date", "Date", "effective_date",
              description="Date from which access is required.", reqd=1),
        field("Access Valid Upto", "Date", "access_valid_upto"),
        field("Requested By", "Link", "created_by", "User",
              default="__user"),
        field("Requested On", "Date", "requested_on",
              default="Today"),
        field("Last Reminder Sent", "Datetime", "last_reminder_sent",
              read_only=1),

        field("Employee Profile", "Column Break",
              "employee_profile_column"),
        field("Employee Name", "Data", "employee_name", reqd=1),
        field("Personal Email", "Data", "personal_email",
              options="Email", reqd=1),
        field("Contact No.", "Phone", "contact_no", reqd=1),
        field("Employee ID", "Data", "employee_id"),
        field("Require Email Configuration?", "Check",
              "require_email_configuration"),
        field("Configured Email", "Data", "configured_email",
              options="Email"),
        field("Designation", "Link", "designation", "Designation", reqd=1),
        field("Department", "Link", "department", "Department", reqd=1),
        field("Sub Function", "Link", "sub_function", "Sub Function"),

        field("", "Section Break", "section_break_kvoq"),
        field("Business Applications", "Table",
              "access_permissions", "Access Permissions"),
        field("Role Access Guide", "Text", "role_access_guide",
              read_only=1),
        field("Remarks", "Small Text", "remarks"),

        field("Approvals", "Section Break", "approvals_section"),
        field("Function Lead Approver", "Link",
              "function_lead_approver", "User", read_only=1),
        field("Function Head Approver", "Link",
              "function_head_approver", "User", read_only=1),
        field("IT Approver", "Link", "it_approver", "User",
              read_only=1),

        field("", "Section Break", "section_break_kmoy"),
        field("Rejection Log", "Table",
              "rejection_log", "AR_Rejection log"),

        field("Provisioned Applications Record", "Tab Break",
              "provisioned_systems_record_tab"),
        field("Access to Business Applications", "Table",
              "it_provisioning_details",
              "Business Applications Access"),

        field("Workflow State", "Link", "workflow_state",
              "Workflow State", hidden=1, read_only=1,
              no_copy=1),
    ]

    create_doctype("Access Request", fields)


def create_workflow_states_and_actions():

    states = [
        "Draft",
        "Pending Functional Lead Review",
        "Pending Functional Head Review",
        "Pending IT Review",
        "Rejected",
        "Approved",
        "Work In Progress",
        "Cancelled",
        "Completed",
    ]

    actions = [
        "Send for Approval",
        "Cancel",
        "Approve",
        "Reject",
        "Recall",
        "Send back to Requestor Review",
        "Send back to Lead Review",
        "Send back to Head Review",
        "Convert to Draft",
        "Mark job as 'In Progress'",
        "Mark Complete",
    ]

    for state in states:
        if not frappe.db.exists("Workflow State", state):
            frappe.get_doc({
                "doctype": "Workflow State",
                "workflow_state_name": state,
            }).insert(ignore_permissions=True)
            print("Created Workflow State:", state)

    for action in actions:
        if not frappe.db.exists("Workflow Action Master", action):
            frappe.get_doc({
                "doctype": "Workflow Action Master",
                "workflow_action_name": action,
            }).insert(ignore_permissions=True)
            print("Created Workflow Action:", action)


def create_workflow():
    name = "Access Request Approval Workflow"

    if frappe.db.exists("Workflow", name):
        print("Workflow already exists.")
        return

    states = [
        ("Draft", "Application Access Requestor", 0),
        ("Pending Functional Lead Review", "Functional Lead", 0),
        ("Pending Functional Head Review", "Functional Head", 0),
        ("Pending IT Review", "IT Reviewer", 0),
        ("Rejected", "Application Access Requestor", 0),
        ("Approved", "IT Configurator", 0),
        ("Work In Progress", "IT Configurator", 0),
        ("Cancelled", "System Manager", 0),
        ("Completed", "System Manager", 0),
    ]

    transitions = [
        ("Draft", "Send for Approval",
         "Pending Functional Lead Review",
         "Application Access Requestor"),
        ("Draft", "Cancel", "Cancelled",
         "Application Access Requestor"),

        ("Pending Functional Lead Review", "Approve",
         "Pending Functional Head Review", "Functional Lead"),
        ("Pending Functional Lead Review", "Reject",
         "Rejected", "Functional Lead"),
        ("Pending Functional Lead Review", "Recall",
         "Draft", "Application Access Requestor"),

        ("Pending Functional Head Review", "Approve",
         "Pending IT Review", "Functional Head"),
        ("Pending Functional Head Review",
         "Send back to Requestor Review", "Draft",
         "Functional Head"),
        ("Pending Functional Head Review", "Recall",
         "Draft", "Application Access Requestor"),
        ("Pending Functional Head Review",
         "Send back to Lead Review",
         "Pending Functional Lead Review", "Functional Head"),

        ("Pending IT Review", "Approve",
         "Approved", "IT Reviewer"),
        ("Pending IT Review", "Send back to Head Review",
         "Pending Functional Head Review", "IT Reviewer"),
        ("Pending IT Review", "Send back to Lead Review",
         "Pending Functional Lead Review", "IT Reviewer"),
        ("Pending IT Review", "Recall",
         "Draft", "Application Access Requestor"),

        ("Rejected", "Convert to Draft",
         "Draft", "Application Access Requestor"),
        ("Rejected", "Cancel",
         "Cancelled", "Application Access Requestor"),

        ("Approved", "Mark job as 'In Progress'",
         "Work In Progress", "IT Configurator"),
        ("Work In Progress", "Mark Complete",
         "Completed", "IT Configurator"),
    ]

    workflow = frappe.get_doc({
        "doctype": "Workflow",
        "workflow_name": name,
        "document_type": "Access Request",
        "is_active": 1,
        "workflow_state_field": "workflow_state",
        "send_email_alert": 0,
        "enable_action_confirmation": 1,
        "states": [
            {
                "state": state,
                "doc_status": status,
                "allow_edit": role
            }
            for state, role, status in states
        ],
        "transitions": [
            {
                "state": state,
                "action": action,
                "next_state": next_state,
                "allowed": role
            }
            for state, action, next_state, role in transitions
        ]
    })

    workflow.insert(ignore_permissions=True)
    print("Created approval workflow.")


def create_approval_master_doctypes():

    # Functional Approver
    create_doctype("Functional Approver", [
        field("Approver", "Link", "approver", "User", reqd=1),
        field("Department", "Link", "department", "Department"),
        field("Role", "Select", "role", "\nHead\nLead"),
    ])

    # IT Approver
    create_doctype("IT Approver", [
        field("Approver", "Link", "approver", "User", reqd=1),
    ])

    # IT Configurator
    create_doctype("IT Configurator", [
        field("Configurator", "Link", "configurator", "User", reqd=1),
        field(
            "System / Application",
            "Link",
            "system__application",
            "Access System list",
            reqd=1
        ),
    ])


def create_master_records():

    systems = [
        (
            "Frappe CRM",
            "Customer Relationship Management (CRM) system used "
            "to manage leads, customer records, sales activities, "
            "and deal pipelines."
        ),
        (
            "Zoho Expense",
            "Cloud-based expense management system for recording "
            "business expenses, managing employee expense claims "
            "and reimbursements, processing approvals, and "
            "tracking organizational spending."
        ),
        (
            "Zoho Analytics",
            "Business intelligence and data analytics platform "
            "for creating reports, dashboards, and insights."
        ),
        (
            "DocOps",
            "Centralized system for submitting, tracking, "
            "reviewing, and processing document requests."
        ),
    ]

    system_names = {}

    for system_name, description in systems:

        existing = frappe.db.get_value(
            "Access System list",
            {"system_name": system_name},
            "name"
        )

        if existing:
            system_names[system_name] = existing
            continue

        doc = frappe.get_doc({
            "doctype": "Access System list",
            "system_name": system_name,
            "description": description,
        })
        doc.insert(ignore_permissions=True)
        system_names[system_name] = doc.name

        print("Created system:", system_name)

    roles = [
        ("Frappe CRM", "Sales Manager"),
        ("Frappe CRM", "Sales User"),

        ("Zoho Analytics", "User (Individual User Login)"),
        ("Zoho Analytics", "Admin (System Administrator)"),
        ("Zoho Analytics", "Workspace Admin"),
        ("Zoho Analytics", "CXO (Management Login)"),

        ("Zoho Expense", "Admin"),
        ("Zoho Expense", "Admin (SUB-TDT-PCH)"),
        ("Zoho Expense", "Admin (APR-TDM-PCC)"),
        ("Zoho Expense", "AP Lead"),
        ("Zoho Expense", "HR Manager"),
        ("Zoho Expense", "Submitter"),
    ]

    for system_name, role_name in roles:

        system_id = system_names[system_name]

        existing = frappe.db.exists(
            "Access Role list",
            {
                "system": system_id,
                "roles": role_name
            }
        )

        if existing:
            continue

        frappe.get_doc({
            "doctype": "Access Role list",
            "system": system_id,
            "roles": role_name,
        }).insert(ignore_permissions=True)

        print("Created role:", role_name)


def create_it_approver_record():

    email = "ahimanshu@vincular.in"

    if not frappe.db.exists("User", email):
        print("Skipping IT Approver: User not found:", email)
        return

    if not frappe.db.exists("IT Approver", {"approver": email}):
        frappe.get_doc({
            "doctype": "IT Approver",
            "approver": email,
        }).insert(ignore_permissions=True)

        print("Created IT Approver:", email)

def grant_requestor_designation_access():
    """Allow requestors to select existing designations on access requests."""
    from frappe.permissions import add_permission, update_permission_property

    frappe.only_for("System Manager")
    role = "Application Access Requestor"
    if not frappe.db.exists("Custom DocPerm", {
        "parent": "Designation", "role": role, "permlevel": 0, "if_owner": 0,
    }):
        add_permission("Designation", role, ptype="read")
    update_permission_property("Designation", role, 0, "read", 1)
    frappe.clear_cache(doctype="Designation")


def grant_requestor_department_access():
    """Allow requestors to select existing departments on access requests."""
    from frappe.permissions import add_permission, update_permission_property

    frappe.only_for("System Manager")
    role = "Application Access Requestor"
    if not frappe.db.exists("Custom DocPerm", {
        "parent": "Department", "role": role, "permlevel": 0, "if_owner": 0,
    }):
        add_permission("Department", role, ptype="read")
    update_permission_property("Department", role, 0, "read", 1)
    frappe.clear_cache(doctype="Department")


def verify_requestor_department_access():
    frappe.only_for("System Manager")
    original_user = frappe.session.user
    try:
        frappe.set_user("workflow.requestor@example.com")
        frappe.has_permission("Department", "read", throw=True)
        return {"can_read": True, "can_create": bool(frappe.has_permission("Department", "create")),
                "can_write": bool(frappe.has_permission("Department", "write")),
                "departments": frappe.get_list("Department", fields=["name"], limit_page_length=5)}
    finally:
        frappe.set_user(original_user)


def verify_requestor_designation_access():
    frappe.only_for("System Manager")
    original_user = frappe.session.user
    try:
        frappe.set_user("workflow.requestor@example.com")
        frappe.has_permission("Designation", "read", throw=True)
        return {"can_read": True, "can_create": bool(frappe.has_permission("Designation", "create")),
                "can_write": bool(frappe.has_permission("Designation", "write")),
                "designations": frappe.get_list("Designation", fields=["name"], limit_page_length=5)}
    finally:
        frappe.set_user(original_user)


def run():

    from access_request_system.setup.assignment import setup_assignment_fields

    setup_assignment_fields()

    create_roles()

    grant_requestor_designation_access()

    grant_requestor_department_access()

    create_master_doctypes()

    create_child_tables()

    create_access_request()

    create_approval_master_doctypes()

    create_master_records()

    create_it_approver_record()

    create_workflow_states_and_actions()

    create_workflow()

    frappe.db.commit()

    print("Access Request System setup completed!")



