# -*- coding: utf-8 -*-
# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, add_days, add_to_date, get_datetime, today
import json
import re
from whatsapp_notify.transport import require_manager

class WhatsAppScheduledReport(Document):
	def validate(self):
		"""التحقق من البيانات قبل الحفظ"""
		# التحقق من صحة JSON في الفلاتر
		if self.filters:
			try:
				if not isinstance(json.loads(self.filters), dict):
					raise ValueError("Filters must be an object")
			except:
				frappe.throw("Filters must be valid JSON format")
		
		# الحصول على نوع التقرير
		if self.enabled:
			for recipient in self.recipients:
				if recipient.recipient_type == "WhatsApp Group":
					recipient.group_id = (recipient.group_id or "").strip()
					if not re.fullmatch(r"\d+(?:-\d+)?@g\.us", recipient.group_id):
						frappe.throw("A complete WhatsApp group ID is required")
				elif recipient.recipient_type == "Role":
					frappe.throw("Role recipient type is not supported; use Phone Number, User, or WhatsApp Group")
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
	
	def _acquire_send_lock(self):
		cache_fn = getattr(frappe, "cache", None)
		if not callable(cache_fn):
			return None
		cache = cache_fn()
		lock_fn = getattr(cache, "lock", None)
		if not callable(lock_fn):
			return None
		lock = lock_fn(f"whatsapp_scheduled_report:{getattr(self, 'name', 'unnamed')}", timeout=600)
		if not lock.acquire(blocking=False):
			return False
		return lock

	def send_report(self):
		"""إرسال التقرير لجميع المستلمين"""
		if not self.enabled:
			frappe.throw("This scheduled report is disabled")

		lock = self._acquire_send_lock()
		if lock is False:
			return {
				"success": False,
				"error": "Report delivery is already in progress",
				"sent": 0,
				"failed": 0,
			}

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
					if not phone:
						raise ValueError("Recipient has no supported address")
					recipient_filters = dict(filters)
					if recipient.company:
						recipient_filters["company"] = recipient.company
					result = self.send_to_recipient(phone, recipient.recipient_name, recipient_filters)
					if not result or not result.get("success"):
						raise ValueError((result or {}).get("message", "Send failed"))
					success_count += 1
				except Exception as e:
					error_count += 1
					frappe.log_error(f"Failed to send to {recipient.recipient_name}: {str(e)}", 
									"WhatsApp Scheduled Report")
			
			# تحديث الحالة
			if success_count:
				self.last_sent = now_datetime()
			self.total_sent = (self.total_sent or 0) + success_count
			self.last_error = f"Sent: {success_count}, Failed: {error_count}" if error_count > 0 else None
			self.calculate_next_scheduled()
			self.save(ignore_permissions=True)
			
			
			return {
				"success": error_count == 0 and success_count > 0,
				"error": self.last_error,
				"sent": success_count,
				"failed": error_count
			}
			
		except Exception as e:
			self.last_error = str(e)
			self.save(ignore_permissions=True)
			frappe.log_error(f"Scheduled Report Error: {str(e)}", "WhatsApp Scheduled Report")
			return {
				"success": False,
				"error": str(e)
			}
		finally:
			if lock:
				try:
					lock.release()
				except Exception:
					pass
	
	def get_recipient_phone(self, recipient):
		"""الحصول على رقم هاتف المستلم"""
		if recipient.recipient_type == "Phone Number":
			return recipient.phone_number
		
		elif recipient.recipient_type == "WhatsApp Group":
			return recipient.group_id
		elif recipient.recipient_type == "User":
			user = frappe.get_doc("User", recipient.user)
			return user.mobile_no if user.enabled else None
		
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
		
		try:
			message = message.format(
				report_name=self.report_name,
				date=today(),
				format=self.file_format or "PDF",
				summary=self.get_report_summary(),
				company=(filters or {}).get("company", "")
			)
		except (KeyError, ValueError, IndexError):
			pass
		
		# إرسال التقرير
		return send_scheduled_report(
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


@frappe.whitelist(methods=["POST"])
def send_now(docname):
	"""إرسال التقرير فوراً"""
	require_manager()
	doc = frappe.get_doc("WhatsApp Scheduled Report", docname)
	doc.check_permission("write")
	result = doc.send_report()
	return result


@frappe.whitelist(methods=["POST"])
def send_all_now():
	require_manager()
	names = frappe.get_list("WhatsApp Scheduled Report", filters={"enabled": 1}, pluck="name")
	for name in names:
		frappe.get_doc("WhatsApp Scheduled Report", name).check_permission("write")
	for name in names:
		frappe.enqueue("whatsapp_notify.whatsapp_notify.doctype.whatsapp_scheduled_report.whatsapp_scheduled_report.send_now",
			queue="long", timeout=600, enqueue_after_commit=True,
			job_id=f"whatsapp_scheduled_report:{name}", docname=name)
	return {"queued": len(names)}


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
				previous = frappe.session.user
				try:
					if not frappe.db.get_value("User", doc.owner, "enabled"):
						raise ValueError("Scheduled report owner is disabled")
					frappe.set_user(doc.owner)
					require_manager()
					doc.check_permission("write")
					doc.send_report()
				finally:
					frappe.set_user(previous)
			except Exception as e:
				frappe.log_error(f"Failed to send scheduled report {report.name}: {str(e)}", 
								"WhatsApp Scheduled Reports")
		
	except Exception as e:
		frappe.log_error(f"Scheduled Reports Error: {str(e)}", "WhatsApp Scheduled Reports")
