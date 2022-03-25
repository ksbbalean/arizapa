// Copyright (c) 2022, Anthony Emmanuel and contributors
// For license information, please see license.txt

frappe.ui.form.on('Coordinator 2022', {
    setup: function(frm){
        set_query(frm);
    },
    onload: function(frm){
        set_query(frm);
    },
    refresh: function(frm) {
        set_query(frm);
    },
    lead_coordinator: frm => {
        set_query(frm);
    }
});

frappe.ui.form.on('C TO L', {
    leader_add: frm => {
        set_query(frm);
    },
    leader: (frm, cdt, cdn)=>{
        let row = locals[cdt][cdn];
        console.log(row)
        if(row.leader==frm.doc.full_name + ' ' + frm.doc.precnt){
            let msg = `${row.leader} is a coordinator and cannot be added as a leader.`
            row.leader = '';
            frm.refresh_field('leader');
            frappe.throw(msg);
        }

        frm.doc.leader.forEach((item, i) => {
            if(item.leader==row.leader && item.idx!=row.idx){
                let msg = `${row.leader} has already been added on row ${item.idx}.`
                row.leader = '';
                frm.refresh_field('leader');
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
            frm.set_query('leader', 'leader', () => {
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
