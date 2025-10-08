import frappe
from frappe.model.document import Document
from frappe import _


class HermosaSupport2022(Document):
    def validate(self):
        # Prevent duplicate CVL entries
        if self.cvl:
            duplicate = frappe.db.exists(
                "Hermosa Support 2022",
                {"cvl": self.cvl, "name": ["!=", self.name]}
            )
            if duplicate:
                frappe.throw(f"Duplicate CVL found: {self.cvl} is already assigned in another Hermosa Support 2022 record.")

    def on_update(self):
        frappe.msgprint("? HermosaSupport2022 on_update triggered")

        old_doc = self.get_doc_before_save()

        if old_doc and old_doc.lead != self.lead:
            frappe.msgprint(f"?? Lead changed from {old_doc.lead} ? {self.lead}")

            # Remove from old Leader 2022
            if old_doc.lead:
                old_leader = frappe.get_doc("Leader 2022", old_doc.lead)
                original_count = len(old_leader.member)
                old_leader.member = [row for row in old_leader.member if row.member != self.cvl]
                if len(old_leader.member) < original_count:
                    frappe.msgprint(f"??? Removed member {self.cvl} from old leader {old_doc.lead}")
                    old_leader.save(ignore_permissions=True)

            # Add to new Leader 2022
            if self.lead:
                new_leader = frappe.get_doc("Leader 2022", self.lead)
                if not any(row.member == self.cvl for row in new_leader.member):
                    new_leader.append("member", {
                        "member": self.cvl,
                        "full_name": self.full_name
                    })
                    frappe.msgprint(f"? Added member {self.cvl} to new leader {self.lead}")
                    new_leader.save(ignore_permissions=True)


class HermosaSupportHelper:

    @staticmethod
    def sync_members_from_leader(leader_doc):
        """Sync all members from Leader 2022 to Hermosa Support 2022."""
        for row in leader_doc.member:
            # Skip syncing the leader themselves
            if row.member == leader_doc.cvl:
                continue

            if not frappe.db.exists("Hermosa Support 2022", {"cvl": row.member, "lead": leader_doc.name}):
                frappe.get_doc({
                    "doctype": "Hermosa Support 2022",
                    "cvl": row.member,
                    "full_name": row.full_name,
                    "lead": leader_doc.name,
                    "lead_coordinator": leader_doc.lead_coordinator,
                    "coor": leader_doc.coordinator,
                    "member": 1
                }).insert(ignore_permissions=True)

    @staticmethod
    def sync_leader_to_hermosa(doc):
        """Ensure leader exists in Hermosa Support 2022."""
        if not frappe.db.exists("Hermosa Support 2022", {"cvl": doc.cvl, "lead": doc.name}):
            frappe.get_doc({
                "doctype": "Hermosa Support 2022",
                "cvl": doc.cvl,
                "full_name": doc.full_name,
                "lead_coordinator": doc.lead_coordinator,
                "coor": doc.coordinator,
                "lead": "",
                "leader": 1
            }).insert(ignore_permissions=True)

    @staticmethod
    def sync_coordinator_to_hermosa(doc):
        from frappe.model.naming import make_autoname

        existing = frappe.get_all(
            "Hermosa Support 2022",
            filters={"cvl": doc.cvl, "coordinator": 1},
            limit=1
        )

        if existing:
            hermosa_doc = frappe.get_doc("Hermosa Support 2022", existing[0].name)
        else:
            hermosa_doc = frappe.new_doc("Hermosa Support 2022")
            hermosa_doc.member_id = make_autoname("LH-MEM-.YYYY.-.####")
            hermosa_doc.coordinator = 1

        hermosa_doc.update({
            "cvl": doc.cvl,
            "full_name": doc.full_name,
            "precnt": doc.precnt,
            "brgy": doc.brgy,
            "dob": doc.dob,
            "lead": doc.lead_coordinator,
        })
        hermosa_doc.save(ignore_permissions=True)

    @staticmethod
    def delete_old_hermosa_entry_by_cvl(cvl):
        """Delete a Hermosa Support 2022 record by CVL."""
        name = frappe.db.get_value("Hermosa Support 2022", {"cvl": cvl})
        if name:
            frappe.delete_doc("Hermosa Support 2022", name)
            frappe.msgprint(_(f"Hermosa Support 2022 entry for CVL {cvl} deleted."), indicator="red")

    @staticmethod
    def update_hermosa_leader_name(old_name, new_name):
        """Update the lead field in Hermosa Support 2022 when leader name changes."""
        frappe.db.sql("""
            UPDATE `tabHermosa Support 2022`
            SET lead = %s
            WHERE lead = %s
        """, (new_name, old_name))

    @staticmethod
    def cleanup_removed_members_from_hermosa(leader_doc):
        """Remove members no longer listed under a leader."""
        current_members = {row.member for row in leader_doc.member}
        existing_entries = frappe.db.get_all(
            "Hermosa Support 2022",
            filters={"lead": leader_doc.name, "member": 1},
            fields=["name", "cvl"]
        )

        for entry in existing_entries:
            if entry["cvl"] not in current_members:
                frappe.delete_doc("Hermosa Support 2022", entry["name"])
