#!/bin/bash

echo "🚀 Starting WhatsApp Notify Service..."
echo ""

# Stop any existing service
echo "⏹️  Stopping existing service..."
lsof -ti:3000 | xargs kill -9 2>/dev/null
sleep 2

# Start service
echo "▶️  Starting service..."
echo "⏳ Please wait 1-2 minutes for initialization..."
echo ""
echo "📋 To monitor logs, open another terminal and run:"
echo "   tail -f /home/erpnext/frappe-bench/apps/whatsapp_notify/whatsapp_service/whatsapp.log"
echo ""

nohup node server-simple.js > whatsapp.log 2>&1 &

echo "✅ Service started!"
echo ""
echo "🔍 Check status:"
echo "   curl http://localhost:3000/health"
echo ""
echo "📱 Open in browser:"
echo "   http://192.168.1.110:3000"
echo ""
