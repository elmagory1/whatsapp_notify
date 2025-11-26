# 🧪 دليل التجربة - WhatsApp Notify

## ✅ الحالة الحالية

### ✔️ تم بنجاح:
1. ✅ تثبيت التطبيق على الموقع `telal.erp.com.ly`
2. ✅ تثبيت مكتبات Node.js
3. ✅ تشغيل خدمة WhatsApp
4. ✅ ظهور QR Code في Terminal
5. ✅ الخدمة جاهزة ومتصلة!

---

## 📱 الخطوة التالية: مسح QR Code

### الطريقة 1: من Terminal (الحالي)
QR Code موجود في Terminal الآن! 

**لمسح الكود:**
1. افتح تطبيق WhatsApp على هاتفك
2. اذهب إلى **الإعدادات** → **الأجهزة المرتبطة**
3. اضغط **ربط جهاز**
4. امسح الكود الظاهر في Terminal

### الطريقة 2: من المتصفح
```bash
# افتح في متصفح جديد:
http://telal.erp.com.ly:3000/qr
```

---

## 🎯 اختبارات سريعة

### 1. فحص الاتصال
```bash
curl http://localhost:3000/health
```

**النتيجة المتوقعة:**
```json
{
  "status": "ok",
  "whatsapp": "ready"
}
```

### 2. إرسال رسالة تجريبية

#### من Python Console:
```bash
bench --site telal.erp.com.ly console
```

```python
from whatsapp_notify.api import send_message

# استبدل الرقم برقمك (بدون + أو 00)
send_message(
    phone="966501234567",  # رقمك هنا
    message="مرحباً! هذه رسالة تجريبية من ERPNext 🎉"
)
```

### 3. اختبار من واجهة Frappe

1. افتح المتصفح: `http://telal.erp.com.ly`
2. اذهب إلى: **WhatsApp Settings**
3. فعّل **Enabled**
4. اضغط **Test Connection** ← يجب أن يظهر "Connected"
5. أدخل رقم هاتف تجريبي
6. اضغط **Send Test Message**

---

## 🧪 اختبار الإشعارات التلقائية

### اختبار 1: عميل جديد

```python
# من Python Console
import frappe

customer = frappe.get_doc({
    "doctype": "Customer",
    "customer_name": "عميل تجريبي",
    "customer_type": "Individual",
    "mobile_no": "966501234567"  # رقمك
})
customer.insert()
```

**النتيجة المتوقعة:** رسالة ترحيب على WhatsApp

### اختبار 2: فاتورة جديدة

```python
# من Python Console
invoice = frappe.get_doc({
    "doctype": "Sales Invoice",
    "customer": "عميل تجريبي",
    "posting_date": frappe.utils.today(),
    "items": [{
        "item_code": "ITEM-001",  # استخدم item موجود
        "qty": 1,
        "rate": 100
    }]
})
invoice.insert()
invoice.submit()
```

**النتيجة المتوقعة:** إشعار فاتورة على WhatsApp

---

## 📊 مراقبة الرسائل

### من واجهة Frappe:
1. اذهب إلى: **WhatsApp Message Log**
2. ستجد جميع الرسائل المرسلة
3. يمكنك فلترة حسب:
   - الحالة (Sent, Failed, Pending)
   - نوع الإشعار
   - التاريخ

### من Terminal:
```bash
# عرض سجلات الخدمة
tail -f /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp.log
```

---

## 🔧 أوامر مفيدة

### إدارة الخدمة:

```bash
# التحقق من عمل الخدمة
ps aux | grep "node server.js"

# إيقاف الخدمة
pkill -f "node server.js"

# إعادة تشغيل الخدمة
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
node server.js &
```

### إعادة ربط WhatsApp:

```bash
# حذف الجلسة الحالية
rm -rf /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp_session

# إعادة تشغيل الخدمة
pkill -f "node server.js"
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
node server.js &
```

---

## 📋 قائمة التحقق

- [ ] مسح QR Code من WhatsApp
- [ ] فحص الاتصال من WhatsApp Settings
- [ ] إرسال رسالة تجريبية
- [ ] إنشاء عميل جديد واختبار الإشعار
- [ ] التحقق من WhatsApp Message Log
- [ ] اختبار القوالب المختلفة

---

## 🎨 القوالب المتاحة

تم إنشاء 4 قوالب افتراضية:

1. **New Customer Welcome** - ترحيب بعميل جديد
2. **New Invoice** - إشعار فاتورة جديدة
3. **Payment Received** - تأكيد استلام دفعة
4. **Payment Reminder** - تذكير بالدفع

يمكنك عرضها من: **WhatsApp Message Template**

---

## 🐛 حل المشاكل

### المشكلة: الخدمة لا تعمل
```bash
cd /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service
node server.js
# راقب الأخطاء
```

### المشكلة: QR Code لا يظهر
```bash
rm -rf whatsapp_session
node server.js
```

### المشكلة: الرسائل لا تُرسل
1. تحقق من Connection Status في WhatsApp Settings
2. تحقق من صحة رقم الهاتف (بدون + أو 00)
3. تحقق من WhatsApp Message Log للأخطاء

---

## 📞 اختبار سريع الآن!

### الطريقة الأسرع:

1. **امسح QR Code** من Terminal الحالي
2. **افتح المتصفح**: http://telal.erp.com.ly
3. **اذهب إلى**: WhatsApp Settings
4. **اضغط**: Test Connection
5. **أدخل رقمك** واضغط Send Test Message

**🎉 إذا وصلتك الرسالة = نجح التطبيق!**

---

## 📚 للمزيد

- [دليل التثبيت الكامل](INSTALLATION_GUIDE.md)
- [أمثلة عملية](EXAMPLES.md)
- [التوثيق الكامل](DOCUMENTATION.md)
- [مرجع سريع](QUICK_REFERENCE.md)

---

**الخدمة تعمل الآن! 🚀**
**جاهز للاختبار! ✅**
