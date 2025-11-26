# 📱 WhatsApp Notify

> تطبيق متكامل لإرسال إشعارات WhatsApp تلقائياً من نظام Frappe/ERPNext

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Frappe](https://img.shields.io/badge/Frappe-v14+-blue.svg)](https://frappeframework.com)
[![Node.js](https://img.shields.io/badge/Node.js-v16+-green.svg)](https://nodejs.org)

---

## ✨ المميزات

- 🔄 **إرسال تلقائي** - إشعارات WhatsApp تلقائية عند الأحداث المختلفة
- 📋 **قوالب مخصصة** - قوالب رسائل قابلة للتخصيص بالكامل
- 📊 **سجل كامل** - تتبع جميع الرسائل المرسلة وحالتها
- 🔁 **إعادة محاولة** - إعادة إرسال الرسائل الفاشلة تلقائياً
- 👥 **إشعارات العملاء** - ترحيب بالعملاء الجدد
- 💰 **إشعارات مالية** - فواتير ودفعات وكشوف حساب
- 📈 **تقارير إدارية** - تقارير يومية للمدراء
- 🌐 **دعم عربي كامل** - واجهة وتوثيق بالعربية

---

## 🚀 البدء السريع

### التثبيت (3 خطوات)

```bash
# 1. تثبيت التطبيق
bench --site your-site.com install-app whatsapp_notify

# 2. تثبيت خدمة WhatsApp
cd apps/whatsapp_notify/whatsapp_service
npm install

# 3. تشغيل الخدمة
pm2 start server.js --name whatsapp-service
pm2 save
```

### الربط بـ WhatsApp

1. افتح **WhatsApp Settings** في Frappe
2. فعّل **Enabled**
3. اضغط **Get QR Code**
4. امسح الكود بتطبيق WhatsApp

**🎉 جاهز للاستخدام!**

---

## 📚 التوثيق

| الدليل | الوصف |
|--------|-------|
| [📖 دليل التثبيت الكامل](INSTALLATION_GUIDE.md) | خطوات التثبيت التفصيلية |
| [⚡ البدء السريع](QUICKSTART.md) | ابدأ في 5 دقائق |
| [📘 التوثيق الكامل](DOCUMENTATION.md) | API و شرح مفصل |
| [💡 أمثلة عملية](EXAMPLES.md) | أكواد جاهزة للاستخدام |
| [📋 مرجع سريع](QUICK_REFERENCE.md) | أوامر وأكواد سريعة |
| [📊 ملخص المشروع](PROJECT_SUMMARY.md) | نظرة شاملة |
| [🌳 هيكل المشروع](PROJECT_STRUCTURE.md) | بنية الملفات |

---

## 💻 مثال سريع

```python
# إرسال رسالة
from whatsapp_notify.api import send_message

send_message(
    phone="966501234567",
    message="مرحباً من ERPNext! 👋"
)

# إرسال باستخدام قالب
from whatsapp_notify.api import send_template_message

customer = frappe.get_doc("Customer", "CUST-00001")
send_template_message("New Customer Welcome", "966501234567", customer)
```

---

## 🎯 الإشعارات التلقائية

يدعم التطبيق إرسال إشعارات تلقائية عند:

- ✅ إنشاء عميل جديد
- ✅ إصدار فاتورة مبيعات
- ✅ استلام دفعة من العميل
- ✅ كشف حساب شهري
- ✅ تقرير يومي للمدراء

---

## 🛠️ المتطلبات

- Frappe Framework v14 أو أحدث
- Node.js v16 أو أحدث
- حساب WhatsApp نشط

---

## 📦 المكونات

### 1. تطبيق Frappe
- **3 DocTypes**: Settings, Message Log, Templates
- **Python API**: إرسال وإدارة الرسائل
- **Hooks**: تنبيهات تلقائية

### 2. خدمة Node.js
- **WhatsApp Web Integration**: باستخدام whatsapp-web.js
- **REST API**: للتواصل مع Frappe
- **Session Management**: إدارة الجلسة

---

## 🔧 الإدارة

### أوامر PM2

```bash
pm2 status                    # عرض الحالة
pm2 logs whatsapp-service     # عرض السجلات
pm2 restart whatsapp-service  # إعادة التشغيل
```

### فحص الاتصال

```bash
curl http://localhost:3000/health
```

---

## 🐛 استكشاف الأخطاء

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

**للمزيد**: راجع [دليل التثبيت](INSTALLATION_GUIDE.md)

---

## 🤝 المساهمة

المساهمات مرحب بها! هذا التطبيق يستخدم:

- `pre-commit` للتحقق من الكود
- `ruff`, `eslint`, `prettier` للتنسيق
- GitHub Actions للاختبارات

```bash
cd apps/whatsapp_notify
pre-commit install
```

---

## 📄 الترخيص

MIT License - يمكنك استخدام وتعديل التطبيق بحرية.

---

## 👨‍💻 المطور

**Mohamed Almagory**
- Email: elmagory@gmail.com
- الموقع: telal.erp.com.ly

---

## ⭐ الدعم

إذا أعجبك المشروع، لا تنسَ إضافة نجمة ⭐

للمساعدة والدعم: [افتح issue](https://github.com/yourusername/whatsapp_notify/issues)

---

**صُنع بـ ❤️ للمجتمع العربي**
