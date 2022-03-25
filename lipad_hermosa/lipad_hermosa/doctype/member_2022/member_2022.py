# Copyright (c) 2022, Anthony Emmanuel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

class Member2022(Document):

	def on_trash(self):
		try:
			hs = frappe.db.sql(f"""
				SELECT name FROM `tabHermosa Support 2022`
				WHERE leader_child="{self.leader_child}"
				;""", as_dict=1)
			if(hs):
				frappe.get_doc('Hermosa Support 2022', hs[0].name).delete()
		except Exception as e:
			frappe.throw(str(e))
			print(str(e), '\n\n\n')
