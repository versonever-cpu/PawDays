// Pure dispatch planning for push-dispatch (testable under Node).
const HHMM = /^([01]\d|2[0-3]):[0-5]\d/;
/** Minutes since midnight of `date` in IANA `zone`. */
export function localMinutes(date, zone) {
  const parts = new Intl.DateTimeFormat('en-GB', { timeZone: zone, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(date);
  const h = Number(parts.find(p => p.type === 'hour').value), m = Number(parts.find(p => p.type === 'minute').value);
  return h * 60 + m;
}
export function inQuietHours(date, zone, start, end) {
  if (!start || !end || !HHMM.test(start) || !HHMM.test(end)) return false;
  const toMin = t => Number(t.slice(0, 2)) * 60 + Number(t.slice(3, 5));
  const now = localMinutes(date, zone), s = toMin(start), e = toMin(end);
  if (s === e) return false;
  return s < e ? now >= s && now < e : now >= s || now < e;
}
const KIND_TEXT = { med: '用藥時間', routine: '例行照護', daily: '今日觀察記錄', visit: '回診提醒', anniversary: '紀念日', test: '測試通知' };
/** Build one notification for a group of due reminders of one user. detail=false never reveals names. */
export function buildNotification(reminders, detail) {
  const n = reminders.length;
  if (reminders.every(r => r.kind === 'test')) return { title: 'PawDays 測試通知', body: '背景通知已可以送達這台裝置。', tag: 'pawdays-test', url: './' };
  if (!detail) return { title: 'PawDays 提醒', body: n === 1 ? '有 1 項照護提醒，點開查看。' : '有 ' + n + ' 項照護提醒，點開查看。', tag: 'pawdays-reminder', url: './' };
  const lines = reminders.slice(0, 4).map(r => (r.label ? String(r.label).slice(0, 60) : KIND_TEXT[r.kind] || '提醒') + (r.slot_time ? '（' + String(r.slot_time).slice(0, 5) + '）' : ''));
  return { title: 'PawDays 提醒', body: lines.join('\n') + (n > 4 ? '\n…還有 ' + (n - 4) + ' 項' : ''), tag: 'pawdays-reminder', url: './' };
}
/** Decide what to do with due reminders. Returns { skipTaken: ids, byOwner: Map(owner -> reminders) }. */
/** staleRefs: ref ids whose source changed since the plan was made (deleted visit, paused routine). */
export function planDue(reminders, takenKeys, memorialPets, staleRefs = new Set()) {
  const skip = [], byOwner = new Map();
  for (const r of reminders) {
    if (memorialPets.has(r.pet_id)) { skip.push(r.id); continue; }
    if (r.ref_id && staleRefs.has(r.ref_id)) { skip.push(r.id); continue; }
    if (r.kind === 'med' && takenKeys.has(r.ref_id + '|' + r.slot_on + '|' + String(r.slot_time || '').slice(0, 5))) { skip.push(r.id); continue; }
    if (!byOwner.has(r.owner_id)) byOwner.set(r.owner_id, []);
    byOwner.get(r.owner_id).push(r);
  }
  return { skip, byOwner };
}
/** Ref ids whose source changed after planning: a visit that was deleted, had its revisit time cleared, or whose
 *  revisit time is more than 3 h in the past (moved earlier); a routine that was deleted or paused. */
export function staleRefIds(due, visits, routines, nowMs) {
  const stale = new Set();
  for (const r of due || []) {
    if (!r.ref_id) continue;
    if (r.kind === 'visit') { const v = (visits || []).find(x => x.id === r.ref_id); const at = v?.next_visit_at ? Date.parse(v.next_visit_at) : NaN; if (!Number.isFinite(at) || at < nowMs - 3 * 3600000) stale.add(r.ref_id); }
    if (r.kind === 'routine') { const c = (routines || []).find(x => x.id === r.ref_id); if (!c || c.paused) stale.add(r.ref_id); }
  }
  return stale;
}
/** A reminder may only go to its owner while that owner still owns the pet or is still a family member of it. */
export function canSeeReminder(r, pets, members) {
  if (!r.pet_id) return true;
  return (pets || []).some(p => p.id === r.pet_id && p.owner_id === r.owner_id)
    || (members || []).some(m => m.pet_id === r.pet_id && m.member_id === r.owner_id);
}
/** Seconds the caller must still wait before another test notification (0 = allowed). Any delivery to any of the
 *  caller's devices in the last `seconds` counts, so the test button cannot be used to spam a device. */
export function testCooldown(subs, nowMs, seconds = 60) {
  let wait = 0;
  for (const s of subs || []) {
    const t = s?.last_sent_at ? Date.parse(s.last_sent_at) : NaN;
    if (Number.isFinite(t)) wait = Math.max(wait, Math.ceil((t + seconds * 1000 - nowMs) / 1000));
  }
  return Math.max(0, Math.min(seconds, wait));
}
