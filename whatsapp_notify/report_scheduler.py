# -*- coding: utf-8 -*-
# Copyright (c) 2024, Mohamed Almagory and contributors
# For license information, please see license.txt

"""
نظام إرسال التقارير عبر الواتساب
"""

import frappe
from frappe import _
from frappe.utils import now_datetime, get_url, today, add_days, get_datetime
from whatsapp_notify.api import send_message
import json
import os
import base64

def send_scheduled_report(report_name, phone_number, filters=None, file_format="PDF", custom_message=None, letter_head=None):
    """
    إرسال تقرير محدد إلى رقم واتساب (باستخدام طريقة Frappe)
    
    Args:
        report_name: اسم التقرير (مثل: "Accounts Payable Summary")
        phone_number: رقم الواتساب
        filters: فلاتر التقرير (dict)
        file_format: نوع الملف (PDF, Excel, HTML, CSV)
        custom_message: رسالة مخصصة (اختياري)
        letter_head: ترويسة الرسالة (اختياري)
    """
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled:
            frappe.log_error("WhatsApp service is not enabled", "Report Scheduler")
            return
        
        # التحقق من وجود التقرير
        if not frappe.db.exists("Report", report_name):
            frappe.log_error(f"Report {report_name} does not exist", "Report Scheduler")
            return
        
        # إعداد الفلاتر الافتراضية
        if filters is None:
            filters = {}
        
        # إضافة تاريخ اليوم إذا لم يكن موجوداً
        if "from_date" not in filters:
            filters["from_date"] = add_days(today(), -30)
        if "to_date" not in filters:
            filters["to_date"] = today()

        # إعداد الرسالة الأساسية
        if custom_message:
            message = custom_message
        else:
            message = f"""📊 *{report_name}*

📅 التاريخ: {today()}
📁 النوع: {file_format}

{get_report_summary(report_name, filters)}

تم إنشاء التقرير بنجاح."""

        # توليد محتوى التقرير فقط للأنواع الداعمة للملفات (XLSX/CSV)
        report_data = None
        if file_format in ["XLSX", "CSV"]:
            report_data = get_report_content_frappe_way(report_name, filters, file_format)
        
        # Log للتحقق
        frappe.log_error(f"Report data generated: {bool(report_data)}, Format: {file_format}, Size: {len(report_data) if report_data else 0}", "Report Data Check")

        # مسار الملفات المرفقة (XLSX/CSV فقط حالياً)
        if report_data and file_format in ["XLSX", "CSV"]:
            # حفظ الملف وإنشاء رابط مباشر (يكتب فوق الملف القديم إذا نفس الاسم)
            file_name = f"{report_name.replace(' ', '_')}_{today()}.{file_format.lower()}"
            
            import os
            public_files_path = frappe.get_site_path("public", "files")
            file_path = os.path.join(public_files_path, file_name)
            
            with open(file_path, "wb") as f:
                f.write(report_data)
            
            # إنشاء رابط مباشر للملف
            site_url = get_url()
            file_url = f"{site_url}/files/{file_name}"
            
            # إضافة رابط الملف المباشر + رابط التقرير
            message += f"\n\n📎 تحميل الملف:\n{file_url}"
            report_link = get_report_link(report_name, filters)
            message += f"\n\n🔗 عرض في النظام:\n{report_link}"

            # إرسال الرسالة (الملف متاح عبر الرابط)
            send_message(
                phone=phone_number,
                message=message,
                notification_type="Scheduled Report"
            )
        else:
            # إرسال رسالة فقط مع رابط التقرير (PDF/HTML أو في حال فشل توليد الملف)
            report_link = get_report_link(report_name, filters)
            message += f"\n\n🔗 رابط التقرير:\n{report_link}"
            
            send_message(
                phone=phone_number,
                message=message,
                notification_type="Scheduled Report"
            )
        
        frappe.log_error(f"Report {report_name} sent successfully to {phone_number}", "Report Scheduler Success")
        
    except Exception as e:
        frappe.log_error(f"Report Scheduler Error: {str(e)}", "Report Scheduler")


