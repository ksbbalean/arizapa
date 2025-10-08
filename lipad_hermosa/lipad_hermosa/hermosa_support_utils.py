import frappe

@frappe.whitelist()
def remove_duplicate_cvl_entries(preview_only=0):
    preview_only = int(preview_only)

    all_entries = frappe.db.sql("""
        SELECT name, cvl, full_name FROM `tabHermosa Support 2022`
        WHERE cvl IS NOT NULL
        ORDER BY creation ASC
    """, as_dict=True)

    seen = set()
    duplicates = []

    for entry in all_entries:
        if entry.cvl in seen:
            duplicates.append({
                "name": entry.name,
                "cvl": entry.cvl,
                "full_name": entry.full_name
            })
        else:
            seen.add(entry.cvl)

    if not preview_only:
        for dup in duplicates:
            frappe.delete_doc("Hermosa Support 2022", dup["name"], ignore_permissions=True)
        frappe.db.commit()

    return {
        "removed_count": len(duplicates),
        "removed_entries": duplicates
    }
