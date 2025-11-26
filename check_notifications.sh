#!/bin/bash

echo "🔍 فحص نظام إشعارات الموردين..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 1. حالة خدمة الواتساب
echo "1️⃣  حالة خدمة الواتساب:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if systemctl is-active --quiet whatsapp-service; then
    echo "✅ الخدمة تعمل"
else
    echo "❌ الخدمة متوقفة"
    echo "   الحل: sudo systemctl restart whatsapp-service"
fi
echo ""

# 2. حالة الاتصال
echo "2️⃣  حالة اتصال الواتساب:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
HEALTH=$(curl -s http://localhost:3000/health 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "$HEALTH" | grep -q '"whatsapp":"ready"'
    if [ $? -eq 0 ]; then
        echo "✅ الواتساب متصل وجاهز"
    else
        echo "⚠️  الواتساب غير جاهز"
        echo "   الحالة: $HEALTH"
        echo "   الحل: افتح http://localhost:3000/qr وامسح QR Code"
    fi
else
    echo "❌ لا يمكن الاتصال بخدمة الواتساب"
    echo "   الحل: تحقق من أن الخدمة تعمل"
fi
echo ""

# 3. آخر الأخطاء
echo "3️⃣  آخر أخطاء الخدمة:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ERROR_COUNT=$(sudo journalctl -u whatsapp-service --since "10 minutes ago" | grep -i "error\|failed" | wc -l)
if [ $ERROR_COUNT -eq 0 ]; then
    echo "✅ لا توجد أخطاء في آخر 10 دقائق"
else
    echo "⚠️  وجدت $ERROR_COUNT أخطاء في آخر 10 دقائق"
    echo "   للمراجعة: sudo journalctl -u whatsapp-service -n 50"
fi
echo ""

# 4. ملخص
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 الخلاصة:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "للتحقق من إعدادات ERPNext:"
echo "  → WhatsApp Settings"
echo "  → تأكد من تفعيل: Enable Supplier Notifications"
echo ""
echo "للتحقق من رسائل الموردين:"
echo "  → WhatsApp Message Log"
echo "  → فلتر: Notification Type = Purchase Invoice"
echo ""
echo "لاختبار الإشعارات:"
echo "  1. أضف مورد برقم هاتفك"
echo "  2. أنشئ فاتورة شراء"
echo "  3. اعتمد الفاتورة (Submit)"
echo "  4. يجب أن تصلك رسالة خلال 2-3 ثواني"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