def generate_report(report_name, filters, file_format="PDF"):
    """توليد التقرير وحفظه كملف"""
    try:
        from frappe.utils.print_format import report_to_pdf
        from frappe.utils.file_manager import save_file
        import os
        
        report = frappe.get_doc("Report", report_name)
        
        # محاولة توليد PDF
        if file_format == "PDF":
            try:
                # استخدام Frappe's built-in PDF generation
                from frappe.utils.pdf import get_pdf
                
                # الحصول على HTML للتقرير
                html = get_report_html(report_name, filters)
                
                if html:
                    # توليد PDF
                    pdf_data = get_pdf(html)
                    
                    # حفظ الملف
                    file_name = f"{report_name.replace(' ', '_')}_{today()}.pdf"
                    file_path = os.path.join(frappe.utils.get_site_path(), "private", "files", file_name)
                    
                    with open(file_path, "wb") as f:
                        f.write(pdf_data)
                    
                    return {
                        "data": True,
                        "file_path": file_path,
                        "file_name": file_name
                    }
            except Exception as pdf_error:
                frappe.log_error(f"PDF Generation Error: {str(pdf_error)}", "Report PDF Generator")
        
        # إذا فشل توليد PDF، أرجع البيانات فقط
        return {"data": True}
        
    except Exception as e:
        frappe.log_error(f"Generate Report Error: {str(e)}", "Report Generator")
        return None


