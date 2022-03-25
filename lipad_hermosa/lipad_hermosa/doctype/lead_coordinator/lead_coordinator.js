// Copyright (c) 2022, Anthony Emmanuel and contributors
// For license information, please see license.txt

frappe.ui.form.on('Lead Coordinator', {
    setup: function(frm){
        set_query(frm);
    },
    onload: function(frm){
        set_query(frm);
    },
	refresh: function(frm) {
        set_query(frm);
    },
    cvl: frm => {
        set_query(frm);
    }
});


frappe.ui.form.on('LC TO C', {
    form_render: frm => {
        set_query(frm);
    },
    coordinator_add: frm => {
        set_query(frm);
    },
    coordinator: (frm, cdt, cdn)=>{
        let row = locals[cdt][cdn];
        if(row.coordinator==frm.doc.cvl){
            let msg = `${row.coordinator} is a leader and cannot be added as a coordinator`
            row.coordinator = '';
            frm.refresh_field('coordinator');
            frappe.throw(msg);
        }

        frm.doc.coordinator.forEach((item, i) => {
            if(item.coordinator==row.coordinator && item.idx!=row.idx){
                let msg = `${row.coordinator} has already been added on row ${item.idx}.`
                row.coordinator = '';
                frm.refresh_field('coordinator');
                frappe.throw(msg);
            }
        });
    }
});


let set_query = frm => {
    cur_frm.call('get_hermosa_list').then(res=>{
        try {
            let hs = res.message;
            hs.push(frm.doc.cvl);
            frm.set_query('coordinator', 'coordinator', () => {
                console.log(frm.doc.brgy)
                return {
                        filters: {
                            name: ['NOT IN', hs],
                            brgy: ["=", frm.doc.brgy]
                    }
                }
            })
            frm.set_query('cvl', () => {
                return {
                        filters: {
                            name: ['NOT IN', hs]
                    }
                }
            })

        } catch (e) {

        } finally {

        }
    })
}
