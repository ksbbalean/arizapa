# coordinator_2022.py
import frappe
from frappe import _
from frappe.model.document import Document

class Coordinator2022(Document):
    def validate(self):
        """Prevent duplicate CVL used as Leader or Member"""
        duplicate_roles = []
        if frappe.db.exists("Leader 2022", {"cvl": self.cvl}):
            duplicate_roles.append("Leader")
        if frappe.db.exists("Member 2022", {"cvl": self.cvl}):
            duplicate_roles.append("Member")
        if duplicate_roles:
            frappe.throw(_(f"CVL is already used as {', '.join(duplicate_roles)}."))

    def on_update(self):
        old_doc = self.get_doc_before_save()
        old_name = old_doc.name if old_doc else None
        new_name = f"{self.full_name} {self.precnt}"

        # Rename coordinator if name changed
        if old_doc and old_name != new_name:
            frappe.rename_doc(self.doctype, old_name, new_name, force=True, merge=False)
            self.name = new_name
            update_related_references_after_rename(old_name, new_name)

        # Transfer coordinator to new Lead Coordinator
        if old_doc and old_doc.lead_coordinator != self.lead_coordinator:
            transfer_coordinator_to_new_lead(self.name, old_doc.lead_coordinator, self.lead_coordinator)

        # If CVL was changed, delete old Hermosa record
        if old_doc and old_doc.cvl != self.cvl:
            delete_old_hermosa_entry_by_cvl(old_doc.cvl)

        create_or_update_coordinator_in_hermosa(self)
        update_leader_records(self, old_doc)
        create_leaders(self)
        cleanup_removed_leaders_from_hermosa(self)

    @frappe.whitelist()
    def get_hermosa_list(self):
        return [i.cvl for i in frappe.db.sql("SELECT DISTINCT cvl FROM `tabHermosa Support 2022`", as_dict=True)]


def update_related_references_after_rename(old_name, new_name):
    tables = {
        "Leader 2022": "coordinator",
        "Hermosa Support 2022": "coor"
    }
    for doctype, field in tables.items():
        frappe.db.sql(f"""
            UPDATE `tab{doctype}`
            SET {field} = %s
            WHERE {field} = %s
        """, (new_name, old_name))


def update_leader_records(doc, old_doc):
    if old_doc and old_doc.full_name != doc.full_name:
        frappe.db.sql("""
            UPDATE `tabLeader 2022`
            SET coordinator = %s
            WHERE coordinator = %s
        """, (doc.name, old_doc.name))


def delete_old_hermosa_entry_by_cvl(cvl):
    record = frappe.db.get_value("Hermosa Support 2022", {"cvl": cvl, "coordinator": 1}, "name")
    if record:
        frappe.delete_doc("Hermosa Support 2022", record)


def create_or_update_coordinator_in_hermosa(doc):
    if frappe.db.exists("Hermosa Support 2022", {"cvl": doc.cvl}):
        return  # Skip silently

    frappe.get_doc({
        "doctype": "Hermosa Support 2022",
        "cvl": doc.cvl,
        "full_name": doc.full_name,
        "first_name": doc.first_name,
        "middle_name": doc.middle_name,
        "last_name": doc.last_name,
        "brgy": doc.brgy,
        "precnt": doc.precnt,
        "cluster": doc.cluster,
        "lead_coordinator": doc.lead_coordinator,
        "coor": doc.name,
        "leader": 0,
        "coordinator": 1,
        "member": 0
    }).insert(ignore_permissions=True)


def create_leaders(doc):
    for leader in doc.leader:
        if frappe.db.exists("Leader 2022", leader.leader):
            continue

        leader_doc = frappe.get_doc({
            "doctype": "Leader 2022",
            "cvl": leader.leader,
            "full_name": leader.full_name,
            "first_name": leader.first_name,
            "middle_name": leader.middle_name,
            "last_name": leader.last_name,
            "brgy": leader.brgy,
            "precnt": leader.precnt,
            "cluster": leader.cluster,
            "coordinator": doc.name,
            "lead_coordinator": doc.lead_coordinator
        })
        leader_doc.insert(ignore_permissions=True)

        if not frappe.db.exists("Hermosa Support 2022", {"cvl": leader.leader}):
            frappe.get_doc({
                "doctype": "Hermosa Support 2022",
                "cvl": leader.leader,
                "full_name": leader.full_name,
                "first_name": leader.first_name,
                "middle_name": leader.middle_name,
                "last_name": leader.last_name,
                "brgy": leader.brgy,
                "precnt": leader.precnt,
                "cluster": leader.cluster,
                "coor": doc.name,
                "lead": f"{leader.full_name} {leader.precnt}",
                "member": 0,
                "leader": 1,
                "coordinator": 0
            }).insert(ignore_permissions=True)


def cleanup_removed_leaders_from_hermosa(doc):
    current_cvls = {l.leader for l in doc.leader}
    existing = frappe.db.get_all("Hermosa Support 2022", {
        "coor": doc.name,
        "leader": 1
    }, ["name", "cvl"])

    for entry in existing:
        if entry.cvl not in current_cvls:
            frappe.delete_doc("Hermosa Support 2022", entry.name)


def transfer_coordinator_to_new_lead(coordinator_name, old_lead, new_lead):
    if not old_lead or not new_lead or old_lead == new_lead:
        return

    # Remove from old lead's coordinator child table
    old_doc = frappe.get_doc("Lead Coordinator", old_lead)
    old_doc.coordinator = [c for c in old_doc.coordinator if c.coordinator != coordinator_name]
    old_doc.save(ignore_permissions=True)

    # Add to new lead's coordinator child table
    new_doc = frappe.get_doc("Lead Coordinator", new_lead)
    new_doc.append("coordinator", {"coordinator": coordinator_name})
    new_doc.save(ignore_permissions=True)
