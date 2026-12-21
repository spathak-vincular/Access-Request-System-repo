# Copyright (c) 2026, Vincular and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class EmployeeEquipmentRequest(Document):
	def validate(self):
		if self.status == "Approved":
			if not self.approved_by:
				self.approved_by = frappe.session.user
			if not self.approval_date:
				self.approval_date = today()

		if self.approval_date and self.request_date:
			if getdate(self.approval_date) < getdate(self.request_date):
				frappe.throw(_("Approval Date cannot be before Request Date."))
