# 📊 نظام التقارير المجدولة عبر الواتساب

## 🎉 تم إضافة DocType جديد!

الآن يمكنك إدارة التقارير المجدولة بشكل كامل من الواجهة - **بدون كتابة كود!**

---

## ✨ ما الجديد؟

### DocType: WhatsApp Scheduled Report

نظام كامل لإدارة التقارير المجدولة يتضمن:

1. ✅ **اختيار التقرير** - من قائمة جميع التقارير
2. ✅ **تحديد التكرار** - يومي، أسبوعي، شهري
3. ✅ **إضافة مستلمين** - أرقام أو مستخدمين
4. ✅ **تخصيص الفلاتر** - بصيغة JSON
5. ✅ **تخصيص الرسالة** - بالكامل
6. ✅ **اختيار نوع الملف** - PDF, Excel, HTML, CSV
7. ✅ **اختيار الترويسة** - من النظام
8. ✅ **إرسال فوري** - بضغطة زر
9. ✅ **متابعة الحالة** - إحصائيات كاملة
10. ✅ **سهل التعديل** - من الواجهة مباشرة

---

## 🚀 البدء السريع (3 دقائق)

### 1. افتح القائمة
```
ERPNext → WhatsApp Scheduled Report → New
```

### 2. املأ البيانات
```
Report Name: Accounts Payable Summary
Frequency: Daily
Send Time: 09:00:00
Recipients: 966501234567
```

### 3. احفظ واختبر
```
Save → Send Now
```

**انتهى!** ✅

---

## 📋 الحقول الرئيسية

### معلومات أساسية:
- **Enabled**: تفعيل/تعطيل
- **Report Name**: اسم التقرير
- **Frequency**: Daily / Weekly / Monthly
- **Send Time**: وقت الإرسال (24 ساعة)

### الفلاتر:
```json
{
  "company": "My Company",
  "from_date": "2024-11-01",
  "to_date": "2024-11-26"
}
```

### المستلمون:
| Type | Value | Name |
|------|-------|------|
| Phone Number | 966501234567 | محمد |
| User | user@company.com | أحمد |

### إعدادات الرسالة:
- **Message Template**: نص الرسالة
- **File Format**: PDF / Excel / HTML / CSV
- **Letter Head**: ترويسة من النظام

### الحالة (تلقائي):
- **Last Sent**: آخر إرسال
- **Next Scheduled**: الموعد التالي
- **Total Sent**: عدد الرسائل
- **Last Error**: آخر خطأ

---

## 🎯 أمثلة جاهزة

### تقرير يومي للحسابات المستحقة
```
Report: Accounts Payable Summary
Frequency: Daily
Time: 09:00
Filters: {"company": "My Company"}
Recipients: 966501234567, 966507654321
Format: PDF
```

### تقرير أسبوعي للمبيعات
```
Report: Sales Analytics
Frequency: Weekly
Time: 09:00
Filters: {"range": "Weekly"}
Recipients: User: sales.manager@company.com
Format: Excel
```

### تقرير شهري للمخزون
```
Report: Stock Balance
Frequency: Monthly
Time: 08:00
Filters: {}
Recipients: 966501234567
Format: PDF
Letter Head: Warehouse Letter Head
```

---

## 📚 الأدلة المتوفرة

### 1. **QUICK_START_DOCTYPE.md**
دليل سريع - 5 دقائق

### 2. **DOCTYPE_SCHEDULED_REPORTS_GUIDE.md**
دليل شامل - كل التفاصيل

### 3. **COMPARISON_OLD_VS_NEW.md**
مقارنة الطريقة القديمة والجديدة

### 4. **SCHEDULED_REPORTS_GUIDE.md**
الطريقة القديمة (من الكود) - للمرجع

### 5. **QUICK_REPORT_EXAMPLES.md**
أمثلة عملية متنوعة

---

## 🔧 المتطلبات

