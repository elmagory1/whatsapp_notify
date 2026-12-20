"""Shared authenticated requests to the local WhatsApp service."""
from urllib.parse import urlsplit

import frappe

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


def service_base_url(service_url):
    raw = (service_url or "").strip().rstrip("/")
    parsed = urlsplit(raw)
    if parsed.scheme != "http" or (parsed.hostname or "").lower() not in LOOPBACK_HOSTS:
        raise ValueError("WhatsApp service_url must use http on loopback (127.0.0.1, localhost, or ::1)")
    return raw


def service_headers():
    token = frappe.conf.get("whatsapp_api_key")
    if not token or len(token) < 32:
        raise ValueError("Configure whatsapp_api_key in site_config.json")
    return {"X-Whatsapp-Key": token}


def require_manager():
    if frappe.session.user != "Administrator":
        frappe.only_for(("System Manager", "Accounts Manager"))


def require_system_manager():
    frappe.only_for("System Manager")
