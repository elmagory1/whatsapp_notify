# 🔍 استكشاف أخطاء إشعارات الموردين

## ❌ المشكلة: لم يصل تنبيه فاتورة الشراء

### ✅ قائمة التحقق السريعة

#### 1. **تحقق من خدمة الواتساب**
```bash
# التحقق من حالة الخدمة
sudo systemctl status whatsapp-service

# التحقق من الاتصال
curl http://localhost:3000/health
```

**يجب أن ترى:**
```json
{"status":"ok","whatsapp":"ready"}
```

**إذا كانت الخدمة متوقفة:**
```bash
sudo systemctl restart whatsapp-service
```

---

#### 2. **تحقق من تفعيل إشعارات الموردين**
```
ERPNext → WhatsApp Settings
```

تأكد من:
- ✅ **Enabled** مفعّل
- ✅ **Enable Supplier Notifications** مفعّل

---

#### 3. **تحقق من رقم هاتف المورد**

افتح المورد وتأكد من:
```
Supplier → Mobile No → يجب أن يحتوي على رقم صحيح
```

**تنسيق الرقم الصحيح:**
- ✅ `966501234567`
- ✅ `+966501234567`
- ❌ `0501234567` (خطأ - بدون كود الدولة)

---

#### 4. **تحقق من اعتماد الفاتورة**

الإشعار يُرسل فقط عند **اعتماد** الفاتورة (Submit)، وليس عند الحفظ فقط.

```
Purchase Invoice → Status = Submitted ✅
```

---

#### 5. **تحقق من سجل الرسائل**

```
ERPNext → WhatsApp Message Log
```

ابحث عن:
- **Reference DocType**: Purchase Invoice
- **Reference Name**: رقم فاتورتك
- **Status**: 
  - ✅ Sent = تم الإرسال
  - ❌ Failed = فشل
  - ⏳ Pending = قيد الإرسال

---

#### 6. **تحقق من سجل الأخطاء**

```
ERPNext → Error Log
```

فلتر:
- **Method**: WhatsApp
- أو ابحث عن: `Purchase Invoice Notification`

---

## 🔧 الحلول حسب المشكلة

### المشكلة 1: خدمة الواتساب متوقفة

**الأعراض:**
```bash
curl http://localhost:3000/health
# Connection refused
```

**الحل:**
```bash
# إعادة تشغيل الخدمة
sudo systemctl restart whatsapp-service

# انتظر 30 ثانية ثم تحقق
sleep 30 && curl http://localhost:3000/health
```

---

### المشكلة 2: الواتساب غير متصل

**الأعراض:**
```json
{"status":"ok","whatsapp":"waiting_for_qr"}
```

**الحل:**
```bash
# افتح المتصفح على
http://localhost:3000/qr

# امسح الـ QR Code بتطبيق الواتساب
```

---

### المشكلة 3: إشعارات الموردين معطلة

**الأعراض:**
- الإعدادات: `Enable Supplier Notifications` = غير مفعّل

**الحل:**
```
1. اذهب إلى: WhatsApp Settings
2. فعّل: Enable Supplier Notifications ✅
3. احفظ
```

---

### المشكلة 4: رقم الهاتف غير صحيح

**الأعراض:**
- الرسالة في Log: "No phone number found"
- أو الرقم بدون كود الدولة

**الحل:**
```
1. افتح المورد
2. أضف رقم الهاتف بالتنسيق الصحيح:
   Mobile No: 966501234567
3. احفظ
```

---

### المشكلة 5: الفاتورة غير معتمدة

**الأعراض:**
- حالة الفاتورة: Draft

**الحل:**
```
1. افتح فاتورة الشراء
2. اضغط Submit
3. سيتم إرسال الإشعار تلقائياً
```

---

### المشكلة 6: خطأ في الكود

**الأعراض:**
- رسالة في Error Log
- Status في Message Log = Failed

**الحل:**
```bash
# راجع سجل الأخطاء
cd /home/erpnext/frappe-bench
bench --site telal.erp.com.ly console

# ثم في Console:
frappe.get_list("Error Log", 
    filters={"method": ["like", "%whatsapp%"]}, 
    fields=["name", "error", "creation"],
    limit=5)
```

---

## 🧪 اختبار شامل

### خطوات الاختبار:

#### 1. تحقق من الخدمة
```bash
curl http://localhost:3000/health
```
**النتيجة المتوقعة:** `"whatsapp":"ready"`

#### 2. تحقق من الإعدادات
```sql
-- في bench console:
frappe.get_doc("WhatsApp Settings").as_dict()
```
**تحقق من:**
- `enabled = 1`
- `enable_supplier_notifications = 1`

#### 3. أنشئ مورد تجريبي
```
Supplier Name: مورد تجريبي
Mobile No: 966501234567 (رقمك)
```

#### 4. أنشئ فاتورة شراء تجريبية
```
Supplier: مورد تجريبي
Item: أي صنف
Qty: 1
Rate: 100
```

#### 5. اعتمد الفاتورة
```
Submit → يجب أن تصلك رسالة فوراً!
```

#### 6. تحقق من السجل
```
WhatsApp Message Log → آخر رسالة
```

---

## 📊 أوامر التشخيص

### 1. حالة الخدمة
```bash
sudo systemctl status whatsapp-service
sudo journalctl -u whatsapp-service -n 50
```

### 2. حالة الاتصال
```bash
curl http://localhost:3000/health
```

### 3. آخر الرسائل
```sql
-- في ERPNext:
SELECT * FROM `tabWhatsApp Message Log` 
WHERE notification_type = 'Purchase Invoice' 
ORDER BY creation DESC 
LIMIT 5;
```

### 4. آخر الأخطاء
```sql
SELECT * FROM `tabError Log` 
WHERE error LIKE '%whatsapp%' 
ORDER BY creation DESC 
LIMIT 5;
```

---

## 🆘 إذا لم تنجح جميع الحلول

### جمع معلومات التشخيص:

```bash
# 1. حالة الخدمة
sudo systemctl status whatsapp-service > /tmp/service_status.txt

# 2. السجلات
sudo journalctl -u whatsapp-service -n 100 > /tmp/service_logs.txt

# 3. حالة الاتصال
curl http://localhost:3000/health > /tmp/health_check.txt

# 4. آخر رسائل الواتساب
tail -100 /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp.log > /tmp/whatsapp_log.txt
```

ثم أرسل هذه الملفات للدعم الفني.

---

## ✅ قائمة التحقق النهائية

قبل إنشاء فاتورة شراء، تأكد من:

- [ ] خدمة الواتساب تعمل (`systemctl status whatsapp-service`)
- [ ] الواتساب متصل (`curl http://localhost:3000/health`)
- [ ] إشعارات الموردين مفعلة (`WhatsApp Settings`)
- [ ] المورد لديه رقم هاتف صحيح
- [ ] الفاتورة تم اعتمادها (Submit)
- [ ] لا توجد أخطاء في Error Log

---

**إذا كانت جميع النقاط صحيحة، يجب أن يصل الإشعار خلال 2-3 ثواني من اعتماد الفاتورة!** ✅
