// PawDays: send due Web Push reminders.
// Called two ways (verify_jwt=false; this function authenticates itself):
//   1. pg_cron every 10 minutes with header x-pawdays-cron = pawdays_private.push_config.cron_secret -> dispatch due rows.
//   2. The signed-in app with its own JWT and {action:'test'} -> one test notification to the caller's devices.
// Never sends doses or medical text; names appear only when the user turned on "顯示毛孩名稱" for that device.
import { createClient } from 'npm:@supabase/supabase-js@2.45.4';
import { generateVapid, sendPush } from './webpush.mjs';
import { buildNotification, inQuietHours, planDue } from './schedule.mjs';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const validUserId = (id: unknown) => typeof id === 'string' && UUID.test(id);
const corsHeaders = (origin: string, allowed?: string): Record<string, string> => {
  const list = String(allowed || '').split(',').map(s => s.trim()).filter(Boolean);
  const allow = !list.length ? '*' : list.includes(origin) ? origin : list[0];
  return { 'Access-Control-Allow-Origin': allow, 'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Vary': 'Origin' };
};
const SUBJECT = 'https://github.com/versonever-cpu';
const json = (body: unknown, status: number, headers: Record<string, string>) =>
  new Response(JSON.stringify(body), { status, headers: { ...headers, 'Content-Type': 'application/json' } });
const safeEqual = (a: string, b: string) => {
  if (!a || !b || a.length !== b.length) return false;
  let x = 0; for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i); return x === 0;
};

async function vapidKeys(admin: any) {
  const { data, error } = await admin.rpc('pawdays_push_config');
  if (error) throw error;
  let row = (data || [])[0];
  if (!row) throw new Error('push config missing');
  if (!row.vapid_public) {
    const keys = await generateVapid();
    await admin.rpc('pawdays_push_set_vapid', { p_public: keys.publicKey, p_private: keys.privateJwk });
    row = ((await admin.rpc('pawdays_push_config')).data || [])[0];
  }
  return { cronSecret: row.cron_secret as string, vapid: { publicKey: row.vapid_public, privateJwk: row.vapid_private_jwk, subject: SUBJECT } };
}

async function deliver(admin: any, subs: any[], reminders: any[], vapid: any, now: Date, ignoreQuiet = false) {
  let sent = 0, gone = 0, quiet = 0;
  for (const sub of subs) {
    if (!ignoreQuiet && inQuietHours(now, sub.time_zone || 'Asia/Taipei', sub.quiet_start, sub.quiet_end)) { quiet++; continue; }
    const note = buildNotification(reminders, !!sub.detail);
    try {
      const r = await sendPush(sub, JSON.stringify(note), vapid);
      if (r.gone) { gone++; await admin.from('push_subscriptions').delete().eq('id', sub.id); }
      else if (r.status >= 200 && r.status < 300) { sent++; await admin.from('push_subscriptions').update({ last_sent_at: now.toISOString(), fail_count: 0 }).eq('id', sub.id); }
      else await admin.from('push_subscriptions').update({ fail_count: (sub.fail_count || 0) + 1 }).eq('id', sub.id);
    } catch (e) {
      console.error('push failed', sub.id, (e as Error)?.message);
      await admin.from('push_subscriptions').update({ fail_count: (sub.fail_count || 0) + 1 }).eq('id', sub.id);
    }
  }
  return { sent, gone, quiet };
}

