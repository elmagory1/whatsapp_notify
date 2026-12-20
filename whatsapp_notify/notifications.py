# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from whatsapp_notify.api import send_template_message, get_phone_from_contact

def send_customer_welcome(doc, method=None):
    """Send welcome message to new customer"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_customer_notifications:
            return
        
        # Get customer phone
        phone = None
        if doc.mobile_no:
            phone = doc.mobile_no
        elif doc.get("customer_primary_contact") or doc.get("supplier_primary_contact") or doc.get("primary_contact"):
            phone = get_phone_from_contact(doc.get("customer_primary_contact") or doc.get("supplier_primary_contact") or doc.get("primary_contact"))
        
        if not phone:
            return
        
        # Check if template exists
        if frappe.db.exists("WhatsApp Message Template", "New Customer Welcome"):
            send_template_message(
                template_name="New Customer Welcome",
                phone=phone,
                doc=doc
            )
        else:
            # Default message
            message = f"""مرحباً {doc.customer_name}! 👋

نشكرك على انضمامك إلينا.
نحن سعداء بخدمتك.

رقم العميل: {doc.name}

للاستفسارات، يرجى التواصل معنا."""
            
            from whatsapp_notify.api import _send_message as send_message
            send_message(
                phone=phone,
                message=message,
                reference_doctype="Customer",
                reference_name=doc.name,
                notification_type="New Customer"
            )
            
    except Exception as e:
        frappe.log_error(f"Customer Welcome Error: {str(e)}", "WhatsApp Notifications")

def send_invoice_notification(doc, method=None):
    """Send notification when invoice is submitted"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_invoice_notifications:
            return
        
        # Get customer phone
        customer = frappe.get_doc("Customer", doc.customer)
        phone = None
        
        if customer.mobile_no:
            phone = customer.mobile_no
        elif customer.get("customer_primary_contact") or customer.get("primary_contact"):
            phone = get_phone_from_contact(customer.get("customer_primary_contact") or customer.get("primary_contact"))
        
        if not phone:
            return
        
        # Check if template exists
        if frappe.db.exists("WhatsApp Message Template", "New Invoice"):
            send_template_message(
                template_name="New Invoice",
                phone=phone,
                doc=doc
            )
        else:
            # Default message
            message = f"""عزيزي {doc.customer_name}،

تم إصدار فاتورة جديدة:

📄 رقم الفاتورة: {doc.name}
📅 التاريخ: {doc.posting_date}
💰 المبلغ الإجمالي: {doc.grand_total} {doc.currency}
💳 المبلغ المستحق: {doc.outstanding_amount} {doc.currency}

يمكنك الاطلاع على الفاتورة من خلال حسابك.

شكراً لتعاملكم معنا."""
            
            from whatsapp_notify.api import _send_message as send_message
            send_message(
                phone=phone,
                message=message,
                reference_doctype="Sales Invoice",
                reference_name=doc.name,
                notification_type="New Invoice"
            )
            
    except Exception as e:
        frappe.log_error(f"Invoice Notification Error: {str(e)}", "WhatsApp Notifications")

def send_payment_notification(doc, method=None):
    """Send notification when payment is received"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_payment_notifications:
            return
        
        # Get party phone
        if doc.party_type != "Customer":
            return
        
        customer = frappe.get_doc("Customer", doc.party)
        phone = None
        
        if customer.mobile_no:
            phone = customer.mobile_no
        elif customer.get("customer_primary_contact") or customer.get("primary_contact"):
            phone = get_phone_from_contact(customer.get("customer_primary_contact") or customer.get("primary_contact"))
        
        if not phone:
            return
        
        # Check if template exists
        if frappe.db.exists("WhatsApp Message Template", "Payment Received"):
            send_template_message(
                template_name="Payment Received",
                phone=phone,
                doc=doc
            )
        else:
            # Default message
            message = f"""عزيزي {doc.party_name}،

تم استلام دفعتك بنجاح! ✅

💰 المبلغ: {doc.paid_amount} {doc.paid_to_account_currency}
📅 التاريخ: {doc.posting_date}
🔖 رقم الإيصال: {doc.name}

