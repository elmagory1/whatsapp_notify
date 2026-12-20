// Copyright (c) 2024, Mohamed Almagory and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Message Log', {
    refresh: function(frm) {
        const err = (frm.doc.error_message || '').toLowerCase();
        const is_uncertain = err.includes('uncertain') || err.startsWith('http 502');
        if (frm.doc.status === 'Failed' && !frm.doc.has_attachment && !is_uncertain && frm.doc.retry_count < 3) {
            frm.add_custom_button(__('Retry Send'), function() {
                frappe.call({
                    method: 'whatsapp_notify.api.retry_message',
                    args: {
                        message_log: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message && r.message.success) {
                            frappe.msgprint(__('Message sent successfully'));
                            frm.reload_doc();
                        } else if (r.message) {
                            frappe.msgprint({
                                title: __('Retry Failed'),
                                indicator: 'red',
                                message: frappe.utils.escape_html(r.message.message || __('Retry failed'))
                            });
                            frm.reload_doc();
                        }
                    }
                });
            });
        }
        
        if (frm.doc.reference_doctype && frm.doc.reference_name) {
            frm.add_custom_button(__('View Reference'), function() {
                frappe.set_route('Form', frm.doc.reference_doctype, frm.doc.reference_name);
            });
        }
    }
});
