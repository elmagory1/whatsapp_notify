# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import json
import pathlib
import frappe
from frappe import _


def after_install():
    """Run after app installation"""
    create_default_templates()
    frappe.msgprint(_("WhatsApp Notify installed successfully! Please configure WhatsApp Settings."))


def _load_fixture_templates():
    fixture_path = pathlib.Path(__file__).resolve().parent / "fixtures" / "whatsapp_message_template.json"
    return json.loads(fixture_path.read_text(encoding="utf-8"))


def create_default_templates():
    """Create default message templates from fixtures"""
    for template_data in _load_fixture_templates():
        template_name = template_data["template_name"]
        if not frappe.db.exists("WhatsApp Message Template", template_name):
            try:
                doc_data = {k: v for k, v in template_data.items() if k not in ("doctype", "name")}
                template = frappe.get_doc({
                    "doctype": "WhatsApp Message Template",
                    **doc_data,
                })
                template.insert(ignore_permissions=True)
                frappe.db.commit()
            except Exception as e:
                frappe.log_error(
                    title=f"WhatsApp Template Error: {template_name}",
                    message=str(e),
                )
