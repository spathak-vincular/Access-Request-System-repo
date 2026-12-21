import unittest
from unittest.mock import patch

from access_request_system.access_request_system.page.access_dashboard import access_dashboard as dashboard


class TestDashboard(unittest.TestCase):
	def setUp(self):
		translation = patch.object(dashboard, "_", side_effect=lambda text: text)
		translation.start()
		self.addCleanup(translation.stop)

	def test_filters_and_permission_checked_queries(self):
		queries = []

		def get_list(doctype, **kwargs):
			queries.append((doctype, {**kwargs, "filters": dict(kwargs["filters"])}))
			return []

		with (
			patch.object(dashboard.frappe, "has_permission", return_value=True) as permission,
			patch.object(dashboard.frappe, "get_list", side_effect=get_list),
			patch.object(dashboard.frappe, "session", dashboard.frappe._dict(user="user@example.com")),
		):
			result = dashboard.get_dashboard(search="Alice", state="Completed", request_type="Joiner", mine="1")
		permission.assert_any_call("Access Request", "read", throw=True)
		self.assertEqual(queries[0][1]["filters"], {"created_by": "user@example.com", "request_type": "Joiner"})
		self.assertEqual(
			queries[0][1]["fields"],
			["workflow_state", {"COUNT": "name", "as": "total"}],
		)
		self.assertEqual(queries[1][1]["filters"]["workflow_state"], "Completed")
		self.assertEqual(queries[1][1]["limit_page_length"], 20)
		self.assertEqual(queries[1][1]["or_filters"][0], ["Access Request", "name", "like", "%Alice%"])
		self.assertTrue(result["can_create"])

	def test_hidden_shortcuts_and_creation(self):
		def permission(doctype, ptype="read", **kwargs):
			return doctype == "Access Request" and ptype == "read"

		with (
			patch.object(dashboard.frappe, "has_permission", side_effect=permission),
			patch.object(dashboard.frappe, "get_list", return_value=[]),
		):
			result = dashboard.get_dashboard()
		self.assertFalse(result["can_create"])
		self.assertEqual(result["shortcuts"], [])

	def test_denied_access_never_queries(self):
		with (
			patch.object(dashboard.frappe, "has_permission", side_effect=PermissionError),
			patch.object(dashboard.frappe, "get_list") as query,
		):
			with self.assertRaises(PermissionError):
				dashboard.get_dashboard()
		query.assert_not_called()

	def test_summary_cards_filter_table_without_narrowing_totals(self):
		for bucket, states in (
			("review", ["Pending Functional Lead Review", "Pending Functional Head Review", "Pending IT Review"]),
			("provisioning", ["Approved", "Work In Progress"]),
		):
			with self.subTest(bucket=bucket):
				queries = []

				def get_list(doctype, **kwargs):
					queries.append(dict(kwargs["filters"]))
					return []

				with (
					patch.object(dashboard.frappe, "has_permission", return_value=False),
					patch.object(dashboard.frappe, "get_list", side_effect=get_list),
				):
					dashboard.get_dashboard(bucket=bucket)
				self.assertEqual(queries[0], {})
				self.assertEqual(queries[1], {"workflow_state": ["in", states]})
