# 🚀 دليل التشغيل التلقائي - WhatsApp Notify

## ✅ لماذا تحتاج خدمة systemd؟

عند انقطاع الكهرباء أو إعادة تشغيل السيرفر، ستعمل الخدمة **تلقائياً** بدون أي تدخل منك!

---

## 📦 التثبيت (خطوة واحدة)

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
./install-service.sh
```

**هذا كل شيء!** ✅

---

## 🔍 التحقق من التثبيت

### 1. التحقق من حالة الخدمة:

```bash
sudo systemctl status whatsapp-service
```

**يجب أن ترى:**
```
● whatsapp-service.service - WhatsApp Notify Service (Fast Mode)
   Loaded: loaded (/etc/systemd/system/whatsapp-service.service; enabled)
   Active: active (running) since ...
```

### 2. التحقق من الاتصال:

```bash
curl http://localhost:3000/health
```

**يجب أن ترى:**
```json
{
  "status": "ok",
  "whatsapp": "ready"
}
```

---

## 🎮 الأوامر الأساسية

### إعادة تشغيل الخدمة:
```bash
sudo systemctl restart whatsapp-service
```

### إيقاف الخدمة:
```bash
sudo systemctl stop whatsapp-service
```

### تشغيل الخدمة:
```bash
sudo systemctl start whatsapp-service
```

### عرض الحالة:
```bash
sudo systemctl status whatsapp-service
```

### تعطيل التشغيل التلقائي:
```bash
sudo systemctl disable whatsapp-service
```

### تفعيل التشغيل التلقائي:
```bash
sudo systemctl enable whatsapp-service
```

---

## 📋 عرض السجلات

### عرض آخر 50 سطر:
```bash
sudo journalctl -u whatsapp-service -n 50
```

### المراقبة المباشرة:
```bash
sudo journalctl -u whatsapp-service -f
```

### عرض سجلات اليوم:
```bash
sudo journalctl -u whatsapp-service --since today
```

### عرض سجلات آخر ساعة:
```bash
sudo journalctl -u whatsapp-service --since "1 hour ago"
```

---

## 🔄 ماذا يحدث عند إعادة تشغيل السيرفر؟

### 1. السيرفر يعيد التشغيل
```
🔌 انقطاع الكهرباء...
🔄 السيرفر يعيد التشغيل...
```

### 2. الخدمة تبدأ تلقائياً
```
✅ systemd يبدأ whatsapp-service
⏳ WhatsApp يتصل (1-2 دقيقة)
🎉 الخدمة جاهزة!
```

### 3. WhatsApp يتصل تلقائياً
- إذا كانت الجلسة محفوظة: **يتصل مباشرة** ✅
- إذا لم تكن محفوظة: **يحتاج QR Code جديد** 📱

---

## 🛠️ استكشاف الأخطاء

### المشكلة: الخدمة لا تعمل

```bash
# التحقق من الحالة
sudo systemctl status whatsapp-service

# عرض الأخطاء
sudo journalctl -u whatsapp-service -n 100 --no-pager
```

### المشكلة: WhatsApp لا يتصل

```bash
# إعادة تشغيل الخدمة
sudo systemctl restart whatsapp-service

# مراقبة السجلات
sudo journalctl -u whatsapp-service -f
```

**انتظر 1-2 دقيقة** للاتصال.

### المشكلة: تحتاج QR Code جديد

```bash
# إيقاف الخدمة
sudo systemctl stop whatsapp-service

# حذف الجلسة
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
rm -rf whatsapp_session/

# تشغيل يدوياً لمسح QR
node server-fast.js
```

بعد المسح، اضغط `Ctrl+C` ثم:

```bash
# تشغيل الخدمة مرة أخرى
sudo systemctl start whatsapp-service
```

---

## 📊 مراقبة الأداء

### استخدام الموارد:
```bash
sudo systemctl status whatsapp-service
```

### استخدام الذاكرة:
```bash
ps aux | grep "server-fast.js"
```

### عدد مرات إعادة التشغيل:
```bash
sudo journalctl -u whatsapp-service | grep "Started"
```

---

## 🔐 الأمان

### الخدمة تعمل تحت مستخدم:
```
User=erpnext
```

### السجلات محفوظة في:
```
/home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp.log
/home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp-error.log
```

### الجلسة محفوظة في:
```
/home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp_session/
```

**احتفظ بنسخة احتياطية من مجلد `whatsapp_session`!**

---

## 🎯 نصائح مهمة

### 1. النسخ الاحتياطي للجلسة

```bash
# إنشاء نسخة احتياطية
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
tar -czf whatsapp_session_backup_$(date +%Y%m%d).tar.gz whatsapp_session/

# استعادة من نسخة احتياطية
tar -xzf whatsapp_session_backup_20250124.tar.gz
```

### 2. المراقبة الدورية

أضف هذا إلى crontab للتحقق كل 5 دقائق:

```bash
crontab -e
```

أضف:
```
*/5 * * * * curl -s http://localhost:3000/health | grep -q "ready" || sudo systemctl restart whatsapp-service
```

### 3. تنظيف السجلات القديمة

```bash
# حذف سجلات أقدم من 7 أيام
sudo journalctl --vacuum-time=7d
```

---

## 📱 اختبار التشغيل التلقائي

### 1. إعادة تشغيل السيرفر:
```bash
sudo reboot
```

### 2. بعد إعادة التشغيل (انتظر 2-3 دقائق):
```bash
# التحقق من الخدمة
sudo systemctl status whatsapp-service

# التحقق من WhatsApp
curl http://localhost:3000/health
```

**يجب أن يعمل كل شيء تلقائياً!** ✅

---

## ✅ الخلاصة

بعد تثبيت الخدمة:

1. ✅ **تعمل تلقائياً** عند تشغيل السيرفر
2. ✅ **تعيد التشغيل تلقائياً** عند حدوث خطأ
3. ✅ **السجلات محفوظة** للمراجعة
4. ✅ **لا تحتاج تدخل يدوي** في معظم الحالات

---

## 🆘 الدعم

إذا واجهت أي مشكلة:

```bash
# جمع معلومات التشخيص
sudo systemctl status whatsapp-service
sudo journalctl -u whatsapp-service -n 100
curl http://localhost:3000/health
ps aux | grep server-fast
```

أرسل النتائج للدعم الفني.

---

**الخدمة الآن محمية ضد انقطاع الكهرباء وإعادة التشغيل!** 🛡️
