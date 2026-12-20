#!/usr/bin/env python3
"""
Install or update Supplier WhatsApp Templates from fixtures
"""

import frappe
from whatsapp_notify.install import _load_fixture_templates

SUPPLIER_TEMPLATES = {"New Supplier Welcome", "Purchase Invoice", "Supplier Payment"}


def install_templates():
    """Install supplier notification templates"""
    for template_data in _load_fixture_templates():
        if template_data["template_name"] not in SUPPLIER_TEMPLATES:
            continue
        doc_data = {k: v for k, v in template_data.items() if k not in ("doctype", "name")}
        try:
            if frappe.db.exists("WhatsApp Message Template", template_data["template_name"]):
                doc = frappe.get_doc("WhatsApp Message Template", template_data["template_name"])
                doc.update(doc_data)
                doc.save(ignore_permissions=True)
                print(f"Updated: {template_data['template_name']}")
            else:
                doc = frappe.get_doc({
                    "doctype": "WhatsApp Message Template",
                    **doc_data,
                })
                doc.insert(ignore_permissions=True)
                print(f"Created: {template_data['template_name']}")
            frappe.db.commit()
        except Exception as e:
            print(f"Error with {template_data['template_name']}: {str(e)}")
            frappe.db.rollback()