شكراً لسرعة سدادكم."""
            
            from whatsapp_notify.api import _send_message as send_message
            send_message(
                phone=phone,
                message=message,
                reference_doctype="Payment Entry",
                reference_name=doc.name,
                notification_type="Payment Received"
            )
            
    except Exception as e:
        frappe.log_error(f"Payment Notification Error: {str(e)}", "WhatsApp Notifications")

def send_monthly_statement(customer_name, from_date, to_date):
    """Send monthly account statement to customer"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_statement_notifications:
            return
        
        customer = frappe.get_doc("Customer", customer_name)
        phone = None
        
        if customer.mobile_no:
            phone = customer.mobile_no
        elif customer.get("customer_primary_contact") or customer.get("primary_contact"):
            phone = get_phone_from_contact(customer.get("customer_primary_contact") or customer.get("primary_contact"))
        
        if not phone:
            return
        
        # Get customer balance
        from erpnext.accounts.utils import get_balance_on
        balance = get_balance_on(party_type="Customer", party=customer_name, date=to_date)
        
        # Get invoices count
        invoices_count = frappe.db.count("Sales Invoice", {
            "customer": customer_name,
            "posting_date": ["between", [from_date, to_date]],
            "docstatus": 1
        })
        
        # Get payments count
        payments_count = frappe.db.count("Payment Entry", {
            "party_type": "Customer",
            "party": customer_name,
            "posting_date": ["between", [from_date, to_date]],
            "docstatus": 1
        })
        
        message = f"""عزيزي {customer.customer_name}،

📊 كشف حساب شهري
📅 من {from_date} إلى {to_date}

📄 عدد الفواتير: {invoices_count}
💳 عدد الدفعات: {payments_count}
💰 الرصيد الحالي: {balance} ريال

للاستفسار عن أي تفاصيل، يرجى التواصل معنا.

شكراً لتعاملكم المستمر."""
        
        from whatsapp_notify.api import _send_message as send_message
        send_message(
            phone=phone,
            message=message,
            reference_doctype="Customer",
            reference_name=customer_name,
            notification_type="Monthly Statement"
        )
        
    except Exception as e:
        frappe.log_error(f"Monthly Statement Error: {str(e)}", "WhatsApp Notifications")

def send_manager_daily_report():
    """Send daily report to managers"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_manager_reports:
            return
        
        from frappe.utils import today, get_datetime
        
        # Get today's statistics
        today_date = today()
        
        # Sales
        total_sales = frappe.db.sql("""
            SELECT SUM(grand_total) as total
            FROM `tabSales Invoice`
            WHERE posting_date = %s AND docstatus = 1
        """, today_date, as_dict=1)[0].total or 0
        
        # Payments
        total_payments = frappe.db.sql("""
            SELECT SUM(paid_amount) as total
            FROM `tabPayment Entry`
            WHERE posting_date = %s AND docstatus = 1 AND payment_type = 'Receive'
        """, today_date, as_dict=1)[0].total or 0
        
        # New customers
        new_customers = frappe.db.count("Customer", {
            "creation": [">=", get_datetime(today_date)]
        })
        
        message = f"""📊 التقرير اليومي
📅 {today_date}

💰 إجمالي المبيعات: {total_sales:,.2f} ريال
💳 إجمالي المقبوضات: {total_payments:,.2f} ريال
👥 عملاء جدد: {new_customers}

تم إرسال هذا التقرير تلقائياً."""
        
        # Get managers (users with specific role)
        managers = frappe.get_all("User", 
            filters={
                "enabled": 1,
                "name": ["in", frappe.get_all("Has Role", 
                    filters={"role": "Sales Manager"}, 
                    pluck="parent")]
            },
            fields=["name", "mobile_no"]
        )
        
        from whatsapp_notify.api import _send_message as send_message
        for manager in managers:
            if manager.mobile_no:
                send_message(
                    phone=manager.mobile_no,
                    message=message,
                    notification_type="Manager Report"
                )
        
    except Exception as e:
        frappe.log_error(f"Manager Report Error: {str(e)}", "WhatsApp Notifications")

def send_supplier_welcome(doc, method=None):
    """Send welcome message to new supplier"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_supplier_notifications:
            return
        
        # Get supplier phone
        phone = None
        if doc.mobile_no:
            phone = doc.mobile_no
        elif doc.get("customer_primary_contact") or doc.get("supplier_primary_contact") or doc.get("primary_contact"):
            phone = get_phone_from_contact(doc.get("customer_primary_contact") or doc.get("supplier_primary_contact") or doc.get("primary_contact"))
        
        if not phone:
            return
        
        # Check if template exists
        if frappe.db.exists("WhatsApp Message Template", "New Supplier Welcome"):
            send_template_message(
                template_name="New Supplier Welcome",
                phone=phone,
                doc=doc
            )
        else:
            # Default message
            message = f"""مرحباً {doc.supplier_name}! 👋

نشكرك على انضمامك كمورد لدينا.
نتطلع للتعاون معكم.

رقم المورد: {doc.name}
مجموعة المورد: {doc.supplier_group or 'غير محدد'}

للاستفسارات، يرجى التواصل معنا."""
            
            from whatsapp_notify.api import _send_message as send_message
            send_message(
                phone=phone,
                message=message,
                reference_doctype="Supplier",
                reference_name=doc.name,
                notification_type="New Supplier"
            )
            
    except Exception as e:
        frappe.log_error(f"Supplier Welcome Error: {str(e)}", "WhatsApp Notifications")