def get_report_html(report_name, filters):
    """الحصول على HTML للتقرير"""
    try:
        # استخدام Frappe's report rendering
        from frappe.desk.query_report import run
        
        result = run(report_name, filters=filters)
        
        if result and result.get("result"):
            # بناء الأعمدة
            columns_html = ''.join([f'<th>{col}</th>' for col in result.get('columns', [])])
            
            # بناء الصفوف (أول 50 صف فقط)
            rows_data = result.get('result', [])[:50]
            rows_html = ''.join([
                '<tr>' + ''.join([f'<td>{cell}</td>' for cell in row]) + '</tr>'
                for row in rows_data
            ])
            
            # بناء HTML
            html = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; direction: rtl; }}
                    h1 {{ color: #333; text-align: center; }}
                    table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: right; }}
                    th {{ background-color: #4CAF50; color: white; }}
                    tr:nth-child(even) {{ background-color: #f2f2f2; }}
                </style>
            </head>
            <body>
                <h1>{report_name}</h1>
                <p><strong>التاريخ:</strong> {today()}</p>
                <p><strong>الفلاتر:</strong> {json.dumps(filters, ensure_ascii=False)}</p>
                <table>
                    <thead>
                        <tr>
                            {columns_html}
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </body>
            </html>
            """
            return html
    except Exception as e:
        frappe.log_error(f"Report HTML Error: {str(e)}", "Report HTML Generator")
    
    return None


def get_report_summary(report_name, filters):
    """الحصول على ملخص التقرير"""
    try:
        if "Accounts Payable" in report_name:
            return "📌 ملخص الحسابات المستحقة الدفع"
        elif "Accounts Receivable" in report_name:
            return "📌 ملخص الحسابات المستحقة القبض"
        elif "Sales" in report_name:
            return "📌 ملخص المبيعات"
        elif "Purchase" in report_name:
            return "📌 ملخص المشتريات"
        else:
            return "📌 ملخص التقرير"
    except:
        return ""


def get_report_link(report_name, filters):
    """الحصول على رابط التقرير"""
    try:
        base_url = get_url()
        filter_string = json.dumps(filters)
        return f"{base_url}/app/query-report/{report_name}?filters={filter_string}"
    except:
        return ""


def get_report_content_frappe_way(report_name, filters, file_format="XLSX"):
    """
    توليد محتوى التقرير باستخدام طريقة Frappe
    (نفس الطريقة المستخدمة في Auto Email Report)
    """
    try:
        from frappe.desk.query_report import run, build_xlsx_data
        from frappe.utils.xlsxutils import make_xlsx
        from frappe.utils.csvutils import to_csv
        
        # تشغيل التقرير
        result = run(report_name, filters=filters)
        
        # Log نوع النتيجة
        frappe.log_error(f"Result type: {type(result)}, Has data: {bool(result)}", "Report Result Type")
        
        if not result:
            frappe.log_error("Result is None or empty", "Report Content Generator")
            return None
        
        # التعامل مع أنواع مختلفة من النتائج
        columns = []
        data = []
        
        if isinstance(result, dict):
            columns = result.get("columns", [])
            data = result.get("result", [])
            frappe.log_error(f"Dict result - Columns: {len(columns)}, Data rows: {len(data)}", "Report Result Details")
        elif isinstance(result, list):
            # إذا كانت النتيجة list مباشرة
            data = result
            frappe.log_error(f"List result - Data rows: {len(data)}", "Report Result Details")
        else:
            frappe.log_error(f"Unknown result type: {type(result)}", "Report Content Generator")
            return None
        
        if not data:
            frappe.log_error("No data in result", "Report Content Generator")
            return None
        
        # توليد الملف حسب النوع
        if file_format == "XLSX":
            # Excel file - استخدام طريقة مباشرة
            try:
                # تحويل البيانات إلى صيغة مناسبة
                report_data = []
                
                # إضافة رأس الأعمدة
                if columns:
                    header = [col.get("label") if isinstance(col, dict) else str(col) for col in columns]
                    report_data.append(header)
                
                # إضافة البيانات
                for row in data:
                    if isinstance(row, (list, tuple)):
                        report_data.append(list(row))
                    elif isinstance(row, dict):
                        report_data.append([row.get(col.get("fieldname") if isinstance(col, dict) else col, "") for col in columns])
                    else:
                        report_data.append([row])
                
                frappe.log_error(f"Excel data prepared: {len(report_data)} rows", "Excel Preparation")
                
                # توليد Excel
                from io import BytesIO
                import xlsxwriter
                
                output = BytesIO()
                workbook = xlsxwriter.Workbook(output)
                worksheet = workbook.add_worksheet()
                
                for row_idx, row_data in enumerate(report_data):
                    for col_idx, cell_data in enumerate(row_data):
                        worksheet.write(row_idx, col_idx, cell_data)
                
                workbook.close()
                output.seek(0)
                
                frappe.log_error(f"Excel file generated successfully", "Excel Generation")
                return output.read()
                
            except Exception as xlsx_error:
                frappe.log_error(f"XLSX Generation Error: {str(xlsx_error)}", "XLSX Generator")
                return None
        
        elif file_format == "CSV":
            # CSV file
            return to_csv(data)
        
        else:
            return None
            
    except Exception as e:
        frappe.log_error(f"Get Report Content Error: {str(e)}", "Report Content Generator")
        return None


def send_message_with_attachment(phone, message, file_content, file_name, notification_type="Custom"):
    """
    إرسال رسالة مع ملف مرفق
    (يحفظ الملف مؤقتاً ثم يرسله)
    """
    try:
        import tempfile
        import shutil
        
        # حفظ الملف مؤقتاً في public/files
        public_files_path = frappe.get_site_path("public", "files")
        file_path = os.path.join(public_files_path, file_name)
        
        # كتابة المحتوى
        with open(file_path, "wb") as f:
            if isinstance(file_content, str):
                f.write(file_content.encode())
            else:
                f.write(file_content)
        
        # إنشاء URL للملف
        site_url = get_url()
        file_url = f"{site_url}/files/{file_name}"
        
        frappe.log_error(f"Sending file: {file_url} to {phone}", "Send File Attempt")
        
        # إرسال عبر API
        from whatsapp_notify.api import send_message_with_file
        
        result = send_message_with_file(
            phone=phone,
            message=message,
            file_url=file_url,
            filename=file_name,
            notification_type=notification_type
        )
        
        frappe.log_error(f"Send file result: {result}", "Send File Result")
        
    except Exception as e:
        frappe.log_error(f"Send Attachment Error: {str(e)}", "WhatsApp Send Attachment")
        # إذا فشل، أرسل الرسالة فقط
        send_message(
            phone=phone,
            message=message,
            notification_type=notification_type
        )


def send_message_with_file(phone, message, file_path, notification_type="Custom"):
    """إرسال رسالة مع ملف"""
    try:
        from whatsapp_notify.api import send_message_with_file as send_file
        import os
        
        # تحويل file_path إلى file_url
        if file_path and os.path.exists(file_path):
            # الحصول على اسم الملف
            filename = os.path.basename(file_path)
            
            # إنشاء URL للملف
            site_url = get_url()
            file_url = f"{site_url}/files/{filename}"
            
            # نسخ الملف إلى مجلد public files
            public_path = frappe.get_site_path("public", "files", filename)
            import shutil
            shutil.copy(file_path, public_path)
            
            send_file(
                phone=phone,
                message=message,
                file_url=file_url,
                filename=filename,
                notification_type=notification_type
            )
        else:
            # إذا لم يكن هناك ملف، أرسل الرسالة فقط
            send_message(
                phone=phone,
                message=message,
                notification_type=notification_type
            )
        
    except Exception as e:
        frappe.log_error(f"Send File Error: {str(e)}", "WhatsApp Send File")
        # إذا فشل إرسال الملف، أرسل الرسالة فقط
        send_message(
            phone=phone,
            message=message,
            notification_type=notification_type
        )


# ============================================
# الوظائف المجدولة
# ============================================

def send_daily_accounts_payable():
    """إرسال تقرير الحسابات المستحقة الدفع يومياً"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_manager_reports:
            return
        
        # الحصول على قائمة المستلمين من الإعدادات
        recipients = get_report_recipients("Accounts Payable Summary")
        
        for recipient in recipients:
            send_scheduled_report(
                report_name="Accounts Payable Summary",
                phone_number=recipient["phone"],
                filters={
                    "company": recipient.get("company"),
                    "from_date": add_days(today(), -30),
                    "to_date": today()
                }
            )
        
    except Exception as e:
        frappe.log_error(f"Daily Accounts Payable Error: {str(e)}", "Report Scheduler")


def send_weekly_accounts_receivable():
    """إرسال تقرير الحسابات المستحقة القبض أسبوعياً"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_manager_reports:
            return
        
        recipients = get_report_recipients("Accounts Receivable Summary")
        
        for recipient in recipients:
            send_scheduled_report(
                report_name="Accounts Receivable Summary",
                phone_number=recipient["phone"],
                filters={
                    "company": recipient.get("company"),
                    "from_date": add_days(today(), -7),
                    "to_date": today()
                }
            )
        
    except Exception as e:
        frappe.log_error(f"Weekly Accounts Receivable Error: {str(e)}", "Report Scheduler")


def send_weekly_sales_report():
    """إرسال تقرير المبيعات أسبوعياً"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled or not settings.enable_manager_reports:
            return
        
        recipients = get_report_recipients("Sales Analytics")
        
        for recipient in recipients:
            send_scheduled_report(
                report_name="Sales Analytics",
                phone_number=recipient["phone"],
                filters={
                    "company": recipient.get("company"),
                    "from_date": add_days(today(), -7),
                    "to_date": today()
                }
            )
        
    except Exception as e:
        frappe.log_error(f"Weekly Sales Report Error: {str(e)}", "Report Scheduler")


def get_report_recipients(report_name):
    """
    الحصول على قائمة المستلمين للتقرير
    يمكن تخصيص هذه الدالة حسب احتياجاتك
    """
    try:
        # يمكنك إنشاء DocType خاص لتخزين المستلمين
        # أو استخدام User roles
        
        # مثال: الحصول على جميع المستخدمين بصلاحية "Accounts Manager"
        users = frappe.get_all(
            "User",
            filters={
                "enabled": 1
            },
            fields=["name", "mobile_no", "full_name"]
        )
        
        recipients = []
        for user in users:
            if user.mobile_no:
                recipients.append({
                    "phone": user.mobile_no,
                    "name": user.full_name,
                    "company": frappe.defaults.get_user_default("company", user.name)
                })
        
        return recipients
        
    except Exception as e:
        frappe.log_error(f"Get Recipients Error: {str(e)}", "Report Scheduler")
        return []


# ============================================
# دالة عامة لإرسال أي تقرير
# ============================================

@frappe.whitelist()
def send_report_now(report_name, phone_number, filters=None):
    """
    إرسال تقرير فوراً (يمكن استدعاؤها من الواجهة)
    """
    if isinstance(filters, str):
        filters = json.loads(filters)
    
    send_scheduled_report(report_name, phone_number, filters)
    
    return {
        "success": True,
        "message": f"تم إرسال التقرير {report_name} إلى {phone_number}"
    }
