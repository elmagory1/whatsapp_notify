const { Client, LocalAuth, MessageMedia } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const fs = require('fs');
const path = require('path');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// WhatsApp Client
let client;
let isReady = false;
let qrCode = null;

// Initialize WhatsApp Client
function initializeClient() {
    client = new Client({
        authStrategy: new LocalAuth({
            dataPath: './whatsapp_session'
        }),
        puppeteer: {
            headless: true,
            args: [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-accelerated-2d-canvas',
                '--no-first-run',
                '--no-zygote',
                '--disable-gpu'
            ]
        }
    });

    // QR Code Event
    client.on('qr', (qr) => {
        console.log('\n📱 QR Code received! Scan it with WhatsApp:\n');
        qrcode.generate(qr, { small: true });
        console.log('\n✅ QR Code is now available at: http://localhost:3000/qr\n');
        qrCode = qr;
        isReady = false;
    });

    // Ready Event
    client.on('ready', () => {
        console.log('✅ WhatsApp Client is ready!');
        isReady = true;
        qrCode = null;
    });

    // Authenticated Event
    client.on('authenticated', () => {
        console.log('✅ WhatsApp Client authenticated!');
    });

    // Authentication Failure
    client.on('auth_failure', (msg) => {
        console.error('❌ Authentication failure:', msg);
        isReady = false;
    });

    // Disconnected Event
    client.on('disconnected', (reason) => {
        console.log('❌ WhatsApp Client disconnected:', reason);
        isReady = false;
        qrCode = null;
    });

    // Loading Event
    client.on('loading_screen', (percent, message) => {
        console.log(`⏳ Loading: ${percent}% - ${message}`);
    });

    // Initialize
    console.log('🔄 Initializing WhatsApp Client...');
    client.initialize().catch(err => {
        console.error('❌ Failed to initialize WhatsApp Client:', err);
    });
}

// API Routes

// Home page
app.get('/', (req, res) => {
    const html = `
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WhatsApp Notify Service</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #25D366 0%, #128C7E 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }
        h1 {
            color: #128C7E;
            margin-bottom: 10px;
            font-size: 2.5em;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 1.1em;
        }
        .status {
            background: #f0f0f0;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }
        .status-item {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #ddd;
        }
        .status-item:last-child { border-bottom: none; }
        .status-label { font-weight: bold; color: #555; }
        .status-value { color: #25D366; font-weight: bold; }
        .endpoints {
            margin-top: 30px;
        }
        .endpoint {
            background: #f9f9f9;
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            border-left: 4px solid #25D366;
        }
        .endpoint-method {
            display: inline-block;
            background: #25D366;
            color: white;
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 0.85em;
            font-weight: bold;
            margin-left: 10px;
        }
        .endpoint-path {
            font-family: 'Courier New', monospace;
            color: #128C7E;
            font-weight: bold;
        }
        .endpoint-desc {
            color: #666;
            font-size: 0.9em;
            margin-top: 5px;
        }
        .footer {
            text-align: center;
            margin-top: 30px;
            color: #999;
            font-size: 0.9em;
        }
        .btn {
            display: inline-block;
            background: #25D366;
            color: white;
            padding: 12px 24px;
            border-radius: 8px;
            text-decoration: none;
            margin: 10px 5px;
            transition: background 0.3s;
        }
        .btn:hover {
            background: #128C7E;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📱 WhatsApp Notify</h1>
        <p class="subtitle">خدمة إرسال رسائل WhatsApp لـ Frappe/ERPNext</p>
        
        <div class="status">
            <div class="status-item">
                <span class="status-label">حالة الخدمة:</span>
                <span class="status-value">✅ تعمل</span>
            </div>
            <div class="status-item">
                <span class="status-label">حالة WhatsApp:</span>
                <span class="status-value" id="wa-status">⏳ جاري التحميل...</span>
            </div>
            <div class="status-item">
                <span class="status-label">المنفذ:</span>
                <span class="status-value">${PORT}</span>
            </div>
        </div>

        <div style="text-align: center; margin: 20px 0;">
            <a href="/qr" class="btn">📱 عرض QR Code</a>
            <a href="/health" class="btn">🔍 فحص الحالة</a>
        </div>

        <div class="endpoints">
            <h3 style="color: #128C7E; margin-bottom: 15px;">📡 API Endpoints</h3>
            
            <div class="endpoint">
                <span class="endpoint-method">GET</span>
                <span class="endpoint-path">/health</span>
                <div class="endpoint-desc">فحص حالة الخدمة</div>
            </div>
            
            <div class="endpoint">
                <span class="endpoint-method">GET</span>
                <span class="endpoint-path">/qr</span>
                <div class="endpoint-desc">الحصول على QR Code للربط</div>
            </div>
            
            <div class="endpoint">
                <span class="endpoint-method">POST</span>
                <span class="endpoint-path">/send</span>
                <div class="endpoint-desc">إرسال رسالة واحدة</div>
            </div>
            
            <div class="endpoint">
                <span class="endpoint-method">POST</span>
                <span class="endpoint-path">/send-bulk</span>
                <div class="endpoint-desc">إرسال رسائل جماعية</div>
            </div>
            
            <div class="endpoint">
                <span class="endpoint-method">POST</span>
                <span class="endpoint-path">/logout</span>
                <div class="endpoint-desc">تسجيل الخروج</div>
            </div>
        </div>

        <div class="footer">
            <p>WhatsApp Notify Service v1.0.0</p>
            <p>صُنع بـ ❤️ للمجتمع العربي</p>
        </div>
    </div>

    <script>
        // Update WhatsApp status
        fetch('/health')
            .then(r => r.json())
            .then(data => {
                const statusEl = document.getElementById('wa-status');
                if (data.whatsapp === 'ready') {
                    statusEl.textContent = '✅ متصل';
                    statusEl.style.color = '#25D366';
                } else if (data.whatsapp === 'initializing') {
                    statusEl.textContent = '⏳ جاري التهيئة';
                    statusEl.style.color = '#FFA500';
                } else {
                    statusEl.textContent = '❌ غير متصل';
                    statusEl.style.color = '#FF0000';
                }
            })
            .catch(() => {
                document.getElementById('wa-status').textContent = '❌ خطأ';
            });
    </script>
</body>
</html>
    `;
    res.send(html);
});

