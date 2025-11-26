# 📊 دليل إدارة التقارير المجدولة - DocType الجديد

## 🎉 ميزة جديدة!

تم إضافة **DocType جديد** لإدارة التقارير المجدولة بشكل سهل وبصري من الواجهة!

---

## ✨ المميزات

### ما يمكنك فعله الآن:

1. ✅ **إنشاء تقرير مجدول** من الواجهة مباشرة
2. ✅ **اختيار التقرير** من قائمة جميع التقارير
3. ✅ **تحديد الفلاتر** بصيغة JSON
4. ✅ **إضافة مستلمين** (أرقام أو مستخدمين)
5. ✅ **تحديد التكرار** (يومي، أسبوعي، شهري)
6. ✅ **تخصيص الرسالة** بالكامل
7. ✅ **اختيار نوع الملف** (PDF, Excel, HTML, CSV)
8. ✅ **اختيار الترويسة** من النظام
9. ✅ **إرسال فوري** بضغطة زر
10. ✅ **متابعة الحالة** (آخر إرسال، عدد الرسائل، الأخطاء)

---

## 🚀 كيفية الاستخدام

### الخطوة 1: فتح القائمة

```
ERPNext → WhatsApp Scheduled Report → New
```

---

### الخطوة 2: ملء البيانات

#### القسم الأول: معلومات أساسية

| الحقل | الوصف | مثال |
|-------|-------|------|
| **Enabled** | تفعيل/تعطيل التقرير | ✅ |
| **Report Name** | اسم التقرير | Accounts Payable Summary |
| **Frequency** | التكرار | Daily / Weekly / Monthly |
| **Send Time** | وقت الإرسال | 09:00:00 |

---

#### القسم الثاني: فلاتر التقرير

```json
{
  "company": "My Company",
  "from_date": "2024-11-01",
  "to_date": "2024-11-26",
  "ageing_based_on": "Posting Date"
}
```

**نصيحة:** اترك `from_date` و `to_date` فارغين لاستخدام القيم التلقائية:
- يومي: آخر يوم
- أسبوعي: آخر 7 أيام
- شهري: آخر 30 يوم

---

#### القسم الثالث: المستلمون

اضغط **Add Row** وأضف:

| Recipient Type | User / Phone Number | Recipient Name | Company |
|----------------|---------------------|----------------|---------|
| Phone Number | 966501234567 | محمد المدير | My Company |
| User | user@example.com | أحمد المحاسب | My Company |

**أنواع المستلمين:**
- **Phone Number**: رقم مباشر
- **User**: مستخدم من النظام (يأخذ رقمه تلقائياً)
- **Role**: جميع المستخدمين بدور معين (قريباً)

---

#### القسم الرابع: إعدادات الرسالة

**Message Template:**
```
📊 *{report_name}*

📅 التاريخ: {date}
🏢 الشركة: My Company
📁 النوع: {format}

{summary}

✅ تم إنشاء التقرير بنجاح.

للاستفسارات: 0501234567
```

**المتغيرات المتاحة:**
- `{report_name}` - اسم التقرير
- `{date}` - تاريخ اليوم
- `{format}` - نوع الملف
- `{summary}` - ملخص تلقائي

**File Format:**
- PDF (افتراضي)
- Excel
- HTML
- CSV

**Letter Head:**
- اختر ترويسة من النظام (اختياري)

---

### الخطوة 3: الحفظ

اضغط **Save** ✅

---

### الخطوة 4: الإرسال

#### إرسال فوري:
اضغط زر **Send Now** في أعلى الصفحة

#### إرسال تلقائي:
سيتم الإرسال تلقائياً حسب الجدول المحدد

---

## 📋 أمثلة عملية

### مثال 1: تقرير يومي للحسابات المستحقة

