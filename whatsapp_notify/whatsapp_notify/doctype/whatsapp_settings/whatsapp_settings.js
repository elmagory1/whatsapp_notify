// Copyright (c) 2024, Mohamed Almagory and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Settings', {
    setup: function(frm) {
        frm.set_query('invoice_print_format', function() {
            return { filters: { doc_type: 'Sales Invoice', disabled: 0 } };
        });
        frm.set_query('purchase_invoice_print_format', function() {
            return { filters: { doc_type: 'Purchase Invoice', disabled: 0 } };
        });
    },

    refresh: function(frm) {
        // Add custom buttons
        frm.add_custom_button(__('Test Connection'), function() {
            test_connection(frm);
        });

        frm.add_custom_button(__('Get QR Code'), function() {
            get_qr_code(frm);
        });

        frm.add_custom_button(__('Send Test Message'), function() {
            send_test_message(frm);
        });
    }
});

function test_connection(frm) {
    frappe.call({
        method: 'whatsapp_notify.whatsapp_notify.doctype.whatsapp_settings.whatsapp_settings.test_connection',
        callback: function(r) {
            if (r.message && r.message.success) {
                if (r.message.whatsapp_ready) {
                    frappe.msgprint({
                        title: __('Connection Successful'),
                        indicator: 'green',
                        message: __('WhatsApp is connected and ready!')
                    });
                } else if (r.message.has_qr) {
                    frappe.msgprint({
                        title: __('QR Code Required'),
                        indicator: 'orange',
                        message: __('Please scan QR code to connect WhatsApp')
                    });
                } else {
                    frappe.msgprint({
                        title: __('Service Running'),
                        indicator: 'blue',
                        message: __('Service is running but WhatsApp is not connected')
                    });
                }
            } else {
                frappe.msgprint({
                    title: __('Connection Failed'),
                    indicator: 'red',
                    message: r.message.message || __('Failed to connect to WhatsApp service')
                });
            }
        }
    });
}

function get_qr_code(frm) {
    frappe.call({
        method: 'whatsapp_notify.whatsapp_notify.doctype.whatsapp_settings.whatsapp_settings.get_qr_code',
        callback: function(r) {
            if (r.message && r.message.success) {
                if (r.message.qr_image) {
                    // Show QR code in dialog
                    let d = new frappe.ui.Dialog({
                        title: __('Scan QR Code'),
                        fields: [
                            {
                                fieldtype: 'HTML',
                                fieldname: 'qr_code_html'
                            }
                        ]
                    });

                    // Generate QR code image using API
                    let qr_html = `
                        <div style="text-align: center; padding: 20px;">
                            <p>${__('Scan this QR code with WhatsApp on your phone')}</p>
                            <img src="data:image/svg+xml;base64,${r.message.qr_image}"
                                 style="max-width: 300px; margin: 20px auto;">
                            <p class="text-muted">${__('Open WhatsApp > Settings > Linked Devices > Link a Device')}</p>
                        </div>
                    `;

                    d.fields_dict.qr_code_html.$wrapper.html(qr_html);
                    d.show();
                } else {
                    frappe.msgprint({
                        title: __('Already Connected'),
                        indicator: 'green',
                        message: r.message.message || __('WhatsApp is already connected')
                    });
                }
            }
        }
    });
}

function send_test_message(frm) {
    let d = new frappe.ui.Dialog({
        title: __('Send Test Message'),
        fields: [
            {
                label: __('Phone Number'),
                fieldname: 'phone',
                fieldtype: 'Data',
                reqd: 1,
                description: __('Enter phone number with country code (e.g., 966501234567)')
            },
            {
                label: __('Message'),
                fieldname: 'message',
                fieldtype: 'Small Text',
                reqd: 1,
                default: 'Hello! This is a test message from WhatsApp Notify.'
            }
        ],
        primary_action_label: __('Send'),
        primary_action(values) {
            frappe.call({
                method: 'whatsapp_notify.api.send_message',
                args: {
                    phone: values.phone,
                    message: values.message
                },
                callback: function(r) {
                    if (r.message && r.message.success) {
                        frappe.msgprint({
                            title: __('Message Sent'),
                            indicator: 'green',
                            message: __('Test message sent successfully!')
                        });
                        d.hide();
                    } else {
                        frappe.msgprint({
                            title: __('Failed'),
                            indicator: 'red',
                            message: r.message.message || __('Failed to send message')
                        });
                    }
                }
            });
        }
    });

    d.show();
}