### 1. خدمة الواتساب تعمل
```bash
curl http://localhost:3000/health
# يجب أن ترى: "whatsapp":"ready"
```

### 2. Scheduler مفعّل
```bash
bench --site telal.erp.com.ly enable-scheduler
```

### 3. الإعدادات
```
WhatsApp Settings:
- ✅ Enabled
- ✅ Enable Manager Reports
```

---

## 📊 التقارير المتاحة

### المحاسبة:
- Accounts Payable Summary
- Accounts Receivable Summary
- General Ledger
- Trial Balance
- Profit and Loss Statement
- Balance Sheet

### المبيعات:
- Sales Analytics
- Sales Register
- Item-wise Sales Register

### المشتريات:
- Purchase Analytics
- Purchase Register

### المخزون:
- Stock Balance
- Stock Ledger
- Stock Summary

**وأي تقرير آخر في ERPNext!**

---

## 🎨 تخصيص الرسالة

### المتغيرات المتاحة:
- `{report_name}` - اسم التقرير
- `{date}` - تاريخ اليوم
- `{format}` - نوع الملف
- `{summary}` - ملخص تلقائي

### مثال:
```
📊 *{report_name}*

📅 التاريخ: {date}
🏢 الشركة: My Company
📁 النوع: {format}

{summary}

✅ تم إنشاء التقرير بنجاح.

للاستفسارات: 0501234567
```

---

## 🔍 استكشاف الأخطاء

### لم يتم الإرسال؟
1. ✅ Enabled = Yes
2. ✅ Next Scheduled <= الآن
3. ✅ Recipients موجودون
4. ✅ WhatsApp Service يعمل
5. ✅ Scheduler مفعّل

### خطأ في الفلاتر؟
- تحقق من صيغة JSON
- استخدم محرر JSON للتحقق
- راجع الأمثلة

### رقم خاطئ؟
- يبدأ بـ 966
- بدون مسافات أو رموز
- مثال: `966501234567`

---

## 📈 الإحصائيات

### عرض التقارير:
```
ERPNext → WhatsApp Scheduled Report → List View
```

### فلترة:
- Enabled = Yes
- Frequency = Daily
- Report Name = "Sales*"

### الإحصائيات:
- Total Sent
- Last Sent
- Last Error

---

## 🎯 أفضل الممارسات

1. ✅ استخدم **User** بدلاً من Phone Number
2. ✅ اترك الفلاتر الافتراضية (from_date/to_date)
3. ✅ خصص الرسالة لكل تقرير
4. ✅ اختبر بـ **Send Now** قبل الجدولة
5. ✅ راقب **Last Sent** و **Last Error**

---

## 🆕 الميزات القادمة

- [ ] دعم Role في المستلمين
- [ ] جدولة مخصصة (Custom)
- [ ] إرسال ملفات مرفقة
- [ ] تقارير متعددة في رسالة واحدة
- [ ] إشعارات عند الفشل

---

## 🤝 المساهمة

لديك اقتراح؟ وجدت مشكلة؟

افتح Issue في GitHub أو تواصل معنا!

---

## 📞 الدعم

### التوثيق:
- `DOCTYPE_SCHEDULED_REPORTS_GUIDE.md`
- `QUICK_START_DOCTYPE.md`

### الأمثلة:
- `QUICK_REPORT_EXAMPLES.md`
- `COMPARISON_OLD_VS_NEW.md`

### المجتمع:
- ERPNext Forum
- GitHub Issues

---

## ✅ الخلاصة

### ما تحتاجه:
1. اسم التقرير
2. التكرار
3. رقم الهاتف

**3 حقول فقط وأنت جاهز!** 🚀

---

## 🎉 ابدأ الآن!

```
ERPNext → WhatsApp Scheduled Report → New
```

**أنشئ تقريرك الأول في 3 دقائق!** 📊📱

---

**نظام التقارير المجدولة - سهل، سريع، فعّال!** ✨