```
Report Name: Accounts Payable Summary
Frequency: Daily
Send Time: 09:00:00

Filters:
{
  "company": "My Company",
  "ageing_based_on": "Posting Date"
}

Recipients:
- Phone: 966501234567 (المدير المالي)
- Phone: 966507654321 (المحاسب)

Message:
📊 *الحسابات المستحقة الدفع*

📅 {date}
💰 ملخص يومي

{summary}

File Format: PDF
Letter Head: Company Letter Head
```

---

### مثال 2: تقرير أسبوعي للمبيعات

```
Report Name: Sales Analytics
Frequency: Weekly
Send Time: 09:00:00

Filters:
{
  "company": "My Company",
  "range": "Weekly"
}

Recipients:
- User: sales.manager@company.com
- User: ceo@company.com

Message:
📊 *تحليل المبيعات الأسبوعي*

📅 الأسبوع المنتهي في {date}
📈 ملخص الأداء

{summary}

File Format: Excel
```

---

### مثال 3: تقرير شهري للمخزون

```
Report Name: Stock Balance
Frequency: Monthly
Send Time: 08:00:00

Filters:
{
  "company": "My Company"
}

Recipients:
- Phone: 966501234567 (مدير المخزون)

Message:
📊 *رصيد المخزون الشهري*

📅 {date}
📦 ملخص المخزون

{summary}

File Format: PDF
Letter Head: Warehouse Letter Head
```

---

## 🎯 التكرار المتاح

### Daily (يومي)
- يرسل كل يوم في الوقت المحدد
- الفلاتر الافتراضية: آخر يوم

### Weekly (أسبوعي)
- يرسل كل أسبوع (يوم الاثنين)
- الفلاتر الافتراضية: آخر 7 أيام

### Monthly (شهري)
- يرسل كل شهر (أول يوم من الشهر)
- الفلاتر الافتراضية: آخر 30 يوم

### Custom (مخصص)
- يمكنك التحكم بالجدولة من الكود
- للمستخدمين المتقدمين

---

## 📊 متابعة الحالة

### الحقول التلقائية:

| الحقل | الوصف |
|-------|-------|
| **Last Sent** | آخر مرة تم الإرسال |
| **Next Scheduled** | الموعد التالي للإرسال |
| **Total Sent** | إجمالي عدد الرسائل المرسلة |
| **Last Error** | آخر خطأ (إن وجد) |

---

## 🔧 إعدادات متقدمة

### تخصيص الفلاتر حسب المستلم

يمكنك إضافة **Company** لكل مستلم، وسيتم تطبيق الفلتر تلقائياً:

```
Recipient 1:
- Phone: 966501234567
- Company: Company A

Recipient 2:
- Phone: 966507654321
- Company: Company B
```

كل مستلم سيحصل على تقرير شركته فقط!

---

### استخدام User بدلاً من Phone Number

```
Recipient Type: User
User: ahmed@company.com
```

**الفوائد:**
- ✅ يأخذ الرقم تلقائياً من ملف المستخدم
- ✅ يأخذ الاسم تلقائياً
- ✅ يأخذ الشركة الافتراضية تلقائياً
- ✅ سهل التحديث (غيّر رقم المستخدم مرة واحدة)

---

## 🧪 الاختبار

### 1. إنشاء تقرير تجريبي:

```
Report Name: Accounts Payable Summary
Frequency: Daily
Send Time: 09:00:00
Filters: {} (فارغ)
Recipients: رقمك
Message: (افتراضي)
File Format: PDF
```

### 2. إرسال فوري:

اضغط **Send Now**

### 3. التحقق:

- ✅ يجب أن تصلك رسالة خلال ثوانٍ
- ✅ تحقق من WhatsApp Message Log
- ✅ تحقق من حقل **Last Sent**

---

## 📱 القوائم والتقارير

### عرض جميع التقارير المجدولة:

```
ERPNext → WhatsApp Scheduled Report → List View
```

