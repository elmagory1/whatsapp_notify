function add_whatsapp_pdf_button(frm) {
    if (frm.doc.docstatus !== 1 || !(frappe.user.has_role("System Manager") || frappe.user.has_role("Accounts Manager"))) return;
    frm.add_custom_button(__("Send WhatsApp PDF"), () => {
        const d = new frappe.ui.Dialog({
            title: __("Send PDF to WhatsApp"),
            fields: [
                {fieldname: "phone", label: __("Phone or Group ID"), fieldtype: "Data", reqd: 1, default: frm.doc.contact_mobile || ""},
                {fieldname: "print_format", label: __("Print Format"), fieldtype: "Link", options: "Print Format",
                 get_query: () => ({filters: {doc_type: frm.doctype, disabled: 0}})},
                {fieldname: "letter_head", label: __("Letter Head"), fieldtype: "Link", options: "Letter Head", default: frm.doc.letter_head || ""},
                {fieldname: "message", label: __("Message"), fieldtype: "Small Text", reqd: 1,
                 default: __("Please find attached invoice {0}.", [frm.doc.name])}
            ],
            primary_action_label: __("Send"),
            primary_action(values) {
                frappe.confirm(__("Send this financial document to the specified recipient?"), () => {
                    frappe.call({
                        method: "whatsapp_notify.api.send_message_with_file",
                        args: {...values, reference_doctype: frm.doctype, reference_name: frm.doc.name, notification_type: "Custom"},
                        freeze: true, freeze_message: __("Generating and sending PDF..."),
                        callback(r) {
                            if (r.message && r.message.success) {
                                frappe.show_alert({message: __("PDF sent"), indicator: "green"});
                                d.hide();
                            } else {
                                frappe.msgprint({message: frappe.utils.escape_html((r.message || {}).message || __("Send failed")), indicator: "red"});
                            }
                        }
                    });
                });
            }
        });
        d.show();
    }, __("Actions"));
}
frappe.ui.form.on("Sales Invoice", {refresh: add_whatsapp_pdf_button});
frappe.ui.form.on("Purchase Invoice", {refresh: add_whatsapp_pdf_button});
