# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import requests
import json
from frappe.utils import now, add_to_date, get_url

@frappe.whitelist()
def send_message(phone, message, reference_doctype=None, reference_name=None, notification_type=None):
    """
    Send WhatsApp message
    
    Args:
        phone: Phone number with country code
        message: Message text
        reference_doctype: Reference document type (optional)
        reference_name: Reference document name (optional)
        notification_type: Type of notification (optional)
    
    Returns:
        dict: Response with success status and message
    """
    try:
        # Get settings
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled:
            return {
                "success": False,
                "message": _("WhatsApp is not enabled")
            }
        
        # Create message log
        log = frappe.get_doc({
            "doctype": "WhatsApp Message Log",
            "phone_number": phone,
            "message": message,
            "status": "Pending",
            "reference_doctype": reference_doctype,
            "reference_name": reference_name,
            "notification_type": notification_type
        })
        log.insert(ignore_permissions=True)
        frappe.db.commit()
        
        # Send message via WhatsApp service
        response = requests.post(
            f"{settings.service_url}/send",
            json={
                "phone": phone,
                "message": message
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                # Update log
                log.status = "Sent"
                log.sent_at = now()
                log.message_id = data.get('message_id')
                log.save(ignore_permissions=True)
                frappe.db.commit()
                
                return {
                    "success": True,
                    "message": _("Message sent successfully"),
                    "log_name": log.name
                }
            else:
                # Update log with error
                log.status = "Failed"
                log.error_message = data.get('message', 'Unknown error')
                log.save(ignore_permissions=True)
                frappe.db.commit()
                
                return {
                    "success": False,
                    "message": data.get('message', 'Failed to send message')
                }
        else:
            # Update log with error
            log.status = "Failed"
            log.error_message = f"HTTP {response.status_code}: {response.text}"
            log.save(ignore_permissions=True)
            frappe.db.commit()
            
            return {
                "success": False,
                "message": _("Failed to send message")
            }
            
    except Exception as e:
        frappe.log_error(f"WhatsApp Send Error: {str(e)}", "WhatsApp API")
        return {
            "success": False,
            "message": str(e)
        }

@frappe.whitelist()
def send_bulk_messages(messages):
    """
    Send bulk WhatsApp messages
    
    Args:
        messages: List of message objects with phone and message fields
    
    Returns:
        dict: Response with results for each message
    """
    try:
        if isinstance(messages, str):
            messages = json.loads(messages)
        
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled:
            return {
                "success": False,
                "message": _("WhatsApp is not enabled")
            }
        
        results = []
        
        for msg in messages:
            result = send_message(
                phone=msg.get('phone'),
                message=msg.get('message'),
                reference_doctype=msg.get('reference_doctype'),
                reference_name=msg.get('reference_name'),
                notification_type=msg.get('notification_type')
            )
            results.append({
                "phone": msg.get('phone'),
                "success": result.get('success'),
                "message": result.get('message')
            })
            
            # Delay between messages
            import time
            time.sleep(settings.send_delay or 2)
        
        return {
            "success": True,
            "results": results
        }
        
    except Exception as e:
        frappe.log_error(f"WhatsApp Bulk Send Error: {str(e)}", "WhatsApp API")
        return {
            "success": False,
            "message": str(e)
        }

@frappe.whitelist()
def retry_message(message_log):
    """
    Retry sending a failed message
    
    Args:
        message_log: Name of WhatsApp Message Log document
    
    Returns:
        dict: Response with success status
    """
    try:
        log = frappe.get_doc("WhatsApp Message Log", message_log)
        settings = frappe.get_single("WhatsApp Settings")
        
        if log.retry_count >= settings.max_retries:
            return {
                "success": False,
                "message": _("Maximum retry attempts reached")
            }
        
        # Update retry count
        log.retry_count += 1
        log.last_retry_at = now()
        log.status = "Retrying"
        log.save(ignore_permissions=True)
        frappe.db.commit()
        
        # Retry sending
        result = send_message(
            phone=log.phone_number,
            message=log.message,
            reference_doctype=log.reference_doctype,
            reference_name=log.reference_name,
            notification_type=log.notification_type
        )
        
        return result
        
    except Exception as e:
        frappe.log_error(f"WhatsApp Retry Error: {str(e)}", "WhatsApp API")
        return {
            "success": False,
            "message": str(e)
        }

def send_template_message(template_name, phone, doc=None, context=None):
    """
    Send message using template
    
    Args:
        template_name: Name of WhatsApp Message Template
        phone: Phone number
        doc: Document object for field substitution
        context: Additional context dict for substitution
    
    Returns:
        dict: Response with success status
    """
    try:
        template = frappe.get_doc("WhatsApp Message Template", template_name)
        
        if not template.enabled:
            return {
                "success": False,
                "message": _("Template is not enabled")
            }
        
        # Prepare message from template
        message = template.message_template
        
        # Substitute fields from doc
        if doc:
            # First, substitute standard fields like name
            if hasattr(doc, 'name'):
                message = message.replace('{name}', str(doc.name))
            
            # Then substitute all other fields
            for field in frappe.get_meta(doc.doctype).fields:
                if field.fieldtype not in ['Table', 'HTML', 'Button']:
                    value = doc.get(field.fieldname) or ''
                    message = message.replace(f"{{{field.fieldname}}}", str(value))
            
            # Substitute common fields that might not be in meta
            common_fields = ['owner', 'creation', 'modified', 'modified_by']
            for field_name in common_fields:
                if hasattr(doc, field_name):
                    value = getattr(doc, field_name, '')
                    message = message.replace(f"{{{field_name}}}", str(value))
        
        # Substitute from context
        if context:
            for key, value in context.items():
                message = message.replace(f"{{{key}}}", str(value))
        
        # Send message
        return send_message(
            phone=phone,
            message=message,
            reference_doctype=doc.doctype if doc else None,
            reference_name=doc.name if doc else None,
            notification_type=template.notification_type
        )
        
    except Exception as e:
        frappe.log_error(f"WhatsApp Template Send Error: {str(e)}", "WhatsApp API")
        return {
            "success": False,
            "message": str(e)
        }

@frappe.whitelist()
def send_message_with_file(phone, message, file_url=None, filename=None, reference_doctype=None, reference_name=None, notification_type=None):
    """
    Send WhatsApp message with file attachment
    
    Args:
        phone: Phone number with country code
        message: Message text
        file_url: URL of file to attach (optional)
        filename: Name of file (optional)
        reference_doctype: Reference document type (optional)
        reference_name: Reference document name (optional)
        notification_type: Type of notification (optional)
    
    Returns:
        dict: Response with success status and message
    """
    try:
        # Get settings
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled:
            return {
                "success": False,
                "message": _("WhatsApp is not enabled")
            }
        
        # Create message log
        log = frappe.get_doc({
            "doctype": "WhatsApp Message Log",
            "phone_number": phone,
            "message": message,
            "status": "Pending",
            "reference_doctype": reference_doctype,
            "reference_name": reference_name,
            "notification_type": notification_type
        })
        log.insert(ignore_permissions=True)
        frappe.db.commit()
        
        # Send message via WhatsApp service
        # استخدام endpoint /send مع media_url (نفس طريقة whatsapp-web.js)
        response = requests.post(
            f"{settings.service_url}/send",
            json={
                "phone": phone,
                "message": message,
                "media_url": file_url,
                "media_caption": message
            },
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                # Update log
                log.status = "Sent"
                log.sent_at = now()
                log.save(ignore_permissions=True)
                frappe.db.commit()
                
                return {
                    "success": True,
                    "message": _("Message and file sent successfully"),
                    "log_name": log.name
                }
            else:
                # Update log with error
                log.status = "Failed"
                log.error_message = data.get('message', 'Unknown error')
                log.save(ignore_permissions=True)
                frappe.db.commit()
                
                return {
                    "success": False,
                    "message": data.get('message', 'Unknown error')
                }
        else:
            # Update log with error
            log.status = "Failed"
            log.error_message = f"HTTP {response.status_code}: {response.text}"
            log.save(ignore_permissions=True)
            frappe.db.commit()
            
            return {
                "success": False,
                "message": f"HTTP {response.status_code}"
            }
            
    except Exception as e:
        frappe.log_error(f"WhatsApp Send with File Error: {str(e)}", "WhatsApp API")
        return {
            "success": False,
            "message": str(e)
        }

@frappe.whitelist()
def get_phone_from_contact(contact_name):
    """
    Get phone number from contact
    
    Args:
        contact_name: Name of Contact document
    
    Returns:
        str: Phone number
    """
    try:
        contact = frappe.get_doc("Contact", contact_name)
        
        # Try to get mobile number first
        for phone in contact.phone_nos:
            if phone.is_primary_mobile_no:
                return phone.phone
        
        # Otherwise get first phone number
        if contact.phone_nos:
            return contact.phone_nos[0].phone
        
        return None
        
    except Exception as e:
        frappe.log_error(f"Get Phone Error: {str(e)}", "WhatsApp API")
        return None

def get_document_pdf_url(doctype, docname):
    """
    Get PDF URL for a document
    
    Args:
        doctype: Document type
        docname: Document name
    
    Returns:
        str: Full URL to PDF
    """
    return get_url(f"/api/method/frappe.utils.print_format.download_pdf?doctype={doctype}&name={docname}&format=Standard&no_letterhead=0")
