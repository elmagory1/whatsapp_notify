# 📎 دليل إرفاق PDF وإضافة روابط

## ✅ الميزات الجديدة

تم إضافة دعم كامل لـ:

1. ✅ **إرسال روابط الفواتير** في رسائل WhatsApp
2. ✅ **إرسال روابط تحميل PDF** للفواتير
3. ✅ **إرفاق ملفات PDF** مباشرة في الرسائل

---

## 📋 الرسالة الجديدة

### قبل:
```
📄 رقم الفاتورة: ACC-SINV-2025-00004
📅 التاريخ: 2025-11-24
💰 المبلغ الإجمالي: 55.0 LYD
```

### بعد:
```
📄 رقم الفاتورة: ACC-SINV-2025-00004
📅 التاريخ: 2025-11-24
💰 المبلغ الإجمالي: 55.0 LYD

🔗 رابط الفاتورة:
http://telal.erp.com.ly/app/sales-invoice/ACC-SINV-2025-00004

📥 تحميل PDF:
http://telal.erp.com.ly/api/method/frappe.utils.print_format.download_pdf?doctype=Sales%20Invoice&name=ACC-SINV-2025-00004
```

---

## 🧪 اختبار الميزة

### 1. اختبار الرسالة مع الروابط

```bash
bench --site telal.erp.com.ly console
```

```python
from whatsapp_notify.notifications import send_invoice_notification
import frappe

# احصل على آخر فاتورة
invoice = frappe.get_last_doc('Sales Invoice')

# أرسل إشعار (سيتضمن الروابط تلقائياً)
send_invoice_notification(invoice, "on_submit")
```

---

### 2. اختبار إرسال ملف PDF مباشرة

```python
from whatsapp_notify.api import send_message_with_file, get_document_pdf_url
import frappe

# احصل على الفاتورة
invoice = frappe.get_last_doc('Sales Invoice')

# احصل على رابط PDF
pdf_url = get_document_pdf_url("Sales Invoice", invoice.name)

# أرسل رسالة مع PDF مرفق
result = send_message_with_file(
    phone="218911234567",  # رقمك
    message=f"مرحباً! إليك فاتورتك {invoice.name}",
    file_url=pdf_url,
    filename=f"{invoice.name}.pdf",
    reference_doctype="Sales Invoice",
    reference_name=invoice.name
)

print(result)
```

---

## 📱 كيف تعمل الميزة؟

### 1. الروابط التلقائية

عند إنشاء فاتورة جديدة، يتم تلقائياً:

1. **إنشاء رابط للفاتورة** في ERPNext
2. **إنشاء رابط لتحميل PDF**
3. **إضافتهم للرسالة**

### 2. إرفاق PDF

يمكنك إرسال PDF مرفق مباشرة باستخدام:

```python
send_message_with_file(
    phone="رقم_الهاتف",
    message="نص_الرسالة",
    file_url="رابط_الملف",
    filename="اسم_الملف.pdf"
)
```

---

## 🔧 API الجديد

### Endpoint: `/send-with-file`

**Method:** POST

**Body:**
```json
{
  "phone": "218911234567",
  "message": "مرحباً! إليك الفاتورة",
  "file_url": "http://example.com/file.pdf",
  "filename": "invoice.pdf"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Message and file sent"
}
```

---

## 📝 تخصيص القوالب

يمكنك الآن استخدام هذه المتغيرات في قوالب الرسائل:

### متغيرات جديدة:

- `{invoice_link}` - رابط الفاتورة في ERPNext
- `{pdf_link}` - رابط تحميل PDF

### مثال:

```
عزيزي {customer_name}،

📄 فاتورة رقم: {name}
💰 المبلغ: {grand_total} {currency}

🔗 عرض الفاتورة:
{invoice_link}

📥 تحميل PDF:
{pdf_link}
```

---

## 🎯 حالات الاستخدام

### 1. إرسال فاتورة مع PDF

```python
from whatsapp_notify.api import send_message_with_file, get_document_pdf_url

pdf_url = get_document_pdf_url("Sales Invoice", "ACC-SINV-2025-00004")

send_message_with_file(
    phone="218911234567",
    message="إليك فاتورتك",
    file_url=pdf_url,
    filename="invoice.pdf"
)
```

### 2. إرسال عرض أسعار

```python
pdf_url = get_document_pdf_url("Quotation", "SAL-QTN-2025-00001")

send_message_with_file(
    phone="218911234567",
    message="عرض السعر المطلوب",
    file_url=pdf_url,
    filename="quotation.pdf"
)
```

### 3. إرسال أي مستند

```python
# أي DocType يدعم الطباعة
pdf_url = get_document_pdf_url("Purchase Order", "MAT-PO-2025-00001")

send_message_with_file(
    phone="218911234567",
    message="أمر الشراء",
    file_url=pdf_url,
    filename="purchase_order.pdf"
)
```

---

## ⚙️ الإعدادات

### في WhatsApp Settings:

لا حاجة لإعدادات إضافية! الميزة تعمل تلقائياً.

---

## 🔍 استكشاف الأخطاء

### المشكلة: الروابط لا تعمل

**الحل:**
```bash
# تأكد من إعدادات الموقع
bench --site telal.erp.com.ly console
```

```python
import frappe
print(frappe.utils.get_url())
# يجب أن يطبع: http://telal.erp.com.ly
```

### المشكلة: PDF لا يُرسل

**الحل:**
1. تأكد من أن خدمة WhatsApp تعمل
2. تأكد من تثبيت `axios`:
```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
npm install axios
```

### المشكلة: "File too large"

**الحل:**
- WhatsApp يدعم ملفات حتى 100MB
- إذا كان الملف أكبر، أرسل الرابط فقط

---

## 📊 مثال كامل

```python
import frappe
from whatsapp_notify.api import send_message_with_file, get_document_pdf_url
from frappe.utils import get_url

# احصل على الفاتورة
invoice = frappe.get_doc("Sales Invoice", "ACC-SINV-2025-00004")

# أنشئ الروابط
invoice_link = get_url(f"/app/sales-invoice/{invoice.name}")
pdf_url = get_document_pdf_url("Sales Invoice", invoice.name)

# أنشئ الرسالة
message = f"""عزيزي {invoice.customer_name}،

تم إصدار فاتورة جديدة:

📄 رقم: {invoice.name}
💰 المبلغ: {invoice.grand_total} {invoice.currency}

🔗 عرض: {invoice_link}
📥 تحميل: {pdf_url}

شكراً لكم."""

# أرسل الرسالة (بدون مرفق)
from whatsapp_notify.api import send_message
send_message(
    phone="218911234567",
    message=message
)

# أو أرسل مع PDF مرفق
send_message_with_file(
    phone="218911234567",
    message="إليك فاتورتك",
    file_url=pdf_url,
    filename=f"{invoice.name}.pdf"
)
```

---

## ✅ الخلاصة

الآن يمكنك:

1. ✅ إرسال روابط الفواتير تلقائياً
2. ✅ إرسال روابط تحميل PDF
3. ✅ إرفاق ملفات PDF مباشرة
4. ✅ استخدام هذه الميزات مع أي DocType

**جاهز للاستخدام!** 🚀
