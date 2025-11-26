# 📱 دليل التثبيت الكامل - WhatsApp Notify

## 🎯 نظرة عامة

هذا الدليل يشرح خطوات تثبيت وإعداد تطبيق WhatsApp Notify على موقعك `telal.erp.com.ly`

---

## ✅ المتطلبات الأساسية

قبل البدء، تأكد من توفر:

- ✅ Frappe Framework v14 أو أحدث
- ✅ ERPNext (اختياري)
- ✅ Node.js v16 أو أحدث
- ✅ npm أو yarn
- ✅ حساب WhatsApp نشط
- ✅ صلاحيات sudo على السيرفر

---

## 📦 الجزء 1: تثبيت التطبيق في Frappe

### الخطوة 1: الانتقال لمجلد Bench

```bash
cd /home/erpnext/frappe-bench
```

### الخطوة 2: تثبيت التطبيق

```bash
# التطبيق موجود بالفعل في apps/whatsapp_notify
# نحتاج فقط لتثبيته على الموقع

bench --site telal.erp.com.ly install-app whatsapp_notify
```

**النتيجة المتوقعة:**
```
Installing whatsapp_notify...
✓ WhatsApp Notify installed successfully!
```

---

## 🚀 الجزء 2: إعداد خدمة WhatsApp (Node.js)

### الخطوة 1: الانتقال لمجلد الخدمة

```bash
cd apps/whatsapp_notify/whatsapp_service
```

### الخطوة 2: تثبيت المكتبات

```bash
npm install
```

**النتيجة المتوقعة:**
```
added 150 packages in 30s
```

### الخطوة 3: إعداد ملف البيئة

```bash
cp .env.example .env
```

يمكنك تعديل `.env` إذا أردت تغيير المنفذ:
```bash
nano .env
```

المحتوى الافتراضي:
```
PORT=3000
NODE_ENV=production
```

---

## 🔧 الجزء 3: تشغيل خدمة WhatsApp

### الخيار 1: التشغيل المباشر (للاختبار)

```bash
npm start
```

**ملاحظة:** هذا الخيار للاختبار فقط. ستتوقف الخدمة عند إغلاق Terminal.

### الخيار 2: استخدام PM2 (موصى به للإنتاج) ⭐

#### 1. تثبيت PM2

```bash
sudo npm install -g pm2
```

#### 2. تشغيل الخدمة

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
pm2 start server.js --name whatsapp-service
```

#### 3. حفظ الإعدادات

```bash
pm2 save
```

#### 4. تفعيل التشغيل التلقائي

```bash
pm2 startup
# اتبع التعليمات التي ستظهر
```

#### 5. التحقق من الحالة

```bash
pm2 status
```

**النتيجة المتوقعة:**
```
┌─────┬────────────────────┬─────────┬─────────┬──────────┐
│ id  │ name               │ status  │ restart │ uptime   │
├─────┼────────────────────┼─────────┼─────────┼──────────┤
│ 0   │ whatsapp-service   │ online  │ 0       │ 5s       │
└─────┴────────────────────┴─────────┴─────────┴──────────┘
```

### الخيار 3: استخدام Systemd Service

```bash
# نسخ ملف الخدمة
sudo cp whatsapp-service.service /etc/systemd/system/

# إعادة تحميل systemd
sudo systemctl daemon-reload

# تفعيل الخدمة
sudo systemctl enable whatsapp-service

# تشغيل الخدمة
sudo systemctl start whatsapp-service

# فحص الحالة
sudo systemctl status whatsapp-service
```

---

## 🔗 الجزء 4: ربط WhatsApp

### الخطوة 1: فتح WhatsApp Settings

1. افتح المتصفح واذهب إلى: `https://telal.erp.com.ly`
2. سجل الدخول
3. في شريط البحث، اكتب: **WhatsApp Settings**
4. افتح الصفحة

### الخطوة 2: تفعيل الخدمة

1. فعّل خيار **Enabled**
2. تأكد من أن **Service URL** هو: `http://localhost:3000`
3. اضغط **Save**

