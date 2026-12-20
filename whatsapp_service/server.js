const { Client, LocalAuth, MessageMedia } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const express = require('express');
const bodyParser = require('body-parser');
const crypto = require('crypto');
const { deliver } = require('./delivery');
require('dotenv').config();

function createApp(options = {}) {
    const app = express();
    const PORT = options.port || process.env.PORT || 3000;
    const token = options.token !== undefined ? options.token : process.env.WHATSAPP_API_KEY;
    if (!token || token.length < 32) throw new Error('Set WHATSAPP_API_KEY (at least 32 characters)');

    const getClient = options.getClient || (() => null);
    const getIsReady = options.getIsReady || (() => false);
    const getIsAuthenticated = options.getIsAuthenticated || (() => false);
    const getQrCode = options.getQrCode || (() => null);
    const renderPdf = options.renderPdf || null;
    const onLogout = options.onLogout || (() => {});
    const MediaClass = options.MessageMedia || MessageMedia;
    const bulkDelayMs = options.bulkDelayMs !== undefined ? options.bulkDelayMs : 2000;

    // Middleware
    app.use((req, res, next) => {
        if (req.path === '/' || req.path === '/health') return next();
        const supplied = Buffer.from(req.get('X-Whatsapp-Key') || '');
        const expected = Buffer.from(token);
        if (supplied.length !== expected.length || !crypto.timingSafeEqual(supplied, expected))
            return res.status(401).json({success: false, message: 'Unauthorized'});
        next();
    });
    app.use(bodyParser.json({limit: '15mb'}));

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
                } else if (data.whatsapp === 'waiting_for_qr') {
                    statusEl.textContent = '📱 بانتظار مسح QR';
                    statusEl.style.color = '#FFA500';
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
    const isReady = getIsReady();
    const isAuthenticated = getIsAuthenticated();
    const qrCode = getQrCode();
    const status = {
        status: 'ok',
        whatsapp: isReady ? 'ready' : (isAuthenticated ? 'authenticating' : (qrCode ? 'waiting_for_qr' : 'initializing')),
        whatsapp_ready: isReady,
        whatsapp_authenticated: isAuthenticated,
        has_qr: Boolean(qrCode),
        timestamp: new Date().toISOString()
    };
    res.json(status);
});

