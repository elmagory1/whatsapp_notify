# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
import requests
import json

class WhatsAppSettings(Document):
    def validate(self):
        if self.enabled:
            self.check_connection()
    
    def check_connection(self):
        """Check connection to WhatsApp service"""
        try:
            response = requests.get(f"{self.service_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('whatsapp_ready'):
                    self.connection_status = "Connected"
                    self.last_connected = frappe.utils.now()
                elif data.get('has_qr'):
                    self.connection_status = "Connecting"
                else:
                    self.connection_status = "Disconnected"
            else:
                self.connection_status = "Error"
        except Exception as e:
            self.connection_status = "Error"
            frappe.log_error(f"WhatsApp Connection Error: {str(e)}")

@frappe.whitelist()
def get_qr_code():
    """Get QR code for WhatsApp authentication"""
    settings = frappe.get_single("WhatsApp Settings")
    
    if not settings.enabled:
        frappe.throw(_("WhatsApp is not enabled"))
    
    try:
        response = requests.get(f"{settings.service_url}/qr", timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            frappe.throw(_("Failed to get QR code"))
    except Exception as e:
        frappe.log_error(f"Get QR Code Error: {str(e)}")
        frappe.throw(_("Failed to connect to WhatsApp service"))

@frappe.whitelist()
def test_connection():
    """Test connection to WhatsApp service"""
    settings = frappe.get_single("WhatsApp Settings")
    
    try:
        response = requests.get(f"{settings.service_url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "status": data.get('status'),
                "whatsapp_ready": data.get('whatsapp_ready'),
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