### الخطوة 3: اختبار الاتصال

1. اضغط على زر **Test Connection**
2. يجب أن ترى رسالة نجاح

### الخطوة 4: الحصول على QR Code

1. اضغط على زر **Get QR Code**
2. ستظهر نافذة بها QR Code

### الخطوة 5: مسح QR Code

1. افتح تطبيق WhatsApp على هاتفك
2. اذهب إلى **الإعدادات** (Settings)
3. اختر **الأجهزة المرتبطة** (Linked Devices)
4. اضغط **ربط جهاز** (Link a Device)
5. امسح QR Code الذي يظهر في المتصفح

### الخطوة 6: التحقق من الاتصال

1. بعد مسح الكود، أغلق النافذة
2. اضغط **Test Connection** مرة أخرى
3. يجب أن ترى: **"WhatsApp is connected and ready!"**

---

## 🧪 الجزء 5: اختبار الإرسال

### اختبار 1: إرسال رسالة تجريبية

1. في صفحة **WhatsApp Settings**
2. اضغط على **Send Test Message**
3. أدخل:
   - **Phone Number**: رقمك (مثال: `966501234567`)
   - **Message**: `مرحباً! هذه رسالة تجريبية`
4. اضغط **Send**

**النتيجة:** يجب أن تصلك الرسالة على WhatsApp خلال ثوانٍ

### اختبار 2: إنشاء عميل جديد

1. اذهب إلى **Customer** → **New**
2. أدخل:
   - **Customer Name**: `عميل تجريبي`
   - **Mobile No**: رقمك
3. **Save** ثم **Submit**

**النتيجة:** يجب أن تصلك رسالة ترحيب تلقائياً

### اختبار 3: فحص السجلات

1. اذهب إلى **WhatsApp Message Log**
2. يجب أن ترى سجل بالرسائل المرسلة
3. تحقق من حالة الإرسال (Status = Sent)

---

## ⚙️ الجزء 6: الإعدادات الموصى بها

### في WhatsApp Settings:

```
✓ Enabled: مفعّل
✓ Service URL: http://localhost:3000
✓ Default Country Code: 966 (للسعودية) أو 218 (لليبيا)
✓ Send Delay: 2 ثانية
✓ Max Retries: 3
✓ Retry Delay: 5 ثواني

الإشعارات:
✓ Enable Customer Notifications: مفعّل
✓ Enable Invoice Notifications: مفعّل
✓ Enable Payment Notifications: مفعّل
✓ Enable Statement Notifications: مفعّل
✓ Enable Manager Reports: مفعّل
```

---

## 📋 الجزء 7: تخصيص القوالب

### عرض القوالب الافتراضية

1. اذهب إلى **WhatsApp Message Template**
2. ستجد 4 قوالب جاهزة:
   - New Customer Welcome
   - New Invoice
   - Payment Received
   - Payment Reminder

### تعديل قالب

1. افتح أي قالب
2. عدّل **Message Template**
3. استخدم `{field_name}` للحقول الديناميكية
4. احفظ

### إنشاء قالب جديد

1. اضغط **New**
2. أدخل:
   - **Template Name**: اسم فريد
   - **Notification Type**: نوع الإشعار
   - **Reference DocType**: نوع المستند
   - **Message Template**: نص الرسالة
3. احفظ

---

## 🔍 الجزء 8: التحقق من التثبيت

### فحص خدمة WhatsApp

```bash
# فحص الحالة
curl http://localhost:3000/health

# النتيجة المتوقعة:
# {"status":"running","whatsapp_ready":true,"has_qr":false}
```

### فحص PM2

```bash
pm2 list
pm2 logs whatsapp-service --lines 20
```

### فحص DocTypes

```bash
bench --site telal.erp.com.ly console
```

في console:
```python
# فحص وجود DocTypes
frappe.db.exists("DocType", "WhatsApp Settings")
frappe.db.exists("DocType", "WhatsApp Message Log")
frappe.db.exists("DocType", "WhatsApp Message Template")

# فحص القوالب
frappe.get_all("WhatsApp Message Template")
```

