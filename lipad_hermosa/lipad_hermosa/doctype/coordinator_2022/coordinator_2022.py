# Copyright (c) 2022, Anthony Emmanuel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

class Coordinator2022(Document):

	def validate(self):
		for i in self.leader:
			if(i.leader==self.full_name+ ' ' + self.precnt):
				frappe.throw(_(f"{i.leader} is a coordinator and cannot be added as a leader on row {i.idx}."))

	def on_update(self):
		create_leader(self)

	@frappe.whitelist()
	def get_hermosa_list(self):
		return [i.cvl for i in frappe.db.sql(f"""
			SELECT cvl FROM `tabHermosa Support 2022`;
		""", as_dict=1)]


def create_leader(doc):
	leaders_dict = {}
	leaders_list = frappe.db.sql(f"""
	SELECT name, full_name, cordinator_child FROM `tabLeader 2022`
	WHERE coordinator="{doc.name}" AND docstatus=0
	;""", as_dict=1)
	for i in leaders_list:
		leaders_dict[i.cordinator_child] = i

	# create leaders
	for i in doc.leader:
		if(leaders_dict.get(i.name)):
			update_leader = frappe.get_doc('Leader 2022', leaders_dict.get(i.name).name)
			update_leader.full_name = i.full_name
			update_leader.first_name= i.first_name,
			update_leader.middle_name = i.middle_name
			update_leader.last_name = i.last_name
			update_leader.docstatus = 0
			update_leader.brgy = i.brgy
			update_leader.lead_coordinator = doc.lead_coordinator
			update_leader.cordinator_child = i.name
			update_leader.precnt = i.precnt
			update_leader.cluster = i.cluster
			update_leader.coordinator = doc.name
			update_leader.leader = 1
			update_leader.save()
			# delete key
			del leaders_dict[i.name]
		else:
		    frappe.get_doc(dict(
		        doctype = 'Leader 2022',
				cvl=i.leader,
		        full_name = i.full_name,
		        first_name= i.first_name,
		        middle_name = i.middle_name,
		        last_name = i.last_name,
		        docstatus = 0,
		        brgy = i.brgy,
		        lead_coordinator = doc.lead_coordinator,
				cordinator_child = i.name,
		        precnt = i.precnt,
		        cluster = i.cluster,
		        coordinator = doc.name,
		        leader = 1,
		        )).insert()
	if leaders_dict:
		for key, value in leaders_dict.items():
			for delmem in frappe.db.sql(f"""
				SELECT name FROM `tabLeader 2022`
				WHERE name="{value.name}"
				;""", as_dict=1):
				frappe.get_doc('Leader 2022', delmem.name).delete()

			for delmem in frappe.db.sql(f"""
				SELECT name FROM `tabHermosa Support 2022`
				WHERE cordinator_child="{value.cordinator_child}"
				;""", as_dict=1):
				frappe.get_doc('Hermosa Support 2022', delmem.name).delete()

	leaders_dict = {}
	leaders_list = frappe.db.sql(f"""
	SELECT name, full_name, cordinator_child FROM `tabHermosa Support 2022`
	WHERE coor="{doc.name}" AND docstatus=0
	;""", as_dict=1)
	for i in leaders_list:
		leaders_dict[i.cordinator_child] = i

	# create leaders
	for i in doc.leader:
		if(leaders_dict.get(i.name)):
			update_leader = frappe.get_doc('Hermosa Support 2022', leaders_dict.get(i.name).name)
			update_leader.full_name = i.full_name
			update_leader.first_name= i.first_name
			update_leader.middle_name = i.middle_name
			update_leader.last_name = i.last_name
			update_leader.docstatus = 0
			update_leader.brgy = i.brgy
			update_leader.lead_coordinator = doc.lead_coordinator
			update_leader.cordinator_child = i.name
			update_leader.precnt = i.precnt
			update_leader.cluster = i.cluster
			update_leader.coor = doc.name
			update_leader.leader = 1
			update_leader.save()
			# delete key
			del leaders_dict[i.name]
		else:
			if not frappe.db.exists({
				'doctype': 'Hermosa Support 2022',
				'cvl':i.leader
			}):
			    frappe.get_doc(dict(
			        doctype = 'Hermosa Support 2022',
					cvl=i.leader,
			        full_name = i.full_name,
			        first_name= i.first_name,
			        middle_name = i.middle_name,
			        last_name = i.last_name,
			        docstatus = 0,
			        brgy = i.brgy,
			        lead_coordinator = doc.lead_coordinator,
					cordinator_child = i.name,
			        precnt = i.precnt,
			        cluster = i.cluster,
			        coor = doc.name,
			        leader = 1,
			        )).insert()
			else:
				frappe.throw(_(f"{i.full_name} already exists in Hermosa Support 2022"))
	if(doc.leader):
		frappe.msgprint(msg=_(f'Leader and Support Profile have been created'), title=_('Automation'),indicator='green')
