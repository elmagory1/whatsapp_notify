// Copyright (c) 2024, Mohamed Almagory and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Message Template', {
    reference_doctype: function(frm) {
        if (frm.doc.reference_doctype) {
            frm.trigger('load_available_fields');
        }
    },
    
    load_available_fields: function(frm) {
        if (!frm.doc.reference_doctype) return;
        
        frappe.model.with_doctype(frm.doc.reference_doctype, function() {
            let meta = frappe.get_meta(frm.doc.reference_doctype);
            let fields = [];
            
            meta.fields.forEach(function(field) {
                if (!['Table', 'HTML', 'Button', 'Column Break', 'Section Break'].includes(field.fieldtype)) {
                    fields.push(`{${field.fieldname}} - ${field.label}`);
                }
            });
            
            frm.set_value('available_fields', fields.join('\n'));
        });
    }
});
