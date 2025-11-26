# 📎 إصلاح إرفاق الملفات

## ❌ المشكلة

الرسالة تصل لكن **بدون ملف PDF مرفق**.

---

## 🔍 السبب

كانت الدالة تمرر `file_path` (مسار محلي) بينما API يتوقع `file_url` (رابط URL).

---

## ✅ الحل

تم تحسين دالة `send_message_with_file` لتقوم بـ:

### 1. تحويل المسار إلى URL
```python
file_path → file_url
/path/to/file.pdf → http://site.com/files/file.pdf
```

### 2. نسخ الملف إلى مجلد public
```python
# من
/private/files/Report.pdf

# إلى
/public/files/Report.pdf
```

### 3. إرسال URL للملف
```python
send_file(
    phone=phone,
    message=message,
    file_url="http://site.com/files/Report.pdf",
    filename="Report.pdf"
)
```

---

## 🔄 الآن يجب أن يعمل!

### اختبر مرة أخرى:

```
1. افتح WhatsApp Scheduled Report
2. افتح تقرير موجود
3. اضغط Send Now
4. تحقق من الواتساب
```

**المتوقع:**
```
📊 Accounts Payable Summary
📅 التاريخ: 2025-11-26
📁 النوع: PDF

📌 ملخص الحسابات المستحقة الدفع

تم إنشاء التقرير بنجاح.

📎 [ملف PDF مرفق] ← يجب أن يظهر الآن!
🔗 رابط التقرير: http://...
```

---

## 📋 التدفق الكامل

### 1. توليد PDF
```python
generate_report()
→ ينشئ HTML
→ يحوله إلى PDF
→ يحفظه في /private/files/
→ يرجع file_path
```

### 2. نسخ إلى Public
```python
send_message_with_file()
→ ينسخ من /private/ إلى /public/
→ ينشئ file_url
```

### 3. إرسال عبر API
```python
send_file()
→ يرسل file_url إلى WhatsApp Service
→ WhatsApp Service يحمل الملف
→ يرفقه مع الرسالة
```

---

## 🔍 التحقق

### 1. تحقق من الملف في public:
```bash
ls -la /home/erpnext/frappe-bench/sites/telal.erp.com.ly/public/files/
```

يجب أن ترى: `Accounts_Payable_Summary_2025-11-26.pdf`

### 2. تحقق من URL:
```
http://telal.erp.com.ly/files/Accounts_Payable_Summary_2025-11-26.pdf
```

يجب أن يفتح الملف في المتصفح

### 3. تحقق من السجلات:
```
ERPNext → Error Log
ابحث عن: "Send File Error"
```

يجب ألا توجد أخطاء

---

## 🆘 إذا لم يعمل

### تحقق من الأذونات:
```bash
# تحقق من مجلد public
ls -la /home/erpnext/frappe-bench/sites/telal.erp.com.ly/public/files/

# إصلاح الأذونات إذا لزم الأمر
chmod 755 /home/erpnext/frappe-bench/sites/telal.erp.com.ly/public/files/
chown -R erpnext:erpnext /home/erpnext/frappe-bench/sites/telal.erp.com.ly/public/files/
```

### تحقق من WhatsApp Service:
```bash
curl http://localhost:3000/health
```

### راجع Error Log:
```
ERPNext → Error Log
فلتر: "WhatsApp Send File"
```

---

## ✅ الخلاصة

**التحسين:**
- ✅ تحويل file_path إلى file_url
- ✅ نسخ الملف إلى مجلد public
- ✅ إرسال URL بدلاً من المسار
- ✅ معالجة الأخطاء بشكل أفضل

**النتيجة:**
- ✅ الرسالة تصل
- ✅ ملف PDF مرفق
- ✅ يمكن فتح الملف مباشرة

---

**جرب الآن - يجب أن يصل الملف!** 📎✅
