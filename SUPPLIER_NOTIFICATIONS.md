# 📦 إشعارات الموردين - WhatsApp Notify

## ✨ الميزات الجديدة

تم إضافة 3 أنواع من الإشعارات للموردين:

### 1. 👋 رسالة ترحيب للمورد الجديد
- **متى تُرسل**: عند إضافة مورد جديد في النظام
- **الحدث**: `Supplier - after_insert`
- **المحتوى**: رسالة ترحيب تحتوي على رقم المورد ومجموعة المورد

### 2. 📄 إشعار فاتورة الشراء
- **متى تُرسل**: عند اعتماد فاتورة شراء جديدة
- **الحدث**: `Purchase Invoice - on_submit`
- **المحتوى**: 
  - رقم الفاتورة
  - تاريخ الفاتورة
  - المبلغ الإجمالي
  - المبلغ المستحق

### 3. 💰 إشعار صرف الدفعة
- **متى تُرسل**: عند اعتماد دفعة نقدية للمورد
- **الحدث**: `Payment Entry - on_submit` (للموردين فقط)
- **المحتوى**:
  - المبلغ المدفوع
  - تاريخ الدفع
  - طريقة الدفع
  - رقم الإيصال

---

## 🚀 التفعيل

### الخطوة 1: تحديث التطبيق

```bash
cd /home/erpnext/frappe-bench
bench --site [site-name] migrate
```

### الخطوة 2: تفعيل الإشعارات

1. اذهب إلى: **WhatsApp Settings**
2. فعّل: **Enable Supplier Notifications** ✅
3. احفظ الإعدادات

---

## 📱 متطلبات رقم الهاتف

لكي يتلقى المورد الإشعارات، يجب أن يكون لديه رقم هاتف في أحد المكانين:

### الطريقة 1: رقم مباشر في المورد
```
Supplier → Mobile No
```

### الطريقة 2: عبر جهة الاتصال
```
Supplier → Primary Contact → Contact → Phone (Primary Mobile)
```

---

## 🎯 أمثلة على الرسائل

### مثال 1: رسالة ترحيب بمورد جديد

```
مرحباً شركة النور للتجارة! 👋

نشكرك على انضمامك كمورد لدينا.
نتطلع للتعاون معكم.

رقم المورد: SUP-2024-00001
مجموعة المورد: موردو المواد الغذائية

للاستفسارات، يرجى التواصل معنا.
```

### مثال 2: إشعار فاتورة شراء

```
عزيزنا شركة النور للتجارة،

تم إصدار فاتورة شراء جديدة:

📄 رقم الفاتورة: PINV-2024-00123
📅 التاريخ: 2024-11-24
💰 المبلغ الإجمالي: 15,000 ريال
💳 المبلغ المستحق: 15,000 ريال

سيتم الدفع حسب الشروط المتفق عليها.

شكراً لتعاونكم المستمر.
```

### مثال 3: إشعار صرف دفعة

```
عزيزنا شركة النور للتجارة،

تم صرف دفعة نقدية لكم! ✅

💰 المبلغ: 15,000 ريال
📅 التاريخ: 2024-11-24
💳 طريقة الدفع: تحويل بنكي
🔖 رقم الإيصال: PAY-2024-00456

شكراً لتعاونكم المستمر معنا.
```

---

## 🔧 التخصيص

### إنشاء قوالب مخصصة

يمكنك إنشاء قوالب رسائل مخصصة:

1. اذهب إلى: **WhatsApp Message Template**
2. أنشئ قالب جديد باسم:
   - `New Supplier Welcome` - للترحيب بالموردين
   - `Purchase Invoice` - لفواتير الشراء
   - `Supplier Payment` - للدفعات

3. استخدم المتغيرات مثل:
   - `{name}` - رقم المستند
   - `{supplier_name}` - اسم المورد
   - `{grand_total}` - المبلغ الإجمالي
   - `{posting_date}` - التاريخ
   - وغيرها...

---

## 🛠️ استكشاف الأخطاء

### المشكلة: الرسائل لا تُرسل

**الحلول:**

1. **تحقق من تفعيل الإشعارات:**
   ```
   WhatsApp Settings → Enable Supplier Notifications ✅
   ```

2. **تحقق من رقم الهاتف:**
   ```
   Supplier → Mobile No (يجب أن يحتوي على رقم صحيح)
   ```

3. **تحقق من حالة الخدمة:**
   ```bash
   curl http://localhost:3000/health
   ```

4. **راجع سجل الأخطاء:**
   ```
   Error Log → فلتر: WhatsApp Notifications
   ```

### المشكلة: رقم الهاتف غير صحيح

تأكد من تنسيق الرقم:
```
✅ صحيح: 966501234567
✅ صحيح: +966501234567
❌ خطأ: 0501234567
```

---

## 📊 مراقبة الرسائل

### عرض سجل الرسائل

```
WhatsApp Message Log → فلتر حسب:
- Reference Doctype: Supplier
- Reference Doctype: Purchase Invoice
- Reference Doctype: Payment Entry
```

### الحالات المتاحة:
- ✅ **Sent** - تم الإرسال بنجاح
- ⏳ **Pending** - قيد الإرسال
- ❌ **Failed** - فشل الإرسال
- 🔄 **Retrying** - إعادة المحاولة

---

## 🎓 نصائح مهمة

### 1. إضافة أرقام الموردين
عند إضافة مورد جديد، تأكد من:
- ✅ إضافة رقم الهاتف في حقل Mobile No
- ✅ استخدام كود الدولة (966 للسعودية)
- ✅ التحقق من صحة الرقم

### 2. اختبار الإشعارات
قبل التفعيل الكامل:
1. أضف مورد تجريبي برقمك
2. أنشئ فاتورة شراء تجريبية
3. تحقق من استلام الرسالة
4. احذف البيانات التجريبية

### 3. الخصوصية
- الرسائل تُرسل فقط للموردين الذين لديهم أرقام هواتف
- يمكن تعطيل الإشعارات في أي وقت من الإعدادات
- جميع الرسائل مسجلة في WhatsApp Message Log

---

## 📝 الملفات المعدلة

### 1. notifications.py
```python
# الوظائف الجديدة:
- send_supplier_welcome()
- send_purchase_invoice_notification()
- send_supplier_payment_notification()
```

### 2. hooks.py
```python
doc_events = {
    "Supplier": {
        "after_insert": "whatsapp_notify.notifications.send_supplier_welcome"
    },
    "Purchase Invoice": {
        "on_submit": "whatsapp_notify.notifications.send_purchase_invoice_notification"
    },
    "Payment Entry": {
        "on_submit": [
            "whatsapp_notify.notifications.send_payment_notification",
            "whatsapp_notify.notifications.send_supplier_payment_notification"
        ]
    }
}
```

### 3. whatsapp_settings.json
```json
{
    "fieldname": "enable_supplier_notifications",
    "fieldtype": "Check",
    "label": "Enable Supplier Notifications",
    "default": "1"
}
```

---

## 🆘 الدعم

إذا واجهت أي مشكلة:

1. **راجع السجلات:**
   ```bash
   sudo journalctl -u whatsapp-service -n 100
   ```

2. **تحقق من حالة الخدمة:**
   ```bash
   curl http://localhost:3000/health
   ```

3. **راجع Error Log في ERPNext:**
   ```
   Error Log → فلتر: WhatsApp
   ```

---

**تم تطوير هذه الميزة لتحسين التواصل مع الموردين وتسهيل عمليات الشراء!** 🎉
