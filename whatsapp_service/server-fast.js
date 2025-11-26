const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(bodyParser.json());

let client;
let isReady = false;
let qrCode = null;
let initStartTime = Date.now();

console.log('🚀 Starting WhatsApp Service (Fast Mode)...\n');

// Initialize with optimized settings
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
            '--disable-gpu',
            '--disable-web-security',
            '--disable-features=IsolateOrigins,site-per-process',
            '--disable-site-isolation-trials',
            '--disable-blink-features=AutomationControlled'
        ],
        executablePath: '/usr/bin/google-chrome'
    }
});

// Events
client.on('qr', (qr) => {
    const elapsed = ((Date.now() - initStartTime) / 1000).toFixed(1);
    console.log(`\n📱 QR Code received after ${elapsed}s!\n`);
    qrcode.generate(qr, { small: true });
    console.log('\n✅ Scan with WhatsApp app\n');
    console.log(`📱 Or visit: http://localhost:${PORT}/qr\n`);
    qrCode = qr;
    isReady = false;
});

client.on('ready', () => {
    const elapsed = ((Date.now() - initStartTime) / 1000).toFixed(1);
    console.log(`\n🎉 WhatsApp READY after ${elapsed}s! 🎉\n`);
    isReady = true;
    qrCode = null;
});

client.on('authenticated', () => {
    console.log('✅ Authenticated!\n');
});

client.on('auth_failure', (msg) => {
    console.error('❌ Auth failure:', msg);
    console.log('💡 Try deleting whatsapp_session/ folder\n');
});

client.on('disconnected', (reason) => {
    console.log('❌ Disconnected:', reason);
    isReady = false;
});

client.on('loading_screen', (percent, message) => {
    console.log(`⏳ Loading: ${percent}% - ${message}`);
});

// Initialize
console.log('🔄 Initializing...\n');
client.initialize().catch(err => {
    console.error('❌ Init error:', err.message);
    console.log('\n💡 Solutions:');
    console.log('1. Delete whatsapp_session/ folder');
    console.log('2. Install chromium: sudo apt install chromium-browser');
    console.log('3. Check logs above for details\n');
});

// Routes
app.get('/', (req, res) => {
    const status = isReady ? '✅ Connected' : (qrCode ? '📱 Waiting for QR scan' : '⏳ Initializing');
    res.send(`
        <html>
        <head><title>WhatsApp Service</title>
        <meta http-equiv="refresh" content="5">
        </head>
        <body style="font-family: Arial; padding: 40px; text-align: center;">
            <h1>📱 WhatsApp Service</h1>
            <h2>${status}</h2>
            <p><a href="/health">Health</a> | <a href="/qr">QR Code</a></p>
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
        res.json({ success: false, message: 'Initializing... please wait' });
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
        res.json({ success: true, message: 'Sent' });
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

// Start
app.listen(PORT, () => {
    console.log(`✅ Server running on port ${PORT}\n`);
});

// Graceful shutdown
process.on('SIGINT', async () => {
    console.log('\n👋 Shutting down...');
    if (client) {
        await client.destroy();
    }
    process.exit(0);
});
