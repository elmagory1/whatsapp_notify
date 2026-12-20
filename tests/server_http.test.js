'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const Module = require('node:module');

let expressAvailable = true;
try {
    require.resolve('express');
    require.resolve('body-parser');
    require.resolve('dotenv');
} catch (_err) {
    expressAvailable = false;
}

class FakeMessageMedia {
    constructor(mimetype, data, filename) {
        Object.assign(this, { mimetype, data, filename });
    }
}

function loadCreateApp() {
    const origLoad = Module._load;
    Module._load = function (request, parent, isMain) {
        if (request === 'whatsapp-web.js') {
            return { Client: class {}, LocalAuth: class {}, MessageMedia: FakeMessageMedia };
        }
        if (request === 'qrcode-terminal') {
            return { generate() {} };
        }
        return origLoad.apply(this, arguments);
    };
    try {
        delete require.cache[require.resolve('../whatsapp_service/server')];
        return require('../whatsapp_service/server').createApp;
    } finally {
        Module._load = origLoad;
    }
}

function request(port, method, path, headers = {}, body = null) {
    return new Promise((resolve, reject) => {
        const payload = body == null ? null : (typeof body === 'string' ? body : JSON.stringify(body));
        const req = http.request({
            hostname: '127.0.0.1',
            port,
            path,
            method,
            headers: {
                ...(payload != null ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(payload) } : {}),
                ...headers
            }
        }, res => {
            const chunks = [];
            res.on('data', chunk => chunks.push(chunk));
            res.on('end', () => {
                const raw = Buffer.concat(chunks).toString('utf8');
                let json = null;
                try { json = JSON.parse(raw); } catch (_e) {}
                resolve({ status: res.statusCode, raw, json });
            });
        });
        req.on('error', reject);
        if (payload != null) req.write(payload);
        req.end();
    });
}

test('HTTP server auth, health, groups, PDF send, 401/413/400/502/503 handling', { skip: !expressAvailable }, async () => {
    const createApp = loadCreateApp();
    const token = 'a'.repeat(32);
    let ready = true;
    let qr = null;
    const sent = [];

    const mockClient = {
        getChats: async () => [
            { isGroup: true, id: { _serialized: '120363000000000000@g.us' }, name: 'الإدارة المالية' },
            { isGroup: false, id: { _serialized: '218911234567@c.us' }, name: 'عميل' }
        ],
        getChatById: async id => (id === '120363000000000000@g.us' ? { isGroup: true } : null),
        isRegisteredUser: async id => id === '218911234567@c.us',
        sendMessage: async (...args) => {
            sent.push(args);
            if (args[1] === 'NO_ID') return {};
            return { id: { _serialized: 'msg-' + sent.length } };
        },
        logout: async () => {}
    };

    assert.throws(() => createApp({ token: 'short' }), /at least 32 characters/);

    const app = createApp({
        token,
        getClient: () => mockClient,
        getIsReady: () => ready,
        getQrCode: () => qr,
        MessageMedia: FakeMessageMedia,
        bulkDelayMs: 0
    });

    const server = await new Promise(resolve => {
        const s = app.listen(0, '127.0.0.1', () => resolve(s));
    });
    const { port } = server.address();

    try {
        // 1. /health requires no auth and returns expected Frappe fields
        const health = await request(port, 'GET', '/health');
        assert.equal(health.status, 200);
        assert.equal(health.json.whatsapp_ready, true);
        assert.equal(health.json.has_qr, false);

        // 2. Protected routes reject missing or wrong API key with 401
        for (const [method, path] of [['GET', '/qr'], ['GET', '/groups'], ['POST', '/send'], ['POST', '/send-bulk'], ['POST', '/logout']]) {
            const unauth = await request(port, method, path);
            assert.equal(unauth.status, 401, `${method} ${path} must reject missing key`);
            const wrong = await request(port, method, path, { 'X-Whatsapp-Key': 'b'.repeat(32) });
            assert.equal(wrong.status, 401, `${method} ${path} must reject wrong key`);
        }

        // 3. /groups returns only groups with valid key
        const groups = await request(port, 'GET', '/groups', { 'X-Whatsapp-Key': token });
        assert.equal(groups.status, 200);
        assert.deepEqual(groups.json.groups, [{ id: '120363000000000000@g.us', name: 'الإدارة المالية' }]);

        // 4. /send delivers Base64 PDF to Libyan individual and WhatsApp group
        const pdfB64 = Buffer.from('%PDF-1.4\n%%EOF').toString('base64');
        const ind = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token }, {
            phone: '0911234567',
            country_code: '218',
            message: 'فاتورة مبيعات',
            attachment: { filename: 'SINV-001.pdf', mimetype: 'application/pdf', data: pdfB64 }
        });
        assert.equal(ind.status, 200);
        assert.equal(ind.json.success, true);
        assert.ok(ind.json.message_id);

        const grp = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token }, {
            phone: '120363000000000000@g.us',
            message: 'تقرير المبيعات',
            attachment: { filename: 'Sales_Register.pdf', mimetype: 'application/pdf', data: pdfB64 }
        });
        assert.equal(grp.status, 200);
        assert.equal(grp.json.success, true);

        // 5. /send rejects remote media_url (400), invalid JSON (400), oversized >15MB (413), missing message ID (502)
        const ssrf = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token }, {
            phone: '0911234567', country_code: '218', message: 'hi', media_url: 'https://evil.example/a.pdf'
        });
        assert.equal(ssrf.status, 400);

        const badJson = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token }, '{bad json');
        assert.equal(badJson.status, 400);

        const tooLarge = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token },
            JSON.stringify({ phone: '0911234567', message: 'x'.repeat(16 * 1024 * 1024) })
        );
        assert.equal(tooLarge.status, 413);

        const noId = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token }, {
            phone: '0911234567', country_code: '218', message: 'NO_ID'
        });
        assert.equal(noId.status, 502);

        // 6. /send-bulk handles partial failure cleanly
        const bulk = await request(port, 'POST', '/send-bulk', { 'X-Whatsapp-Key': token }, {
            messages: [
                { phone: '0911234567', country_code: '218', message: 'ok' },
                { phone: '0999999999', country_code: '218', message: 'unregistered' }
            ]
        });
        assert.equal(bulk.status, 200);
        assert.equal(bulk.json.success, false);
        assert.equal(bulk.json.results[0].success, true);
        assert.equal(bulk.json.results[1].success, false);

        // 7. When not ready, /send & /groups return 503 and /qr returns qr_code
        ready = false;
        qr = 'TEST-QR-DATA';
        const notReady = await request(port, 'POST', '/send', { 'X-Whatsapp-Key': token }, {
            phone: '0911234567', message: 'hi'
        });
        assert.equal(notReady.status, 503);

        const qrRes = await request(port, 'GET', '/qr', { 'X-Whatsapp-Key': token });
        assert.equal(qrRes.status, 200);
        assert.equal(qrRes.json.qr_code, 'TEST-QR-DATA');
    } finally {
        await new Promise(resolve => server.close(resolve));
    }
});
