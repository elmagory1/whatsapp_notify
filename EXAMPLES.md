# 📚 أمثلة عملية - WhatsApp Notify

## المحتويات

1. [أمثلة أساسية](#أمثلة-أساسية)
2. [إشعارات العملاء](#إشعارات-العملاء)
3. [إشعارات الفواتير](#إشعارات-الفواتير)
4. [إشعارات الدفعات](#إشعارات-الدفعات)
5. [كشوف الحساب](#كشوف-الحساب)
6. [التقارير الإدارية](#التقارير-الإدارية)
7. [حالات متقدمة](#حالات-متقدمة)

---

## أمثلة أساسية

### إرسال رسالة بسيطة

```python
import frappe
from whatsapp_notify.api import send_message

# إرسال رسالة
result = send_message(
    phone="966501234567",
    message="مرحباً! كيف حالك؟"
)

if result.get("success"):
    frappe.msgprint("تم إرسال الرسالة بنجاح")
else:
    frappe.msgprint(f"فشل الإرسال: {result.get('message')}")
```

### إرسال رسالة مع إيموجي

```python
message = """
مرحباً! 👋

نتمنى لك يوماً سعيداً! 😊

✨ عروض خاصة اليوم
🎁 خصم 20%
📞 اتصل بنا الآن
"""

send_message("966501234567", message)
```

---

## إشعارات العملاء

### 1. ترحيب بعميل جديد (تلقائي)

```python
# يتم تشغيله تلقائياً عند إنشاء عميل جديد
# لكن يمكن استدعاؤه يدوياً:

from whatsapp_notify.notifications import send_customer_welcome

customer = frappe.get_doc("Customer", "CUST-00001")
send_customer_welcome(customer)
```

### 2. إرسال عرض خاص للعملاء

```python
# الحصول على جميع العملاء النشطين
customers = frappe.get_all("Customer",
    filters={"disabled": 0},
    fields=["name", "customer_name", "mobile_no"]
)

from whatsapp_notify.api import send_message

for customer in customers:
    if customer.mobile_no:
        message = f"""
عزيزي {customer.customer_name}،

🎉 عرض خاص لك!

خصم 25% على جميع المنتجات
صالح حتى نهاية الشهر

للطلب: اتصل بنا الآن
        """
        
        send_message(
            phone=customer.mobile_no,
            message=message,
            reference_doctype="Customer",
            reference_name=customer.name,
            notification_type="Custom"
        )
        
        # تأخير بين الرسائل
        import time
        time.sleep(3)
```

### 3. تهنئة بمناسبة

```python
from frappe.utils import today, getdate

# الحصول على العملاء الذين لديهم عيد ميلاد اليوم
# (يتطلب حقل custom_birthday في Customer)

customers = frappe.db.sql("""
    SELECT name, customer_name, mobile_no, custom_birthday
    FROM `tabCustomer`
    WHERE DAY(custom_birthday) = DAY(%s)
    AND MONTH(custom_birthday) = MONTH(%s)
    AND disabled = 0
    AND mobile_no IS NOT NULL
""", (today(), today()), as_dict=1)

for customer in customers:
    message = f"""
🎂 عيد ميلاد سعيد {customer.customer_name}! 🎉

نتمنى لك يوماً مليئاً بالفرح والسعادة

🎁 هدية خاصة بانتظارك
زرنا اليوم واحصل على خصم 30%

مع أطيب التمنيات ❤️
    """
    
    send_message(customer.mobile_no, message)
```

---

## إشعارات الفواتير

### 1. إشعار فاتورة جديدة (تلقائي)

```python
# يتم تلقائياً عند submit الفاتورة
# لكن يمكن إرساله يدوياً:

from whatsapp_notify.notifications import send_invoice_notification

invoice = frappe.get_doc("Sales Invoice", "SINV-00001")
send_invoice_notification(invoice)
```

### 2. إرسال رابط الفاتورة

```python
invoice = frappe.get_doc("Sales Invoice", "SINV-00001")
customer = frappe.get_doc("Customer", invoice.customer)

# إنشاء رابط للفاتورة
invoice_link = f"https://telal.erp.com.ly/api/method/frappe.utils.print_format.download_pdf?doctype=Sales%20Invoice&name={invoice.name}&format=Standard&no_letterhead=0"

message = f"""
عزيزي {invoice.customer_name}،

📄 فاتورة جديدة: {invoice.name}
💰 المبلغ: {invoice.grand_total} {invoice.currency}

📥 تحميل الفاتورة:
{invoice_link}

شكراً لتعاملكم معنا
"""

if customer.mobile_no:
    send_message(customer.mobile_no, message)
```

### 3. تذكير بالفواتير المستحقة

```python
from frappe.utils import today, add_days

# الحصول على الفواتير المستحقة خلال 3 أيام
due_date = add_days(today(), 3)

invoices = frappe.get_all("Sales Invoice",
    filters={
        "docstatus": 1,
        "outstanding_amount": [">", 0],
        "due_date": ["<=", due_date]
    },
    fields=["name", "customer", "customer_name", "due_date", "outstanding_amount", "currency"]
)

for inv in invoices:
    customer = frappe.get_doc("Customer", inv.customer)
    
    if customer.mobile_no:
        message = f"""
عزيزي {inv.customer_name}،

تذكير ودي بفاتورة مستحقة:

📄 رقم الفاتورة: {inv.name}
📅 تاريخ الاستحقاق: {inv.due_date}
💰 المبلغ المستحق: {inv.outstanding_amount} {inv.currency}

نرجو التكرم بالسداد في أقرب وقت.

شكراً لتفهمكم 🙏
        """
        
        send_message(
            phone=customer.mobile_no,
            message=message,
            reference_doctype="Sales Invoice",
            reference_name=inv.name,
            notification_type="Custom"
        )
```

---

## إشعارات الدفعات

### 1. إشعار استلام دفعة (تلقائي)

```python
# يتم تلقائياً عند submit الدفعة
# لكن يمكن إرساله يدوياً:

from whatsapp_notify.notifications import send_payment_notification

payment = frappe.get_doc("Payment Entry", "PAY-00001")
send_payment_notification(payment)
```

### 2. إيصال دفع مفصل

```python
payment = frappe.get_doc("Payment Entry", "PAY-00001")

if payment.party_type == "Customer":
    customer = frappe.get_doc("Customer", payment.party)
    
    # حساب الرصيد المتبقي
    from erpnext.accounts.utils import get_balance_on
    balance = get_balance_on(
        party_type="Customer",
        party=payment.party,
        date=payment.posting_date
    )
    
    message = f"""
إيصال دفع 🧾

العميل: {payment.party_name}
المبلغ المدفوع: {payment.paid_amount} {payment.paid_to_account_currency}
التاريخ: {payment.posting_date}
رقم الإيصال: {payment.name}

الرصيد المتبقي: {abs(balance)} {payment.paid_to_account_currency}

شكراً لسرعة سدادكم ✅
    """
    
    if customer.mobile_no:
        send_message(customer.mobile_no, message)
```

---

## كشوف الحساب

### 1. كشف حساب شهري

```python
from whatsapp_notify.notifications import send_monthly_statement
from frappe.utils import today, add_months, get_first_day, get_last_day

# الشهر الماضي
last_month = add_months(today(), -1)
from_date = get_first_day(last_month)
to_date = get_last_day(last_month)

# إرسال لعميل واحد
send_monthly_statement("CUST-00001", from_date, to_date)

# أو إرسال لجميع العملاء
customers = frappe.get_all("Customer",
    filters={"disabled": 0},
    pluck="name"
)

for customer in customers:
    send_monthly_statement(customer, from_date, to_date)
    import time
    time.sleep(5)  # تأخير 5 ثواني بين كل رسالة
```

### 2. كشف حساب مفصل

```python
from erpnext.accounts.utils import get_balance_on

customer_name = "CUST-00001"
customer = frappe.get_doc("Customer", customer_name)

# الحصول على الفواتير
invoices = frappe.get_all("Sales Invoice",
    filters={
        "customer": customer_name,
        "docstatus": 1,
        "posting_date": ["between", [from_date, to_date]]
    },
    fields=["name", "posting_date", "grand_total", "outstanding_amount"]
)

# الحصول على الدفعات
payments = frappe.get_all("Payment Entry",
    filters={
        "party_type": "Customer",
        "party": customer_name,
        "docstatus": 1,
        "posting_date": ["between", [from_date, to_date]]
    },
    fields=["name", "posting_date", "paid_amount"]
)

# بناء الرسالة
message = f"""
📊 كشف حساب مفصل
العميل: {customer.customer_name}
الفترة: {from_date} إلى {to_date}

📄 الفواتير ({len(invoices)}):
"""

for inv in invoices:
    message += f"\n• {inv.name}: {inv.grand_total} ريال"

message += f"\n\n💳 الدفعات ({len(payments)}):"

for pay in payments:
    message += f"\n• {pay.name}: {pay.paid_amount} ريال"

balance = get_balance_on(party_type="Customer", party=customer_name)
message += f"\n\n💰 الرصيد الحالي: {abs(balance)} ريال"

if customer.mobile_no:
    send_message(customer.mobile_no, message)
```

---

## التقارير الإدارية

### 1. تقرير يومي (تلقائي)

```python
# يتم إرساله تلقائياً كل يوم
# لكن يمكن إرساله يدوياً:

from whatsapp_notify.notifications import send_manager_daily_report

send_manager_daily_report()
```

### 2. تقرير أسبوعي مفصل

```python
from frappe.utils import today, add_days, get_datetime

# آخر 7 أيام
end_date = today()
start_date = add_days(end_date, -7)

# إحصائيات المبيعات
sales_data = frappe.db.sql("""
    SELECT 
        COUNT(*) as count,
        SUM(grand_total) as total,
        AVG(grand_total) as average
    FROM `tabSales Invoice`
    WHERE posting_date BETWEEN %s AND %s
    AND docstatus = 1
""", (start_date, end_date), as_dict=1)[0]

# إحصائيات الدفعات
payments_data = frappe.db.sql("""
    SELECT 
        COUNT(*) as count,
        SUM(paid_amount) as total
    FROM `tabPayment Entry`
    WHERE posting_date BETWEEN %s AND %s
    AND docstatus = 1
    AND payment_type = 'Receive'
""", (start_date, end_date), as_dict=1)[0]

# عملاء جدد
new_customers = frappe.db.count("Customer", {
    "creation": [">=", get_datetime(start_date)]
})

message = f"""
📊 التقرير الأسبوعي
📅 من {start_date} إلى {end_date}

💰 المبيعات:
• عدد الفواتير: {sales_data.count}
• الإجمالي: {sales_data.total:,.2f} ريال
• المتوسط: {sales_data.average:,.2f} ريال

💳 المقبوضات:
• عدد الدفعات: {payments_data.count}
• الإجمالي: {payments_data.total:,.2f} ريال

👥 عملاء جدد: {new_customers}

تم إنشاء هذا التقرير تلقائياً
"""

# إرسال للمدراء
managers = frappe.get_all("User",
    filters={
        "enabled": 1,
        "name": ["in", frappe.get_all("Has Role",
            filters={"role": "Sales Manager"},
            pluck="parent")]
    },
    fields=["name", "mobile_no"]
)

for manager in managers:
    if manager.mobile_no:
        send_message(manager.mobile_no, message)
```

### 3. تنبيه بأداء ضعيف

```python
from frappe.utils import today

# مبيعات اليوم
today_sales = frappe.db.sql("""
    SELECT SUM(grand_total) as total
    FROM `tabSales Invoice`
    WHERE posting_date = %s AND docstatus = 1
""", today(), as_dict=1)[0].total or 0

# الهدف اليومي (مثال: 10000 ريال)
daily_target = 10000

if today_sales < daily_target * 0.5:  # أقل من 50% من الهدف
    message = f"""
⚠️ تنبيه: أداء ضعيف اليوم

📅 التاريخ: {today()}
💰 المبيعات: {today_sales:,.2f} ريال
🎯 الهدف: {daily_target:,.2f} ريال
📉 النسبة: {(today_sales/daily_target)*100:.1f}%

يرجى اتخاذ الإجراءات اللازمة
    """
    
    # إرسال للمدير العام
    gm = frappe.get_value("User", {"role": "General Manager"}, "mobile_no")
    if gm:
        send_message(gm, message)
```

---

## حالات متقدمة

### 1. إرسال مع صورة (يتطلب تعديل)

```python
# ملاحظة: يتطلب إضافة دعم الوسائط في API

message = "شاهد منتجنا الجديد!"
media_url = "https://example.com/product.jpg"

# سيتم إضافة هذه الميزة لاحقاً
```

### 2. جدولة رسائل مستقبلية

```python
# إنشاء Scheduled Job لإرسال رسالة في وقت محدد

def schedule_message(phone, message, send_date):
    """جدولة رسالة للإرسال في تاريخ محدد"""
    
    # إنشاء سجل مجدول
    scheduled_msg = frappe.get_doc({
        "doctype": "Scheduled Message",  # يتطلب إنشاء هذا DocType
        "phone": phone,
        "message": message,
        "scheduled_date": send_date,
        "status": "Pending"
    })
    scheduled_msg.insert()
    
    return scheduled_msg.name

# مثال: إرسال تذكير بعد 3 أيام
from frappe.utils import add_days, today

schedule_message(
    phone="966501234567",
    message="تذكير: موعدك غداً الساعة 10 صباحاً",
    send_date=add_days(today(), 3)
)
```

### 3. إرسال حسب شريحة العملاء

```python
# إرسال لعملاء VIP فقط

vip_customers = frappe.get_all("Customer",
    filters={
        "disabled": 0,
        "customer_group": "VIP"  # أو أي معيار آخر
    },
    fields=["name", "customer_name", "mobile_no"]
)

message = """
عزيزنا العميل المميز،

🌟 عرض حصري لعملاء VIP

خصم 40% على جميع المنتجات
+ شحن مجاني
+ هدية مفاجأة

صالح لمدة 48 ساعة فقط!

للطلب: اتصل الآن
"""

for customer in vip_customers:
    if customer.mobile_no:
        send_message(customer.mobile_no, message)
```

### 4. إرسال بناءً على سلوك العميل

```python
# العملاء الذين لم يشتروا منذ 3 أشهر

from frappe.utils import add_months, today

three_months_ago = add_months(today(), -3)

inactive_customers = frappe.db.sql("""
    SELECT DISTINCT c.name, c.customer_name, c.mobile_no
    FROM `tabCustomer` c
    WHERE c.disabled = 0
    AND c.mobile_no IS NOT NULL
    AND NOT EXISTS (
        SELECT 1 FROM `tabSales Invoice` si
        WHERE si.customer = c.name
        AND si.posting_date >= %s
        AND si.docstatus = 1
    )
""", three_months_ago, as_dict=1)

message = """
نفتقدك! 💙

لاحظنا أنك لم تزرنا منذ فترة

🎁 عرض خاص للعودة:
خصم 30% على طلبك القادم

نحن بانتظارك!
"""

for customer in inactive_customers:
    send_message(customer.mobile_no, message)
```

---

## نصائح مهمة

### ✅ أفضل الممارسات

1. **اختبر دائماً على رقم واحد أولاً**
2. **استخدم تأخير بين الرسائل (2-5 ثواني)**
3. **لا ترسل أكثر من 50 رسالة في الساعة**
4. **احترم خصوصية العملاء**
5. **وفر خيار إلغاء الاشتراك**

### ⚠️ تجنب

1. ❌ إرسال رسائل spam
2. ❌ الإرسال في أوقات غير مناسبة
3. ❌ رسائل طويلة جداً
4. ❌ استخدام أرقام غير صحيحة

---

**للمزيد من الأمثلة، راجع `DOCUMENTATION.md`**