Deno.serve(async (req: Request) => {
  const cors = corsHeaders(req.headers.get('Origin') || '', Deno.env.get('PAWDAYS_ALLOWED_ORIGINS'));
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  if (req.method !== 'POST') return json({ error: 'method' }, 405, cors);
  const url = Deno.env.get('SUPABASE_URL'), service = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');
  if (!url || !service) return json({ error: 'config' }, 500, cors);
  const admin = createClient(url, service, { auth: { persistSession: false, autoRefreshToken: false } });
  let body: any = {};
  try { body = await req.json(); } catch { /* empty */ }
  const now = new Date();
  try {
    const { cronSecret, vapid } = await vapidKeys(admin);
    if (body?.action === 'test') {
      const auth = req.headers.get('Authorization') || '';
      if (!auth.startsWith('Bearer ')) return json({ error: 'auth' }, 401, cors);
      const { data: who } = await admin.auth.getUser(auth.slice(7));
      const uid = who?.user?.id;
      if (!validUserId(uid)) return json({ error: 'auth' }, 401, cors);
      const { data: subs } = await admin.from('push_subscriptions').select('*').eq('owner_id', uid);
      if (!subs?.length) return json({ error: 'no-device' }, 404, cors);
      const result = await deliver(admin, subs, [{ kind: 'test' }], vapid, now, true);
      return json({ ok: true, ...result }, 200, cors);
    }
    if (!safeEqual(req.headers.get('x-pawdays-cron') || '', cronSecret)) return json({ error: 'auth' }, 401, cors);
    const since = new Date(now.getTime() - 30 * 60000).toISOString();
    const { data: due, error } = await admin.from('push_reminders').select('*').is('sent_at', null)
      .lte('fire_at', now.toISOString()).gt('fire_at', since).order('fire_at').limit(2000);
    if (error) throw error;
    if (!due?.length) return json({ ok: true, due: 0 }, 200, cors);
    const petIds = [...new Set(due.map((r: any) => r.pet_id).filter(Boolean))];
    const medIds = [...new Set(due.filter((r: any) => r.kind === 'med' && r.ref_id).map((r: any) => r.ref_id))];
    const { data: pets } = petIds.length ? await admin.from('pets').select('id,owner_id,profile_details').in('id', petIds) : { data: [] };
    const { data: members } = petIds.length ? await admin.from('pet_members').select('pet_id,member_id').in('pet_id', petIds) : { data: [] };
    const { data: logs } = medIds.length ? await admin.from('medication_logs').select('medication_id,dose_on,dose_time,status')
      .in('medication_id', medIds).gte('dose_on', new Date(now.getTime() - 2 * 86400000).toISOString().slice(0, 10)) : { data: [] };
    const visitIds = [...new Set(due.filter((r: any) => r.kind === 'visit' && r.ref_id).map((r: any) => r.ref_id))];
    const routineIds = [...new Set(due.filter((r: any) => r.kind === 'routine' && r.ref_id).map((r: any) => r.ref_id))];
    const { data: visits } = visitIds.length ? await admin.from('health_records').select('id,next_visit_at').in('id', visitIds) : { data: [] };
    const { data: routines } = routineIds.length ? await admin.from('care_routines').select('id,paused').in('id', routineIds) : { data: [] };
    // A visit whose record was deleted or whose revisit time was cleared/moved since planning is stale; so is a paused routine.
    const stale = new Set<string>();
    for (const r of due) {
      if (r.kind === 'visit' && r.ref_id) { const v = (visits || []).find((x: any) => x.id === r.ref_id); if (!v?.next_visit_at || Date.parse(v.next_visit_at) < now.getTime() - 3 * 3600000) stale.add(r.ref_id); }
      if (r.kind === 'routine' && r.ref_id) { const c = (routines || []).find((x: any) => x.id === r.ref_id); if (!c || c.paused) stale.add(r.ref_id); }
    }
    const memorial = new Set((pets || []).filter((p: any) => p.profile_details?.stopped_on).map((p: any) => p.id));
    const canSee = (r: any) => !r.pet_id || (pets || []).some((p: any) => p.id === r.pet_id && p.owner_id === r.owner_id)
      || (members || []).some((m: any) => m.pet_id === r.pet_id && m.member_id === r.owner_id);
    const taken = new Set((logs || []).filter((l: any) => l.status === 'taken' || l.status === 'skipped')
      .map((l: any) => l.medication_id + '|' + l.dose_on + '|' + String(l.dose_time || '').slice(0, 5)));
    const visible = due.filter(canSee), lost = due.filter((r: any) => !canSee(r)).map((r: any) => r.id);
    const { skip, byOwner } = planDue(visible, taken, memorial, stale);
    let sent = 0, gone = 0, quiet = 0;
    for (const [owner, list] of byOwner) {
      const { data: subs } = await admin.from('push_subscriptions').select('*').eq('owner_id', owner);
      if (subs?.length) { const r = await deliver(admin, subs, list, vapid, now); sent += r.sent; gone += r.gone; quiet += r.quiet; }
    }
    const done = [...due.map((r: any) => r.id)];
    for (let i = 0; i < done.length; i += 200) await admin.from('push_reminders').update({ sent_at: now.toISOString() }).in('id', done.slice(i, i + 200));
    // Keep the table small: drop sent rows older than 2 days.
    await admin.from('push_reminders').delete().lt('fire_at', new Date(now.getTime() - 2 * 86400000).toISOString());
    return json({ ok: true, due: due.length, skipped: skip.length + lost.length, sent, gone, quiet }, 200, cors);
  } catch (error) {
    console.error('push-dispatch failed', (error as Error)?.message);
    return json({ error: 'failed' }, 500, cors);
  }
});
