const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(bodyParser.json());

// WhatsApp Client
let client;
let isReady = false;
let qrCode = null;

console.log('🚀 Starting WhatsApp Service...');

// Initialize WhatsApp Client with timeout
const initTimeout = setTimeout(() => {
    console.log('⚠️  Initialization taking too long, this is normal for first time...');
    console.log('⏳ Please wait, loading WhatsApp Web...');
}, 30000);

client = new Client({
    authStrategy: new LocalAuth({
        dataPath: './whatsapp_session'
    }),
    puppeteer: {
        headless: true,
        timeout: 120000, // 2 minutes timeout
        args: [
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-dev-shm-usage',
            '--disable-accelerated-2d-canvas',
            '--no-first-run',
            '--no-zygote',
            '--single-process',
            '--disable-gpu'
        ]
    }
});

// QR Code Event
client.on('qr', (qr) => {
    console.log('\n📱 QR Code received!\n');
    qrcode.generate(qr, { small: true });
    console.log('\n✅ Scan the QR code above with WhatsApp\n');
    qrCode = qr;
    isReady = false;
});

// Ready Event
client.on('ready', () => {
    clearTimeout(initTimeout);
    console.log('\n🎉🎉🎉 WhatsApp Client is READY! 🎉🎉🎉\n');
    console.log('✅ You can now send messages!');
    console.log('✅ Service URL: http://192.168.1.110:3000\n');
    isReady = true;
    qrCode = null;
});

// Authenticated Event
client.on('authenticated', () => {
    console.log('✅ WhatsApp authenticated!');
});

// Auth Failure
client.on('auth_failure', (msg) => {
    console.error('❌ Authentication failure:', msg);
});

// Disconnected
client.on('disconnected', (reason) => {
    console.log('❌ Disconnected:', reason);
    isReady = false;
});

// Initialize
console.log('🔄 Initializing WhatsApp Client...');
console.log('⏳ This may take 1-2 minutes, please be patient...\n');

client.initialize().catch(err => {
    clearTimeout(initTimeout);
    console.error('❌ Failed to initialize:', err.message);
    console.log('\n💡 Try restarting the service or check TROUBLESHOOTING.md\n');
});

// Routes
app.get('/', (req, res) => {
    res.send(`
        <html dir="rtl">
        <head><title>WhatsApp Service</title></head>
        <body style="font-family: Arial; padding: 40px; text-align: center;">
            <h1>📱 WhatsApp Notify Service</h1>
            <p>الحالة: ${isReady ? '✅ متصل' : '⏳ جاري الاتصال...'}</p>
            <p><a href="/health">فحص الحالة</a> | <a href="/qr">QR Code</a></p>
        </body>
        </html>
    `);
});

app.get('/health', (req, res) => {
    res.json({
        status: 'ok',
        whatsapp: isReady ? 'ready' : (qrCode ? 'waiting_for_qr' : 'initializing'),
        timestamp: new Date().toISOString()
    });
});

app.get('/qr', (req, res) => {
    if (isReady) {
        res.json({ success: true, message: 'Already connected' });
    } else if (qrCode) {
        res.json({ success: true, qr_code: qrCode });
    } else {
        res.json({ success: false, message: 'QR Code not available yet' });
    }
});

app.post('/send', async (req, res) => {
    if (!isReady) {
        return res.status(503).json({ success: false, message: 'WhatsApp not ready' });
    }

    const { phone, message } = req.body;
    
    if (!phone || !message) {
        return res.status(400).json({ success: false, message: 'Phone and message required' });
    }

    try {
        const chatId = phone.includes('@') ? phone : `${phone}@c.us`;
        await client.sendMessage(chatId, message);
        res.json({ success: true, message: 'Message sent' });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
});

app.post('/send-bulk', async (req, res) => {
    if (!isReady) {
        return res.status(503).json({ success: false, message: 'WhatsApp not ready' });
    }

    const { messages } = req.body;
    
    if (!messages || !Array.isArray(messages)) {
        return res.status(400).json({ success: false, message: 'Messages array required' });
    }

    const results = [];
    
    for (const msg of messages) {
        try {
            const chatId = msg.phone.includes('@') ? msg.phone : `${msg.phone}@c.us`;
            await client.sendMessage(chatId, msg.message);
            results.push({ phone: msg.phone, success: true });
            await new Promise(resolve => setTimeout(resolve, 2000));
        } catch (error) {
            results.push({ phone: msg.phone, success: false, error: error.message });
        }
    }

    res.json({ success: true, results });
});

// Start Server
app.listen(PORT, () => {
    console.log(`✅ Server running on port ${PORT}`);
});

// Graceful Shutdown
process.on('SIGINT', async () => {
    console.log('Shutting down...');
    if (client) {
        await client.destroy();
    }
    process.exit(0);
});
