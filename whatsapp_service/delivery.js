'use strict';

const MAX_BYTES = 10 * 1024 * 1024;
const TYPES = {
    'application/pdf': '.pdf',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': '.xlsx',
    'text/csv': '.csv',
    'text/html': '.html'
};

function fail(message, status = 400) {
    throw Object.assign(new Error(message), { status });
}

function normalizeDigits(text) {
    return text.replace(/[\u0660-\u0669\u06F0-\u06F9]/g, ch => {
        const code = ch.charCodeAt(0);
        return String(code >= 0x06F0 ? code - 0x06F0 : code - 0x0660);
    });
}

function chatIdFor(phone, countryCode = '966') {
    if (typeof phone !== 'string') fail('Invalid recipient');
    const raw = normalizeDigits(phone.trim());
    if (/^\d+(?:-\d+)?@g\.us$/.test(raw)) return raw;
    if (/^[1-9]\d{7,14}@c\.us$/.test(raw)) return raw;
    if (!/^\+?[\d\s().-]+$/.test(raw)) fail('Invalid recipient');
    const cc = normalizeDigits(String(countryCode || '').trim()).replace(/^(?:\+|00)/, '');
    let digits = raw.replace(/\D/g, '');
    const international = raw.startsWith('+') || digits.startsWith('00');
    if (!raw.startsWith('+') && digits.startsWith('00')) digits = digits.slice(2);
    if (!international && (digits.startsWith('0') || digits.length === 9)) {
        if (!/^[1-9]\d{0,2}$/.test(cc)) fail('Invalid default country code');
        digits = cc + digits.replace(/^0+/, '');
    }
    if (/^2180[1-9]\d{7,8}$/.test(digits)) {
        digits = '218' + digits.slice(4);
    }
    if (!/^[1-9]\d{7,14}$/.test(digits)) fail('Invalid international number');
    return digits + '@c.us';
}

function validateAttachment(a) {
    if (!a || typeof a !== 'object' || !TYPES[a.mimetype]) fail('Unsupported attachment type');
    if (typeof a.filename !== 'string' || !a.filename.toLowerCase().endsWith(TYPES[a.mimetype]) ||
        /[\\/\x00-\x1f\x7f]/.test(a.filename) || a.filename.length > 180) fail('Invalid filename');
    if (typeof a.data !== 'string' || !a.data || a.data.length > Math.ceil(MAX_BYTES / 3) * 4 ||
        !/^[A-Za-z0-9+/]+={0,2}$/.test(a.data)) fail('Invalid or oversized attachment');
    const bytes = Buffer.from(a.data, 'base64');
    if (!bytes.length || bytes.length > MAX_BYTES || bytes.toString('base64') !== a.data) fail('Invalid or oversized attachment');
    if (a.mimetype === 'application/pdf' && bytes.subarray(0, 5).toString() !== '%PDF-') fail('Attachment is not a PDF');
    return a;
}

async function deliver(client, MessageMedia, payload) {
    const {phone, message, attachment, media_url, media_caption, country_code} = payload;
    if (typeof message !== 'string' || !message.trim()) fail('Message is required');
    if (media_url) fail('Remote media URLs are disabled; send an attachment instead');
    const chatId = chatIdFor(phone, country_code || process.env.DEFAULT_COUNTRY_CODE || '966');
    const a = attachment == null ? null : validateAttachment(attachment);
    if (chatId.endsWith('@g.us')) {
        let chat;
        try {
            chat = await client.getChatById(chatId);
        } catch (_err) {
            fail('Group not found', 404);
        }
        if (!chat || !chat.isGroup) fail('Group not found', 404);
    } else if (!(await client.isRegisteredUser(chatId))) {
        fail('Phone not registered on WhatsApp', 404);
    }
    const result = a
        ? await client.sendMessage(chatId, new MessageMedia(a.mimetype, a.data, a.filename), {
            caption: media_caption || message, sendMediaAsDocument: true
        })
        : await client.sendMessage(chatId, message);
    if (!result || !result.id || !result.id._serialized) fail('No message ID returned; delivery uncertain', 502);
    return {success: true, message_id: result.id._serialized};
}

module.exports = {chatIdFor, validateAttachment, deliver, MAX_BYTES};
