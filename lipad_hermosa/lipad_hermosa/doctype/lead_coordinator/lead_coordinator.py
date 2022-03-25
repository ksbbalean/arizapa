# Copyright (c) 2022, Anthony Emmanuel and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

class LeadCoordinator(Document):
	"""
	Do something.
	"""

	def validate(self):
		for i in self.coordinator:
			if(i.coordinator==self.cvl):
				frappe.throw(_(f"{i.coordinator} is a leader and cannot be added as a coordinator on row {i.idx}."))

	def on_update(self):
		create_hms_support(self)

	@frappe.whitelist()
	def get_hermosa_list(self):
		return [i.cvl for i in frappe.db.sql(f"""
			SELECT cvl FROM `tabHermosa Support 2022`;
		""", as_dict=1)]


def create_hms_support(doc):
	# check for doc existence and create
	if not (frappe.db.exists({
		'doctype': 'Hermosa Support 2022',
		'cvl':doc.cvl
		})):
		frappe.get_doc(dict(
			doctype = 'Hermosa Support 2022',
			cvl = doc.cvl,
			full_name = doc.full_name,
			first_name= doc.first_name,
			middle_name = doc.middle_name,
			last_name = doc.last_name,
			docstatus = 0,
			brgy = doc.brgy,
			lead_coordinator = doc.name,
			precnt = doc.precnt,
			cluster = doc.cluster,
			coordinator = 1,
		)).insert()

	# build cordinators
	coordinators_dict = {}
	coordinators_list = frappe.db.sql(f"""
	SELECT name, full_name, lead_cordinator_child FROM `tabCoordinator 2022`
	WHERE lead_coordinator="{doc.name}" AND docstatus=0
	;""", as_dict=1)
	for i in coordinators_list:
		coordinators_dict[i.lead_cordinator_child] = i

	# create cordinators
	for i in doc.coordinator:
		if(coordinators_dict.get(i.name)):
			update_coordinator = frappe.get_doc('Coordinator 2022', coordinators_dict.get(i.name).name)
			update_coordinator.full_name = i.full_name
			update_coordinator.first_name= i.first_name
			update_coordinator.middle_name = i.middle_name
			update_coordinator.last_name = i.last_name
			update_coordinator.docstatus = 0
			update_coordinator.lead_cordinator_child = i.name
			update_coordinator.brgy = i.brgy
			update_coordinator.lead_coordinator = doc.name
			update_coordinator.precnt = i.precnt
			update_coordinator.cluster = i.cluster
			update_coordinator.coordinator = 1
			update_coordinator.save()
			# delete key
			del coordinators_dict[i.name]
		else:
		    frappe.get_doc(dict(
		        doctype = 'Coordinator 2022',
				cvl = i.coordinator,
		        full_name = i.full_name,
		        first_name= i.first_name,
		        middle_name = i.middle_name,
		        last_name = i.last_name,
		        docstatus = 0,
				lead_cordinator_child = i.name,
		        brgy = i.brgy,
		        lead_coordinator = doc.name,
		        precnt = i.precnt,
		        cluster = i.cluster,
		        coordinator = 1,
		        )).insert()
	if coordinators_dict:
		for key, value in coordinators_dict.items():
			for delmem in frappe.db.sql(f"""
				SELECT name FROM `tabHermosa Support 2022`
				WHERE coor="{value.name}"
				;""", as_dict=1):
				frappe.get_doc('Hermosa Support 2022', delmem.name).delete()
			delete_cordinator = frappe.get_doc('Coordinator 2022', value.name).delete()
	# done

	support_dict = {}
	support_list = frappe.db.sql(f"""
	SELECT name, full_name, lead_cordinator_child FROM `tabHermosa Support 2022`
	WHERE lead_coordinator="{doc.name}" AND docstatus=0
	AND lead_cordinator_child IS NOT NULL
	;""", as_dict=1)
	for i in support_list:
		support_dict[i.lead_cordinator_child] = i

	for i in doc.coordinator:
		if(support_dict.get(i.name)):
			hermosa_update = frappe.get_doc('Hermosa Support 2022', support_dict.get(i.name).name)
			hermosa_update.full_name = i.full_name
			hermosa_update.first_name= i.first_name
			hermosa_update.middle_name = i.middle_name
			hermosa_update.last_name = i.last_name
			hermosa_update.docstatus = 0
			hermosa_update.brgy = i.brgy
			hermosa_update.lead_coordinator = doc.name
			hermosa_update.precnt = i.precnt
			hermosa_update.cluster = i.cluster
			hermosa_update.coordinator = 1
			hermosa_update.save()
			del support_dict[i.name]
		else:
			if not frappe.db.exists({
				'doctype': 'Hermosa Support 2022',
				'cvl': i.coordinator
			}):
				frappe.get_doc(dict(
			        doctype = 'Hermosa Support 2022',
					cvl=i.coordinator,
			        full_name = i.full_name,
			        first_name= i.first_name,
			        middle_name = i.middle_name,
			        last_name = i.last_name,
			        docstatus = 0,
			        brgy = i.brgy,
			        lead_coordinator = doc.name,
					lead_cordinator_child = i.name,
			        precnt = i.precnt,
			        cluster = i.cluster,
			        coordinator = 1,
			        )).insert()
			else:
				frappe.throw(_(f"{i.full_name} already exists in Hermosa Support 2022"))
	if support_dict:
		for key, value in support_dict.items():
			frappe.get_doc('Hermosa Support 2022', value.name).delete()

	frappe.msgprint(msg=_(f'Coordinator and Support Profile have been created'), title=_('Automation'),indicator='green')