### فلترة:
- ✅ Enabled = Yes (المفعلة فقط)
- ✅ Frequency = Daily (اليومية فقط)
- ✅ Report Name = "Sales*" (تقارير المبيعات)

---

## 🔍 استكشاف الأخطاء

### المشكلة: لم يتم الإرسال

**التحقق:**
1. Enabled = ✅
2. Next Scheduled <= الآن
3. Recipients موجودون
4. WhatsApp Service يعمل
5. Scheduler مفعّل

**الحل:**
```bash
# تفعيل scheduler
bench --site telal.erp.com.ly enable-scheduler

# تشغيل يدوي
bench --site telal.erp.com.ly console

from whatsapp_notify.whatsapp_notify.doctype.whatsapp_scheduled_report.whatsapp_scheduled_report import send_scheduled_reports
send_scheduled_reports()
```

---

### المشكلة: خطأ في الفلاتر

**التحقق:**
- الفلاتر بصيغة JSON صحيحة
- الأقواس والفواصل صحيحة
- الأسماء مطابقة للتقرير

**مثال صحيح:**
```json
{
  "company": "My Company",
  "from_date": "2024-11-01"
}
```

**مثال خاطئ:**
```json
{
  company: My Company  ❌ (بدون علامات تنصيص)
  from_date: 2024-11-01  ❌ (بدون فاصلة)
}
```

---

### المشكلة: رقم الهاتف خاطئ

**التحقق:**
- الرقم يبدأ بـ 966
- لا يوجد مسافات أو رموز
- الرقم صحيح ومفعّل على الواتساب

**صحيح:** `966501234567`
**خاطئ:** `+966 50 123 4567` أو `0501234567`

---

## 🎯 أفضل الممارسات

### 1. استخدم User بدلاً من Phone Number
```
✅ Recipient Type: User
❌ Recipient Type: Phone Number
```

### 2. اترك الفلاتر الافتراضية
```
✅ Filters: {} أو لا تضع from_date/to_date
❌ Filters: {"from_date": "2024-01-01"} (تاريخ ثابت)
```

### 3. خصص الرسالة
```
✅ رسالة واضحة ومفيدة
❌ الرسالة الافتراضية فقط
```

### 4. اختبر أولاً
```
✅ Send Now قبل الجدولة
❌ جدولة مباشرة بدون اختبار
```

### 5. راقب الحالة
```
✅ تحقق من Last Sent و Last Error
❌ جدولة ونسيان
```

---

## 📊 الإحصائيات

### عرض إحصائيات التقارير:

```sql
-- في Report Builder
SELECT 
  report_name,
  frequency,
  total_sent,
  last_sent,
  enabled
FROM `tabWhatsApp Scheduled Report`
ORDER BY total_sent DESC
```

---

## 🆕 ما الجديد؟

### مقارنة: قبل وبعد

#### قبل (الطريقة القديمة):
```python
# يجب كتابة كود Python
def send_daily_report():
    send_scheduled_report(
        report_name="...",
        phone_number="...",
        filters={...}
    )

# يجب تعديل hooks.py
scheduler_events = {
    "daily": ["..."]
}

# يجب إعادة تشغيل النظام
bench restart
```

#### بعد (الطريقة الجديدة):
```
1. افتح WhatsApp Scheduled Report
2. اضغط New
3. املأ النموذج
4. احفظ
5. انتهى! ✅
```

---

## ✅ الخلاصة

### الآن يمكنك:

1. ✅ **إنشاء تقارير مجدولة** من الواجهة
2. ✅ **تخصيص كل شيء** (التقرير، الفلاتر، المستلمين، الرسالة)
3. ✅ **إرسال فوري** بضغطة زر
4. ✅ **متابعة الحالة** والإحصائيات
5. ✅ **بدون كتابة كود** أو تعديل ملفات

---

## 🚀 ابدأ الآن!

```
ERPNext → WhatsApp Scheduled Report → New
```

**أنشئ تقريرك الأول في 5 دقائق!** 📊📱
