"""Import the supplied sub function list without duplicating existing records."""

import frappe


SUB_FUNCTIONS = {
    "Project Operations - VTLIPL": [
        "GEM", "WMGT", "Scheme-X", "STQC", "GMA", "FSSAI", "TAC-IMEI",
        "ARAI", "CDSCO", "PESO", "LME", "BEE", "COMSEC", "MTCTE", "ISI", "WPC", "CRS",
    ],
    "Systems & Technology Group - VTLIPL": [
        "IT Security", "Business Apps", "Reporting & Analytics", "IT Infra",
    ],
}


def import_for_spathak():
    """Create the two departments under Spathak, as requested, then import."""
    frappe.only_for("System Manager")
    department_map = {}
    try:
        for source in SUB_FUNCTIONS:
            title = source.removesuffix(" - VTLIPL")
            name = frappe.db.get_value("Department", {
                "department_name": title, "company": "Spathak",
            }, "name")
            if not name:
                name = frappe.get_doc({
                    "doctype": "Department", "department_name": title,
                    "company": "Spathak", "is_group": 0,
                    "parent_department": "All Departments",
                }).insert(ignore_permissions=True).name
            department_map[source] = name
        result = run(department_map=department_map)
        result["department_map"] = department_map
        return result
    except Exception:
        frappe.db.rollback()
        raise


def run(department_map=None, allow_blank_department=False):
    """Use exact departments unless an explicit mapping or blank links are requested."""
    frappe.only_for("System Manager")
    department_map = department_map or {}
    created, existing = [], []
    try:
        for source_department, titles in SUB_FUNCTIONS.items():
            department = department_map.get(source_department, source_department)
            if not frappe.db.exists("Department", department):
                if allow_blank_department:
                    department = None
                else:
                    frappe.throw(f"Department does not exist: {department}")
            for title in titles:
                filters = {"sub_function_name": title, "department": department or ["is", "not set"]}
                name = frappe.db.get_value("Sub Function", filters, "name")
                if name:
                    existing.append(name)
                    continue
                doc = frappe.get_doc({
                    "doctype": "Sub Function", "sub_function_name": title,
                    "department": department,
                }).insert(ignore_permissions=True)
                created.append(doc.name)
        frappe.db.commit()
    except Exception:
        frappe.db.rollback()
        raise
    return {"created": created, "existing": existing}
