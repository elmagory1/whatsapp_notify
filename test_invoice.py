#!/usr/bin/env python3
"""
Test script for invoice notification
"""

import frappe
from whatsapp_notify.api import send_template_message

def test_invoice_template():
    frappe.init(site='telal.erp.com.ly')
    frappe.connect()
    
    # Get a sample invoice
    invoice = frappe.get_last_doc('Sales Invoice')
    
    print(f"Testing with invoice: {invoice.name}")
    print(f"Customer: {invoice.customer_name}")
    print(f"Grand Total: {invoice.grand_total}")
    print(f"Date: {invoice.posting_date}")
    print()
    
    # Test template substitution
    template = frappe.get_doc("WhatsApp Message Template", "New Invoice")
    message = template.message_template
    
    print("Original template:")
    print(message)
    print("\n" + "="*50 + "\n")
    
    # Substitute fields
    if hasattr(invoice, 'name'):
        message = message.replace('{name}', str(invoice.name))
    
    for field in frappe.get_meta(invoice.doctype).fields:
        if field.fieldtype not in ['Table', 'HTML', 'Button']:
            value = invoice.get(field.fieldname) or ''
            message = message.replace(f"{{{field.fieldname}}}", str(value))
    
    print("After substitution:")
    print(message)
    print("\n" + "="*50 + "\n")
    
    # Test actual sending (uncomment to send)
    # phone = "218911234567"  # Replace with your number
    # result = send_template_message("New Invoice", phone, invoice)
    # print("Send result:", result)
    
    frappe.destroy()

if __name__ == "__main__":
    test_invoice_template()
