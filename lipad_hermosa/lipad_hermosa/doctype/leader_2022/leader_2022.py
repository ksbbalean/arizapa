import frappe
from frappe.model.document import Document

class Leader2022(Document):
    def validate(self):
        """Prevent duplicate CVL used as Coordinator or Member"""
        duplicate_roles = []
        if frappe.db.exists("Coordinator 2022", {"cvl": self.cvl}):
            duplicate_roles.append("Coordinator")
        if frappe.db.exists("Member 2022", {"cvl": self.cvl}):
            duplicate_roles.append("Member")
        if duplicate_roles:
            frappe.throw(f"CVL is already used as {', '.join(duplicate_roles)}.")

    def on_update(self):
        old_doc = self.get_doc_before_save()
        old_name = old_doc.name if old_doc else None
        new_name = f"{self.full_name} {self.precnt}"

        # Rename if full_name or precnt changed
        if old_doc and old_name != new_name:
            frappe.rename_doc(self.doctype, old_name, new_name, force=True, merge=False)
            self.name = new_name
            update_related_records_after_rename(old_name, new_name)

        # Transfer leader to new coordinator
        if old_doc and old_doc.coordinator != self.coordinator:
            transfer_leader_to_new_coordinator(self.name, old_doc.coordinator, self.coordinator)

        # If CVL changed, delete old Hermosa entry
        if old_doc and old_doc.cvl != self.cvl:
            delete_old_hermosa_entry_by_cvl(old_doc.cvl)

        update_related_records(self, old_doc)
        create_members(self)
        cleanup_removed_members_from_hermosa(self)
        create_or_update_hermosa_leader(self)

    @frappe.whitelist()
    def get_hermosa_list(self):
        return [i.cvl for i in frappe.db.sql("SELECT DISTINCT cvl FROM `tabHermosa Support 2022`", as_dict=True)]


def update_related_records_after_rename(old_name, new_name):
    # Update leader name in Hermosa Support 2022
    frappe.db.sql("""
        UPDATE `tabHermosa Support 2022`
        SET lead = %s
        WHERE lead = %s
    """, (new_name, old_name))

    # Update leader field in C TO L child table under Coordinator 2022
    children = frappe.get_all("C TO L", filters={"leader": old_name}, fields=["name"])
    for child in children:
        frappe.db.set_value("C TO L", child.name, "leader", new_name)

    # Update leader field in Member 2022
    frappe.db.sql("""
        UPDATE `tabMember 2022`
        SET leader = %s
        WHERE leader = %s
    """, (new_name, old_name))


def update_related_records(doc, old_doc):
    if old_doc and old_doc.full_name != doc.full_name:
        frappe.db.sql("""
            UPDATE `tabMember 2022`
            SET leader = %s
            WHERE leader = %s
        """, (doc.name, old_doc.name))


def delete_old_hermosa_entry_by_cvl(cvl):
    record = frappe.db.get_value("Hermosa Support 2022", {"cvl": cvl, "leader": 1}, "name")
    if record:
        frappe.delete_doc("Hermosa Support 2022", record)


def create_or_update_hermosa_leader(doc):
    if frappe.db.exists("Hermosa Support 2022", {"cvl": doc.cvl}):
        return  # Skip if already exists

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
        "lead": doc.name,
        "coor": doc.coordinator,
        "leader": 1,
        "coordinator": 0,
        "member": 0
    }).insert(ignore_permissions=True)


def create_members(doc):
    for member in doc.member:
        if frappe.db.exists("Member 2022", {"cvl": member.member}):
            continue

        mem_doc = frappe.get_doc({
            "doctype": "Member 2022",
            "cvl": member.member,
            "full_name": member.full_name,
            "first_name": member.first_name,
            "middle_name": member.middle_name,
            "last_name": member.last_name,
            "brgy": member.brgy,
            "precnt": member.precnt,
            "cluster": member.cluster,
            "leader": doc.name
        })
        mem_doc.insert(ignore_permissions=True)

        if not frappe.db.exists("Hermosa Support 2022", {"cvl": member.member}):
            frappe.get_doc({
                "doctype": "Hermosa Support 2022",
                "cvl": member.member,
                "full_name": member.full_name,
                "first_name": member.first_name,
                "middle_name": member.middle_name,
                "last_name": member.last_name,
                "brgy": member.brgy,
                "precnt": member.precnt,
                "cluster": member.cluster,
                "lead": doc.name,
                "coor": doc.coordinator,
                "leader": 0,
                "coordinator": 0,
                "member": 1
            }).insert(ignore_permissions=True)


def cleanup_removed_members_from_hermosa(doc):
    current_cvls = {m.member for m in doc.member}
    existing = frappe.db.get_all("Hermosa Support 2022", {
        "lead": doc.name,
        "member": 1
    }, ["name", "cvl"])

    for entry in existing:
        if entry.cvl not in current_cvls:
            frappe.delete_doc("Hermosa Support 2022", entry.name)


def transfer_leader_to_new_coordinator(leader_name, old_coor, new_coor):
    if not old_coor or not new_coor or old_coor == new_coor:
        return

    # Remove from old coordinator's leader table
    old_doc = frappe.get_doc("Coordinator 2022", old_coor)
    old_doc.leader = [l for l in old_doc.leader if l.leader != leader_name]
    old_doc.save(ignore_permissions=True)

    # Add to new coordinator's leader table
    new_doc = frappe.get_doc("Coordinator 2022", new_coor)
    new_doc.append("leader", {"leader": leader_name})
    new_doc.save(ignore_permissions=True)