---

## 🐛 استكشاف الأخطاء

### المشكلة 1: الخدمة لا تعمل

```bash
# فحص السجلات
pm2 logs whatsapp-service

# إعادة التشغيل
pm2 restart whatsapp-service

# فحص المنفذ
sudo netstat -tulpn | grep 3000
```

### المشكلة 2: QR Code لا يظهر

```bash
# حذف الجلسة القديمة
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
rm -rf whatsapp_session

# إعادة تشغيل الخدمة
pm2 restart whatsapp-service

# الحصول على QR Code مرة أخرى من WhatsApp Settings
```

### المشكلة 3: الرسائل لا تُرسل

1. **تحقق من Connection Status:**
   - يجب أن يكون "Connected"

2. **تحقق من رقم الهاتف:**
   - يجب أن يبدأ برمز الدولة
   - لا تستخدم + أو مسافات
   - مثال صحيح: `966501234567`

3. **افحص السجلات:**
   ```bash
   # في Frappe
   bench --site telal.erp.com.ly console
   ```
   ```python
   # فحص الرسائل الفاشلة
   frappe.get_all("WhatsApp Message Log", 
       filters={"status": "Failed"},
       fields=["name", "phone_number", "error_message"]
   )
   ```

### المشكلة 4: الإشعارات التلقائية لا تعمل

1. تحقق من تفعيل الإشعارات في WhatsApp Settings
2. تحقق من وجود رقم موبايل للعميل
3. افحص Error Log:
   ```bash
   bench --site telal.erp.com.ly console
   ```
   ```python
   frappe.get_all("Error Log", 
       filters={"error": ["like", "%WhatsApp%"]},
       order_by="creation desc",
       limit=5
   )
   ```

---

## 📚 الخطوات التالية

بعد التثبيت الناجح:

1. ✅ اقرأ [دليل البدء السريع](QUICKSTART.md)
2. ✅ راجع [الأمثلة العملية](EXAMPLES.md)
3. ✅ اطلع على [التوثيق الكامل](DOCUMENTATION.md)
4. ✅ جرب إنشاء عميل وفاتورة لاختبار الإشعارات
5. ✅ خصص القوالب حسب احتياجاتك

---

## 🔒 نصائح الأمان

1. **لا تعرض خدمة Node.js للإنترنت مباشرة**
   - اتركها على localhost فقط

2. **احمِ مجلد الجلسة**
   ```bash
   chmod 700 /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp_session
   ```

3. **خذ نسخ احتياطية دورية**
   ```bash
   cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
   tar -czf whatsapp_session_backup_$(date +%Y%m%d).tar.gz whatsapp_session/
   ```

4. **راقب الاستخدام**
   - لا ترسل أكثر من 50 رسالة في الساعة
   - استخدم حساب WhatsApp Business للاستخدام التجاري

---

## 📞 الدعم والمساعدة

### للمساعدة:
- **Email**: elmagory@gmail.com
- **الموقع**: telal.erp.com.ly

### الموارد:
- [دليل البدء السريع](QUICKSTART.md)
- [التوثيق الكامل](DOCUMENTATION.md)
- [أمثلة عملية](EXAMPLES.md)
- [README خدمة WhatsApp](whatsapp_service/README.md)

---

## ✅ قائمة التحقق النهائية

قبل الانتهاء، تأكد من:

- [ ] التطبيق مثبت على الموقع
- [ ] خدمة Node.js تعمل (PM2)
- [ ] WhatsApp متصل (Connection Status = Connected)
- [ ] تم اختبار إرسال رسالة بنجاح
- [ ] القوالب الافتراضية موجودة
- [ ] الإشعارات التلقائية مفعّلة
- [ ] تم أخذ نسخة احتياطية من الجلسة

---

**🎉 مبروك! تم تثبيت WhatsApp Notify بنجاح!**

استمتع باستخدام التطبيق وإرسال إشعارات WhatsApp تلقائياً! 📱✨
