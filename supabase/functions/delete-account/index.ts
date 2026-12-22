// PawDays: delete the signed-in user's cloud account.
// Order: verify the caller's JWT -> remove their Storage files -> delete the auth user (database rows
// cascade from auth.users -> pets -> records). Files go first so a failure never leaves ownerless photos;
// a retry is safe because every step is idempotent. The service role key comes from the Edge Function
// environment (set by Supabase) and never reaches the app.
import { createClient } from 'npm:@supabase/supabase-js@2.45.4';
import { CONFIRM_PHRASE, planRemoval, chunks, corsHeaders, validUserId } from './plan.mjs';

const BUCKET = 'pawdays-private';
const json = (body: unknown, status: number, headers: Record<string, string>) =>
  new Response(JSON.stringify(body), { status, headers: { ...headers, 'Content-Type': 'application/json' } });

async function listPrefix(admin: any, prefix: string, depth = 0): Promise<string[]> {
  if (depth > 3) return [];
  const out: string[] = [];
  for (let offset = 0; offset < 20000; offset += 1000) {
    const { data, error } = await admin.storage.from(BUCKET).list(prefix, { limit: 1000, offset });
    if (error) throw error;
    for (const item of data || []) {
      const path = prefix + '/' + item.name;
      if (item.id) out.push(path); else out.push(...await listPrefix(admin, path, depth + 1));
    }
    if (!data || data.length < 1000) break;
  }
  return out;
}

Deno.serve(async (req: Request) => {
  const cors = corsHeaders(req.headers.get('Origin') || '', Deno.env.get('PAWDAYS_ALLOWED_ORIGINS'));
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  if (req.method !== 'POST') return json({ error: 'method' }, 405, cors);
  const url = Deno.env.get('SUPABASE_URL'), service = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');
  if (!url || !service) return json({ error: 'config' }, 500, cors);
  const auth = req.headers.get('Authorization') || '';
  if (!auth.startsWith('Bearer ')) return json({ error: 'auth' }, 401, cors);
  let body: any = {};
  try { body = await req.json(); } catch { /* empty body */ }
  if (body?.confirm !== CONFIRM_PHRASE) return json({ error: 'confirm' }, 400, cors);
  const admin = createClient(url, service, { auth: { persistSession: false, autoRefreshToken: false } });
  // Verify the caller's own access token; the user id always comes from the verified token, never the body.
  const { data: who, error: whoError } = await admin.auth.getUser(auth.slice(7));
  const uid = who?.user?.id;
  if (whoError || !validUserId(uid)) return json({ error: 'auth' }, 401, cors);
  try {
    const own: string[] = [];
    for (let offset = 0; offset < 50000; offset += 1000) {
      const { data, error } = await admin.from('media_assets').select('object_path').eq('owner_id', uid).order('id').range(offset, offset + 999);
      if (error) throw error;
      own.push(...(data || []).map((r: any) => r.object_path));
      if (!data || data.length < 1000) break;
    }
    const prefixObjects = await listPrefix(admin, uid!);
    const { data: others, error: othersError } = await admin.from('media_assets').select('object_path').neq('owner_id', uid).like('object_path', uid + '/%').limit(10000);
    if (othersError) throw othersError;
    const remove = planRemoval(uid!, own, prefixObjects, (others || []).map((r: any) => r.object_path));
    for (const part of chunks(remove)) {
      const { error } = await admin.storage.from(BUCKET).remove(part);
      if (error) throw error;
    }
    const { error: delError } = await admin.auth.admin.deleteUser(uid!);
    if (delError) throw delError;
    return json({ ok: true, removed_files: remove.length }, 200, cors);
  } catch (error) {
    console.error('delete-account failed', uid, (error as Error)?.message);
    return json({ error: 'failed', retry: true }, 500, cors);
  }
});
