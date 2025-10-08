frappe.ready(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const name = urlParams.get('name');

    if (!name) {
        frappe.msgprint("Missing supporter ID in URL.");
        console.error("Missing name param in URL.");
        return;
    }

    frappe.call({
        method: "frappe.client.set_value",
        args: {
            doctype: "Orani Supporter",
            name: name,
            fieldname: {
                delivered: 1
            }
        },
        callback: function (r) {
            if (!r.exc) {
                frappe.msgprint("? Successfully marked as delivered.");
                console.log(`Document ${name} marked as delivered.`);
                setTimeout(() => {
                    window.location.href = `/app/hermosa-support-2022/${name}`;
                }, 1500);
            } else {
                frappe.msgprint("? Failed to mark as delivered.");
                console.error("Error:", r.exc);
            }
        },
        error: function(err) {
            frappe.msgprint("? API call failed.");
            console.error("Call failed:", err);
        }
    });
});
