import frappe
from frappe import _

@frappe.whitelist()
def get_leaders(coordinator):
    leader = frappe.db.sql(f""" SELECT name, full_name, workflow_state FROM `tabHermosa Support 2022` WHERE coor='{coordinator}' """, as_dict=True)
    return leader
 