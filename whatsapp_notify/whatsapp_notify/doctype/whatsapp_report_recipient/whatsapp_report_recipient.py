# -*- coding: utf-8 -*-
# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class WhatsAppReportRecipient(Document):
	def validate(self):
		"""التحقق من البيانات"""
		# التحقق من رقم الهاتف
		if self.recipient_type == "Phone Number" and not self.phone_number:
			frappe.throw("Phone Number is required when Recipient Type is Phone Number")
		
		# التحقق من المستخدم
		if self.recipient_type == "User" and not self.user:
			frappe.throw("User is required when Recipient Type is User")
		
		# الحصول على الاسم تلقائياً
		if not self.recipient_name:
			if self.recipient_type == "User" and self.user:
				user = frappe.get_doc("User", self.user)
				self.recipient_name = user.full_name
				self.phone_number = user.mobile_no
			elif self.recipient_type == "Phone Number":
				self.recipient_name = self.phone_number
