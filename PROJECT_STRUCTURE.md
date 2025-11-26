# 📁 هيكل المشروع - WhatsApp Notify

## 🌳 شجرة الملفات الكاملة

```
whatsapp_notify/
│
├── 📄 README.md                          # نظرة عامة
├── 📄 INSTALLATION_GUIDE.md              # دليل التثبيت الكامل ⭐
├── 📄 QUICKSTART.md                      # دليل البدء السريع
├── 📄 DOCUMENTATION.md                   # التوثيق الكامل
├── 📄 EXAMPLES.md                        # أمثلة عملية
├── 📄 PROJECT_SUMMARY.md                 # ملخص المشروع
├── 📄 QUICK_REFERENCE.md                 # مرجع سريع
├── 📄 PROJECT_STRUCTURE.md               # هذا الملف
│
├── 📄 license.txt                        # الترخيص (MIT)
├── 📄 pyproject.toml                     # إعدادات Python
├── 📄 .gitignore
├── 📄 .editorconfig
├── 📄 .eslintrc
├── 📄 .pre-commit-config.yaml
│
├── 📁 .github/                           # GitHub Actions
│   └── workflows/
│       ├── ci.yml
│       └── linters.yml
│
├── 📁 whatsapp_notify/                   # التطبيق الرئيسي
│   │
│   ├── 📄 __init__.py
│   ├── 📄 hooks.py                       # Hooks و Events ⭐
│   ├── 📄 api.py                         # API للإرسال ⭐
│   ├── 📄 notifications.py               # التنبيهات التلقائية ⭐
│   ├── 📄 install.py                     # إعداد التثبيت
│   │
│   ├── 📁 public/                        # الملفات العامة
│   │   ├── css/
│   │   ├── js/
│   │   └── icons/
│   │
│   ├── 📁 templates/                     # قوالب HTML
│   │   ├── pages/
│   │   └── includes/
│   │
│   ├── 📁 fixtures/                      # البيانات الافتراضية
│   │   ├── __init__.py
│   │   └── whatsapp_message_template.json
│   │
│   ├── 📁 whatsapp_notify/               # الوحدة الرئيسية
│   │   └── doctype/                      # DocTypes
│   │       │
│   │       ├── 📁 whatsapp_settings/     # إعدادات WhatsApp ⭐
│   │       │   ├── __init__.py
│   │       │   ├── whatsapp_settings.json
│   │       │   ├── whatsapp_settings.py
│   │       │   └── whatsapp_settings.js
│   │       │
│   │       ├── 📁 whatsapp_message_log/  # سجل الرسائل ⭐
│   │       │   ├── __init__.py
│   │       │   ├── whatsapp_message_log.json
│   │       │   ├── whatsapp_message_log.py
│   │       │   └── whatsapp_message_log.js
│   │       │
│   │       └── 📁 whatsapp_message_template/  # قوالب الرسائل ⭐
│   │           ├── __init__.py
│   │           ├── whatsapp_message_template.json
│   │           ├── whatsapp_message_template.py
│   │           └── whatsapp_message_template.js
│   │
│   └── 📁 config/                        # الإعدادات
│       └── desktop.py
│
└── 📁 whatsapp_service/                  # خدمة Node.js ⭐
    │
    ├── 📄 server.js                      # الخادم الرئيسي ⭐
    ├── 📄 package.json                   # المكتبات المطلوبة
    ├── 📄 .env.example                   # مثال للإعدادات
    ├── 📄 .gitignore
    ├── 📄 README.md                      # دليل الخدمة
    ├── 📄 whatsapp-service.service       # Systemd service
    │
    ├── 📁 whatsapp_session/              # جلسة WhatsApp (يُنشأ تلقائياً)
    │   └── (ملفات الجلسة)
    │
    └── 📁 node_modules/                  # المكتبات (يُنشأ بعد npm install)
        └── (المكتبات)
```

---

## 📋 شرح الملفات الرئيسية

### 📚 ملفات التوثيق

