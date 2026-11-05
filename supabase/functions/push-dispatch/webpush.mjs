// Minimal Web Push (RFC 8291 aes128gcm payload + RFC 8292 VAPID) on WebCrypto only.
// Runs unchanged in Deno (Edge Functions) and Node 20+ (tests). No third-party crypto.
const subtle = globalThis.crypto.subtle;
const enc = new TextEncoder();
export function b64u(bytes) { let s = ''; const b = new Uint8Array(bytes); for (let i = 0; i < b.length; i++) s += String.fromCharCode(b[i]); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
export function unb64u(text) { const t = String(text).replace(/-/g, '+').replace(/_/g, '/'); const s = atob(t + '='.repeat((4 - t.length % 4) % 4)); const out = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i); return out; }
function concat(...parts) { const n = parts.reduce((a, p) => a + p.length, 0), out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out; }
async function hkdf(salt, ikm, info, length) {
  const key = await subtle.importKey('raw', ikm, 'HKDF', false, ['deriveBits']);
  return new Uint8Array(await subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt, info }, key, length * 8));
}
/** Generate a VAPID key pair. Returns { publicKey: base64url raw 65 bytes, privateJwk }. */
export async function generateVapid() {
  const pair = await subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  const raw = new Uint8Array(await subtle.exportKey('raw', pair.publicKey));
  return { publicKey: b64u(raw), privateJwk: await subtle.exportKey('jwk', pair.privateKey) };
}
/** VAPID Authorization header value for the push service of `endpoint`. */
export async function vapidAuthorization(endpoint, publicKey, privateJwk, subject, now = Date.now()) {
  const aud = new URL(endpoint).origin;
  const header = b64u(enc.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' })));
  const claims = b64u(enc.encode(JSON.stringify({ aud, exp: Math.floor(now / 1000) + 12 * 3600, sub: subject })));
  const key = await subtle.importKey('jwk', privateJwk, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const sig = new Uint8Array(await subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, enc.encode(header + '.' + claims)));
  return 'vapid t=' + header + '.' + claims + '.' + b64u(sig) + ', k=' + publicKey;
}
/** Encrypt `payload` (string) for a subscription {p256dh, auth} (base64url). Returns the request body bytes. */
export async function encryptPayload(payload, p256dh, authSecret, opts = {}) {
  const uaPublic = unb64u(p256dh), auth = unb64u(authSecret);
  if (uaPublic.length !== 65 || uaPublic[0] !== 4) throw new Error('bad p256dh');
  if (auth.length !== 16) throw new Error('bad auth');
  const pair = opts.serverKeys || await subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const asPublic = new Uint8Array(await subtle.exportKey('raw', pair.publicKey));
  const uaKey = await subtle.importKey('raw', uaPublic, { name: 'ECDH', namedCurve: 'P-256' }, false, []);
  const shared = new Uint8Array(await subtle.deriveBits({ name: 'ECDH', public: uaKey }, pair.privateKey, 256));
  const ikm = await hkdf(auth, shared, concat(enc.encode('WebPush: info\0'), uaPublic, asPublic), 32);
  const salt = opts.salt || globalThis.crypto.getRandomValues(new Uint8Array(16));
  const cek = await hkdf(salt, ikm, enc.encode('Content-Encoding: aes128gcm\0'), 16);
  const nonce = await hkdf(salt, ikm, enc.encode('Content-Encoding: nonce\0'), 12);
  const plain = concat(enc.encode(payload), new Uint8Array([2]));
  if (plain.length > 3993) throw new Error('payload too large');
  const aes = await subtle.importKey('raw', cek, 'AES-GCM', false, ['encrypt']);
  const cipher = new Uint8Array(await subtle.encrypt({ name: 'AES-GCM', iv: nonce }, aes, plain));
  const rs = new Uint8Array([0, 0, 16, 0]); // 4096
  return concat(salt, rs, new Uint8Array([65]), asPublic, cipher);
}
/** Send one push. Returns { status, gone } where gone means the subscription should be deleted. */
export async function sendPush(sub, payload, vapid, fetchImpl = fetch) {
  const body = await encryptPayload(payload, sub.p256dh, sub.auth_key);
  const res = await fetchImpl(sub.endpoint, { method: 'POST', headers: {
    'Authorization': await vapidAuthorization(sub.endpoint, vapid.publicKey, vapid.privateJwk, vapid.subject),
    'Content-Encoding': 'aes128gcm', 'Content-Type': 'application/octet-stream', 'TTL': '3600', 'Urgency': 'normal'
  }, body });
  return { status: res.status, gone: res.status === 404 || res.status === 410 };
}
