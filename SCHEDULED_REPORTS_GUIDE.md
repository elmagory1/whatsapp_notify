# 📊 دليل إرسال التقارير المجدولة عبر الواتساب

## 🎯 الميزات

يمكنك الآن إرسال أي تقرير من ERPNext عبر الواتساب:
- ✅ **يومياً** - مثل: Accounts Payable Summary
- ✅ **أسبوعياً** - مثل: Sales Analytics, Accounts Receivable
- ✅ **شهرياً** - حسب الحاجة
- ✅ **فوري** - إرسال تقرير الآن

---

## 🚀 الإعداد السريع

### الخطوة 1: تفعيل التقارير المجدولة

```
ERPNext → WhatsApp Settings
```

تأكد من:
- ✅ **Enabled** مفعّل
- ✅ **Enable Manager Reports** مفعّل

---

### الخطوة 2: إضافة رقم الهاتف للمستخدم

```
User → Mobile No → 966501234567
```

---

### الخطوة 3: تفعيل Scheduler

```bash
# تأكد من أن scheduler يعمل
bench --site telal.erp.com.ly enable-scheduler
```

---

## 📋 التقارير المجدولة الافتراضية

### 1. يومياً (كل يوم الساعة 9 صباحاً)

#### 📊 Accounts Payable Summary
```python
# يرسل تلقائياً إلى:
- Accounts Manager
- Finance Manager
```

**محتوى التقرير:**
- الحسابات المستحقة الدفع
- آخر 30 يوم
- حسب المورد

---

### 2. أسبوعياً (كل اثنين الساعة 9 صباحاً)

#### 📊 Accounts Receivable Summary
```python
# يرسل تلقائياً إلى:
- Accounts Manager
- Sales Manager
```

**محتوى التقرير:**
- الحسابات المستحقة القبض
- آخر 7 أيام
- حسب العميل

---

#### 📊 Sales Analytics
```python
# يرسل تلقائياً إلى:
- Sales Manager
- CEO
```

**محتوى التقرير:**
- تحليل المبيعات
- آخر 7 أيام
- حسب الصنف والعميل

---

## 🔧 تخصيص التقارير

### إضافة تقرير جديد

#### 1. عدّل ملف `report_scheduler.py`:

```python
def send_daily_my_custom_report():
    """إرسال تقريري المخصص يومياً"""
    try:
        settings = frappe.get_single("WhatsApp Settings")
        
        if not settings.enabled:
            return
        
        # إرسال التقرير
        send_scheduled_report(
            report_name="اسم التقرير",  # مثل: "Stock Balance"
            phone_number="966501234567",  # رقم المستلم
            filters={
                "company": "شركتي",
                "from_date": add_days(today(), -30),
                "to_date": today()
            }
        )
        
    except Exception as e:
        frappe.log_error(f"Custom Report Error: {str(e)}", "Report Scheduler")
```

#### 2. أضف الوظيفة إلى `hooks.py`:

```python
scheduler_events = {
    "daily": [
        "whatsapp_notify.report_scheduler.send_daily_my_custom_report"
    ]
}
```

---

## 📱 إرسال تقرير فوري

### من Python Console:

```python
# افتح console
bench --site telal.erp.com.ly console

# أرسل تقرير
from whatsapp_notify.report_scheduler import send_scheduled_report

send_scheduled_report(
    report_name="Accounts Payable Summary",
    phone_number="966501234567",
    filters={
        "company": "شركتي",
        "from_date": "2024-01-01",
        "to_date": "2024-11-26"
    }
)
```

---

### من API:

```python
import requests

response = requests.post(
    "https://your-site.com/api/method/whatsapp_notify.report_scheduler.send_report_now",
    json={
        "report_name": "Accounts Payable Summary",
        "phone_number": "966501234567",
        "filters": {
            "company": "شركتي",
            "from_date": "2024-01-01",
            "to_date": "2024-11-26"
        }
    },
    headers={
        "Authorization": "token YOUR_API_KEY:YOUR_API_SECRET"
    }
)
```

---

## 🎨 تخصيص الرسالة

### تعديل نص الرسالة:

عدّل دالة `send_scheduled_report` في `report_scheduler.py`:

```python
# إعداد الرسالة
message = f"""📊 *{report_name}*

📅 التاريخ: {today()}
🏢 الشركة: {filters.get('company', 'الكل')}
📁 الفترة: من {filters.get('from_date')} إلى {filters.get('to_date')}

{get_report_summary(report_name, filters)}

✅ تم إنشاء التقرير بنجاح.

للاستفسارات: 0501234567"""
```

---

## 📊 التقارير المتاحة

### تقارير المحاسبة:
- ✅ Accounts Payable Summary
- ✅ Accounts Receivable Summary
- ✅ General Ledger
- ✅ Trial Balance
- ✅ Profit and Loss Statement
- ✅ Balance Sheet

### تقارير المبيعات:
- ✅ Sales Analytics
- ✅ Sales Register
- ✅ Item-wise Sales Register
- ✅ Customer-wise Sales Register

### تقارير المشتريات:
- ✅ Purchase Analytics
- ✅ Purchase Register
- ✅ Supplier-wise Purchase Register

### تقارير المخزون:
- ✅ Stock Balance
- ✅ Stock Ledger
- ✅ Stock Summary

---

## ⏰ جدولة مخصصة

### كل ساعة:
```python
scheduler_events = {
    "hourly": [
        "whatsapp_notify.report_scheduler.send_hourly_report"
    ]
}
```

