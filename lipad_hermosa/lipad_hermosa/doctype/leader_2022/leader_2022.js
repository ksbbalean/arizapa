// Copyright (c) 2022, Anthony Emmanuel and contributors
// For license information, please see license.txt

frappe.ui.form.on('Leader 2022', {
    setup: function(frm){
        set_query(frm);
    },
    onload: function(frm){
        set_query(frm);
    },
    refresh: function(frm) {
        set_query(frm);
    },
    coordinator: frm => {
        set_query(frm);
    },
    lead_coordinator: frm => {
        set_query(frm);
    }
});

frappe.ui.form.on('L TO M', {
    member_add: frm => {
        set_query(frm);
    },
    member: (frm, cdt, cdn)=>{
        let row = locals[cdt][cdn];
        console.log(row)
        if(row.member==frm.doc.full_name + ' ' + frm.doc.precnt){
            let msg = `${row.member} is a leader and cannot be added as a member.`
            row.member = '';
            frm.refresh_field('member');
            frappe.throw(msg);
        }
        frm.doc.member.forEach((item, i) => {
            if(item.member==row.member && item.idx!=row.idx){
                let msg = `${row.member} has already been added on row ${item.idx}.`
                row.member = '';
                frm.refresh_field('member');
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
            frm.set_query('member', 'member', () => {
                return {
                    filters: {
                        name: ['NOT IN', hs],
                        brgy: ["=", frm.doc.brgy]
                    }
                }
            })

        } catch (e) {

        } finally {

        }
    })
}