// Health check endpoint
app.get('/health', (req, res) => {
    const status = {
        status: 'ok',
        whatsapp: client ? (client.info ? 'ready' : 'initializing') : 'not_initialized',
        timestamp: new Date().toISOString()
    };
    res.json(status);
});

// Get QR Code
app.get('/qr', (req, res) => {
    if (isReady) {
        res.json({
            success: true,
            message: 'WhatsApp is already connected',
            qr_code: null
        });
    } else if (qrCode) {
        res.json({
            success: true,
            qr_code: qrCode
        });
    } else {
        res.json({
            success: false,
            message: 'QR Code not available yet. Please wait...'
        });
    }
});

// Send Message
app.post('/send', async (req, res) => {
    try {
        if (!isReady) {
            return res.status(503).json({
                success: false,
                message: 'WhatsApp client is not ready. Please scan QR code first.'
            });
        }

        const { phone, message, media_url, media_caption } = req.body;

        if (!phone || !message) {
            return res.status(400).json({
                success: false,
                message: 'Phone number and message are required'
            });
        }

        // Format phone number (remove + and spaces)
        let formattedPhone = phone.replace(/[^0-9]/g, '');
        
        // Add country code if not present
        if (!formattedPhone.startsWith('966') && !formattedPhone.startsWith('20')) {
            formattedPhone = '966' + formattedPhone; // Default to Saudi Arabia
        }

        const chatId = formattedPhone + '@c.us';

        // Check if number exists on WhatsApp
        const numberExists = await client.isRegisteredUser(chatId);
        if (!numberExists) {
            return res.status(404).json({
                success: false,
                message: 'Phone number is not registered on WhatsApp'
            });
        }

        // Send message with or without media
        let result;
        if (media_url) {
            const media = await MessageMedia.fromUrl(media_url);
            result = await client.sendMessage(chatId, media, {
                caption: media_caption || message
            });
        } else {
            result = await client.sendMessage(chatId, message);
        }

        res.json({
            success: true,
            message: 'Message sent successfully',
            message_id: result.id._serialized
        });

    } catch (error) {
        console.error('Error sending message:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send message',
            error: error.message
        });
    }
});

// Send Bulk Messages
app.post('/send-bulk', async (req, res) => {
    try {
        if (!isReady) {
            return res.status(503).json({
                success: false,
                message: 'WhatsApp client is not ready'
            });
        }

        const { messages } = req.body;

        if (!messages || !Array.isArray(messages)) {
            return res.status(400).json({
                success: false,
                message: 'Messages array is required'
            });
        }

        const results = [];

        for (const msg of messages) {
            try {
                let formattedPhone = msg.phone.replace(/[^0-9]/g, '');
                if (!formattedPhone.startsWith('966') && !formattedPhone.startsWith('20')) {
                    formattedPhone = '966' + formattedPhone;
                }

                const chatId = formattedPhone + '@c.us';
                const numberExists = await client.isRegisteredUser(chatId);

                if (numberExists) {
                    const result = await client.sendMessage(chatId, msg.message);
                    results.push({
                        phone: msg.phone,
                        success: true,
                        message_id: result.id._serialized
                    });
                } else {
                    results.push({
                        phone: msg.phone,
                        success: false,
                        error: 'Number not registered on WhatsApp'
                    });
                }

                // Delay between messages to avoid spam detection
                await new Promise(resolve => setTimeout(resolve, 2000));

            } catch (error) {
                results.push({
                    phone: msg.phone,
                    success: false,
                    error: error.message
                });
            }
        }

        res.json({
            success: true,
            results: results
        });

    } catch (error) {
        console.error('Error sending bulk messages:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send bulk messages',
            error: error.message
        });
    }
});

// Logout
app.post('/logout', async (req, res) => {
    try {
        await client.logout();
        isReady = false;
        qrCode = null;
        res.json({
            success: true,
            message: 'Logged out successfully'
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            message: 'Failed to logout',
            error: error.message
        });
    }
});

// Start Server
app.listen(PORT, () => {
    console.log(`🚀 WhatsApp Service running on port ${PORT}`);
    initializeClient();
});

// Graceful Shutdown
process.on('SIGINT', async () => {
    console.log('Shutting down gracefully...');
    if (client) {
        await client.destroy();
    }
    process.exit(0);
});