### كل 6 ساعات:
```python
scheduler_events = {
    "hourly": [
        "whatsapp_notify.report_scheduler.send_report_every_6_hours"
    ]
}

# في الدالة:
def send_report_every_6_hours():
    from frappe.utils import now_datetime
    hour = now_datetime().hour
    if hour % 6 == 0:  # كل 6 ساعات
        send_scheduled_report(...)
```

### شهرياً (أول يوم من الشهر):
```python
scheduler_events = {
    "daily": [
        "whatsapp_notify.report_scheduler.send_monthly_report"
    ]
}

# في الدالة:
def send_monthly_report():
    from frappe.utils import today, getdate
    if getdate(today()).day == 1:  # أول يوم من الشهر
        send_scheduled_report(...)
```

---

## 👥 إدارة المستلمين

### الطريقة 1: حسب دور المستخدم (Role)

```python
def get_report_recipients(report_name):
    """الحصول على المستلمين حسب الدور"""
    
    # للمحاسبة
    if "Accounts" in report_name:
        role = "Accounts Manager"
    # للمبيعات
    elif "Sales" in report_name:
        role = "Sales Manager"
    # للمشتريات
    elif "Purchase" in report_name:
        role = "Purchase Manager"
    else:
        role = "System Manager"
    
    # الحصول على المستخدمين
    users = frappe.get_all(
        "Has Role",
        filters={"role": role, "parenttype": "User"},
        fields=["parent"]
    )
    
    recipients = []
    for user in users:
        user_doc = frappe.get_doc("User", user.parent)
        if user_doc.enabled and user_doc.mobile_no:
            recipients.append({
                "phone": user_doc.mobile_no,
                "name": user_doc.full_name,
                "company": frappe.defaults.get_user_default("company", user.parent)
            })
    
    return recipients
```

---

### الطريقة 2: قائمة ثابتة

```python
def get_report_recipients(report_name):
    """قائمة ثابتة من المستلمين"""
    
    recipients = [
        {
            "phone": "966501234567",
            "name": "محمد المدير",
            "company": "شركتي"
        },
        {
            "phone": "966507654321",
            "name": "أحمد المحاسب",
            "company": "شركتي"
        }
    ]
    
    return recipients
```

---

## 🔍 استكشاف الأخطاء

### التحقق من السجلات:

```
ERPNext → Error Log
```

فلتر: `Report Scheduler`

---

### التحقق من Scheduler:

```bash
# التحقق من حالة scheduler
bench --site telal.erp.com.ly doctor

# عرض الوظائف المجدولة
bench --site telal.erp.com.ly show-pending-jobs

# تشغيل وظيفة يدوياً
bench --site telal.erp.com.ly execute whatsapp_notify.report_scheduler.send_daily_accounts_payable
```

---

### التحقق من الرسائل المرسلة:

```
ERPNext → WhatsApp Message Log
```

فلتر: `Notification Type = Scheduled Report`

---

## 📝 أمثلة عملية

### مثال 1: تقرير يومي للحسابات المستحقة

```python
# في report_scheduler.py
def send_daily_payables():
    send_scheduled_report(
        report_name="Accounts Payable Summary",
        phone_number="966501234567",
        filters={
            "company": "My Company",
            "report_date": today(),
            "ageing_based_on": "Posting Date"
        }
    )

# في hooks.py
scheduler_events = {
    "daily": ["whatsapp_notify.report_scheduler.send_daily_payables"]
}
```

---

### مثال 2: تقرير أسبوعي للمبيعات

```python
# في report_scheduler.py
def send_weekly_sales():
    send_scheduled_report(
        report_name="Sales Analytics",
        phone_number="966501234567",
        filters={
            "company": "My Company",
            "from_date": add_days(today(), -7),
            "to_date": today(),
            "range": "Weekly"
        }
    )

# في hooks.py
scheduler_events = {
    "weekly": ["whatsapp_notify.report_scheduler.send_weekly_sales"]
}
```

---

### مثال 3: تقرير شهري للمخزون

```python
# في report_scheduler.py
def send_monthly_stock():
    from frappe.utils import getdate
    
    # فقط في أول يوم من الشهر
    if getdate(today()).day == 1:
        send_scheduled_report(
            report_name="Stock Balance",
            phone_number="966501234567",
            filters={
                "company": "My Company",
                "from_date": add_days(today(), -30),
                "to_date": today()
            }
        )

# في hooks.py
scheduler_events = {
    "daily": ["whatsapp_notify.report_scheduler.send_monthly_stock"]
}
```

---

## 🎯 الخلاصة

### ما تم إضافته:

1. ✅ **نظام كامل لإرسال التقارير**
   - يومي، أسبوعي، شهري، فوري

2. ✅ **3 تقارير افتراضية**
   - Accounts Payable (يومي)
   - Accounts Receivable (أسبوعي)
   - Sales Analytics (أسبوعي)

3. ✅ **سهولة التخصيص**
   - إضافة تقارير جديدة
   - تعديل الجدولة
   - تخصيص المستلمين

4. ✅ **إرسال فوري**
   - من Console
   - من API
   - من الواجهة

---

## 🚀 البدء الآن

### 1. تفعيل Scheduler:
```bash
bench --site telal.erp.com.ly enable-scheduler
```

### 2. إضافة رقم هاتفك:
```
User → Mobile No → 966501234567
```

### 3. اختبار إرسال فوري:
```bash
bench --site telal.erp.com.ly console

from whatsapp_notify.report_scheduler import send_scheduled_report
send_scheduled_report("Accounts Payable Summary", "966501234567")
```

---

**الآن يمكنك استلام أي تقرير عبر الواتساب تلقائياً!** 📊📱
