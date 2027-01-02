// Web Push crypto checked against an independent Node-crypto implementation of the RECEIVER side
// (RFC 8291 decrypt) and a node:crypto ES256 verify of the VAPID JWT. No network.
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { readFileSync } from 'node:fs';
import { generateVapid, vapidAuthorization, encryptPayload, b64u, unb64u, sendPush } from '../supabase/functions/push-dispatch/webpush.mjs';
import { inQuietHours, buildNotification, planDue, localMinutes, staleRefIds, canSeeReminder, testCooldown } from '../supabase/functions/push-dispatch/schedule.mjs';
// Browser side keys
const ua = crypto.createECDH('prime256v1'); ua.generateKeys();
const uaPub = ua.getPublicKey(); const authSecret = crypto.randomBytes(16);
const payload = JSON.stringify({ title: 'PawDays 提醒', body: '小白：用藥時間（08:00）' });
const body = await encryptPayload(payload, b64u(uaPub), b64u(authSecret));
// receiver decrypt (independent implementation)
const buf = Buffer.from(body);
const salt = buf.subarray(0, 16), rs = buf.readUInt32BE(16), idlen = buf[20], asPub = buf.subarray(21, 21 + idlen), ct = buf.subarray(21 + idlen);
assert.equal(rs, 4096); assert.equal(idlen, 65);
const shared = ua.computeSecret(asPub);
const hk = (s, ikm, info, len) => Buffer.from(crypto.hkdfSync('sha256', ikm, s, info, len));
const ikm = hk(authSecret, shared, Buffer.concat([Buffer.from('WebPush: info\0'), uaPub, asPub]), 32);
const cek = hk(salt, ikm, Buffer.from('Content-Encoding: aes128gcm\0'), 16);
const nonce = hk(salt, ikm, Buffer.from('Content-Encoding: nonce\0'), 12);
const d = crypto.createDecipheriv('aes-128-gcm', cek, nonce); d.setAuthTag(ct.subarray(ct.length - 16));
const plain = Buffer.concat([d.update(ct.subarray(0, ct.length - 16)), d.final()]);
assert.equal(plain[plain.length - 1], 2, 'last-record delimiter');
assert.equal(plain.subarray(0, plain.length - 1).toString('utf8'), payload);
// a second encryption uses fresh salt and server key
const body2 = await encryptPayload(payload, b64u(uaPub), b64u(authSecret));
assert.notDeepEqual(Buffer.from(body2).subarray(0, 16), salt);
await assert.rejects(encryptPayload(payload, b64u(Buffer.alloc(65, 1)).slice(0, 10), b64u(authSecret)));
await assert.rejects(encryptPayload('x'.repeat(4000), b64u(uaPub), b64u(authSecret)), /too large/);
// VAPID
const vapid = await generateVapid();
assert.equal(unb64u(vapid.publicKey).length, 65);
const header = await vapidAuthorization('https://web.push.apple.com/abc', vapid.publicKey, vapid.privateJwk, 'https://github.com/versonever-cpu', 1_800_000_000_000);
const m = /^vapid t=([^.]+)\.([^.]+)\.([^,]+), k=(.+)$/.exec(header); assert.ok(m, header);
const claims = JSON.parse(Buffer.from(unb64u(m[2])).toString());
assert.equal(claims.aud, 'https://web.push.apple.com'); assert.equal(claims.exp, 1_800_000_000 + 43200); assert.ok(claims.sub.startsWith('https://'));
const pubKeyObj = crypto.createPublicKey({ key: { kty: 'EC', crv: 'P-256', x: vapid.privateJwk.x, y: vapid.privateJwk.y }, format: 'jwk' });
assert.ok(crypto.verify('sha256', Buffer.from(m[1] + '.' + m[2]), { key: pubKeyObj, dsaEncoding: 'ieee-p1363' }, Buffer.from(unb64u(m[3]))), 'JWT signature verifies');
assert.equal(m[4], vapid.publicKey);
// sendPush maps 410 to gone, sends required headers
const seen = [];
const r = await sendPush({ endpoint: 'https://fcm.googleapis.com/fcm/send/x', p256dh: b64u(uaPub), auth_key: b64u(authSecret) }, payload, { ...vapid, subject: 'https://github.com/versonever-cpu' }, async (url, init) => { seen.push(init.headers); return { status: 410 }; });
assert.deepEqual(r, { status: 410, gone: true });
assert.equal(seen[0]['Content-Encoding'], 'aes128gcm'); assert.equal(seen[0]['TTL'], '3600');
// schedule helpers
const t = new Date('2026-11-05T14:30:00Z'); // 22:30 Taipei
assert.equal(localMinutes(t, 'Asia/Taipei'), 22 * 60 + 30);
assert.equal(inQuietHours(t, 'Asia/Taipei', '22:00', '07:00'), true);
assert.equal(inQuietHours(t, 'Asia/Taipei', '07:00', '22:00'), false);
assert.equal(inQuietHours(t, 'Asia/Taipei', null, null), false);
const generic = buildNotification([{ kind: 'med', label: '小白：假藥' }], false);
assert.ok(!generic.body.includes('小白') && !generic.body.includes('假藥'), 'generic text never leaks names');
const detailed = buildNotification([{ kind: 'med', label: '小白：假藥', slot_time: '08:00:00' }], true);
assert.equal(detailed.body, '小白：假藥（08:00）');
assert.match(buildNotification([1, 2, 3, 4, 5, 6].map(i => ({ kind: 'daily', label: 'x' + i })), true).body, /還有 2 項/);
const plan = planDue([
  { id: 'a', owner_id: 'u1', pet_id: 'p1', kind: 'med', ref_id: 'm1', slot_on: '2026-11-05', slot_time: '08:00:00' },
  { id: 'b', owner_id: 'u1', pet_id: 'p1', kind: 'med', ref_id: 'm2', slot_on: '2026-11-05', slot_time: '08:00:00' },
  { id: 'c', owner_id: 'u2', pet_id: 'p9', kind: 'daily', ref_id: null, slot_on: '2026-11-05', slot_time: '20:00:00' },
  { id: 'd', owner_id: 'u1', pet_id: 'p2', kind: 'routine', ref_id: 'r1', slot_on: '2026-11-05', slot_time: '09:00:00' }
], new Set(['m1|2026-11-05|08:00']), new Set(['p2']));
assert.deepEqual(plan.skip.sort(), ['a', 'd']);
assert.deepEqual([...plan.byOwner.keys()].sort(), ['u1', 'u2']);
const plan2 = planDue([
  { id: 'v', owner_id: 'u1', pet_id: 'p1', kind: 'visit', ref_id: 'h1', slot_on: '2026-11-06', slot_time: '20:00:00' },
  { id: 'w', owner_id: 'u1', pet_id: 'p1', kind: 'visit', ref_id: 'h2', slot_on: '2026-11-06', slot_time: '20:00:00' },
  { id: 'y', owner_id: 'u1', pet_id: 'p1', kind: 'anniversary', ref_id: null, slot_on: '2026-11-06', slot_time: '09:00:00' }
], new Set(), new Set(), new Set(['h2']));
assert.deepEqual(plan2.skip, ['w']);
assert.equal(plan2.byOwner.get('u1').length, 2);
assert.match(buildNotification([{ kind: 'visit' }], true).body, /回診提醒/);
assert.doesNotMatch(buildNotification([{ kind: 'visit', label: '小白：明天 10:30 回診' }], false).body, /小白/);
// batch 9: stale/visibility rules as pure functions, and the test-button cooldown
const NOW = Date.parse('2026-11-05T12:00:00Z');
const dueS = [{ kind: 'visit', ref_id: 'v-ok' }, { kind: 'visit', ref_id: 'v-gone' }, { kind: 'visit', ref_id: 'v-null' }, { kind: 'visit', ref_id: 'v-moved' }, { kind: 'visit', ref_id: 'v-bad' },
  { kind: 'routine', ref_id: 'r-ok' }, { kind: 'routine', ref_id: 'r-paused' }, { kind: 'routine', ref_id: 'r-gone' }, { kind: 'med', ref_id: 'm1' }, { kind: 'daily' }];
