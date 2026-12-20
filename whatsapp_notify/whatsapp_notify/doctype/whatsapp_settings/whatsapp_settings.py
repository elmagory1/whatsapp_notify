# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
import requests
import json
from whatsapp_notify.transport import service_base_url, service_headers, require_system_manager

class WhatsAppSettings(Document):
    def validate(self):
        if self.enabled:
            service_base_url(self.service_url)
            self.check_connection()
    
    def check_connection(self):
        """Check connection to WhatsApp service"""
        try:
            response = requests.get(f"{service_base_url(self.service_url)}/health", timeout=5, allow_redirects=False)
            if response.status_code == 200:
                data = response.json()
                if data.get('whatsapp_ready'):
                    self.connection_status = "Connected"
                    self.last_connected = frappe.utils.now()
                elif data.get('whatsapp_authenticated') or data.get('has_qr'):
                    self.connection_status = "Connecting"
                else:
                    self.connection_status = "Disconnected"
            else:
                self.connection_status = "Error"
        except Exception as e:
            self.connection_status = "Error"
            frappe.log_error(title="WhatsApp Connection Error", message=str(e))

@frappe.whitelist()
def get_qr_code():
    """Get QR code for WhatsApp authentication"""
    require_system_manager()
    settings = frappe.get_single("WhatsApp Settings")
    
    if not settings.enabled:
        frappe.throw(_("WhatsApp is not enabled"))
    
    try:
        response = requests.get(f"{service_base_url(settings.service_url)}/qr", headers=service_headers(), timeout=10, allow_redirects=False)
        if response.status_code == 200:
            data = response.json()
            if data.get("ready"):
                frappe.db.set_single_value("WhatsApp Settings", {
                    "connection_status": "Connected",
                    "last_connected": frappe.utils.now(),
                })
                frappe.db.commit()
            elif data.get("qr_code"):
                import base64
                from io import BytesIO
                import pyqrcode
                qr = pyqrcode.create(data["qr_code"])
                output = BytesIO()
                qr.svg(output, scale=8)
                data["qr_image"] = base64.b64encode(output.getvalue()).decode("ascii")
            return data
        else:
            frappe.throw(_("Failed to get QR code"))
    except Exception as e:
        frappe.log_error(title="WhatsApp Get QR Code Error", message=str(e))
        frappe.throw(_("Failed to connect to WhatsApp service"))

@frappe.whitelist()
def test_connection():
    """Test connection to WhatsApp service"""
    require_system_manager()
    settings = frappe.get_single("WhatsApp Settings")
    
    try:
        response = requests.get(f"{service_base_url(settings.service_url)}/health", timeout=5, allow_redirects=False)
        if response.status_code == 200:
            data = response.json()
            if data.get("whatsapp_ready"):
                frappe.db.set_single_value("WhatsApp Settings", {
                    "connection_status": "Connected",
                    "last_connected": frappe.utils.now(),
                })
            elif data.get("whatsapp_authenticated") or data.get("has_qr"):
                frappe.db.set_single_value("WhatsApp Settings", "connection_status", "Connecting")
            else:
                frappe.db.set_single_value("WhatsApp Settings", "connection_status", "Disconnected")
            frappe.db.commit()
            return {
                "success": True,
                "status": data.get('status'),
                "whatsapp": data.get('whatsapp'),
                "whatsapp_ready": data.get('whatsapp_ready'),
                "whatsapp_authenticated": data.get('whatsapp_authenticated'),
                "has_qr": data.get('has_qr')
            }
        else:
            return {
                "success": False,
                "message": "Service is not responding"
            }
    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }
