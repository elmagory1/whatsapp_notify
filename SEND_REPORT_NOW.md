# 📊 إرسال تقرير الآن - دليل سريع

## 🚀 الطريقة الأسرع (3 خطوات)

### الخطوة 1: افتح Console
```bash
cd /home/erpnext/frappe-bench
bench --site telal.erp.com.ly console
```

### الخطوة 2: نفذ الكود
```python
from whatsapp_notify.report_scheduler import send_scheduled_report

send_scheduled_report(
    report_name="Accounts Payable Summary",
    phone_number="966501234567"  # ضع رقمك هنا
)
```

### الخطوة 3: تحقق من الواتساب
يجب أن تصلك رسالة خلال ثوانٍ! ✅

---

## 📱 أمثلة جاهزة

### Accounts Payable (الحسابات المستحقة الدفع)
```python
send_scheduled_report("Accounts Payable Summary", "966501234567")
```

### Sales Analytics (تحليل المبيعات)
```python
send_scheduled_report("Sales Analytics", "966501234567")
```

### Stock Balance (رصيد المخزون)
```python
send_scheduled_report("Stock Balance", "966501234567")
```

### Profit and Loss (قائمة الدخل)
```python
send_scheduled_report("Profit and Loss Statement", "966501234567")
```

---

## ⏰ جدولة تلقائية

### يومياً (9 صباحاً):
التقارير التالية ترسل تلقائياً:
- ✅ Accounts Payable Summary

### أسبوعياً (كل اثنين 9 صباحاً):
- ✅ Accounts Receivable Summary
- ✅ Sales Analytics

---

## 🔧 التخصيص

### إضافة فلاتر:
```python
send_scheduled_report(
    report_name="Sales Analytics",
    phone_number="966501234567",
    filters={
        "from_date": "2024-11-01",
        "to_date": "2024-11-26",
        "company": "My Company"
    }
)
```

### إرسال لعدة أرقام:
```python
phones = ["966501234567", "966507654321"]

for phone in phones:
    send_scheduled_report("Accounts Payable Summary", phone)
```

---

## ✅ التحقق

### 1. حالة الخدمة:
```bash
curl http://localhost:3000/health
```

### 2. سجل الرسائل:
```
ERPNext → WhatsApp Message Log
```

### 3. سجل الأخطاء:
```
ERPNext → Error Log → فلتر: Report Scheduler
```

---

## 📋 التقارير المتاحة

- Accounts Payable Summary
- Accounts Receivable Summary
- Sales Analytics
- Purchase Analytics
- Stock Balance
- General Ledger
- Trial Balance
- Profit and Loss Statement
- Balance Sheet
- وأي تقرير آخر في ERPNext!

---

## 🆘 حل المشاكل

### لم تصل الرسالة؟

1. تحقق من خدمة الواتساب:
```bash
curl http://localhost:3000/health
```

2. تحقق من رقم الهاتف (يجب أن يبدأ بـ 966)

3. راجع Error Log في ERPNext

---

**ابدأ الآن بإرسال تقريرك الأول!** 🚀
