import frappe
from frappe.model.document import Document

class Brgy(Document):
    def refresh(self):
        # Increment the view count
        self.db_set("votes", (self.votes or 0) + 1, update_modified=False)