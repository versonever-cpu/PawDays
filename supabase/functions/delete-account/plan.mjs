// Pure helpers for delete-account (no Deno/Node APIs) so tests can run under Node.
export const CONFIRM_PHRASE = 'DELETE_MY_ACCOUNT';
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export function validUserId(id) { return typeof id === 'string' && UUID.test(id); }
/** Decide which Storage objects to remove.
 * ownPaths: object_path of media rows the user owns (their own pets, incl. files family uploaded).
 * prefixObjects: every object stored under `<uid>/`.
 * keptByOthers: object_path under `<uid>/` still referenced by someone else's media row
 *   (a photo this user uploaded as a family member stays in the other owner's album). */
export function planRemoval(uid, ownPaths, prefixObjects, keptByOthers) {
  if (!validUserId(uid)) throw new Error('invalid user');
  const keep = new Set(keptByOthers || []);
  const out = new Set();
  for (const p of ownPaths || []) if (typeof p === 'string' && p && !p.startsWith('local:')) out.add(p);
  for (const p of prefixObjects || []) if (typeof p === 'string' && p.startsWith(uid + '/') && !keep.has(p)) out.add(p);
  for (const p of keep) out.delete(p);
  return [...out].sort();
}
export function chunks(list, size = 100) { const out = []; for (let i = 0; i < list.length; i += size) out.push(list.slice(i, i + size)); return out; }
export function corsHeaders(origin, allowed) {
  const list = String(allowed || '').split(',').map(s => s.trim()).filter(Boolean);
  const allow = !list.length ? '*' : list.includes(origin) ? origin : list[0];
  return { 'Access-Control-Allow-Origin': allow, 'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Vary': 'Origin' };
}