// Get QR Code
app.get('/qr', (req, res) => {
    const isReady = getIsReady();
    const isAuthenticated = getIsAuthenticated();
    const qrCode = getQrCode();
    if (isReady) {
        res.json({
            success: true,
            ready: true,
            message: 'WhatsApp is already connected',
            qr_code: null
        });
    } else if (isAuthenticated) {
        res.json({
            success: true,
            authenticating: true,
            message: 'WhatsApp authenticated, finalizing connection...',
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

app.get('/groups', async (req, res) => {
    if (!getIsReady()) return res.status(503).json({success: false, message: 'WhatsApp not ready'});
    try {
        const chats = await getClient().getChats();
        const groups = chats
            .filter(c => c && c.isGroup && c.id && c.id._serialized)
            .map(c => ({
                id: c.id._serialized,
                name: String(c.name || (c.groupMetadata && c.groupMetadata.subject) || '').trim()
            }))
            .sort((a, b) => {
                if (Boolean(a.name) !== Boolean(b.name)) return a.name ? -1 : 1;
                return a.name.localeCompare(b.name, 'ar');
            });
        res.json({success: true, groups});
    } catch (error) {
        res.status(502).json({success: false, message: 'Could not fetch groups'});
    }
});

// Render HTML to PDF using Chromium (full Arabic, RTL, Flexbox, and Web Fonts support)
app.post('/render-pdf', async (req, res) => {
    const body = req.body || {};
    const html = body.html;
    if (typeof html !== 'string' || !html.trim() || html.length > 10 * 1024 * 1024) {
        return res.status(400).json({success: false, message: 'Provide non-empty HTML up to 10 MB'});
    }
    const format = typeof body.format === 'string' && body.format.length <= 20 ? body.format : 'A4';
    const preferCssPageSize = body.prefer_css_page_size !== false;

    if (renderPdf) {
        try {
            const pdfBuffer = await renderPdf({html, format, preferCssPageSize});
            return res.json({success: true, data: Buffer.from(pdfBuffer).toString('base64')});
        } catch (error) {
            return res.status(502).json({success: false, message: error.message || 'PDF render failed'});
        }
    }

    const activeClient = getClient();
    const browser = activeClient && activeClient.pupBrowser;
    if (!browser || (typeof browser.connected === 'boolean' && !browser.connected)) {
        return res.status(503).json({success: false, message: 'Chromium browser not ready'});
    }

    let page;
    try {
        page = await browser.newPage();
        await page.setRequestInterception(true);
        page.on('request', (interceptedReq) => {
            const reqUrl = interceptedReq.url() || '';
            if (
                reqUrl.startsWith('data:') ||
                reqUrl.startsWith('about:') ||
                reqUrl.startsWith('https://fonts.googleapis.com/') ||
                reqUrl.startsWith('https://fonts.gstatic.com/')
            ) {
                interceptedReq.continue();
            } else {
                interceptedReq.abort();
            }
        });
        await page.emulateMediaType('print');
        await page.setContent(html, {waitUntil: 'networkidle0', timeout: 30000});
        await page.evaluate(() => (document.fonts ? document.fonts.ready : Promise.resolve())).catch(() => {});
        const pdfBuffer = await page.pdf({
            format,
            printBackground: true,
            preferCSSPageSize: preferCssPageSize
        });
        return res.json({success: true, data: Buffer.from(pdfBuffer).toString('base64')});
    } catch (error) {
        return res.status(502).json({success: false, message: error.message || 'PDF render failed'});
    } finally {
        if (page) {
            await page.close().catch(() => {});
        }
    }
});

// One delivery pipeline for all entry points.
app.post('/send', async (req, res) => {
    if (!getIsReady()) return res.status(503).json({success: false, message: 'WhatsApp not ready'});
    try {
        res.json(await deliver(getClient(), MediaClass, req.body || {}));
    } catch (error) {
        res.status(error.status || 502).json({success: false, message: error.message || 'Delivery failed'});
    }
});

app.post('/send-bulk', async (req, res) => {
    if (!getIsReady()) return res.status(503).json({success: false, message: 'WhatsApp not ready'});
    const messages = req.body && req.body.messages;
    if (!Array.isArray(messages) || !messages.length || messages.length > 100)
        return res.status(400).json({success: false, message: 'Provide 1–100 messages'});
    const results = [];
    for (let i = 0; i < messages.length; i++) {
        const msg = messages[i];
        try {
            if (!msg || typeof msg !== 'object') throw new Error('Invalid message entry');
            results.push({phone: msg.phone, ...await deliver(getClient(), MediaClass, msg)});
        } catch (error) {
            results.push({phone: msg && msg.phone, success: false, error: error.message});
        }
        if (i < messages.length - 1 && bulkDelayMs > 0) {
            await new Promise(resolve => setTimeout(resolve, bulkDelayMs));
        }
    }
    res.json({success: results.every(r => r.success), results});
});

app.use((error, req, res, next) => {
    if (error.type === 'entity.too.large')
        return res.status(413).json({success: false, message: 'Request exceeds 15 MB'});
    if (error.type === 'entity.parse.failed')
        return res.status(400).json({success: false, message: 'Invalid JSON'});
    next(error);
});

// Logout
app.post('/logout', async (req, res) => {
    try {
        const activeClient = getClient();
        if (activeClient) {
            await activeClient.logout();
        }
        onLogout();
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

    return app;
}

function startServer() {
    const PORT = process.env.PORT || 3000;
    let client;
    let isReady = false;
    let isAuthenticated = false;
    let qrCode = null;

    function initializeClient() {
        client = new Client({
            authStrategy: new LocalAuth({
                dataPath: './whatsapp_session'
            }),
            puppeteer: {
                headless: true,
                timeout: 120000,
                ...(process.env.CHROME_EXECUTABLE ? {executablePath: process.env.CHROME_EXECUTABLE} : {}),
                args: [
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--no-first-run',
                    '--disable-gpu'
                ]
            }
        });

        client.on('qr', (qr) => {
            console.log('\n📱 QR Code received! Scan it with WhatsApp:\n');
            qrcode.generate(qr, { small: true });
            console.log('\n✅ QR Code is now available at: http://localhost:3000/qr\n');
            qrCode = qr;
            isReady = false;
            isAuthenticated = false;
        });

        client.on('ready', () => {
            console.log('✅ WhatsApp Client is ready!');
            isReady = true;
            isAuthenticated = true;
            qrCode = null;
        });

        client.on('authenticated', () => {
            console.log('✅ WhatsApp Client authenticated!');
            isAuthenticated = true;
            qrCode = null;
        });

        client.on('auth_failure', (msg) => {
            console.error('❌ Authentication failure:', msg);
            isReady = false;
            isAuthenticated = false;
            qrCode = null;
        });

        client.on('disconnected', (reason) => {
            console.log('❌ WhatsApp Client disconnected:', reason);
            isReady = false;
            isAuthenticated = false;
            qrCode = null;
        });

        client.on('loading_screen', (percent, message) => {
            console.log(`⏳ Loading: ${percent}% - ${message}`);
        });

        console.log('🔄 Initializing WhatsApp Client...');
        client.initialize().catch(err => {
            console.error('❌ Failed to initialize WhatsApp Client:', err);
        });
    }

    const app = createApp({
        port: PORT,
        getClient: () => client,
        getIsReady: () => isReady,
        getIsAuthenticated: () => isAuthenticated,
        getQrCode: () => qrCode,
        onLogout: () => {
            isReady = false;
            isAuthenticated = false;
            qrCode = null;
        }
    });

    const server = app.listen(PORT, '127.0.0.1', () => {
        console.log(`🚀 WhatsApp Service running on port ${PORT}`);
        initializeClient();
    });

    let shuttingDown = false;
    async function shutdown(signal) {
        if (shuttingDown) return;
        shuttingDown = true;
        console.log(`Shutting down gracefully (${signal})...`);
        server.close();
        if (client) {
            try {
                await client.destroy();
            } catch (err) {
                console.error('Error destroying WhatsApp client:', err);
            }
        }
        process.exit(0);
    }

    process.on('SIGINT', () => shutdown('SIGINT'));
    process.on('SIGTERM', () => shutdown('SIGTERM'));

    return { app, server };
}

if (require.main === module) {
    startServer();
}

module.exports = { createApp, startServer };
