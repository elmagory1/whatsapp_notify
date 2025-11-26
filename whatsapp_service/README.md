# WhatsApp Service - خدمة إرسال WhatsApp

## نظرة عامة

خدمة Node.js تستخدم whatsapp-web.js للتواصل مع WhatsApp Web وإرسال الرسائل.

## التثبيت

### 1. تثبيت المكتبات

```bash
npm install
```

### 2. إعداد البيئة

```bash
cp .env.example .env
```

عدّل `.env` حسب الحاجة:
```
PORT=3000
NODE_ENV=production
```

## التشغيل

### الطريقة 1: تشغيل مباشر

```bash
npm start
```

### الطريقة 2: وضع التطوير

```bash
npm run dev
```

### الطريقة 3: PM2 (موصى بها للإنتاج)

```bash
# تثبيت PM2
npm install -g pm2

# تشغيل الخدمة
pm2 start server.js --name whatsapp-service

# حفظ الإعدادات
pm2 save

# تشغيل تلقائي عند بدء النظام
pm2 startup
```

### الطريقة 4: Systemd Service

```bash
# نسخ ملف الخدمة
sudo cp whatsapp-service.service /etc/systemd/system/

# تحديث المسارات في الملف إذا لزم الأمر
sudo nano /etc/systemd/system/whatsapp-service.service

# إعادة تحميل systemd
sudo systemctl daemon-reload

# تفعيل الخدمة
sudo systemctl enable whatsapp-service

# تشغيل الخدمة
sudo systemctl start whatsapp-service

# فحص الحالة
sudo systemctl status whatsapp-service
```

## API Endpoints

### GET /health

فحص حالة الخدمة

**Response:**
```json
{
    "status": "running",
    "whatsapp_ready": true,
    "has_qr": false
}
```

### GET /qr

الحصول على QR Code للمصادقة

**Response:**
```json
{
    "success": true,
    "qr_code": "1@ABC123..."
}
```

### POST /send

إرسال رسالة واحدة

**Request:**
```json
{
    "phone": "966501234567",
    "message": "Hello World",
    "media_url": "https://example.com/image.jpg",  // اختياري
    "media_caption": "Image caption"  // اختياري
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

### POST /send-bulk

إرسال رسائل جماعية

**Request:**
```json
{
    "messages": [
        {
            "phone": "966501234567",
            "message": "Message 1"
        },
        {
            "phone": "966507654321",
            "message": "Message 2"
        }
    ]
}
```

**Response:**
```json
{
    "success": true,
    "results": [
        {
            "phone": "966501234567",
            "success": true,
            "message_id": "..."
        },
        {
            "phone": "966507654321",
            "success": true,
            "message_id": "..."
        }
    ]
}
```

### POST /logout

تسجيل الخروج من WhatsApp

**Response:**
```json
{
    "success": true,
    "message": "Logged out successfully"
}
```

## اختبار الخدمة

### باستخدام curl

```bash
# فحص الحالة
curl http://localhost:3000/health

# الحصول على QR Code
curl http://localhost:3000/qr

# إرسال رسالة
curl -X POST http://localhost:3000/send \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "966501234567",
    "message": "Test message"
  }'
```

### باستخدام Python

```python
import requests

# فحص الحالة
response = requests.get("http://localhost:3000/health")
print(response.json())

# إرسال رسالة
response = requests.post("http://localhost:3000/send", json={
    "phone": "966501234567",
    "message": "Test message"
})
print(response.json())
```

## استكشاف الأخطاء

### الخدمة لا تبدأ

```bash
# تحقق من السجلات
pm2 logs whatsapp-service

# أو
sudo journalctl -u whatsapp-service -f
```

### QR Code لا يظهر

```bash
# احذف الجلسة القديمة
rm -rf whatsapp_session

# أعد تشغيل الخدمة
pm2 restart whatsapp-service
```

### خطأ في الاتصال

```bash
# تحقق من أن المنفذ 3000 غير مستخدم
sudo netstat -tulpn | grep 3000

# أو غيّر المنفذ في .env
```

### مشاكل الذاكرة

```bash
# زيادة حد الذاكرة
pm2 start server.js --name whatsapp-service --max-memory-restart 500M
```

## الأمان

### توصيات الأمان

1. **تشغيل على localhost فقط**
   - لا تعرض الخدمة للإنترنت مباشرة
   - استخدم reverse proxy إذا لزم الأمر

2. **استخدام Firewall**
   ```bash
   # السماح فقط من localhost
   sudo ufw allow from 127.0.0.1 to any port 3000
   ```

3. **حماية مجلد الجلسة**
   ```bash
   chmod 700 whatsapp_session
   ```

4. **استخدام HTTPS**
   - في بيئة الإنتاج، استخدم HTTPS للاتصال بالخدمة

## الصيانة

### النسخ الاحتياطي

```bash
# نسخ احتياطي للجلسة
tar -czf whatsapp_session_backup_$(date +%Y%m%d).tar.gz whatsapp_session/
```

### التحديث

```bash
# تحديث المكتبات
npm update

# إعادة تشغيل الخدمة
pm2 restart whatsapp-service
```

### المراقبة

```bash
# مراقبة الخدمة
pm2 monit

# عرض السجلات
pm2 logs whatsapp-service --lines 100
```

## الأداء

### تحسين الأداء

1. **استخدام PM2 Cluster Mode**
   ```bash
   pm2 start server.js -i 2 --name whatsapp-service
   ```

2. **تحديد حد الذاكرة**
   ```bash
   pm2 start server.js --max-memory-restart 500M
   ```

3. **تفعيل Auto Restart**
   ```bash
   pm2 start server.js --cron-restart="0 3 * * *"  # إعادة تشغيل يومياً الساعة 3 صباحاً
   ```

## الدعم

للمساعدة:
- Email: elmagory@gmail.com
- GitHub Issues

## الترخيص

MIT License
