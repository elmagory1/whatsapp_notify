'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {chatIdFor, validateAttachment, deliver, MAX_BYTES} = require('../whatsapp_service/delivery');
const pdf = {filename: 'فاتورة.pdf', mimetype: 'application/pdf', data: Buffer.from('%PDF-1.4\n%%EOF').toString('base64')};
class Media { constructor(mimetype, data, filename) { Object.assign(this, {mimetype, data, filename}); } }
function mock() {
    const calls = [];
    return {calls, client: {
        isRegisteredUser: async id => {calls.push(['registered', id]); return true;},
        getChatById: async id => {calls.push(['group', id]); return {isGroup: true};},
        sendMessage: async (...args) => {calls.push(['send', ...args]); return {id:{_serialized:'test-id'}};}
    }};
}
test('Libyan local, international, Egyptian, Saudi and group IDs', () => {
    for (const phone of ['0911234567','+218911234567','00218911234567','218911234567','218911234567@c.us'])
        assert.equal(chatIdFor(phone,'218'),'218911234567@c.us');
    assert.equal(chatIdFor('120363000000000000@g.us','218'),'120363000000000000@g.us');
    assert.equal(chatIdFor('501234567','966'),'966501234567@c.us');
    assert.equal(chatIdFor('+201012345678','218'),'201012345678@c.us');
    assert.throws(()=>chatIdFor('bad@g.us'));
});
test('PDF sent as named document with caption to individual', async () => {
    const {client,calls}=mock();
    assert.equal((await deliver(client,Media,{phone:'0911234567',country_code:'218',message:'invoice',attachment:pdf})).message_id,'test-id');
    assert.equal(calls[1][1],'218911234567@c.us');
    assert.equal(calls[1][2].data,pdf.data);
    assert.deepEqual(calls[1][3],{caption:'invoice',sendMediaAsDocument:true});
});
test('group uses group lookup and not phone registration', async () => {
    const {client,calls}=mock();
    await deliver(client,Media,{phone:'12345-67890@g.us',message:'report',attachment:pdf});
    assert.deepEqual(calls[0],['group','12345-67890@g.us']);
    assert.equal(calls[1][1],'12345-67890@g.us');
});
test('plain text remains supported', async () => {
    const {client,calls}=mock();
    await deliver(client,Media,{phone:'+218911234567',message:'hello'});
    assert.deepEqual(calls[1],['send','218911234567@c.us','hello']);
});
test('invalid base64, HTML as PDF, oversized, remote URL and traversal blocked', async () => {
    const {client,calls}=mock();
    for (const bad of [{...pdf,data:'a==='},{...pdf,data:Buffer.from('<html>').toString('base64')},
        {...pdf,data:Buffer.alloc(MAX_BYTES+1).toString('base64')},{...pdf,filename:'../private.pdf'}])
        assert.throws(()=>validateAttachment(bad));
    await assert.rejects(deliver(client,Media,{phone:'+218911234567',message:'x',media_url:'https://example.com/a.pdf'}));
    assert.equal(calls.length,0);
});
test('missing group and unregistered number never send', async () => {
    const {client,calls}=mock();
    client.getChatById=async()=>null;
    client.isRegisteredUser=async()=>false;
    await assert.rejects(deliver(client,Media,{phone:'12345@g.us',message:'x',attachment:pdf}));
    await assert.rejects(deliver(client,Media,{phone:'+218911234567',message:'x',attachment:pdf}));
    assert.equal(calls.length,0);
});
test('missing message ID is uncertain, not successful', async () => {
    const {client}=mock();
    client.sendMessage=async()=>undefined;
    await assert.rejects(deliver(client,Media,{phone:'218911234567',message:'x',attachment:pdf}),/uncertain/);
});
test('Libyan trunk-0, +218 country code, Arabic-Indic digits and group lookup errors', async () => {
    assert.equal(chatIdFor('+218 091 123 4567', '218'), '218911234567@c.us');
    assert.equal(chatIdFor('00218 092 555 4433', '+218'), '218925554433@c.us');
    assert.equal(chatIdFor('٠٩١١٢٣٤٥٦٧', '+218'), '218911234567@c.us');
    assert.equal(chatIdFor('911234567', '00218'), '218911234567@c.us');

    const {client} = mock();
    client.getChatById = async () => { throw new Error('Evaluation failed: chat not found'); };
    await assert.rejects(
        deliver(client, Media, {phone: '12345@g.us', message: 'x', attachment: pdf}),
        err => err.status === 404 && /Group not found/.test(err.message)
    );
});