| الملف | الوصف | الأهمية |
|------|-------|---------|
| `INSTALLATION_GUIDE.md` | دليل التثبيت الكامل خطوة بخطوة | ⭐⭐⭐⭐⭐ |
| `QUICKSTART.md` | البدء السريع في 5 دقائق | ⭐⭐⭐⭐ |
| `DOCUMENTATION.md` | التوثيق الكامل والمفصل | ⭐⭐⭐⭐⭐ |
| `EXAMPLES.md` | أمثلة عملية جاهزة | ⭐⭐⭐⭐ |
| `PROJECT_SUMMARY.md` | ملخص المشروع | ⭐⭐⭐ |
| `QUICK_REFERENCE.md` | مرجع سريع للطباعة | ⭐⭐⭐ |

### 🐍 ملفات Python الرئيسية

#### `whatsapp_notify/hooks.py`
```python
# يحتوي على:
- app_name, app_title, app_description
- fixtures (القوالب الافتراضية)
- doc_events (الأحداث التلقائية)
- scheduler_events (المهام المجدولة)
```

#### `whatsapp_notify/api.py`
```python
# يحتوي على:
- send_message()              # إرسال رسالة
- send_bulk_messages()        # إرسال جماعي
- retry_message()             # إعادة محاولة
- send_template_message()     # إرسال بقالب
- get_phone_from_contact()    # الحصول على رقم
```

#### `whatsapp_notify/notifications.py`
```python
# يحتوي على:
- send_customer_welcome()     # ترحيب عميل جديد
- send_invoice_notification() # إشعار فاتورة
- send_payment_notification() # إشعار دفعة
- send_monthly_statement()    # كشف حساب شهري
- send_manager_daily_report() # تقرير يومي
```

#### `whatsapp_notify/install.py`
```python
# يحتوي على:
- after_install()             # يُنفذ بعد التثبيت
- create_default_templates()  # إنشاء القوالب
```

### 📦 DocTypes

#### 1. WhatsApp Settings (Single)
```json
{
  "enabled": "Check",
  "service_url": "Data",
  "connection_status": "Select",
  "default_country_code": "Data",
  "send_delay": "Int",
  "max_retries": "Int",
  "enable_customer_notifications": "Check",
  "enable_invoice_notifications": "Check",
  "enable_payment_notifications": "Check",
  "enable_statement_notifications": "Check",
  "enable_manager_reports": "Check"
}
```

#### 2. WhatsApp Message Log
```json
{
  "phone_number": "Data",
  "recipient_name": "Data",
  "status": "Select",
  "message": "Long Text",
  "reference_doctype": "Link",
  "reference_name": "Dynamic Link",
  "notification_type": "Select",
  "message_id": "Data",
  "error_message": "Small Text",
  "retry_count": "Int"
}
```

#### 3. WhatsApp Message Template
```json
{
  "template_name": "Data",
  "enabled": "Check",
  "notification_type": "Select",
  "reference_doctype": "Link",
  "message_template": "Long Text",
  "description": "Small Text",
  "available_fields": "Long Text"
}
```

### 🟢 خدمة Node.js

#### `whatsapp_service/server.js`
```javascript
// يحتوي على:
- Express Server (Port 3000)
- WhatsApp Client (whatsapp-web.js)
- API Endpoints:
  * GET  /health
  * GET  /qr
  * POST /send
  * POST /send-bulk
  * POST /logout
```

#### `whatsapp_service/package.json`
```json
{
  "dependencies": {
    "whatsapp-web.js": "^1.23.0",
    "qrcode-terminal": "^0.12.0",
    "express": "^4.18.2",
    "body-parser": "^1.20.2",
    "cors": "^2.8.5",
    "dotenv": "^16.3.1"
  }
}
```

---

## 🔄 تدفق البيانات

### إرسال رسالة تلقائية:

```
1. حدث في Frappe (مثال: إنشاء عميل)
   ↓
2. hooks.py → doc_events → send_customer_welcome()
   ↓
3. notifications.py → يحضر بيانات العميل
   ↓
4. api.py → send_message()
   ↓
5. HTTP Request → http://localhost:3000/send
   ↓
6. server.js → WhatsApp Client → إرسال الرسالة
   ↓
7. Response → تحديث WhatsApp Message Log
```

