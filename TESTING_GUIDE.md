# 🧪 دليل الاختبار الشامل

## ✅ تم إعادة تشغيل السيرفر

```bash
bench restart ✅
```

جميع التحديثات الآن نشطة!

---

## 🎯 خطوات الاختبار

### 1️⃣ اختبار DocType الجديد

#### الخطوة 1: فتح القائمة
```
ERPNext → Search → "WhatsApp Scheduled Report"
```

**المتوقع:** يجب أن ترى DocType جديد ✅

---

#### الخطوة 2: إنشاء تقرير تجريبي
```
New → املأ البيانات:

Report Name: Accounts Payable Summary
Frequency: Daily
Send Time: 09:00:00

Recipients:
- Add Row
- Recipient Type: Phone Number
- Phone Number: 966501234567 (رقمك)
- Recipient Name: اسمك

Filters: 
{}
(اتركها فارغة أو ضع {"company": "My Company"})

Message Template:
(اترك الافتراضي)

File Format: PDF
```

**المتوقع:** يتم الحفظ بدون أخطاء ✅

---

#### الخطوة 3: اختبار زر Send Now
```
Actions → Send Now → Yes
```

**المتوقع:**
- رسالة: "Sending WhatsApp Report..."
- بعد ثوانٍ: "Report sent successfully! Sent: 1, Failed: 0"
- تحديث Last Sent
- زيادة Total Sent

---

#### الخطوة 4: التحقق من الواتساب
```
افتح الواتساب على رقمك
```

**المتوقع:**
```
📊 Accounts Payable Summary

📅 التاريخ: 2025-11-26
📁 النوع: PDF

📌 ملخص الحسابات المستحقة الدفع

تم إنشاء التقرير بنجاح.

📎 [ملف PDF مرفق]
🔗 رابط التقرير: http://...
```

---

### 2️⃣ اختبار ملف PDF

#### التحقق من الملف:
```
1. افتح الملف المرفق في الواتساب
2. يجب أن يفتح PDF
3. يحتوي على:
   - عنوان التقرير
   - التاريخ
   - الفلاتر
   - جدول البيانات
```

**المتوقع:** PDF منسق بشكل جميل ✅

---

### 3️⃣ اختبار سجل الرسائل

```
ERPNext → WhatsApp Message Log
فلتر: Notification Type = Scheduled Report
```

**المتوقع:**
- رسالة جديدة
- Status = Sent
- Phone Number = رقمك
- Message = نص الرسالة
- Reference DocType = WhatsApp Scheduled Report

---

### 4️⃣ اختبار المؤشرات (Indicators)

```
افتح التقرير مرة أخرى
```

**المتوقع في أعلى الصفحة:**
- 🔵 Last Sent: 2025-11-26 22:44:00
- 🟢 Next: 2025-11-27 09:00:00
- 🟠 Total Sent: 1

---

### 5️⃣ اختبار زر Test Filters

```
Actions → Test Filters
```

**المتوقع:**
- نافذة منبثقة
- جدول بالفلاتر
- عرض جميع الحقول والقيم

---

### 6️⃣ اختبار إشعارات الموردين

#### إنشاء مورد جديد:
```
ERPNext → Supplier → New

Supplier Name: مورد تجريبي
Mobile No: 966501234567 (رقمك)
Save
```

**المتوقع:**
```
رسالة واتساب:
مرحباً مورد تجريبي! 👋

نشكرك على انضمامك كمورد لدينا.
نتطلع للتعاون معكم.

🏢 رقم المورد: SUP-00001
📦 مجموعة المورد: ...
```

---

#### إنشاء فاتورة شراء:
```
ERPNext → Purchase Invoice → New

Supplier: مورد تجريبي
Item: أي صنف
Qty: 1
Rate: 100
Submit
```

**المتوقع:**
```
رسالة واتساب:
عزيزنا مورد تجريبي،

تم إصدار فاتورة شراء جديدة:

📄 رقم الفاتورة: PINV-00001
📅 التاريخ: 2025-11-26
💰 المبلغ الإجمالي: 100 ريال
💳 المبلغ المستحق: 100 ريال
```

---

### 7️⃣ اختبار خدمة الواتساب

```bash
curl http://localhost:3000/health
```

**المتوقع:**
```json
{"status":"ok","whatsapp":"ready"}
```

---

## 📊 قائمة التحقق الكاملة

### DocType:
- [ ] WhatsApp Scheduled Report موجود
- [ ] يمكن إنشاء تقرير جديد
- [ ] زر Send Now يعمل
- [ ] زر Test Filters يعمل
- [ ] المؤشرات تظهر بشكل صحيح

### الإرسال:
- [ ] الرسالة تصل على الواتساب
- [ ] ملف PDF مرفق
- [ ] رابط التقرير يعمل
- [ ] التنسيق صحيح

### السجلات:
- [ ] WhatsApp Message Log يسجل الرسالة
- [ ] Notification Type = Scheduled Report
- [ ] Status = Sent
- [ ] لا توجد أخطاء في Error Log

### إشعارات الموردين:
- [ ] رسالة ترحيب عند إضافة مورد
- [ ] إشعار عند فاتورة شراء
- [ ] إشعار عند دفعة للمورد

### الخدمات:
- [ ] WhatsApp Service يعمل
- [ ] Scheduler مفعّل
- [ ] لا توجد أخطاء في السجلات

---

## 🔍 استكشاف المشاكل

### المشكلة 1: DocType غير موجود
```bash
# الحل
bench --site telal.erp.com.ly migrate
bench restart
```

### المشكلة 2: زر Send Now لا يعمل
```
# التحقق من
1. JavaScript file موجود
2. لا توجد أخطاء في Console
3. إعادة تحميل الصفحة (Ctrl+F5)
```

### المشكلة 3: لا يصل PDF
```
# التحقق من
1. Error Log
2. أذونات مجلد files
3. WhatsApp Service يعمل
```

### المشكلة 4: خطأ Notification Type
```
# تأكد من أن migrate تم تشغيله
bench --site telal.erp.com.ly migrate
```

---

## 📝 ملاحظات الاختبار

### سجل نتائجك:

```
التاريخ: 2025-11-26
الوقت: 22:44

✅ DocType يعمل
✅ Send Now يعمل
✅ الرسالة وصلت
✅ PDF مرفق
✅ إشعارات الموردين تعمل
✅ السجلات صحيحة

المشاكل المكتشفة:
- لا يوجد

التوصيات:
- كل شيء يعمل بشكل ممتاز!
```

---

## 🎉 النتيجة المتوقعة

إذا نجحت جميع الاختبارات:

### ✅ النظام جاهز للإنتاج!

يمكنك الآن:
1. إنشاء تقارير مجدولة من الواجهة
2. إرسال تقارير فورية بضغطة زر
3. استلام إشعارات الموردين تلقائياً
4. الحصول على ملفات PDF مرفقة
5. متابعة جميع الرسائل من السجلات

---

## 📚 المراجع

- `DOCTYPE_SCHEDULED_REPORTS_GUIDE.md` - دليل شامل
- `QUICK_START_DOCTYPE.md` - دليل سريع
- `PDF_REPORTS_FIXED.md` - دليل PDF
- `FIXED_SCHEDULED_REPORT.md` - إصلاح Notification Type

---

**ابدأ الاختبار الآن!** 🚀
