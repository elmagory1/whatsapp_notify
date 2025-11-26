# 🚀 دليل سريع - إنشاء تقرير مجدول (5 دقائق)

## ✨ الطريقة الجديدة السهلة!

لا حاجة لكتابة كود - كل شيء من الواجهة!

---

## 📋 الخطوات (5 دقائق)

### 1️⃣ افتح القائمة
```
ERPNext → Search → "WhatsApp Scheduled Report" → New
```

---

### 2️⃣ املأ البيانات الأساسية

| الحقل | القيمة |
|-------|--------|
| **Enabled** | ✅ |
| **Report Name** | Accounts Payable Summary |
| **Frequency** | Daily |
| **Send Time** | 09:00:00 |

---

### 3️⃣ أضف الفلاتر (اختياري)

```json
{
  "company": "My Company"
}
```

**أو اتركها فارغة** `{}` لاستخدام القيم الافتراضية

---

### 4️⃣ أضف المستلمين

اضغط **Add Row**:

| Recipient Type | Phone Number | Recipient Name |
|----------------|--------------|----------------|
| Phone Number | 966501234567 | محمد المدير |

**أو استخدم User:**

| Recipient Type | User | Recipient Name |
|----------------|------|----------------|
| User | user@company.com | (تلقائي) |

---

### 5️⃣ خصص الرسالة (اختياري)

```
📊 *{report_name}*

📅 التاريخ: {date}
💼 الشركة: My Company

{summary}

✅ تم إنشاء التقرير بنجاح.
```

**أو اترك الافتراضي**

---

### 6️⃣ اختر نوع الملف

- ✅ PDF (افتراضي)
- Excel
- HTML
- CSV

---

### 7️⃣ احفظ

اضغط **Save** ✅

---

### 8️⃣ اختبر الآن!

اضغط **Send Now** في أعلى الصفحة

**يجب أن تصلك رسالة خلال ثوانٍ!** 📱

---

## 🎯 أمثلة جاهزة

### مثال 1: تقرير يومي بسيط

```
Report: Accounts Payable Summary
Frequency: Daily
Time: 09:00
Filters: {}
Recipients: 966501234567
```

**احفظ → Send Now → انتهى!** ✅

---

### مثال 2: تقرير أسبوعي للمبيعات

```
Report: Sales Analytics
Frequency: Weekly
Time: 09:00
Filters: {"company": "My Company"}
Recipients: 
  - User: sales.manager@company.com
  - User: ceo@company.com
```

---

### مثال 3: تقرير شهري للمخزون

```
Report: Stock Balance
Frequency: Monthly
Time: 08:00
Filters: {}
Recipients: 966501234567
Format: Excel
```

---

## ✅ قائمة التحقق

قبل الحفظ:

- [ ] Report Name محدد
- [ ] Frequency محدد
- [ ] Recipients مضافون
- [ ] Enabled = ✅

---

## 🔍 التحقق من الإرسال

### 1. حالة التقرير:
```
افتح التقرير → تحقق من:
- Last Sent (آخر إرسال)
- Total Sent (عدد الرسائل)
- Last Error (الأخطاء)
```

### 2. سجل الرسائل:
```
ERPNext → WhatsApp Message Log
فلتر: Notification Type = Scheduled Report
```

---

## 🆘 حل المشاكل

### لم تصل الرسالة؟

1. ✅ تحقق من Enabled
2. ✅ تحقق من رقم الهاتف (يبدأ بـ 966)
3. ✅ تحقق من خدمة الواتساب:
```bash
curl http://localhost:3000/health
```

---

## 🎉 الخلاصة

### ما تحتاجه فقط:

1. اسم التقرير
2. التكرار (يومي/أسبوعي/شهري)
3. رقم الهاتف

**3 حقول فقط وأنت جاهز!** 🚀

---

## 📚 المزيد من المعلومات

راجع الدليل الشامل:
```
DOCTYPE_SCHEDULED_REPORTS_GUIDE.md
```

---

**ابدأ الآن - أنشئ تقريرك الأول!** 📊
