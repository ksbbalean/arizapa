import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.delete_doc import check_if_doc_is_linked

class LeadCoordinator(Document):
    def validate(self):
        """Prevent Lead Coordinator from being added as a Coordinator under themselves."""
        for i in self.coordinator:
            if i.coordinator == self.cvl:
                frappe.throw(_(f"{i.full_name} is a lead coordinator and cannot be listed under themselves on row {i.idx}."))

    def on_update(self):
        old_doc = self.get_doc_before_save()
        old_name = old_doc.name if old_doc else None
        new_name = f"{self.full_name} {self.precnt}"

        # Rename if full name or precinct changed
        if old_doc and old_name != new_name:
            frappe.rename_doc(self.doctype, old_name, new_name, force=True, merge=False)
            self.name = new_name
            update_related_records_after_rename(old_name, new_name)

        # Transfer coordinators to new Lead Coordinator if changed
        if old_doc and old_doc.cvl != self.cvl:
            update_coordinator_lead_table(self, old_doc.cvl, self.cvl)

        create_lead_coordinator_in_hermosa(self)
        update_related_records(self, old_doc)
        create_coordinators(self)
        delete_removed_coordinators(self)

    @frappe.whitelist()
    def get_hermosa_list(self):
        """Return all unique CVLs from Hermosa Support 2022."""
        return [i.cvl for i in frappe.db.sql("""
            SELECT DISTINCT cvl FROM `tabHermosa Support 2022`
        """, as_dict=True)]


def update_related_records_after_rename(old_name, new_name):
    related_tables = {
        "Coordinator 2022": "lead_coordinator",
        "Leader 2022": "lead_coordinator",
        "Member 2022": "lead_coordinator",
        "Hermosa Support 2022": "lead_coordinator"
    }

    for table, field in related_tables.items():
        frappe.db.sql(f"""
            UPDATE `tab{table}`
            SET {field} = %s
            WHERE {field} = %s
        """, (new_name, old_name))

    frappe.msgprint(_("Lead Coordinator name updated in related records."), indicator="green")


def update_related_records(doc, old_doc):
    if old_doc and old_doc.full_name != doc.full_name:
        for doctype, field in [
            ("Coordinator 2022", "lead_coordinator"),
            ("Leader 2022", "lead_coordinator"),
            ("Member 2022", "lead_coordinator"),
            ("Hermosa Support 2022", "lead_coordinator")
        ]:
            frappe.db.sql(f"""
                UPDATE `tab{doctype}`
                SET {field} = %s
                WHERE {field} = %s
            """, (doc.full_name, old_doc.full_name))

        frappe.msgprint(_("Lead Coordinator details updated in related records."), indicator="green")


def update_coordinator_lead_table(doc, old_cvl, new_cvl):
    frappe.db.sql("""
        UPDATE `tabLC TO C`
        SET lead_coordinator = %s, full_name = %s
        WHERE lead_coordinator = %s
    """, (doc.name, doc.full_name, old_cvl))

    frappe.msgprint(_(f"Coordinators reassigned to Lead Coordinator {doc.full_name}"), indicator="blue")


def create_coordinators(doc):
    """Create or update Coordinator 2022 records from child table."""
    existing = {
        i.cvl: i for i in frappe.get_all(
            "Coordinator 2022",
            filters={"lead_coordinator": doc.name, "docstatus": 0},
            fields=["name", "cvl", "full_name"]
        )
    }

    for i in doc.coordinator:
        if i.coordinator in existing:
            coor = frappe.get_doc("Coordinator 2022", existing[i.coordinator].name)
            coor.update({
                "cvl": i.coordinator,
                "full_name": i.full_name,
                "first_name": i.first_name,
                "middle_name": i.middle_name,
                "last_name": i.last_name,
                "brgy": i.brgy,
                "precnt": i.precnt,
                "cluster": i.cluster,
                "lead_coordinator": doc.name
            })
            coor.save()
            del existing[i.coordinator]
        else:
            try:
                frappe.get_doc({
                    "doctype": "Coordinator 2022",
                    "cvl": i.coordinator,
                    "full_name": i.full_name,
                    "first_name": i.first_name,
                    "middle_name": i.middle_name,
                    "last_name": i.last_name,
                    "brgy": i.brgy,
                    "precnt": i.precnt,
                    "cluster": i.cluster,
                    "lead_coordinator": doc.name
                }).insert()
            except frappe.DuplicateEntryError:
                frappe.msgprint(_(f"{i.full_name} already exists in Coordinator 2022"), indicator="orange")

        if not frappe.db.exists("Hermosa Support 2022", {"cvl": i.coordinator, "lead_coordinator": doc.name}):
            frappe.get_doc({
                "doctype": "Hermosa Support 2022",
                "cvl": i.coordinator,
                "full_name": i.full_name,
                "first_name": i.first_name,
                "middle_name": i.middle_name,
                "last_name": i.last_name,
                "brgy": i.brgy,
                "precnt": i.precnt,
                "cluster": i.cluster,
                "lead_coordinator": doc.name,
                "coor": 0,
                "coordinator": 1,
                "leader": 0,
                "member": 0
            }).insert(ignore_permissions=True)

    for key, value in existing.items():
        try:
            doc_to_delete = frappe.get_doc("Coordinator 2022", value.name)
            check_if_doc_is_linked(doc_to_delete)
            doc_to_delete.delete()
        except frappe.LinkExistsError:
            frappe.msgprint(_(f"Cannot delete Coordinator {value.full_name} because it is still linked."), indicator="orange")
        except Exception as e:
            frappe.msgprint(_(f"Error deleting Coordinator: {str(e)}"), indicator="red")

    frappe.msgprint(_("Coordinator and Hermosa entries synced."), indicator="green")


def delete_removed_coordinators(doc):
    current_cvls = {i.coordinator for i in doc.coordinator}
    existing = frappe.db.sql("""
        SELECT name, cvl FROM `tabHermosa Support 2022`
        WHERE lead_coordinator = %s AND coordinator = 1
    """, (doc.name,), as_dict=True)

    for entry in existing:
        if entry.cvl not in current_cvls:
            frappe.delete_doc("Hermosa Support 2022", entry.name)

    frappe.msgprint(_("Obsolete coordinators removed from Hermosa Support 2022."), indicator="red")


def create_lead_coordinator_in_hermosa(doc):
    if not frappe.db.exists("Hermosa Support 2022", {"cvl": doc.cvl, "lead_coordinator": doc.name}):
        frappe.get_doc({
            "doctype": "Hermosa Support 2022",
            "cvl": doc.cvl,
            "full_name": doc.full_name,
            "lead_coordinator": doc.name,
            "coor": 0,
            "coordinator": 0,
            "leader": 0,
            "member": 0
        }).insert(ignore_permissions=True)

        frappe.msgprint(_(f"Lead Coordinator {doc.full_name} added to Hermosa Support 2022"), indicator="green")
