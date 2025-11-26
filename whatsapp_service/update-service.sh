#!/bin/bash

echo "🔄 تحديث خدمة WhatsApp لتكون أكثر موثوقية..."
echo ""

# إيقاف الخدمة الحالية
echo "⏸️  إيقاف الخدمة الحالية..."
sudo systemctl stop whatsapp-service

# نسخ ملف الخدمة المحدث
echo "📋 نسخ ملف الخدمة المحدث..."
sudo cp whatsapp-service.service /etc/systemd/system/

# إعادة تحميل systemd
echo "🔄 إعادة تحميل systemd..."
sudo systemctl daemon-reload

# تفعيل الخدمة للتشغيل التلقائي
echo "✅ تفعيل التشغيل التلقائي..."
sudo systemctl enable whatsapp-service

# بدء الخدمة
echo "▶️  بدء الخدمة..."
sudo systemctl start whatsapp-service

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ تم التحديث بنجاح!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 التحسينات المضافة:"
echo ""
echo "1. ⏰ انتظار 30 ثانية بعد بدء الشبكة"
echo "   → يضمن توفر الاتصال قبل بدء الخدمة"
echo ""
echo "2. 🔄 إعادة محاولة محسنة"
echo "   → 5 محاولات خلال 5 دقائق"
echo "   → فترة انتظار 30 ثانية بين المحاولات"
echo ""
echo "3. 🌐 انتظار الشبكة الكامل"
echo "   → After=network-online.target"
echo "   → Wants=network-online.target"
echo ""
echo "4. 🛡️ حدود الموارد"
echo "   → ذاكرة: 1GB كحد أقصى"
echo "   → معالج: 80% كحد أقصى"
echo ""
echo "5. ⏱️ مهلات مناسبة"
echo "   → 120 ثانية للتشغيل"
echo "   → 30 ثانية للإيقاف"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "⏳ الخدمة تبدأ الآن..."
echo "   (ستنتظر 30 ثانية ثم تبدأ الاتصال)"
echo ""
echo "📋 للتحقق من الحالة بعد دقيقتين:"
echo "   curl http://localhost:3000/health"
echo ""
echo "📋 لمراقبة السجلات:"
echo "   sudo journalctl -u whatsapp-service -f"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
