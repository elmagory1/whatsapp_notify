# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt
import json
import time
import frappe
from frappe import _
from frappe.utils import now, get_url
import requests
from whatsapp_notify.attachments import make_attachment, document_pdf, resolve_file
from whatsapp_notify.transport import service_base_url, service_headers, require_manager


def _failure(message, log=None):
    if log:
        log.status = "Failed"
        log.error_message = str(message)[:1000]
        log.save(ignore_permissions=True)
    return {"success": False, "message": str(message), "log_name": log.name if log else None}


def _deliver_log(log, settings, attachment=None):
    payload = {"phone": log.phone_number, "message": log.message,
               "country_code": settings.default_country_code or "966"}
    if attachment is not None:
        payload["attachment"] = attachment
    try:
        base_url = service_base_url(settings.service_url)
        response = requests.post(base_url + "/send",
                                 json=payload, headers=service_headers(),
                                 timeout=(5, 120 if attachment else 30), allow_redirects=False)
        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.status_code != 200 or not data.get("success") or not data.get("message_id"):
            return _failure(f"HTTP {response.status_code}: {data.get('message', 'Invalid service response')}", log)
    except requests.RequestException:
        return _failure("Connection/timeout: delivery uncertain; check WhatsApp before resending", log)
    except ValueError as exc:
        return _failure(str(exc), log)
    log.status = "Sent"
    log.error_message = None
    log.sent_at = now()
    log.message_id = data["message_id"]
    log.save(ignore_permissions=True)
    return {"success": True, "message": _("Message sent successfully"), "log_name": log.name}


def _send_message(phone, message, reference_doctype=None, reference_name=None,
                  notification_type=None, attachment=None, attachment_factory=None):
    settings = frappe.get_single("WhatsApp Settings")
    if not settings.enabled:
        return _failure(_("WhatsApp is not enabled"))
    auto_pdf = (attachment is None and attachment_factory is None and settings.get("attach_invoice_pdf")
                and reference_doctype in ("Sales Invoice", "Purchase Invoice")
                and notification_type in ("New Invoice", "Purchase Invoice") and reference_name)
    log = frappe.get_doc({
        "doctype": "WhatsApp Message Log", "phone_number": phone, "message": message,
        "status": "Pending", "reference_doctype": reference_doctype,
        "reference_name": reference_name, "notification_type": notification_type,
        "has_attachment": int(bool(attachment is not None or attachment_factory or auto_pdf)),
    }).insert(ignore_permissions=True)
    try:
        if auto_pdf:
            print_format = (
                settings.get("invoice_print_format")
                if reference_doctype == "Sales Invoice"
                else settings.get("purchase_invoice_print_format")
            )
            attachment = make_attachment(document_pdf(reference_doctype, reference_name, print_format),
                reference_name + ".pdf")
        elif attachment_factory:
            attachment = attachment_factory()
        if attachment is not None:
            log.attachment_filename = attachment["filename"]
            log.save(ignore_permissions=True)
    except Exception as exc:
        return _failure("Attachment generation failed: " + str(exc), log)
    return _deliver_log(log, settings, attachment)


@frappe.whitelist(methods=["POST"])
def send_message(phone, message, reference_doctype=None, reference_name=None, notification_type=None):
    require_manager()
    if bool(reference_doctype) != bool(reference_name):
        raise ValueError("Both reference_doctype and reference_name are required")
    if reference_doctype and reference_name:
        frappe.get_doc(reference_doctype, reference_name).check_permission("read")
    return _send_message(phone, message, reference_doctype, reference_name, notification_type)


@frappe.whitelist(methods=["POST"])
def send_bulk_messages(messages):
    require_manager()
    if isinstance(messages, str):
        messages = json.loads(messages)
    settings = frappe.get_single("WhatsApp Settings")
    results = []
    for msg in messages:
        result = send_message(phone=msg.get("phone"), message=msg.get("message"),
                              reference_doctype=msg.get("reference_doctype"),
                              reference_name=msg.get("reference_name"),
                              notification_type=msg.get("notification_type"))
        results.append({"phone": msg.get("phone"), **result})
        time.sleep(settings.send_delay or 2)
    return {"success": all(r["success"] for r in results), "results": results}


@frappe.whitelist(methods=["POST"])
def retry_message(message_log):
    require_manager()
    log = frappe.get_doc("WhatsApp Message Log", message_log)
    log.check_permission("write")
    settings = frappe.get_single("WhatsApp Settings")
    if not settings.enabled or log.status != "Failed":
        return _failure("Only failed messages can be retried while enabled")
    if log.has_attachment:
        return _failure("Regenerate and resend the original attachment explicitly; text-only retry is disabled")
    if "uncertain" in (log.error_message or "").lower() or (log.error_message or "").startswith("HTTP 502"):
        return _failure("Delivery uncertain; verify on WhatsApp before a new send")
    if (log.retry_count or 0) >= settings.max_retries:
        return _failure(_("Maximum retry attempts reached"))
    log.retry_count = (log.retry_count or 0) + 1
    log.last_retry_at = now()
    log.status = "Retrying"
    log.save(ignore_permissions=True)
    return _deliver_log(log, settings)


@frappe.whitelist(methods=["POST"])
def send_message_with_file(phone, message, file_url=None, filename=None, reference_doctype=None,
                           reference_name=None, notification_type=None, print_format=None, letter_head=None):
    require_manager()
    if bool(reference_doctype) != bool(reference_name):
        raise ValueError("Both reference_doctype and reference_name are required")
    if reference_doctype and reference_name:
        frappe.get_doc(reference_doctype, reference_name).check_permission("read")
    return _send_message(phone, message, reference_doctype, reference_name, notification_type,
        attachment_factory=lambda: resolve_file(file_url, filename, reference_doctype, reference_name,
                                                print_format, letter_head))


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
        return _send_message(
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
        contact.check_permission("read")
        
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
    from urllib.parse import urlencode
    return get_url("/api/method/frappe.utils.print_format.download_pdf?" + urlencode({"doctype": doctype, "name": docname, "format": "Standard", "no_letterhead": 0}))

@frappe.whitelist()
def get_groups():
    require_manager()
    settings = frappe.get_single("WhatsApp Settings")
    response = requests.get(service_base_url(settings.service_url) + "/groups",
                            headers=service_headers(), timeout=30, allow_redirects=False)
    response.raise_for_status()
    return response.json()
