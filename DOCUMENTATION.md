# 📱 WhatsApp Notify - دليل الاستخدام الكامل

## 📖 المحتويات

1. [نظرة عامة](#نظرة-عامة)
2. [التثبيت](#التثبيت)
3. [الإعداد](#الإعداد)
4. [الاستخدام](#الاستخدام)
5. [الإشعارات التلقائية](#الإشعارات-التلقائية)
6. [API Reference](#api-reference)
7. [استكشاف الأخطاء](#استكشاف-الأخطاء)

---

## نظرة عامة

تطبيق متكامل لإرسال إشعارات WhatsApp تلقائياً من نظام Frappe/ERPNext باستخدام whatsapp-web.js

### المميزات الرئيسية

- ✅ إرسال رسائل WhatsApp تلقائياً عند الأحداث المختلفة
- ✅ قوالب رسائل قابلة للتخصيص بالكامل
- ✅ سجل كامل لجميع الرسائل المرسلة
- ✅ إعادة محاولة إرسال الرسائل الفاشلة تلقائياً
- ✅ إشعارات للعملاء الجدد
- ✅ إشعارات الفواتير والمدفوعات
- ✅ تقارير يومية للمدراء
- ✅ كشوف حساب شهرية

---

## التثبيت

### المتطلبات

- Frappe Framework v14 أو أحدث
- ERPNext (اختياري)
- Node.js v16 أو أحدث
- npm أو yarn

### خطوات التثبيت

#### 1. تثبيت التطبيق في Frappe

```bash
cd /home/erpnext/frappe-bench
bench get-app whatsapp_notify
bench --site telal.erp.com.ly install-app whatsapp_notify
```

#### 2. تثبيت خدمة WhatsApp (Node.js)

```bash
cd apps/whatsapp_notify/whatsapp_service
npm install
cp .env.example .env
```

#### 3. تشغيل خدمة WhatsApp

**الطريقة الأولى: تشغيل مباشر**
```bash
cd apps/whatsapp_notify/whatsapp_service
npm start
```

**الطريقة الثانية: استخدام PM2 (موصى بها)**
```bash
# تثبيت PM2
npm install -g pm2

# تشغيل الخدمة
cd apps/whatsapp_notify/whatsapp_service
pm2 start server.js --name whatsapp-service

# حفظ الإعدادات
pm2 save

# تشغيل تلقائي عند بدء النظام
pm2 startup
```

---

## الإعداد

### 1. إعداد WhatsApp Settings

1. افتح Frappe Desk
2. ابحث عن **WhatsApp Settings**
3. قم بتفعيل **Enabled**
4. أدخل رابط الخدمة: `http://localhost:3000`
5. اضغط على زر **Get QR Code**
6. امسح QR Code بتطبيق WhatsApp على هاتفك:
   - افتح WhatsApp
   - اذهب إلى الإعدادات
   - اختر "الأجهزة المرتبطة"
   - اضغط "ربط جهاز"
   - امسح الكود

### 2. اختبار الاتصال

بعد مسح QR Code:
1. اضغط على **Test Connection**
2. يجب أن ترى رسالة "WhatsApp is connected and ready!"
3. جرب إرسال رسالة تجريبية بالضغط على **Send Test Message**

### 3. إعداد القوالب

يتم تحميل قوالب افتراضية تلقائياً:

#### قالب ترحيب العملاء الجدد
```
مرحباً {customer_name}! 👋

نشكرك على انضمامك إلينا.
نحن سعداء بخدمتك.

رقم العميل: {name}

للاستفسارات، يرجى التواصل معنا.
```

#### قالب إشعار الفاتورة
```
عزيزي {customer_name}،

تم إصدار فاتورة جديدة:

📄 رقم الفاتورة: {name}
📅 التاريخ: {posting_date}
💰 المبلغ الإجمالي: {grand_total} {currency}
💳 المبلغ المستحق: {outstanding_amount} {currency}

يمكنك الاطلاع على الفاتورة من خلال حسابك.

شكراً لتعاملكم معنا.
```

---

## الاستخدام

### إرسال رسالة يدوياً

#### من واجهة Frappe

1. افتح **WhatsApp Message Log**
2. اضغط **New**
3. أدخل رقم الهاتف والرسالة
4. احفظ

#### من Python

```python
import frappe
from whatsapp_notify.api import send_message

# إرسال رسالة بسيطة
result = send_message(
    phone="966501234567",
    message="مرحباً! هذه رسالة تجريبية"
)

# إرسال رسالة مع مرجع
result = send_message(
    phone="966501234567",
    message="تم إصدار فاتورتك",
    reference_doctype="Sales Invoice",
    reference_name="SINV-00001",
    notification_type="New Invoice"
)
```

### إرسال رسالة باستخدام قالب

```python
from whatsapp_notify.api import send_template_message

# الحصول على المستند
customer = frappe.get_doc("Customer", "CUST-00001")

# إرسال باستخدام القالب
result = send_template_message(
    template_name="New Customer Welcome",
    phone="966501234567",
    doc=customer
)
```

### إرسال رسائل جماعية

```python
from whatsapp_notify.api import send_bulk_messages

messages = [
    {
        "phone": "966501234567",
        "message": "رسالة للعميل الأول",
        "notification_type": "Custom"
    },
    {
        "phone": "966507654321",
        "message": "رسالة للعميل الثاني",
        "notification_type": "Custom"
    }
]

result = send_bulk_messages(messages)
```

---

## الإشعارات التلقائية

### 1. إشعار عميل جديد

يتم إرسال رسالة ترحيب تلقائياً عند إنشاء عميل جديد.

**المتطلبات:**
- يجب أن يحتوي العميل على رقم موبايل في حقل `mobile_no`
- أو يجب أن يكون له جهة اتصال أساسية

**التفعيل/التعطيل:**
من **WhatsApp Settings** → فعّل/عطّل **Enable Customer Notifications**

### 2. إشعار فاتورة جديدة

يتم إرسال إشعار للعميل عند إصدار فاتورة مبيعات (Submit).

**المعلومات المرسلة:**
- رقم الفاتورة
- التاريخ
- المبلغ الإجمالي
- المبلغ المستحق

**التفعيل/التعطيل:**
من **WhatsApp Settings** → فعّل/عطّل **Enable Invoice Notifications**

### 3. إشعار استلام دفعة

يتم إرسال إشعار للعميل عند استلام دفعة منه (Submit Payment Entry).

**المعلومات المرسلة:**
- المبلغ المدفوع
- التاريخ
- رقم الإيصال

**التفعيل/التعطيل:**
من **WhatsApp Settings** → فعّل/عطّل **Enable Payment Notifications**

### 4. كشف حساب شهري

يمكن إرسال كشف حساب شهري للعملاء يدوياً أو تلقائياً.

```python
from whatsapp_notify.notifications import send_monthly_statement

send_monthly_statement(
    customer_name="CUST-00001",
    from_date="2024-01-01",
    to_date="2024-01-31"
)
```

**المعلومات المرسلة:**
- عدد الفواتير
- عدد الدفعات
- الرصيد الحالي

### 5. تقرير المدراء اليومي

يتم إرسال تقرير يومي تلقائياً للمدراء (Sales Manager).

**المعلومات المرسلة:**
- إجمالي المبيعات اليوم
- إجمالي المقبوضات اليوم
- عدد العملاء الجدد

**التفعيل/التعطيل:**
من **WhatsApp Settings** → فعّل/عطّل **Enable Manager Reports**

**الجدولة:**
يتم الإرسال تلقائياً كل يوم عبر Scheduler

---

## API Reference

### Python API

#### send_message()

إرسال رسالة WhatsApp

```python
from whatsapp_notify.api import send_message

result = send_message(
    phone="966501234567",           # مطلوب
    message="نص الرسالة",            # مطلوب
    reference_doctype="Customer",    # اختياري
    reference_name="CUST-00001",    # اختياري
    notification_type="Custom"       # اختياري
)
```

**القيمة المرجعة:**
```python
{
    "success": True,
    "message": "Message sent successfully",
    "log_name": "WA-MSG-00001"
}
```

#### send_template_message()

إرسال رسالة باستخدام قالب

```python
from whatsapp_notify.api import send_template_message

result = send_template_message(
    template_name="New Invoice",     # مطلوب
    phone="966501234567",            # مطلوب
    doc=invoice_doc,                 # اختياري
    context={"custom_field": "value"} # اختياري
)
```

#### send_bulk_messages()

إرسال رسائل جماعية

```python
from whatsapp_notify.api import send_bulk_messages

messages = [
    {"phone": "966501234567", "message": "رسالة 1"},
    {"phone": "966507654321", "message": "رسالة 2"}
]

result = send_bulk_messages(messages)
```

### REST API (Node.js Service)

#### GET /health

فحص حالة الخدمة

**Response:**
```json
{
    "status": "running",
    "whatsapp_ready": true,
    "has_qr": false
}
```

#### GET /qr

الحصول على QR Code

**Response:**
```json
{
    "success": true,
    "qr_code": "1@ABC123..."
}
```

#### POST /send

إرسال رسالة واحدة

**Request:**
```json
{
    "phone": "966501234567",
    "message": "Hello World"
}
```

**Response:**
```json
{
    "success": true,
    "message": "Message sent successfully",
    "message_id": "true_966501234567@c.us_..."
}
```

---

## استكشاف الأخطاء

### المشكلة: الخدمة لا تعمل

**الحل:**
```bash
# تحقق من حالة الخدمة
curl http://localhost:3000/health

# تحقق من logs
pm2 logs whatsapp-service

# أعد تشغيل الخدمة
pm2 restart whatsapp-service
```

### المشكلة: QR Code لا يظهر

**الحل:**
```bash
# احذف الجلسة القديمة
rm -rf whatsapp_service/whatsapp_session

# أعد تشغيل الخدمة
pm2 restart whatsapp-service
```

### المشكلة: الرسائل لا تُرسل

**الأسباب المحتملة:**

1. **WhatsApp غير متصل**
   - تحقق من Connection Status في WhatsApp Settings
   - يجب أن يكون "Connected"

2. **رقم الهاتف غير صحيح**
   - يجب أن يبدأ برمز الدولة (مثال: 966 للسعودية)
   - لا تستخدم + أو مسافات

3. **الرقم غير مسجل على WhatsApp**
   - تحقق من أن الرقم مسجل على WhatsApp

4. **تم حظر الحساب**
   - لا ترسل أكثر من 50 رسالة في الساعة
   - استخدم حساب WhatsApp Business

**التحقق:**
```python
# افحص سجل الأخطاء
frappe.get_all("WhatsApp Message Log", 
    filters={"status": "Failed"},
    fields=["name", "phone_number", "error_message"]
)
```

### المشكلة: الإشعارات التلقائية لا تعمل

**الحل:**

1. تحقق من أن التطبيق مثبت بشكل صحيح
2. تحقق من تفعيل الإشعارات في WhatsApp Settings
3. تحقق من وجود رقم موبايل للعميل
4. افحص Error Log في Frappe

---

## ملاحظات مهمة

### الأمان

- ✅ يتم تخزين جلسة WhatsApp محلياً في مجلد `whatsapp_session`
- ✅ يجب حماية الوصول إلى خدمة Node.js (استخدم firewall)
- ✅ يُنصح بتشغيل الخدمة على localhost فقط
- ✅ استخدم HTTPS في بيئة الإنتاج

### حدود الاستخدام

- ⚠️ لا ترسل أكثر من 50 رسالة في الساعة
- ⚠️ استخدم حساب WhatsApp Business للاستخدام التجاري
- ⚠️ احتفظ بنسخة احتياطية من مجلد `whatsapp_session`
- ⚠️ للاستخدام على نطاق واسع، استخدم WhatsApp Business API الرسمي

### أفضل الممارسات

1. **اختبر دائماً قبل الإرسال الجماعي**
2. **استخدم قوالب واضحة ومختصرة**
3. **لا ترسل رسائل غير مرغوب فيها (Spam)**
4. **احترم خصوصية العملاء**
5. **وفر خيار إلغاء الاشتراك**

---

## الدعم

للمساعدة والدعم:
- Email: elmagory@gmail.com
- GitHub Issues: [Create an issue](https://github.com/yourusername/whatsapp_notify/issues)

---

## الترخيص

MIT License - يمكنك استخدام وتعديل التطبيق بحرية.
