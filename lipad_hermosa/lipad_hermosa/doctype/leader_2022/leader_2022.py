# Copyright (c) 2022, Anthony Emmanuel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

class Leader2022(Document):

	def validate(self):
		for i in self.member:
			if(i.member==self.full_name+ ' ' + self.precnt):
				frappe.throw(_(f"{i.member} is a leader and cannot be added as a member on row {i.idx}."))

	def on_update(self):
		create_member(self)

	@frappe.whitelist()
	def get_hermosa_list(self):
		return [i.cvl for i in frappe.db.sql(f"""
			SELECT cvl FROM `tabHermosa Support 2022`;
		""", as_dict=1)]


def create_member(doc):
	members_dict = {}
	members_list = frappe.db.sql(f"""
	SELECT name, full_name, leader_child FROM `tabMember 2022`
	WHERE leader="{doc.name}" AND docstatus=0
	;""", as_dict=1)
	for i in members_list:
		members_dict[i.leader_child] = i

	# create leaders
	for i in doc.member:
		if(members_dict.get(i.name)):
			update_member = frappe.get_doc('Member 2022', members_dict.get(i.name).name)
			update_member.full_name = i.full_name
			update_member.first_name= i.first_name
			update_member.middle_name = i.middle_name
			update_member.last_name = i.last_name
			update_member.docstatus = 0
			update_member.brgy = i.brgy
			update_member.precnt = i.precnt
			update_member.cluster = i.cluster
			update_member.lead_coordinator = doc.lead_coordinator
			update_member.leader_child = i.name
			update_member.coordinator = doc.coordinator
			update_member.leader = doc.name
			update_member.save()
			# delete key
			del members_dict[i.name]
		else:
		    frappe.get_doc(dict(
		        doctype = 'Member 2022',
				cvl=i.member,
		        full_name = i.full_name,
		        first_name= i.first_name,
		        middle_name = i.middle_name,
		        last_name = i.last_name,
		        docstatus = 0,
		        brgy = i.brgy,
		        precnt = i.precnt,
		        cluster = i.cluster,
		        lead_coordinator = doc.lead_coordinator,
				leader_child = i.name,
		        coordinator = doc.coordinator,
		        leader = doc.name,
		        )).insert()
	if members_dict:
		for key, value in members_dict.items():
			for delmem in frappe.db.sql(f"""
				SELECT name FROM `tabMember 2022`
				WHERE name="{value.name}"
				;""", as_dict=1):
				frappe.get_doc('Member 2022', delmem.name).delete()


	members_dict = {}
	members_list = frappe.db.sql(f"""
	SELECT name, full_name, leader_child FROM `tabHermosa Support 2022`
	WHERE lead="{doc.name}" AND docstatus=0
	;""", as_dict=1)
	for i in members_list:
		members_dict[i.leader_child] = i

	# create leaders
	for i in doc.member:
		if(members_dict.get(i.name)):
			update_member = frappe.get_doc('Hermosa Support 2022', members_dict.get(i.name).name)
			update_member.full_name = i.full_name
			update_member.first_name= i.first_name
			update_member.middle_name = i.middle_name
			update_member.last_name = i.last_name
			update_member.docstatus = 0
			update_member.brgy = i.brgy
			update_member.lead = doc.name
			update_member.precnt = i.precnt
			update_member.cluster = i.cluster
			update_member.lead_coordinator = doc.lead_coordinator
			update_member.leader_child = i.name
			update_member.coor = doc.coordinator
			update_member.lead = doc.name
			update_member.member = 1
			update_member.save()
			# delete key
			del members_dict[i.name]
		else:
			if not frappe.db.exists({
				'doctype': 'Hermosa Support 2022',
				'cvl': i.member,
			}):
			    frappe.get_doc(dict(
			        doctype = 'Hermosa Support 2022',
					cvl=i.member,
			        full_name = i.full_name,
			        first_name= i.first_name,
			        middle_name = i.middle_name,
			        last_name = i.last_name,
			        docstatus = 0,
			        brgy = i.brgy,
			        precnt = i.precnt,
			        cluster = i.cluster,
			        lead_coordinator = doc.lead_coordinator,
					leader_child = i.name,
			        coor = doc.coordinator,
			        lead = doc.name,
			        member = 1,
			        )).insert()
			else:
				frappe.throw(_(f"{i.full_name} already exists in Hermosa Support 2022"))

	if(doc.member):
		frappe.msgprint(msg=_(f'Member and Support Profile have been created'), title=_('Automation'),indicator='green')
