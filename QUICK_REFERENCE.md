# 📱 مرجع سريع - WhatsApp Notify

## 🚀 التثبيت (3 خطوات)

```bash
# 1. تثبيت التطبيق
bench --site telal.erp.com.ly install-app whatsapp_notify

# 2. تثبيت وتشغيل خدمة WhatsApp
cd apps/whatsapp_notify/whatsapp_service
npm install
pm2 start server.js --name whatsapp-service
pm2 save

# 3. ربط WhatsApp من المتصفح
# WhatsApp Settings → Get QR Code → امسح الكود
```

---

## 📞 أرقام الهواتف

### ✅ صحيح:
- `966501234567` (السعودية)
- `218911234567` (ليبيا)
- `20101234567` (مصر)

### ❌ خطأ:
- `+966501234567` (لا تستخدم +)
- `0501234567` (أضف رمز الدولة)
- `966 50 123 4567` (بدون مسافات)

---

## 💻 أكواد سريعة

### إرسال رسالة
```python
from whatsapp_notify.api import send_message
send_message("966501234567", "مرحباً!")
```

### إرسال بقالب
```python
from whatsapp_notify.api import send_template_message
customer = frappe.get_doc("Customer", "CUST-00001")
send_template_message("New Customer Welcome", "966501234567", customer)
```

### إرسال جماعي
```python
from whatsapp_notify.api import send_bulk_messages
messages = [
    {"phone": "966501234567", "message": "رسالة 1"},
    {"phone": "966507654321", "message": "رسالة 2"}
]
send_bulk_messages(messages)
```

---

## 🔧 أوامر PM2

```bash
pm2 status                    # عرض الحالة
pm2 logs whatsapp-service     # عرض السجلات
pm2 restart whatsapp-service  # إعادة التشغيل
pm2 stop whatsapp-service     # إيقاف
pm2 delete whatsapp-service   # حذف
```

---

## 🔍 فحص الاتصال

```bash
# فحص خدمة WhatsApp
curl http://localhost:3000/health

# فحص من Python
frappe.call("whatsapp_notify.whatsapp_notify.doctype.whatsapp_settings.whatsapp_settings.test_connection")
```

---

## 🐛 حل المشاكل

### الخدمة لا تعمل
```bash
pm2 restart whatsapp-service
pm2 logs whatsapp-service --lines 50
```

### QR Code لا يظهر
```bash
rm -rf apps/whatsapp_notify/whatsapp_service/whatsapp_session
pm2 restart whatsapp-service
```

### الرسائل لا تُرسل
1. تحقق: Connection Status = "Connected"
2. تحقق: رقم الهاتف صحيح
3. افحص: WhatsApp Message Log

---

## 📋 الإشعارات التلقائية

| الحدث | متى يُرسل | الشرط |
|------|----------|-------|
| عميل جديد | عند إنشاء Customer | يجب وجود mobile_no |
| فاتورة جديدة | عند Submit فاتورة | يجب وجود رقم للعميل |
| استلام دفعة | عند Submit دفعة | party_type = Customer |
| تقرير يومي | كل يوم تلقائياً | للمدراء فقط |

---

## ⚙️ الإعدادات الموصى بها

```
✓ Enabled: مفعّل
✓ Service URL: http://localhost:3000
✓ Default Country Code: 966 أو 218
✓ Send Delay: 2 ثانية
✓ Max Retries: 3
✓ جميع الإشعارات: مفعّلة
```

---

## 📚 الملفات المهمة

| الملف | الوصف |
|------|-------|
| `INSTALLATION_GUIDE.md` | دليل التثبيت الكامل |
| `QUICKSTART.md` | البدء السريع |
| `DOCUMENTATION.md` | التوثيق الكامل |
| `EXAMPLES.md` | أمثلة عملية |
| `PROJECT_SUMMARY.md` | ملخص المشروع |

---

## ⚠️ تذكر

- ✅ لا ترسل أكثر من 50 رسالة/ساعة
- ✅ استخدم حساب WhatsApp Business
- ✅ خذ نسخة احتياطية من whatsapp_session
- ✅ راقب السجلات بانتظام

---

## 📞 الدعم

**Email**: elmagory@gmail.com
**الموقع**: telal.erp.com.ly

---

**طُبع في: نوفمبر 2024**