def send_purchase_invoice_notification(doc, method=None):
    """Send notification when purchase invoice is submitted"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_supplier_notifications:
            return
        
        # Get supplier phone
        supplier = frappe.get_doc("Supplier", doc.supplier)
        phone = None
        
        if supplier.mobile_no:
            phone = supplier.mobile_no
        elif supplier.get("supplier_primary_contact") or supplier.get("primary_contact"):
            phone = get_phone_from_contact(supplier.get("supplier_primary_contact") or supplier.get("primary_contact"))
        
        if not phone:
            return
        
        # Check if template exists
        if frappe.db.exists("WhatsApp Message Template", "Purchase Invoice"):
            send_template_message(
                template_name="Purchase Invoice",
                phone=phone,
                doc=doc
            )
        else:
            # Default message
            message = f"""عزيزنا {doc.supplier_name}،

تم إصدار فاتورة شراء جديدة:

📄 رقم الفاتورة: {doc.name}
📅 التاريخ: {doc.posting_date}
💰 المبلغ الإجمالي: {doc.grand_total} {doc.currency}
💳 المبلغ المستحق: {doc.outstanding_amount} {doc.currency}

سيتم الدفع حسب الشروط المتفق عليها.

شكراً لتعاونكم المستمر."""
            
            from whatsapp_notify.api import _send_message as send_message
            send_message(
                phone=phone,
                message=message,
                reference_doctype="Purchase Invoice",
                reference_name=doc.name,
                notification_type="Purchase Invoice"
            )
            
    except Exception as e:
        frappe.log_error(f"Purchase Invoice Notification Error: {str(e)}", "WhatsApp Notifications")

def send_supplier_payment_notification(doc, method=None):
    """Send notification when payment is made to supplier"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_supplier_notifications:
            return
        
        # Only for supplier payments
        if doc.party_type != "Supplier":
            return
        
        # Get supplier phone
        supplier = frappe.get_doc("Supplier", doc.party)
        phone = None
        
        if supplier.mobile_no:
            phone = supplier.mobile_no
        elif supplier.get("supplier_primary_contact") or supplier.get("primary_contact"):
            phone = get_phone_from_contact(supplier.get("supplier_primary_contact") or supplier.get("primary_contact"))
        
        if not phone:
            return
        
        # Check if template exists
        if frappe.db.exists("WhatsApp Message Template", "Supplier Payment"):
            send_template_message(
                template_name="Supplier Payment",
                phone=phone,
                doc=doc
            )
        else:
            # Default message
            payment_mode = doc.mode_of_payment or 'غير محدد'
            message = f"""عزيزنا {doc.party_name}،

تم صرف دفعة نقدية لكم! ✅

💰 المبلغ: {doc.paid_amount} {doc.paid_from_account_currency}
📅 التاريخ: {doc.posting_date}
💳 طريقة الدفع: {payment_mode}
🔖 رقم الإيصال: {doc.name}

شكراً لتعاونكم المستمر معنا."""
            
            from whatsapp_notify.api import _send_message as send_message
            send_message(
                phone=phone,
                message=message,
                reference_doctype="Payment Entry",
                reference_name=doc.name,
                notification_type="Supplier Payment"
            )
            
    except Exception as e:
        frappe.log_error(f"Supplier Payment Notification Error: {str(e)}", "WhatsApp Notifications")

def enqueue_invoice_notification(doc, method=None):
    """Queue after successful accounting transaction; no outbound call on rollback."""
    settings = frappe.get_single("WhatsApp Settings")
    if not settings.enabled:
        return
    if doc.doctype == "Sales Invoice" and not settings.enable_invoice_notifications:
        return
    if doc.doctype == "Purchase Invoice" and not settings.enable_supplier_notifications:
        return
    frappe.enqueue("whatsapp_notify.notifications.process_invoice_notification",
                   queue="long", timeout=300, enqueue_after_commit=True,
                   job_id=f"whatsapp_invoice:{doc.doctype}:{doc.name}",
                   doctype=doc.doctype, name=doc.name, user=frappe.session.user)


def process_invoice_notification(doctype, name, user):
    previous = frappe.session.user
    try:
        frappe.set_user(user)
        doc = frappe.get_doc(doctype, name)
        doc.check_permission("read")
        if doc.docstatus != 1:
            return
        notification_type = "New Invoice" if doctype == "Sales Invoice" else "Purchase Invoice"
        if frappe.db.exists("WhatsApp Message Log", {
            "reference_doctype": doctype,
            "reference_name": name,
            "notification_type": notification_type,
            "status": ["in", ["Sent", "Pending", "Retrying"]],
        }):
            return
        if doctype == "Sales Invoice":
            send_invoice_notification(doc)
        elif doctype == "Purchase Invoice":
            send_purchase_invoice_notification(doc)
    finally:
        frappe.set_user(previous)