const st = staleRefIds(dueS, [{ id: 'v-ok', next_visit_at: '2026-11-05T14:00:00Z' }, { id: 'v-null', next_visit_at: null }, { id: 'v-moved', next_visit_at: '2026-11-05T08:00:00Z' }, { id: 'v-bad', next_visit_at: 'nope' }],
  [{ id: 'r-ok', paused: false }, { id: 'r-paused', paused: true }], NOW);
assert.deepEqual([...st].sort(), ['r-gone', 'r-paused', 'v-bad', 'v-gone', 'v-moved', 'v-null']);
assert.equal(staleRefIds(null, null, null, NOW).size, 0);
const petsV = [{ id: 'p1', owner_id: 'A' }], membersV = [{ pet_id: 'p1', member_id: 'C' }];
assert.equal(canSeeReminder({ pet_id: 'p1', owner_id: 'A' }, petsV, membersV), true);
assert.equal(canSeeReminder({ pet_id: 'p1', owner_id: 'C' }, petsV, membersV), true);
assert.equal(canSeeReminder({ pet_id: 'p1', owner_id: 'B' }, petsV, membersV), false, 'removed family member gets nothing');
assert.equal(canSeeReminder({ pet_id: 'p9', owner_id: 'A' }, petsV, membersV), false, 'deleted pet gets nothing');
assert.equal(canSeeReminder({ pet_id: null, owner_id: 'A' }, [], []), true);
assert.equal(testCooldown([{ last_sent_at: null }, {}], NOW), 0);
assert.equal(testCooldown([{ last_sent_at: '2026-11-05T11:59:30Z' }, { last_sent_at: '2026-11-05T11:50:00Z' }], NOW), 30);
assert.equal(testCooldown([{ last_sent_at: '2026-11-05T11:59:00Z' }], NOW), 0);
assert.equal(testCooldown([{ last_sent_at: '2026-11-05T12:30:00Z' }], NOW), 60, 'clock skew never blocks for more than the window');
const src = readFileSync(new URL('../supabase/functions/push-dispatch/index.ts', import.meta.url), 'utf8');
assert.match(src, /testCooldown\(subs, now\.getTime\(\)\)/);assert.match(src, /429/);
assert.match(src, /staleRefIds\(due, visits, routines, now\.getTime\(\)\)/);assert.match(src, /canSeeReminder\(r, pets, members\)/);
console.log('PASS web push: RFC 8291 payload decrypts with an independent receiver, VAPID ES256 verifies, quiet hours, generic text, taken/memorial/stale-visit skip, visibility rules, test cooldown');
