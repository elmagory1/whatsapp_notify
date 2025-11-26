# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class WhatsAppMessageTemplate(Document):
    def validate(self):
        if self.reference_doctype:
            self.set_available_fields()
    
    def set_available_fields(self):
        """Set available fields from reference doctype"""
        if not self.reference_doctype:
            return
        
        meta = frappe.get_meta(self.reference_doctype)
        fields = []
        
        for field in meta.fields:
            if field.fieldtype not in ['Table', 'HTML', 'Button', 'Column Break', 'Section Break']:
                fields.append(f"{field.fieldname} ({field.label})")
        
        self.available_fields = "\n".join(fields)
