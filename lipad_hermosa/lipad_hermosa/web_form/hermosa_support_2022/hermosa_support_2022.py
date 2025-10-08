import frappe

def get_context(context):
    name = frappe.form_dict.name
    context.name = name
    return context