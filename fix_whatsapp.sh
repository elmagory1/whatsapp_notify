#!/bin/bash

echo "🔧 إصلاح خدمة الواتساب..."
echo ""

# إيقاف الخدمة
echo "⏸️  إيقاف الخدمة..."
sudo systemctl stop whatsapp-service

# الانتظار
echo "⏳ الانتظار 10 ثواني..."
sleep 10

# تشغيل الخدمة
echo "▶️  تشغيل الخدمة..."
sudo systemctl start whatsapp-service

# الانتظار للاتصال
echo "⏳ انتظار الاتصال (60 ثانية)..."
echo "   يمكنك مراقبة السجلات في نافذة أخرى:"
echo "   sudo journalctl -u whatsapp-service -f"
echo ""

for i in {1..60}; do
    echo -ne "\r   ⏳ $i/60 ثانية..."
    sleep 1
done

echo ""
echo ""

# التحقق
echo "📊 التحقق من الحالة:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
HEALTH=$(curl -s http://localhost:3000/health 2>/dev/null)

if [ $? -ne 0 ]; then
    echo "❌ لا يمكن الاتصال بالخدمة"
    echo ""
    echo "الحلول المقترحة:"
    echo "1. تحقق من أن الخدمة تعمل:"
    echo "   sudo systemctl status whatsapp-service"
    echo ""
    echo "2. راجع السجلات:"
    echo "   sudo journalctl -u whatsapp-service -n 50"
    exit 1
fi

echo "$HEALTH"
echo ""

if echo "$HEALTH" | grep -q '"whatsapp":"ready"'; then
    echo "✅ نجح الإصلاح! الخدمة تعمل بشكل صحيح"
    echo ""
    echo "يمكنك الآن:"
    echo "  • إرسال الرسائل"
    echo "  • استقبال الإشعارات"
    echo "  • فتح: http://localhost:3000/qr"
    
elif echo "$HEALTH" | grep -q '"whatsapp":"initializing"'; then
    echo "⏳ الخدمة لا تزال تتصل..."
    echo ""
    echo "الحلول:"
    echo "1. انتظر دقيقة أخرى ثم تحقق:"
    echo "   curl http://localhost:3000/health"
    echo ""
    echo "2. إذا استمرت المشكلة، أعد تشغيل الخدمة:"
    echo "   sudo systemctl restart whatsapp-service"
    echo ""
    echo "3. راجع السجلات:"
    echo "   sudo journalctl -u whatsapp-service -f"
    
elif echo "$HEALTH" | grep -q '"whatsapp":"waiting_for_qr"'; then
    echo "📱 الخدمة تنتظر مسح QR Code"
    echo ""
    echo "الحل:"
    echo "1. افتح المتصفح على:"
    echo "   http://localhost:3000/qr"
    echo ""
    echo "2. امسح QR Code بتطبيق الواتساب"
    echo ""
    echo "3. بعد المسح، تحقق من الحالة:"
    echo "   curl http://localhost:3000/health"
    
else
    echo "⚠️  حالة غير معروفة"
    echo ""
    echo "راجع السجلات:"
    echo "  sudo journalctl -u whatsapp-service -n 50"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
