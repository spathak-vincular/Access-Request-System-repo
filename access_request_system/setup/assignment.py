"""Install the ToDo metadata used by Access Request assignments."""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def setup_assignment_fields():
	# Retain an existing site's table and its rows when migrating the server script.
	if frappe.get_meta("ToDo").has_field("custom_to_state"):
		return

	create_custom_fields({
		"ToDo": [{
			"fieldname": "custom_to_state",
			"label": "Close on Workflow States",
			"fieldtype": "Table",
			"options": "Access Request ToDo State",
			"insert_after": "reference_name",
			"read_only": 1,
			"no_copy": 1,
		}]
	})
