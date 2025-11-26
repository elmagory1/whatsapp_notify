#!/bin/bash

echo "🔄 إعادة تشغيل خدمة WhatsApp..."
echo ""

# إيقاف الخدمة الحالية
echo "⏹️  إيقاف الخدمة..."
pkill -f "node server-simple" 2>/dev/null
sleep 2

# حذف الجلسة القديمة (اختياري - احذف التعليق إذا أردت البدء من جديد)
# echo "🗑️  حذف الجلسة القديمة..."
# rm -rf whatsapp_session/

# بدء الخدمة
echo "▶️  بدء الخدمة..."
echo ""
echo "📱 انتظر ظهور QR Code (1-2 دقيقة)..."
echo "📋 إذا كان الحساب مربوط سابقاً، سيتصل تلقائياً"
echo ""

node server-simple.js
