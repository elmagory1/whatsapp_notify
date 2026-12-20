# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe import _

def after_install():
    """Run after app installation"""
    create_default_templates()
    frappe.msgprint(_("WhatsApp Notify installed successfully! Please configure WhatsApp Settings."))

def create_default_templates():
    """Create default message templates"""
    
    templates = [
        {
            "template_name": "New Customer Welcome",
            "enabled": 1,
            "notification_type": "New Customer",
            "reference_doctype": "Customer",
            "message_template": """مرحباً {customer_name}! 👋

نشكرك على انضمامك إلينا.
نحن سعداء بخدمتك.

رقم العميل: {name}

للاستفسارات، يرجى التواصل معنا.""",
            "description": "رسالة ترحيب للعملاء الجدد"
        },
        {
            "template_name": "New Invoice",
            "enabled": 1,
            "notification_type": "New Invoice",
            "reference_doctype": "Sales Invoice",
            "message_template": """عزيزي {customer_name}،

تم إصدار فاتورة جديدة:

📄 رقم الفاتورة: {name}
📅 التاريخ: {posting_date}
💰 المبلغ الإجمالي: {grand_total} {currency}
💳 المبلغ المستحق: {outstanding_amount} {currency}

يمكنك الاطلاع على الفاتورة من خلال حسابك.

شكراً لتعاملكم معنا.""",
            "description": "إشعار بإصدار فاتورة جديدة"
        },
        {
            "template_name": "Payment Received",
            "enabled": 1,
            "notification_type": "Payment Received",
            "reference_doctype": "Payment Entry",
            "message_template": """عزيزي {party_name}،

تم استلام دفعتك بنجاح! ✅

💰 المبلغ: {paid_amount} {paid_to_account_currency}
📅 التاريخ: {posting_date}
🔖 رقم الإيصال: {name}

شكراً لسرعة سدادكم.""",
            "description": "إشعار باستلام دفعة"
        },
        {
            "template_name": "Payment Reminder",
            "enabled": 1,
            "notification_type": "Custom",
            "reference_doctype": "Sales Invoice",
            "message_template": """عزيزي {customer_name}،

تذكير ودي بوجود مستحقات:

📄 الفاتورة: {name}
📅 تاريخ الاستحقاق: {due_date}
💰 المبلغ المستحق: {outstanding_amount} {currency}

نرجو التكرم بالسداد في أقرب وقت ممكن.

شكراً لتفهمكم.""",
            "description": "تذكير بالدفع"
        }
    ]
    
    for template_data in templates:
        if not frappe.db.exists("WhatsApp Message Template", template_data["template_name"]):
            try:
                template = frappe.get_doc({
                    "doctype": "WhatsApp Message Template",
                    **template_data
                })
                template.insert(ignore_permissions=True)
                frappe.db.commit()
            except Exception as e:
                frappe.log_error(
                    title=f"WhatsApp Template Error: {template_data['template_name']}",
                    message=str(e),
                )
