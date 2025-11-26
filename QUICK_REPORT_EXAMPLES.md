# 🚀 أمثلة سريعة - إرسال التقارير

## 📱 إرسال تقرير فوري

### من Terminal:

```bash
cd /home/erpnext/frappe-bench

bench --site telal.erp.com.ly console
```

ثم في Console:

```python
from whatsapp_notify.report_scheduler import send_scheduled_report

# مثال 1: Accounts Payable Summary
send_scheduled_report(
    report_name="Accounts Payable Summary",
    phone_number="966501234567"
)

# مثال 2: Sales Analytics
send_scheduled_report(
    report_name="Sales Analytics",
    phone_number="966501234567",
    filters={
        "from_date": "2024-11-01",
        "to_date": "2024-11-26"
    }
)

# مثال 3: Stock Balance
send_scheduled_report(
    report_name="Stock Balance",
    phone_number="966501234567",
    filters={
        "company": "My Company"
    }
)
```

---

## 📊 التقارير الشائعة

### 1. Accounts Payable Summary (الحسابات المستحقة الدفع)

```python
send_scheduled_report(
    report_name="Accounts Payable Summary",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "report_date": "2024-11-26",
        "ageing_based_on": "Posting Date"
    }
)
```

**الرسالة المتوقعة:**
```
📊 *Accounts Payable Summary*

📅 التاريخ: 2024-11-26
📁 النوع: PDF

📌 ملخص الحسابات المستحقة الدفع

تم إنشاء التقرير بنجاح.
```

---

### 2. Accounts Receivable Summary (الحسابات المستحقة القبض)

```python
send_scheduled_report(
    report_name="Accounts Receivable Summary",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "report_date": "2024-11-26"
    }
)
```

---

### 3. Sales Analytics (تحليل المبيعات)

```python
send_scheduled_report(
    report_name="Sales Analytics",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "from_date": "2024-11-01",
        "to_date": "2024-11-26",
        "range": "Monthly"
    }
)
```

---

### 4. Purchase Analytics (تحليل المشتريات)

```python
send_scheduled_report(
    report_name="Purchase Analytics",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "from_date": "2024-11-01",
        "to_date": "2024-11-26"
    }
)
```

---

### 5. Stock Balance (رصيد المخزون)

```python
send_scheduled_report(
    report_name="Stock Balance",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "from_date": "2024-11-01",
        "to_date": "2024-11-26"
    }
)
```

---

### 6. General Ledger (دفتر الأستاذ العام)

```python
send_scheduled_report(
    report_name="General Ledger",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "from_date": "2024-11-01",
        "to_date": "2024-11-26",
        "group_by": "Group by Voucher (Consolidated)"
    }
)
```

---

### 7. Trial Balance (ميزان المراجعة)

```python
send_scheduled_report(
    report_name="Trial Balance",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "from_date": "2024-11-01",
        "to_date": "2024-11-26"
    }
)
```

---

### 8. Profit and Loss Statement (قائمة الدخل)

```python
send_scheduled_report(
    report_name="Profit and Loss Statement",
    phone_number="966501234567",
    filters={
        "company": "My Company",
        "from_date": "2024-11-01",
        "to_date": "2024-11-26",
        "periodicity": "Monthly"
    }
)
```

---

## ⏰ جدولة التقارير

### يومياً (كل يوم الساعة 9 صباحاً):

```python
# في report_scheduler.py
def send_daily_report():
    send_scheduled_report(
        report_name="Accounts Payable Summary",
        phone_number="966501234567"
    )

# في hooks.py
scheduler_events = {
    "daily": ["whatsapp_notify.report_scheduler.send_daily_report"]
}
```

---

### أسبوعياً (كل اثنين):

```python
# في report_scheduler.py
def send_weekly_report():
    from frappe.utils import getdate, today
    
    # فقط يوم الاثنين (0 = Monday)
    if getdate(today()).weekday() == 0:
        send_scheduled_report(
            report_name="Sales Analytics",
            phone_number="966501234567",
            filters={
                "from_date": add_days(today(), -7),
                "to_date": today()
            }
        )

# في hooks.py
scheduler_events = {
    "daily": ["whatsapp_notify.report_scheduler.send_weekly_report"]
}
```

---

### شهرياً (أول يوم من الشهر):

```python
# في report_scheduler.py
def send_monthly_report():
    from frappe.utils import getdate, today
    
    # فقط أول يوم من الشهر
    if getdate(today()).day == 1:
        send_scheduled_report(
            report_name="Profit and Loss Statement",
            phone_number="966501234567",
            filters={
                "from_date": add_days(today(), -30),
                "to_date": today()
            }
        )

# في hooks.py
scheduler_events = {
    "daily": ["whatsapp_notify.report_scheduler.send_monthly_report"]
}
```

---

## 👥 إرسال لعدة مستلمين

```python
# قائمة المستلمين
recipients = [
    "966501234567",  # المدير العام
    "966507654321",  # المدير المالي
    "966509876543"   # مدير المبيعات
]

# إرسال لجميع المستلمين
for phone in recipients:
    send_scheduled_report(
        report_name="Sales Analytics",
        phone_number=phone,
        filters={
            "from_date": "2024-11-01",
            "to_date": "2024-11-26"
        }
    )
```

---

## 🎯 تقارير مخصصة حسب الشركة

```python
# للشركات المتعددة
companies = ["Company A", "Company B", "Company C"]

for company in companies:
    send_scheduled_report(
        report_name="Accounts Payable Summary",
        phone_number="966501234567",
        filters={
            "company": company,
            "report_date": today()
        }
    )
```

---

## 📝 سكريبت جاهز للاستخدام

احفظ هذا في ملف `send_report.py`:

```python
#!/usr/bin/env python3
"""
سكريبت لإرسال تقرير عبر الواتساب
الاستخدام: python send_report.py "Report Name" "966501234567"
"""

import sys
import frappe

def send_report(report_name, phone):
    frappe.init(site='telal.erp.com.ly')
    frappe.connect()
    
    from whatsapp_notify.report_scheduler import send_scheduled_report
    
    send_scheduled_report(
        report_name=report_name,
        phone_number=phone
    )
    
    print(f"✅ تم إرسال {report_name} إلى {phone}")
    
    frappe.destroy()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("الاستخدام: python send_report.py 'Report Name' '966501234567'")
        sys.exit(1)
    
    report_name = sys.argv[1]
    phone = sys.argv[2]
    
    send_report(report_name, phone)
```

**الاستخدام:**
```bash
python send_report.py "Accounts Payable Summary" "966501234567"
```

---

## 🔧 اختبار سريع

```bash
# 1. افتح console
bench --site telal.erp.com.ly console

# 2. نفذ هذا الكود
from whatsapp_notify.report_scheduler import send_scheduled_report
send_scheduled_report("Accounts Payable Summary", "966501234567")

# 3. تحقق من WhatsApp Message Log
# يجب أن ترى رسالة جديدة
```

---

## ✅ قائمة التحقق

قبل إرسال التقرير:

- [ ] خدمة الواتساب تعمل (`curl http://localhost:3000/health`)
- [ ] التقرير موجود في ERPNext
- [ ] رقم الهاتف صحيح (مع كود الدولة)
- [ ] Enable Manager Reports مفعّل في WhatsApp Settings
- [ ] Scheduler مفعّل (`bench --site telal.erp.com.ly enable-scheduler`)

---

**جرب إرسال تقريرك الأول الآن!** 🚀
