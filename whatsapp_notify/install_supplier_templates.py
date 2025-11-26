#!/usr/bin/env python3
"""
Install Supplier WhatsApp Templates
"""

import frappe
from frappe import _

def install_templates():
    """Install supplier notification templates"""
    
    templates = [
        {
            "name": "New Supplier Welcome",
            "template_name": "New Supplier Welcome",
            "enabled": 1,
            "notification_type": "New Supplier",
            "reference_doctype": "Supplier",
            "message_template": """مرحباً {supplier_name}! 👋

نشكرك على انضمامك كمورد لدينا.
نتطلع للتعاون معكم.

🏢 رقم المورد: {name}
📦 مجموعة المورد: {supplier_group}

للاستفسارات، يرجى التواصل معنا.""",
            "description": "رسالة ترحيب للموردين الجدد"
        },
        {
            "name": "Purchase Invoice",
            "template_name": "Purchase Invoice",
            "enabled": 1,
            "notification_type": "Purchase Invoice",
            "reference_doctype": "Purchase Invoice",
            "message_template": """عزيزنا {supplier_name}،

تم إصدار فاتورة شراء جديدة:

📄 رقم الفاتورة: {name}
📅 التاريخ: {posting_date}
💰 المبلغ الإجمالي: {grand_total} {currency}
💳 المبلغ المستحق: {outstanding_amount} {currency}

سيتم الدفع حسب الشروط المتفق عليها.

شكراً لتعاونكم المستمر.""",
            "description": "إشعار بإصدار فاتورة شراء"
        },
        {
            "name": "Supplier Payment",
            "template_name": "Supplier Payment",
            "enabled": 1,
            "notification_type": "Supplier Payment",
            "reference_doctype": "Payment Entry",
            "message_template": """عزيزنا {party_name}،

تم صرف دفعة نقدية لكم! ✅

💰 المبلغ: {paid_amount} {paid_from_account_currency}
📅 التاريخ: {posting_date}
💳 طريقة الدفع: {mode_of_payment}
🔖 رقم الإيصال: {name}

شكراً لتعاونكم المستمر معنا.""",
            "description": "إشعار بصرف دفعة للمورد"
        }
    ]
    
    for template_data in templates:
        try:
            if frappe.db.exists("WhatsApp Message Template", template_data["name"]):
                # Update existing template
                doc = frappe.get_doc("WhatsApp Message Template", template_data["name"])
                doc.update(template_data)
                doc.save()
                print(f"✅ Updated: {template_data['name']}")
            else:
                # Create new template
                doc = frappe.get_doc({
                    "doctype": "WhatsApp Message Template",
                    **template_data
                })
                doc.insert()
                print(f"✅ Created: {template_data['name']}")
            
            frappe.db.commit()
            
        except Exception as e:
            print(f"❌ Error with {template_data['name']}: {str(e)}")
            frappe.db.rollback()
    
    print("\n🎉 Installation completed!")

