import frappe

def execute():
    """
    Copy Lipad Hermosa CVL to CVL 2022 Voters doctype
    """
    print("Copying Lipad Hermosa CVL records to CVL 2020 Voters")
    frappe.db.sql("""
        INSERT INTO `tabCVL 2022 Voters` (

            name, creation, modified,
            modified_by, owner, docstatus, parent,
            parentfield, parenttype, idx,
            member_image, did_not_vote, dob, full_name,
            first_name, middle_name, last_name, cvlid,
            brgy, prcnt, cluster, lead, coor, member,
            leader, coordinator, unique_id, id_printed,
            willing, delivered, category, lft, rgt,
            is_group, old_parent, amended_from, _user_tags,
            _comments, _assign, _liked_by, workflow_state,
            kaina, senior, lgbtq, ka_ina_solo_parent, lead_coordinator,
            lead_coor
        )
            SELECT name, creation, modified,
            modified_by, owner, docstatus, parent,
            parentfield, parenttype, idx,
            member_image, did_not_vote, dob, full_name,
            first_name, middle_name, last_name, cvlid,
            brgy, prcnt, cluster, lead, coor, member,
            leader, coordinator, unique_id, id_printed,
            willing, delivered, category, lft, rgt,
            is_group, old_parent, amended_from, _user_tags,
            _comments, _assign, _liked_by, workflow_state,
            kaina, senior, lgbtq, ka_ina_solo_parent, lead_coordinator,
            lead_coor FROM `tabLipad Hermosa CVL`
    """)
    #
    # print("Updating CVL 2020 Voters")
    # frappe.db.sql("""
    #     UPDATE `tabCVL 2020 Voters`
    #     SET doctype='CVL 2020 Voters'
    # """)
