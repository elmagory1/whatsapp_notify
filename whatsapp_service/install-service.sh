#!/bin/bash

echo "🔧 تثبيت خدمة WhatsApp Notify..."
echo ""

# نسخ ملف الخدمة
echo "📋 نسخ ملف الخدمة..."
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
echo "✅ تم التثبيت بنجاح!"
echo ""
echo "📋 الأوامر المفيدة:"
echo "   sudo systemctl status whatsapp-service    # عرض الحالة"
echo "   sudo systemctl restart whatsapp-service   # إعادة التشغيل"
echo "   sudo systemctl stop whatsapp-service      # إيقاف"
echo "   sudo systemctl start whatsapp-service     # تشغيل"
echo "   sudo journalctl -u whatsapp-service -f    # عرض السجلات"
echo ""
