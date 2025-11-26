# 🔧 استكشاف الأخطاء - WhatsApp Notify

## ⚠️ المشكلة: WhatsApp لا يتصل (Initializing)

### الأسباب المحتملة:

1. **Puppeteer/Chrome يستغرق وقتاً طويلاً**
2. **مكتبات النظام مفقودة**
3. **مشكلة في الذاكرة أو الموارد**

---

## ✅ الحلول

### الحل 1: تثبيت مكتبات Chrome المطلوبة

```bash
sudo apt-get update
sudo apt-get install -y \
    gconf-service \
    libasound2 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libc6 \
    libcairo2 \
    libcups2 \
    libdbus-1-3 \
    libexpat1 \
    libfontconfig1 \
    libgcc1 \
    libgconf-2-4 \
    libgdk-pixbuf2.0-0 \
    libglib2.0-0 \
    libgtk-3-0 \
    libnspr4 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libstdc++6 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxss1 \
    libxtst6 \
    ca-certificates \
    fonts-liberation \
    libappindicator1 \
    libnss3 \
    lsb-release \
    xdg-utils \
    wget
```

### الحل 2: استخدام نسخة أحدث من whatsapp-web.js

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
npm install whatsapp-web.js@latest
```

### الحل 3: تشغيل مع سجلات مفصلة

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service

# إيقاف الخدمة الحالية
lsof -ti:3000 | xargs kill -9

# تشغيل مع سجلات كاملة
DEBUG=* node server.js 2>&1 | tee whatsapp.log
```

### الحل 4: استخدام Chromium المثبت على النظام

عدّل `server.js`:

```javascript
client = new Client({
    authStrategy: new LocalAuth({
        dataPath: './whatsapp_session'
    }),
    puppeteer: {
        headless: true,
        executablePath: '/usr/bin/chromium-browser', // أو '/usr/bin/google-chrome'
        args: [
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-dev-shm-usage',
            '--disable-accelerated-2d-canvas',
            '--no-first-run',
            '--no-zygote',
            '--disable-gpu'
        ]
    }
});
```

### الحل 5: حذف الجلسة وإعادة المحاولة

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service

# حذف الجلسة القديمة
rm -rf whatsapp_session

# إيقاف الخدمة
lsof -ti:3000 | xargs kill -9

# إعادة التشغيل
node server.js
```

### الحل 6: زيادة الذاكرة المخصصة لـ Node.js

```bash
NODE_OPTIONS="--max-old-space-size=4096" node server.js
```

---

## 🔍 فحص السجلات

### عرض آخر 50 سطر من السجلات:

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
tail -50 whatsapp.log
```

### مراقبة السجلات المباشرة:

```bash
tail -f whatsapp.log
```

---

## 🚀 حل بديل: استخدام PM2 مع إعادة التشغيل التلقائي

```bash
# تثبيت PM2
sudo npm install -g pm2

# تشغيل الخدمة
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
pm2 start server.js --name whatsapp-service --max-memory-restart 500M

# حفظ التكوين
pm2 save

# تفعيل التشغيل التلقائي
pm2 startup
```

### أوامر PM2 المفيدة:

```bash
pm2 status                    # عرض الحالة
pm2 logs whatsapp-service     # عرض السجلات
pm2 restart whatsapp-service  # إعادة التشغيل
pm2 stop whatsapp-service     # إيقاف
pm2 delete whatsapp-service   # حذف
pm2 monit                     # مراقبة الموارد
```

---

## 📱 حل بديل: استخدام WhatsApp Business API الرسمي

إذا استمرت المشاكل، يمكنك استخدام WhatsApp Business API الرسمي:

1. **Meta Business Suite**: https://business.facebook.com
2. **WhatsApp Business API**: https://developers.facebook.com/docs/whatsapp
3. **Twilio WhatsApp**: https://www.twilio.com/whatsapp

---

## 🧪 اختبار سريع

### اختبار 1: تحقق من عمل Puppeteer

```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
node -e "const puppeteer = require('puppeteer'); puppeteer.launch({headless: true}).then(browser => {console.log('✅ Puppeteer works!'); browser.close();}).catch(err => console.error('❌ Error:', err));"
```

### اختبار 2: تحقق من المنفذ 3000

```bash
curl http://localhost:3000/health
```

**النتيجة المتوقعة:**
```json
{
  "status": "ok",
  "whatsapp": "ready",
  "timestamp": "..."
}
```

---

## 💡 نصائح

1. **الصبر**: قد يستغرق Puppeteer 1-2 دقيقة في المرة الأولى
2. **الموارد**: تأكد من توفر 512MB RAM على الأقل
3. **الشبكة**: تأكد من اتصال إنترنت مستقر
4. **الأذونات**: تأكد من أذونات الكتابة في مجلد whatsapp_session

---

## 📞 إذا استمرت المشكلة

### جرب هذا الأمر الكامل:

```bash
# 1. إيقاف الخدمة
lsof -ti:3000 | xargs kill -9

# 2. حذف الجلسة
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
rm -rf whatsapp_session

# 3. إعادة تثبيت المكتبات
rm -rf node_modules package-lock.json
npm install

# 4. تشغيل مع سجلات كاملة
node server.js 2>&1 | tee debug.log
```

**انتظر 2-3 دقائق** ثم تحقق من:
- `http://localhost:3000/` - يجب أن تظهر الصفحة الرئيسية
- `http://localhost:3000/qr` - يجب أن يظهر QR Code

---

## 📧 الدعم

إذا لم تنجح أي من الحلول:

1. أرسل محتوى ملف `debug.log`
2. أرسل نتيجة `curl http://localhost:3000/health`
3. أرسل نتيجة `node --version` و `npm --version`

**Email**: elmagory@gmail.com
