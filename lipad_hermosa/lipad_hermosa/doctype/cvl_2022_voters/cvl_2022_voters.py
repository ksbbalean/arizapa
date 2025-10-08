# cvl_2022_voters.py

import frappe
from frappe.model.document import Document

class CVL2022Voters(Document):
    def on_trash(self):
        # Skip the cleanup logic to prevent any errors during deletion
        pass
