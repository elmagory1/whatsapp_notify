# 🧪 تعليمات الاختبار التالي

## ✅ تم إضافة Logging

تم إضافة سجلات تفصيلية لمعرفة ما يحدث بالضبط عند توليد التقرير.

---

## 🔍 اختبر الآن

### الخطوات:

```
1. افتح WhatsApp Scheduled Report
2. افتح التقرير الموجود
3. تأكد من File Format: XLSX
4. اضغط Send Now
5. انتظر قليلاً
```

---

## 📋 بعد الإرسال

### 1. تحقق من Error Log:

```
ERPNext → Error Log
ابحث عن: "Report Data Check"
```

**يجب أن ترى:**
```
Report data generated: True
Format: XLSX
Size: [حجم الملف بالبايتات]
```

### 2. تحقق من الملفات:

```bash
ls -lah /home/erpnext/frappe-bench/sites/telal.erp.com.ly/public/files/ | grep -i accounts | tail -3
```

**يجب أن ترى:**
```
Accounts_Payable_Summary_2025-11-26.xlsx  ← ملف Excel!
```

### 3. تحقق من الواتساب:

**يجب أن تصل رسالة مع ملف Excel مرفق!**

---

## 🔍 السيناريوهات المحتملة

### السيناريو 1: report_data = True, Size > 0
```
✅ التوليد نجح
✅ يجب أن يكون الملف .xlsx
✅ يجب أن يصل مرفقاً
```

**إذا لم يصل:**
- تحقق من WhatsApp Service logs
- تحقق من media_url في الطلب

---

### السيناريو 2: report_data = False أو Size = 0
```
❌ التوليد فشل
```

**السبب المحتمل:**
- خطأ في run() function
- التقرير لا يرجع بيانات
- مشكلة في الفلاتر

**الحل:**
- راجع Error Log للتفاصيل
- اختبر التقرير من الواجهة أولاً

---

### السيناريو 3: الملف .pdf بدلاً من .xlsx
```
❌ File Format لم يُطبق
```

**السبب:**
- التقرير القديم لم يُحدث
- Cache issue

**الحل:**
```
1. افتح التقرير
2. غيّر File Format إلى CSV ثم XLSX
3. Save
4. Ctrl+F5 (تحديث الصفحة)
5. Send Now
```

---

## 📊 معلومات إضافية

### حجم الملف المتوقع:

```
Excel (XLSX): عادة 5-50 KB
CSV: عادة 1-10 KB
PDF: عادة 20-200 KB
```

### الوقت المتوقع:

```
توليد Excel: 1-3 ثوان
حفظ الملف: < 1 ثانية
إرسال WhatsApp: 2-5 ثوان
───────────────────────────
المجموع: 3-9 ثوان
```

---

## 🆘 إذا لم يعمل

### أرسل لي:

1. **Error Log:**
```
ERPNext → Error Log → "Report Data Check"
انسخ المحتوى
```

2. **الملفات:**
```bash
ls -lah /home/erpnext/frappe-bench/sites/telal.erp.com.ly/public/files/ | grep -i accounts | tail -5
```

3. **WhatsApp Service Status:**
```bash
curl http://localhost:3000/health
```

---

## ✅ النتيجة المتوقعة

### في Error Log:
```
Report data generated: True
Format: XLSX  
Size: 15234 (مثال)
```

### في الملفات:
```
Accounts_Payable_Summary_2025-11-26.xlsx
```

### في الواتساب:
```
📊 Accounts Payable Summary
📅 التاريخ: 2025-11-26
📁 النوع: XLSX

📎 [ملف Excel مرفق] ← يجب أن يكون موجود!
🔗 رابط التقرير: http://...
```

---

**اختبر الآن وأخبرني بالنتيجة!** 🧪✅
