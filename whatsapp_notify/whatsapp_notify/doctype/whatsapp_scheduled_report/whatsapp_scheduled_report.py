# -*- coding: utf-8 -*-
# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, add_days, add_to_date, get_datetime, today
import json

class WhatsAppScheduledReport(Document):
	def validate(self):
		"""التحقق من البيانات قبل الحفظ"""
		# التحقق من صحة JSON في الفلاتر
		if self.filters:
			try:
				json.loads(self.filters)
			except:
				frappe.throw("Filters must be valid JSON format")
		
		# الحصول على نوع التقرير
		if self.report_name:
			report = frappe.get_doc("Report", self.report_name)
			self.report_type = report.report_type
		
		# حساب الموعد التالي للإرسال
		self.calculate_next_scheduled()
	
	def calculate_next_scheduled(self):
		"""حساب موعد الإرسال التالي"""
		if not self.enabled:
			self.next_scheduled = None
			return
		
		now = now_datetime()
		
		if self.frequency == "Daily":
			# يومياً
			next_date = add_days(today(), 1)
			self.next_scheduled = f"{next_date} {self.send_time or '09:00:00'}"
		
		elif self.frequency == "Weekly":
			# أسبوعياً (كل اثنين)
			next_date = add_days(today(), 7)
			self.next_scheduled = f"{next_date} {self.send_time or '09:00:00'}"
		
		elif self.frequency == "Monthly":
			# شهرياً (أول يوم من الشهر القادم)
			next_date = add_to_date(today(), months=1, as_string=True)
			self.next_scheduled = f"{next_date} {self.send_time or '09:00:00'}"
	
	def send_report(self):
		"""إرسال التقرير لجميع المستلمين"""
		if not self.enabled:
			frappe.throw("This scheduled report is disabled")
		
		try:
			# الحصول على الفلاتر
			filters = {}
			if self.filters:
				filters = json.loads(self.filters)
			
			# إضافة التواريخ الافتراضية
			if "from_date" not in filters:
				if self.frequency == "Daily":
					filters["from_date"] = add_days(today(), -1)
				elif self.frequency == "Weekly":
					filters["from_date"] = add_days(today(), -7)
				elif self.frequency == "Monthly":
					filters["from_date"] = add_days(today(), -30)
			
			if "to_date" not in filters:
				filters["to_date"] = today()
			
			# إرسال لكل مستلم
			success_count = 0
			error_count = 0
			
			for recipient in self.recipients:
				try:
					phone = self.get_recipient_phone(recipient)
					if phone:
						self.send_to_recipient(phone, recipient.recipient_name, filters)
						success_count += 1
				except Exception as e:
					error_count += 1
					frappe.log_error(f"Failed to send to {recipient.recipient_name}: {str(e)}", 
									"WhatsApp Scheduled Report")
			
			# تحديث الحالة
			self.last_sent = now_datetime()
			self.total_sent = (self.total_sent or 0) + success_count
			self.last_error = f"Sent: {success_count}, Failed: {error_count}" if error_count > 0 else None
			self.calculate_next_scheduled()
			self.save(ignore_permissions=True)
			
			frappe.db.commit()
			
			return {
				"success": True,
				"sent": success_count,
				"failed": error_count
			}
			
		except Exception as e:
			self.last_error = str(e)
			self.save(ignore_permissions=True)
			frappe.db.commit()
			frappe.log_error(f"Scheduled Report Error: {str(e)}", "WhatsApp Scheduled Report")
			return {
				"success": False,
				"error": str(e)
			}
	
	def get_recipient_phone(self, recipient):
		"""الحصول على رقم هاتف المستلم"""
		if recipient.recipient_type == "Phone Number":
			return recipient.phone_number
		
		elif recipient.recipient_type == "User":
			user = frappe.get_doc("User", recipient.user)
			return user.mobile_no
		
		elif recipient.recipient_type == "Role":
			# الحصول على جميع المستخدمين بهذا الدور
			# سيتم تنفيذه لاحقاً
			pass
		
		return None
	
	def send_to_recipient(self, phone, name, filters):
		"""إرسال التقرير لمستلم واحد"""
		from whatsapp_notify.report_scheduler import send_scheduled_report
		
		# تخصيص الرسالة
		message = self.message_template or """📊 *{report_name}*

📅 التاريخ: {date}
📁 النوع: {format}

تم إنشاء التقرير بنجاح."""
		
		message = message.format(
			report_name=self.report_name,
			date=today(),
			format=self.file_format or "PDF",
			summary=self.get_report_summary()
		)
		
		# إرسال التقرير
		send_scheduled_report(
			report_name=self.report_name,
			phone_number=phone,
			filters=filters,
			file_format=self.file_format or "PDF",
			custom_message=message,
			letter_head=self.letter_head
		)
	
	def get_report_summary(self):
		"""الحصول على ملخص التقرير"""
		if "Accounts Payable" in self.report_name:
			return "📌 ملخص الحسابات المستحقة الدفع"
		elif "Accounts Receivable" in self.report_name:
			return "📌 ملخص الحسابات المستحقة القبض"
		elif "Sales" in self.report_name:
			return "📌 ملخص المبيعات"
		elif "Purchase" in self.report_name:
			return "📌 ملخص المشتريات"
		elif "Stock" in self.report_name:
			return "📌 ملخص المخزون"
		else:
			return "📌 ملخص التقرير"


@frappe.whitelist()
def send_now(docname):
	"""إرسال التقرير فوراً"""
	doc = frappe.get_doc("WhatsApp Scheduled Report", docname)
	result = doc.send_report()
	return result


def send_scheduled_reports():
	"""
	دالة مجدولة لإرسال جميع التقارير المستحقة
	يتم استدعاؤها كل ساعة من scheduler
	"""
	try:
		now = now_datetime()
		
		# الحصول على جميع التقارير المفعلة والمستحقة
		reports = frappe.get_all(
			"WhatsApp Scheduled Report",
			filters={
				"enabled": 1,
				"next_scheduled": ["<=", now]
			},
			fields=["name"]
		)
		
		for report in reports:
			try:
				doc = frappe.get_doc("WhatsApp Scheduled Report", report.name)
				doc.send_report()
			except Exception as e:
				frappe.log_error(f"Failed to send scheduled report {report.name}: {str(e)}", 
								"WhatsApp Scheduled Reports")
		
	except Exception as e:
		frappe.log_error(f"Scheduled Reports Error: {str(e)}", "WhatsApp Scheduled Reports")
