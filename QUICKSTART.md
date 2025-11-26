# 🚀 دليل البدء السريع - WhatsApp Notify

## خطوات التشغيل السريعة (5 دقائق)

### 1️⃣ تثبيت التطبيق

```bash
cd /home/erpnext/frappe-bench
bench --site telal.erp.com.ly install-app whatsapp_notify
```

### 2️⃣ تثبيت وتشغيل خدمة WhatsApp

```bash
# الانتقال لمجلد الخدمة
cd apps/whatsapp_notify/whatsapp_service

# تثبيت المكتبات
npm install

# نسخ ملف الإعدادات
cp .env.example .env

# تشغيل الخدمة
npm start
```

**أو استخدم PM2 للتشغيل في الخلفية:**

```bash
npm install -g pm2
cd apps/whatsapp_notify/whatsapp_service
pm2 start server.js --name whatsapp-service
pm2 save
```

### 3️⃣ ربط WhatsApp

1. افتح المتصفح واذهب إلى: `http://telal.erp.com.ly`
2. ابحث عن **WhatsApp Settings**
3. فعّل **Enabled**
4. اضغط **Get QR Code**
5. امسح الكود بتطبيق WhatsApp على هاتفك

### 4️⃣ اختبار الإرسال

اضغط على **Send Test Message** وأدخل:
- رقم الهاتف: `966501234567`
- الرسالة: `مرحباً! هذه رسالة تجريبية`

---

## ✅ الإعدادات الموصى بها

### في WhatsApp Settings:

```
✓ Enabled: مفعّل
✓ Service URL: http://localhost:3000
✓ Default Country Code: 966 (للسعودية)
✓ Send Delay: 2 ثانية
✓ Max Retries: 3
✓ Enable Customer Notifications: مفعّل
✓ Enable Invoice Notifications: مفعّل
✓ Enable Payment Notifications: مفعّل
```

---

## 📋 أمثلة سريعة

### إرسال رسالة من Python

```python
from whatsapp_notify.api import send_message

send_message(
    phone="966501234567",
    message="مرحباً من ERPNext!"
)
```

### إرسال باستخدام قالب

```python
from whatsapp_notify.api import send_template_message

customer = frappe.get_doc("Customer", "CUST-00001")
send_template_message("New Customer Welcome", "966501234567", customer)
```

### إرسال لجميع العملاء

```python
from whatsapp_notify.api import send_bulk_messages

customers = frappe.get_all("Customer", 
    filters={"disabled": 0},
    fields=["name", "customer_name", "mobile_no"]
)

messages = []
for customer in customers:
    if customer.mobile_no:
        messages.append({
            "phone": customer.mobile_no,
            "message": f"مرحباً {customer.customer_name}! لدينا عروض جديدة"
        })

send_bulk_messages(messages)
```

---

## 🔧 أوامر مفيدة

### إدارة خدمة WhatsApp

```bash
# عرض الحالة
pm2 status

# عرض السجلات
pm2 logs whatsapp-service

# إعادة التشغيل
pm2 restart whatsapp-service

# إيقاف الخدمة
pm2 stop whatsapp-service

# حذف الخدمة
pm2 delete whatsapp-service
```

### فحص الاتصال

```bash
# فحص صحة الخدمة
curl http://localhost:3000/health

# الحصول على QR Code
curl http://localhost:3000/qr
```

---

## ⚠️ حل المشاكل السريع

### الخدمة لا تعمل؟

```bash
pm2 restart whatsapp-service
pm2 logs whatsapp-service --lines 50
```

### QR Code لا يظهر؟

```bash
rm -rf apps/whatsapp_notify/whatsapp_service/whatsapp_session
pm2 restart whatsapp-service
```

### الرسائل لا تُرسل؟

1. تحقق من Connection Status = "Connected"
2. تحقق من صحة رقم الهاتف (يبدأ برمز الدولة)
3. افحص WhatsApp Message Log للأخطاء

---

## 📱 أرقام الهواتف

### تنسيق الأرقام الصحيح:

✅ `966501234567` (السعودية)
✅ `966551234567`
✅ `20101234567` (مصر)
✅ `218911234567` (ليبيا)

❌ `+966501234567` (لا تستخدم +)
❌ `0501234567` (يجب إضافة رمز الدولة)
❌ `966 50 123 4567` (لا تستخدم مسافات)

---

## 🎯 الخطوات التالية

1. ✅ راجع القوالب في **WhatsApp Message Template**
2. ✅ عدّل القوالب حسب احتياجاتك
3. ✅ جرب إنشاء عميل جديد لاختبار الإشعار التلقائي
4. ✅ جرب إصدار فاتورة لاختبار إشعار الفاتورة
5. ✅ اقرأ الدليل الكامل في `DOCUMENTATION.md`

---

## 📞 الدعم

للمساعدة: elmagory@gmail.com

**استمتع باستخدام WhatsApp Notify! 🎉**
