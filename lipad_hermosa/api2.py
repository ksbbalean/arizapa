import frappe
from frappe import _


@frappe.whitelist()
def get_leader_showup(lead_coordinator):
    lead = frappe.db.sql(f""" SELECT name, full_name, coor, SUM(CASE WHEN workflow_state = 'Image captured' AND coordinator = 'yes' AND leader = 'yes' THEN 1 ELSE 0 END) as "Captured", SUM(CASE WHEN workflow_state = 'Listed' AND coordinator = 'yes' AND leader = 'yes' THEN 1 ELSE 0 END) as Listed FROM `tabHermosa Support 2022` WHERE lead_coordinator='{lead_coordinator}' GROUP BY lead order by coor asc, full_name """, as_dict=True)
    return lead
    