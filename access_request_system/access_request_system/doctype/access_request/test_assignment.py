"""Unit checks for routing, ToDo lifecycle, and notification idempotence."""

import unittest
from unittest.mock import MagicMock, patch

from . import assignment


class TestAssignment(unittest.TestCase):
	def setUp(self):
		self.patcher = patch.object(assignment, "frappe")
		self.frappe = self.patcher.start()
		self.addCleanup(self.patcher.stop)
		self.doc = MagicMock()
		self.doc.name = "AR-001"
		self.doc.doctype = "Access Request"
		self.doc.owner = "creator@example.com"
		self.doc.department = "Engineering"
		self.values = {"created_by": self.doc.owner}
		self.doc.get.side_effect = self.values.get
		self.frappe.get_all.return_value = []
		self.frappe.db.exists.return_value = None
		self.frappe.db.get_value.return_value = "Test <User>"
		self.frappe.utils.get_url_to_form.return_value = "https://example.com/app/access-request/AR-001"

	def test_draft_creates_creator_todo_without_email(self):
		self.doc.workflow_state = "Draft"
		assignment.assign_access_request(self.doc)
		payload = self.frappe.get_doc.call_args.args[0]
		self.assertEqual(payload["allocated_to"], self.doc.owner)
		self.frappe.get_doc.return_value.insert.assert_called_once_with(ignore_permissions=True)
		self.frappe.sendmail.assert_not_called()

	def test_lead_routing_deduplicates_users(self):
		self.doc.workflow_state = "Pending Functional Lead Review"
		self.frappe.get_all.side_effect = [["lead@example.com", "lead@example.com", None], []]
		assignment.assign_access_request(self.doc)
		self.assertEqual(self.frappe.get_all.call_args_list[0].kwargs["filters"], {
			"department": "Engineering", "role": "Lead",
		})
		self.frappe.sendmail.assert_not_called()

	def test_approved_assigns_configurators_across_systems(self):
		self.doc.workflow_state = "Approved"
		self.values["access_permissions"] = [{"system": "CRM"}, {"system": "Analytics"}]
		self.frappe.get_all.side_effect = [["it@example.com"], ["it@example.com"], []]
		assignment.assign_access_request(self.doc)
		self.frappe.sendmail.assert_not_called()
		self.assertEqual(self.frappe.get_all.call_args_list[1].kwargs["filters"], {
			"system__application": "Analytics",
		})

	def test_existing_todo_is_updated_without_email(self):
		self.doc.workflow_state = "Draft"
		self.frappe.db.exists.return_value = "TODO-001"
		assignment.assign_access_request(self.doc)
		self.frappe.get_doc.return_value.save.assert_called_once_with(ignore_permissions=True)
		self.frappe.sendmail.assert_not_called()

	def test_completion_closes_todo_without_email(self):
		self.doc.workflow_state = "Completed"
		self.doc.has_value_changed.return_value = True
		self.values["function_lead_approver"] = self.doc.owner
		self.values["function_head_approver"] = "head@example.com"
		self.frappe.get_all.return_value = ["TODO-001"]
		todo = self.frappe.get_doc.return_value
		todo.custom_to_state = [MagicMock(to_stage="Completed")]
		assignment.assign_access_request(self.doc)
		self.assertEqual(todo.status, "Closed")
		self.frappe.sendmail.assert_not_called()
		self.frappe.sendmail.reset_mock()
		self.doc.has_value_changed.return_value = False
		assignment.assign_access_request(self.doc)
		self.frappe.sendmail.assert_not_called()