### إرسال رسالة يدوية:

```
1. المستخدم → Python Code
   ↓
2. api.py → send_message()
   ↓
3. HTTP Request → http://localhost:3000/send
   ↓
4. server.js → WhatsApp Client → إرسال الرسالة
   ↓
5. Response → تحديث WhatsApp Message Log
```

---

## 📊 قاعدة البيانات

### الجداول المنشأة:

1. `tabWhatsApp Settings` (Single)
2. `tabWhatsApp Message Log`
3. `tabWhatsApp Message Template`

### العلاقات:

```
WhatsApp Message Log
├── reference_doctype → DocType
├── reference_name → Dynamic Link
└── notification_type → WhatsApp Message Template

WhatsApp Message Template
└── reference_doctype → DocType
```

---

## 🔌 نقاط الاتصال (Integration Points)

### مع ERPNext:

1. **Customer** → `after_insert` → send_customer_welcome()
2. **Sales Invoice** → `on_submit` → send_invoice_notification()
3. **Payment Entry** → `on_submit` → send_payment_notification()

### مع Frappe:

1. **Scheduler** → `daily` → send_manager_daily_report()
2. **Hooks** → `after_install` → create_default_templates()

### مع WhatsApp Service:

1. **HTTP API** → `localhost:3000`
2. **WebSocket** → QR Code Events

---

## 🛠️ الأدوات المستخدمة

### Backend:
- **Frappe Framework** - إطار العمل الرئيسي
- **Python 3** - لغة البرمجة
- **MariaDB** - قاعدة البيانات

### Frontend:
- **JavaScript** - للواجهات
- **Frappe UI** - مكتبة الواجهات

### WhatsApp Integration:
- **Node.js** - منصة التشغيل
- **whatsapp-web.js** - مكتبة WhatsApp
- **Puppeteer** - التحكم بالمتصفح
- **Express** - خادم API

### DevOps:
- **PM2** - إدارة العمليات
- **Systemd** - خدمة النظام
- **Git** - التحكم بالإصدارات

---

## 📈 الإحصائيات

### حجم المشروع:

| المكون | العدد | الحجم |
|--------|------|-------|
| DocTypes | 3 | - |
| Python Files | 6 | ~800 سطر |
| JavaScript Files | 3 | ~400 سطر |
| Node.js Files | 2 | ~300 سطر |
| Documentation | 7 | ~60 KB |
| Total Files | ~25 | ~3500 سطر |

### المكتبات:

| النوع | العدد |
|------|------|
| Python Dependencies | ~5 |
| Node.js Dependencies | ~6 |
| Total | ~11 |

---

## 🔐 الأمان

### الملفات الحساسة:

```
⚠️ whatsapp_service/.env              # إعدادات البيئة
⚠️ whatsapp_service/whatsapp_session/ # جلسة WhatsApp
```

### الملفات المحمية بـ .gitignore:

```
node_modules/
whatsapp_session/
.env
*.log
```

---

## 🚀 نقاط البداية

### للمطورين:

1. **ابدأ من**: `INSTALLATION_GUIDE.md`
2. **ثم اقرأ**: `DOCUMENTATION.md`
3. **جرب**: `EXAMPLES.md`

### للمستخدمين:

1. **ابدأ من**: `QUICKSTART.md`
2. **للمرجع**: `QUICK_REFERENCE.md`
3. **للمساعدة**: `INSTALLATION_GUIDE.md`

### للمدراء:

1. **نظرة عامة**: `PROJECT_SUMMARY.md`
2. **الهيكل**: `PROJECT_STRUCTURE.md` (هذا الملف)

---

## 📞 الدعم

للمساعدة والاستفسارات:
- **Email**: elmagory@gmail.com
- **الموقع**: telal.erp.com.ly

---

**آخر تحديث: نوفمبر 2024**
**الإصدار: 1.0.0**
