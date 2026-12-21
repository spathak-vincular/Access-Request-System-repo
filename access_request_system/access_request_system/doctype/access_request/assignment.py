"""Assignment flow ported from the Access request assignment server script."""

from html import escape

import frappe

def assign_access_request(doc):
	state = doc.workflow_state
	doc_name = str(doc.name)

	TODO_DESCRIPTION = {
		"Draft":
			"Action Required on Access Request '" + doc_name + "'",

		"Pending Functional Lead Review":
			"Functional Lead Review Required on '" + doc_name + "'",

		"Pending Functional Head Review":
			"Functional Head Review Required on '" + doc_name + "'",

		"Pending IT Review":
			"IT Review Required on '" + doc_name + "'",

		"Approved":
			"Configuration Required on Access Request '" + doc_name + "'",

		"Rejected":
			"Action Required on Access Request '" + doc_name + "'",

		"Cancelled":
			"Action Required on Access Request '" + doc_name + "'",

		"Completed":
			"Action Required on Access Request '" + doc_name + "'"
	}

	todo_description = TODO_DESCRIPTION.get(
		state,
		"Action Required on Access Request '" + doc_name + "'"
	)

	CLOSE_STATES = {
		"Draft": [
			"Pending Functional Lead Review",
			"Cancelled"
		],

		"Pending Functional Lead Review": [
			"Pending Functional Head Review",
			"Rejected",
			"Draft"
		],

		"Pending Functional Head Review": [
			"Pending IT Review",
			"Rejected",
			"Draft"
		],

		"Pending IT Review": [
			"Approved",
			"Rejected",
			"Draft"
		],

		"Rejected": [
			"Cancelled"
		],

		"Approved": [
			"Completed"
		]
	}

	users = []
	creator = doc.get("created_by") or doc.owner

	if state == "Draft":
		if creator:
			users = [creator]

	elif state == "Pending Functional Lead Review":
		approvers = frappe.get_all(
			"Functional Approver",
			filters={
				"department": doc.department,
				"role": "Lead"
			},
			pluck="approver"
		)
		if approvers:
			users = approvers
		else:
			frappe.msgprint("No Functional Lead found for department: " + str(doc.department))

	elif state == "Pending Functional Head Review":
		approvers = frappe.get_all(
			"Functional Approver",
			filters={
				"department": doc.department,
				"role": "Head"
			},
			pluck="approver"
		)
		if approvers:
			users = approvers
		else:
			frappe.msgprint("No Functional Head found for department: " + str(doc.department))

	elif state == "Pending IT Review":
		approvers = frappe.get_all(
			"IT Approver",
			filters={
				"approver": ["is", "set"]
			},
			pluck="approver"
		)

		if approvers:
			users = approvers
		else:
			frappe.msgprint("No IT Approver found.")

	elif state == "Rejected":
		if creator:
			users = [creator]

	elif state == "Approved":
		access_permissions = doc.get("access_permissions") or []

		users = set()

		for row in access_permissions:
			target_system = row.get("system")

			if not target_system:
				continue

			configurators = frappe.get_all(
				"IT Configurator",
				filters={"system__application": target_system},
				pluck="configurator"
			)

			for user in configurators:
				if user:
					users.add(user)

		users = list(users)

		if not users:
			frappe.msgprint("No IT Configurator found for the selected systems.")

	unique_users = []
	for u in users:
		if u and u not in unique_users:
			unique_users.append(u)

	users = unique_users

	todo_names = frappe.get_all(
		"ToDo",
		filters={
			"reference_type": doc.doctype,
			"reference_name": doc.name,
			"status": "Open"
		},
		pluck="name"
	)

	for old_todo_name in todo_names:
		old_todo = frappe.get_doc("ToDo", old_todo_name)
		should_close = False

		if old_todo.custom_to_state:
			for row in old_todo.custom_to_state:
				if row.to_stage == state:
					should_close = True
					break

		if should_close:
			old_todo.status = "Closed"
			old_todo.save(ignore_permissions=True)

	for user in users:

		todo_name = frappe.db.exists(
			"ToDo",
			{
				"reference_type": doc.doctype,
				"reference_name": doc.name,
				"allocated_to": user,
				"status": "Open"
			}
		)

		if todo_name:
			todo = frappe.get_doc("ToDo", todo_name)
			todo.description = todo_description
			todo.set("custom_to_state", [])

			for close_state in CLOSE_STATES.get(state, []):
				todo.append("custom_to_state", {"to_stage": close_state})

			todo.save(ignore_permissions=True)

		else:
			todo = frappe.get_doc({
				"doctype": "ToDo",
				"allocated_to": user,
				"reference_type": doc.doctype,
				"reference_name": doc.name,
				"description": todo_description,
				"status": "Open"
			})

			for close_state in CLOSE_STATES.get(state, []):
				todo.append("custom_to_state", {"to_stage": close_state})

			todo.insert(ignore_permissions=True)

			user_name = frappe.db.get_value("User", user, "full_name") or user
			record_link = frappe.utils.get_url_to_form(doc.doctype, doc_name)

			if state == "Pending Functional Lead Review":
				action_message = "Kindly review the Access Request for Functional Lead approval."
			elif state == "Pending Functional Head Review":
				action_message = "Kindly review the Access Request for Functional Head approval."
			elif state == "Pending IT Review":
				action_message = "Kindly review the Access Request for IT approval."
			elif state == "Approved":
				action_message = "The Access Request is approved. Please proceed with system configuration."
			elif state == "Rejected":
				action_message = "Your Access Request has been rejected. Kindly review comments."
			else:
				action_message = "Action is required on the Access Request."

			submitter_name = frappe.db.get_value("User", creator, "full_name") or creator

			message = (
				"<p>Hello " + escape(str(user_name)) + ",</p>"
				"<p><b>Submitted By:</b> " + escape(str(submitter_name)) + "</p>"
				"<p>" + action_message + "</p>"
				"<p><a href='" + escape(record_link, quote=True) + "'>"
				"Click here to open Access Request " + escape(doc_name) + "</a></p>"
			)

			# Email temporarily disabled until an outgoing Email Account is configured.
			# frappe.sendmail(
			# 	recipients=[user],
			# 	subject=str(todo.description),
			# 	message=message,
			# 	reference_doctype=doc.doctype,
			# 	reference_name=doc.name,
			# 	now=False
			# )

		if user != doc.owner:
			share_exists = frappe.db.exists(
				"DocShare",
				{
					"share_doctype": doc.doctype,
					"share_name": doc.name,
					"user": user
				}
			)

			if not share_exists:
				frappe.get_doc({
					"doctype": "DocShare",
					"user": user,
					"share_doctype": doc.doctype,
					"share_name": doc.name,
					"read": 1,
					"write": 1,
					"share": 0,
					"submit": 0,
					"everyone": 0
				}).insert(ignore_permissions=True)

	if state == "Completed" and doc.has_value_changed("workflow_state"):

		completion_users = []

		if doc.get("function_lead_approver"):
			completion_users.append(doc.get("function_lead_approver"))

		if doc.get("function_head_approver"):
			completion_users.append(doc.get("function_head_approver"))

		if doc.get("created_by"):
			completion_users.append(doc.get("created_by"))

		completion_users = list(set(
			user for user in completion_users if user
		))

		record_link = frappe.utils.get_url_to_form(doc.doctype, doc_name)

		for user in completion_users:

			user_name = frappe.db.get_value(
				"User",
				user,
				"full_name"
			) or user

			message = (
				"<p>Hello " + escape(str(user_name)) + ",</p>"
				"<p><b>Access Request " + escape(doc_name) + " has been completed.</b></p>"
				"<p>The requested access configuration has been completed.</p>"
				"<p><a href='" + escape(record_link, quote=True) + "'>"
				"Click here to open Access Request " + escape(doc_name) + "</a></p>"
			)

			# Email temporarily disabled until an outgoing Email Account is configured.
			# frappe.sendmail(
			# 	recipients=[user],
			# 	subject="Access Request '" + doc_name + "' Completed",
			# 	message=message,
			# 	reference_doctype=doc.doctype,
			# 	reference_name=doc.name,
			# 	now=False
			# )
