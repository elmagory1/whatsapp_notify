# ✅ تم إصلاح مشكلة {name}

## 🔧 المشكلة

كان حقل `{name}` لا يتم استبداله في قوالب الرسائل، فكانت الرسالة تظهر:

```
📄 رقم الفاتورة: {name}
```

بدلاً من:

```
📄 رقم الفاتورة: ACC-SINV-2025-00001
```

---

## ✅ الحل المطبق

تم تعديل ملف `api.py` لمعالجة حقل `name` بشكل خاص قبل معالجة الحقول الأخرى.

### التعديلات:

1. ✅ إضافة معالجة خاصة لحقل `name`
2. ✅ إضافة معالجة للحقول الشائعة (`owner`, `creation`, `modified`)
3. ✅ تحسين ترتيب الاستبدال

---

## 🧪 اختبار الإصلاح

### الطريقة 1: من Frappe Console

```bash
cd /home/erpnext/frappe-bench
bench --site telal.erp.com.ly console
```

ثم الصق هذا الكود:

```python
# اختبار القالب
exec(open('test_template.py').read())
```

يجب أن ترى الرسالة **بعد الاستبدال** مع رقم الفاتورة الفعلي!

---

### الطريقة 2: إرسال فاتورة تجريبية

```bash
bench --site telal.erp.com.ly console
```

```python
from whatsapp_notify.api import send_template_message
import frappe

# احصل على آخر فاتورة
invoice = frappe.get_last_doc('Sales Invoice')

# أرسل باستخدام القالب (استبدل الرقم برقمك)
result = send_template_message(
    template_name="New Invoice",
    phone="218911234567",  # رقمك هنا
    doc=invoice
)

print(result)
```

---

### الطريقة 3: إنشاء فاتورة جديدة

ببساطة أنشئ فاتورة جديدة من واجهة ERPNext:

1. اذهب إلى **Sales Invoice**
2. أنشئ فاتورة جديدة
3. احفظها واضغط **Submit**
4. **يجب أن تصل رسالة WhatsApp** مع رقم الفاتورة الصحيح!

---

## 📋 التحقق من السجلات

بعد إرسال الرسالة، تحقق من:

**WhatsApp Message Log** في Frappe

يجب أن ترى الرسالة مع:
- ✅ Status: Sent
- ✅ Message: يحتوي على رقم الفاتورة الفعلي (ليس {name})

---

## 🔍 إذا لم يعمل

### 1. تأكد من إعادة تحميل الكود:

```bash
bench --site telal.erp.com.ly clear-cache
bench restart
```

### 2. تحقق من السجلات:

```bash
bench --site telal.erp.com.ly console
```

```python
import frappe
frappe.get_all('Error Log', 
    filters={'error': ['like', '%WhatsApp%']},
    fields=['name', 'error', 'creation'],
    order_by='creation desc',
    limit=5
)
```

---

## 📝 ملاحظات مهمة

### الحقول المدعومة في القوالب:

يمكنك الآن استخدام أي من هذه الحقول في قوالب الرسائل:

#### حقول أساسية:
- `{name}` - اسم المستند (مثل: ACC-SINV-2025-00001)
- `{owner}` - المنشئ
- `{creation}` - تاريخ الإنشاء
- `{modified}` - تاريخ التعديل
- `{modified_by}` - المعدّل

#### حقول الفاتورة (Sales Invoice):
- `{customer_name}` - اسم العميل
- `{posting_date}` - تاريخ الفاتورة
- `{grand_total}` - المبلغ الإجمالي
- `{outstanding_amount}` - المبلغ المستحق
- `{currency}` - العملة
- `{due_date}` - تاريخ الاستحقاق
- وجميع الحقول الأخرى في DocType

#### حقول العميل (Customer):
- `{customer_name}` - اسم العميل
- `{customer_type}` - نوع العميل
- `{customer_group}` - مجموعة العميل
- `{territory}` - المنطقة
- وجميع الحقول الأخرى

---

## ✅ الخلاصة

تم إصلاح المشكلة! الآن جميع الحقول بما فيها `{name}` يتم استبدالها بشكل صحيح في قوالب الرسائل.

**جرب إرسال فاتورة جديدة الآن!** 🚀
