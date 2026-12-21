# Copyright (c) 2026, Vincular and contributors
# For license information, please see license.txt

from .assignment import assign_access_request
from frappe.model.document import Document


class AccessRequest(Document):
	def on_update(self):
		assign_access_request(self)
