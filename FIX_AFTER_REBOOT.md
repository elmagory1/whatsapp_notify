# 🔧 حل مشكلة الخدمة بعد إعادة التشغيل

## ❌ المشكلة
بعد انقطاع الكهرباء أو إعادة تشغيل الجهاز، الخدمة تظل عالقة في:
```
⏳ Initializing
⏳ Loading: 99% - WhatsApp
```

---

## ✅ الحل السريع (3 خطوات)

### الخطوة 1: إيقاف الخدمة
```bash
sudo systemctl stop whatsapp-service
```

### الخطوة 2: الانتظار 10 ثواني
```bash
sleep 10
```

### الخطوة 3: تشغيل الخدمة
```bash
sudo systemctl start whatsapp-service
```

### الخطوة 4: التحقق (بعد دقيقة)
```bash
# انتظر 60 ثانية
sleep 60

# تحقق من الحالة
curl http://localhost:3000/health
```

**يجب أن ترى:**
```json
{"status":"ok","whatsapp":"ready"}
```

---

## 🔄 الحل الكامل (إذا لم ينجح الحل السريع)

### 1. إيقاف الخدمة تماماً
```bash
sudo systemctl stop whatsapp-service
```

### 2. حذف ملفات القفل (Lock Files)
```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service

# حذف ملفات القفل المؤقتة
rm -f .wwebjs_auth/.wwebjs_cache/*.lock 2>/dev/null
rm -f whatsapp_session/.wwebjs_cache/*.lock 2>/dev/null
```

### 3. الانتظار
```bash
sleep 15
```

### 4. تشغيل الخدمة
```bash
sudo systemctl start whatsapp-service
```

### 5. مراقبة السجلات
```bash
# في نافذة طرفية منفصلة
sudo journalctl -u whatsapp-service -f
```

### 6. التحقق بعد دقيقتين
```bash
sleep 120
curl http://localhost:3000/health
```

---

## 🆘 الحل الجذري (إذا تكررت المشكلة)

### إعادة إنشاء الجلسة من الصفر:

#### ⚠️ تحذير: ستحتاج لمسح QR Code مرة أخرى

```bash
# 1. إيقاف الخدمة
sudo systemctl stop whatsapp-service

# 2. نسخ احتياطي للجلسة القديمة
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
tar -czf whatsapp_session_backup_$(date +%Y%m%d_%H%M%S).tar.gz whatsapp_session/

# 3. حذف الجلسة القديمة
rm -rf whatsapp_session/

# 4. تشغيل الخدمة
sudo systemctl start whatsapp-service

# 5. مراقبة السجلات
sudo journalctl -u whatsapp-service -f
```

#### بعد 30 ثانية:
```bash
# افتح المتصفح على
http://localhost:3000/qr

# امسح QR Code بتطبيق الواتساب
```

#### بعد المسح:
```bash
# تحقق من الحالة
curl http://localhost:3000/health

# يجب أن ترى: "whatsapp":"ready"
```

---

## 🔍 التشخيص

### تحقق من السجلات:
```bash
# آخر 100 سطر
sudo journalctl -u whatsapp-service -n 100

# المراقبة المباشرة
sudo journalctl -u whatsapp-service -f
```

### ابحث عن:
- ✅ `WhatsApp READY` = نجح الاتصال
- ⏳ `Loading: 99%` = عالق
- ❌ `Error` أو `Failed` = خطأ

---

## 📋 سكريبت تلقائي للإصلاح

احفظ هذا في ملف `fix_whatsapp.sh`:

```bash
#!/bin/bash

echo "🔧 إصلاح خدمة الواتساب..."
echo ""

# إيقاف الخدمة
echo "⏸️  إيقاف الخدمة..."
sudo systemctl stop whatsapp-service

# الانتظار
echo "⏳ الانتظار 10 ثواني..."
sleep 10

# تشغيل الخدمة
echo "▶️  تشغيل الخدمة..."
sudo systemctl start whatsapp-service

# الانتظار للاتصال
echo "⏳ انتظار الاتصال (60 ثانية)..."
sleep 60

# التحقق
echo ""
echo "📊 التحقق من الحالة:"
HEALTH=$(curl -s http://localhost:3000/health)
echo "$HEALTH"

if echo "$HEALTH" | grep -q '"whatsapp":"ready"'; then
    echo ""
    echo "✅ نجح الإصلاح! الخدمة تعمل بشكل صحيح"
else
    echo ""
    echo "⚠️  الخدمة لا تزال تتصل..."
    echo "   انتظر دقيقة أخرى ثم تحقق من:"
    echo "   curl http://localhost:3000/health"
    echo ""
    echo "   أو راجع السجلات:"
    echo "   sudo journalctl -u whatsapp-service -f"
fi
```

### الاستخدام:
```bash
chmod +x fix_whatsapp.sh
./fix_whatsapp.sh
```

---

## 🎯 الوقاية من المشكلة

### زيادة وقت الانتظار عند بدء التشغيل:

عدّل ملف الخدمة:
```bash
sudo nano /etc/systemd/system/whatsapp-service.service
```

أضف هذه الأسطر في قسم `[Service]`:
```ini
[Service]
...
# انتظار 30 ثانية بعد بدء الشبكة
ExecStartPre=/bin/sleep 30

# إعادة المحاولة عند الفشل
RestartSec=30
StartLimitInterval=200
StartLimitBurst=5
```

ثم:
```bash
sudo systemctl daemon-reload
sudo systemctl restart whatsapp-service
```

---

## 📊 مراقبة الأداء

### تحقق من استخدام الموارد:
```bash
# استخدام الذاكرة والمعالج
ps aux | grep server-fast.js

# حالة الخدمة
sudo systemctl status whatsapp-service
```

---

## ✅ قائمة التحقق بعد إعادة التشغيل

بعد كل إعادة تشغيل للجهاز:

1. [ ] انتظر 2-3 دقائق بعد تشغيل الجهاز
2. [ ] تحقق من حالة الخدمة: `curl http://localhost:3000/health`
3. [ ] إذا كانت "initializing" لأكثر من 3 دقائق → أعد تشغيل الخدمة
4. [ ] إذا كانت "waiting_for_qr" → امسح QR Code
5. [ ] إذا كانت "ready" → كل شيء يعمل! ✅

---

## 🆘 الدعم

إذا استمرت المشكلة:

```bash
# جمع معلومات التشخيص
sudo systemctl status whatsapp-service > /tmp/service_status.txt
sudo journalctl -u whatsapp-service -n 200 > /tmp/service_logs.txt
curl http://localhost:3000/health > /tmp/health.txt
ps aux | grep server-fast > /tmp/process.txt

# أرسل هذه الملفات للدعم الفني
```

---

**في معظم الحالات، إعادة تشغيل الخدمة يحل المشكلة!** 🔄
