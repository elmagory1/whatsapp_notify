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
                frm.reload_doc();
                if (r.message.whatsapp_ready) {
                    frappe.msgprint({
                        title: __('Connection Successful'),
                        indicator: 'green',
                        message: __('WhatsApp is connected and ready!')
                    });
                } else if (r.message.whatsapp_authenticated) {
                    frappe.msgprint({
                        title: __('Authenticating'),
                        indicator: 'blue',
                        message: __('WhatsApp authenticated. Finalizing connection, please check again in a few seconds.')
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
                        message: __('Service is running and initializing WhatsApp client...')
                    });
                }
            } else {
                frappe.msgprint({
                    title: __('Connection Failed'),
                    indicator: 'red',
                    message: (r.message && r.message.message) || __('Failed to connect to WhatsApp service')
                });
            }
        }
    });
}

function get_qr_code(frm) {
    let poll_timer = null;
    let last_qr = null;
    let closed = false;

    const d = new frappe.ui.Dialog({
        title: __('Scan QR Code'),
        fields: [
            {
                fieldtype: 'HTML',
                fieldname: 'qr_code_html'
            }
        ],
        primary_action_label: __('Refresh QR'),
        primary_action() {
            fetch_qr();
        }
    });

    function stop_polling() {
        closed = true;
        if (poll_timer) {
            clearInterval(poll_timer);
            poll_timer = null;
        }
    }

    d.onhide = stop_polling;

    function render_status(html) {
        d.fields_dict.qr_code_html.$wrapper.html(`<div style="text-align: center; padding: 20px;">${html}</div>`);
    }

    function fetch_qr() {
        if (closed) return;
        frappe.call({
            method: 'whatsapp_notify.whatsapp_notify.doctype.whatsapp_settings.whatsapp_settings.get_qr_code',
            freeze: false,
            callback: function(r) {
                if (closed || !r.message) return;
                const msg = r.message;
                if (msg.ready || (msg.success && !msg.qr_image && !msg.authenticating)) {
                    stop_polling();
                    d.hide();
                    frm.reload_doc();
                    frappe.msgprint({
                        title: __('Connected'),
                        indicator: 'green',
                        message: msg.message || __('WhatsApp is connected and ready!')
                    });
                } else if (msg.authenticating) {
                    render_status(`
                        <p style="font-size: 15px; font-weight: 600; color: #128C7E;">${__('Authenticated! Finalizing WhatsApp connection...')}</p>
                        <p class="text-muted">${__('Please wait a few seconds while WhatsApp finishes syncing.')}</p>
                    `);
                } else if (msg.qr_image) {
                    if (msg.qr_code !== last_qr) {
                        last_qr = msg.qr_code;
                        render_status(`
                            <p>${__('Scan this QR code with WhatsApp on your phone')}</p>
                            <img src="data:image/svg+xml;base64,${msg.qr_image}"
                                 style="max-width: 300px; margin: 16px auto; display: block;">
                            <p class="text-muted">${__('Open WhatsApp > Settings > Linked Devices > Link a Device')}</p>
                            <p class="text-muted" style="font-size: 12px;">${__('QR refreshes automatically every 5 seconds until connected.')}</p>
                        `);
                    }
                } else {
                    render_status(`<p class="text-muted">${frappe.utils.escape_html(msg.message || __('Waiting for QR code...'))}</p>`);
                }
            }
        });
    }

    render_status(`<p class="text-muted">${__('Loading QR code...')}</p>`);
    d.show();
    fetch_qr();
    poll_timer = setInterval(fetch_qr, 5000);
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
                default: __('Hello! This is a test message from WhatsApp Notify.')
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
