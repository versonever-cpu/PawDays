/**
 * PawDays Widget snapshot contract, version 1.
 *
 * This module is the only place that decides widget priority. The iOS
 * extension renders the strings produced here and does not sort again.
 * Nothing in this file schedules notifications or talks to Supabase.
 *
 * Display order, locked to the 2026-10-29 owner decision and the home
 * today-task order already in app.js:
 * 1. overdue items, then later-today items, then future items
 * 2. within a phase, earlier time first, then id
 * 3. ids use the home prefixes, so "med:" sorts before "obs:" and
 *    "obs:" sorts before "routine:" when the timestamp is equal
 * 4. a daily observation stays "pending" and sorts at 23:59 local,
 *    matching todayTasks(); its real clock time is only for the label
 *    and the local-notification plan
 * 5. the home widget shows the first item only
 * 6. companionship days are the headline only when no reminder exists
 * 7. a configured reminder with nothing left to show stays
 *    "今天的提醒已完成" and does not fall through to companionship
 * 8. the default lock screen prints both the count and the medicine names
 * 9. an older revision never replaces a newer snapshot
 */

export const CONTRACT_VERSION = 1;
export const APP_GROUP_ID = 'group.app.pawdays.shared';
export const APP_GROUP_REGISTERED = false;
export const SNAPSHOT_KEY = 'pawdays.widget.snapshot.v1';
export const SNAPSHOT_FILE_NAME = 'widget-snapshot-v1.json';
export const WIDGET_KIND = 'PawDaysTodayWidget';
export const DEEP_LINK_SCHEME = 'pawdays';
export const LOCAL_NOTIFICATION_CAP = 64;
export const TIMELINE_CAP = 16;
export const TIMELINE_MIN_GAP_MS = 5 * 60 * 1000;
export const HORIZON_DAYS = 7;
export const MAX_SNAPSHOT_BYTES = 32768;

export const DISPLAY_PRIORITY = Object.freeze([
  '有需處理項目時，主畫面只先顯示排序後的第一個。',
  '排序：已到時間，然後今日稍後，然後未來；同一層再按時間，再按 id。',
  'id 前綴沿用首頁：med: 早於 obs:，obs: 早於 routine:。',
  '今日觀察不標成已到時間，排序時間固定為當天 23:59；實際時間只用於文案與本機預排。',
  '完全沒有設立提醒時，主標題改為已陪伴幾天，藥名位置寫無藥名。',
  '有設立提醒但目前沒有待辦時，主標題是今天的提醒已完成，不改成陪伴天數。',
  '鎖定畫面預設同時寫出件數與藥名；沒有藥名時仍寫出無藥名。',
  '較舊的 revision 不會蓋掉較新的快照；下次刷新前繼續顯示舊資料。'
]);

export const CLEAR_REASONS = Object.freeze(['logout', 'account-switch', 'family-revoke', 'pet-deleted']);
export const LOCK_SCREEN_STYLES = Object.freeze(['count-and-names', 'count-only']);

const PHASE_RANK = { overdue: 0, pending: 1, upcoming: 2 };
const DAY_MS = 86400000;

const TOP_KEYS = new Set(['revision', 'generatedAt', 'now', 'today', 'utcOffset', 'lockScreenStyle', 'showNotificationDetail', 'scope', 'pet', 'medications', 'routines', 'observations']);
const PET_KEYS = new Set(['id', 'name', 'species', 'joinedOn', 'stoppedOn']);
const MED_KEYS = new Set(['id', 'name', 'active', 'hasSchedule', 'occurrences']);
const ROUTINE_KEYS = new Set(['id', 'title', 'active', 'paused', 'hasSchedule', 'occurrences']);
const OCCURRENCE_KEYS = new Set(['date', 'time', 'status']);
const OBSERVATION_KEYS = new Set(['enabled', 'items']);
const OBS_ITEM_KEYS = new Set(['id', 'label', 'date', 'time', 'status']);
const SCOPE_KEYS = new Set(['mode', 'accountId']);

function fail(message) {
  throw new Error(message);
}

function ownKeys(value, label) {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) fail(`${label}格式不正確`);
  const keys = Object.keys(value);
  if (keys.some(key => key === '__proto__' || key === 'constructor' || key === 'prototype')) fail(`${label}含不允許的欄位`);
  return keys;
}

function allowOnly(value, allowed, label) {
  for (const key of ownKeys(value, label)) {
    if (!allowed.has(key)) fail(`不能放入小工具：${label}.${key}`);
  }
}

function isDate(value) {
  return typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value);
}

function isTime(value) {
  if (typeof value !== 'string' || !/^\d{2}:\d{2}$/.test(value)) return false;
  const [hour, minute] = value.split(':').map(Number);
  return hour <= 23 && minute <= 59;
}

function parseOffset(utcOffset) {
  const match = /^([+-])(\d{2}):(\d{2})$/.exec(utcOffset || '');
  if (!match) fail('utcOffset 必須是 +08:00 這種固定偏移');
  const minutes = Number(match[2]) * 60 + Number(match[3]);
  if (Number(match[2]) > 14 || Number(match[3]) > 59) fail('utcOffset 超出範圍');
  return match[1] === '-' ? -minutes : minutes;
}

function parseInstant(iso) {
  if (typeof iso !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$/.test(iso)) {
    fail('時間必須含秒與時區偏移');
  }
  const ms = Date.parse(iso);
  if (Number.isNaN(ms)) fail('時間無法解讀');
  return ms;
}

function instant(date, time, utcOffset) {
  if (!isDate(date) || !isTime(time)) fail('日期或時間格式不正確');
  return parseInstant(`${date}T${time}:00${utcOffset}`);
}

export function formatInstant(ms, utcOffset) {
  const shifted = new Date(ms + parseOffset(utcOffset) * 60000);
  const pad = number => String(number).padStart(2, '0');
  return `${shifted.getUTCFullYear()}-${pad(shifted.getUTCMonth() + 1)}-${pad(shifted.getUTCDate())}T${pad(shifted.getUTCHours())}:${pad(shifted.getUTCMinutes())}:${pad(shifted.getUTCSeconds())}${utcOffset}`;
}

export function civilDate(ms, utcOffset) {
  return formatInstant(ms, utcOffset).slice(0, 10);
}

export function dayNumber(date) {
  if (!isDate(date)) fail('日期格式不正確');
  return Math.round(Date.parse(`${date}T00:00:00Z`) / DAY_MS);
}

/** Inclusive companionship days. Same noon-delta as app.js daysTogether. */
export function daysTogether(joinedOn, today) {
  if (!isDate(joinedOn) || !isDate(today)) return 0;
  const start = Date.parse(`${joinedOn}T12:00:00Z`);
  const end = Date.parse(`${today}T12:00:00Z`);
  return Math.max(1, Math.round((end - start) / DAY_MS) + 1);
}

/** Inclusive days through the rainbow date. Same UTC dayNumber as app.js memorialDays. */
export function memorialDays(joinedOn, stoppedOn) {
  if (!isDate(joinedOn) || !isDate(stoppedOn)) return 0;
  return Math.max(1, dayNumber(stoppedOn) - dayNumber(joinedOn) + 1);
}

export function companionshipDays(pet, today) {
  if (!pet?.joinedOn) return 0;
  if (pet.stoppedOn) return memorialDays(pet.joinedOn, pet.stoppedOn);
  return daysTogether(pet.joinedOn, today);
}

function text(value, max, label) {
  if (typeof value !== 'string') fail(`${label}格式不正確`);
  const trimmed = value.trim();
  if (!trimmed || [...trimmed].length > max) fail(`${label}需為 1 至 ${max} 字`);
  return trimmed;
}

function identifier(value, label) {
  if (typeof value !== 'string' || !/^[A-Za-z0-9_-]{1,80}$/.test(value)) fail(`${label}格式不正確`);
  return value;
}

function boolean(value, label) {
  if (typeof value !== 'boolean') fail(`${label}必須是布林值`);
  return value;
}

function normalizeScope(scope) {
  allowOnly(scope, SCOPE_KEYS, 'scope');
  if (scope.mode !== 'guest' && scope.mode !== 'cloud') fail('scope.mode 只接受 guest 或 cloud');
  if (scope.mode === 'guest') {
    if (scope.accountId !== null) fail('本機試用的 accountId 必須是 null');
    return { mode: 'guest', accountId: null };
  }
  return { mode: 'cloud', accountId: identifier(scope.accountId, 'accountId') };
}

function normalizePet(pet) {
  allowOnly(pet, PET_KEYS, 'pet');
  if (pet.species !== 'cat' && pet.species !== 'dog') fail('毛孩種類不正確');
  if (!isDate(pet.joinedOn)) fail('請填收編日');
  if (pet.stoppedOn !== null && !isDate(pet.stoppedOn)) fail('彩虹日期不正確');
  if (pet.stoppedOn && pet.stoppedOn < pet.joinedOn) fail('彩虹日期不能早於收編日');
  return {
    id: identifier(pet.id, '毛孩 id'),
    name: text(pet.name, 60, '毛孩名字'),
    species: pet.species,
    joinedOn: pet.joinedOn,
    stoppedOn: pet.stoppedOn,
    memorial: Boolean(pet.stoppedOn)
  };
}

function normalizeOccurrence(row, label) {
  allowOnly(row, OCCURRENCE_KEYS, label);
  if (!isDate(row.date) || !isTime(row.time)) fail(`${label}的日期或時間不正確`);
  if (!['due', 'taken', 'skipped'].includes(row.status)) fail(`${label}的狀態不正確`);
  return { date: row.date, time: row.time, status: row.status };
}

function normalizeMedications(rows) {
  if (!Array.isArray(rows)) fail('medications 格式不正確');
  return rows.map(row => {
    allowOnly(row, MED_KEYS, 'medication');
    if (!Array.isArray(row.occurrences)) fail('用藥時段格式不正確');
    return {
      id: identifier(row.id, '用藥 id'),
      name: text(row.name, 40, '藥名'),
      active: boolean(row.active, '用藥 active'),
      hasSchedule: boolean(row.hasSchedule, '用藥 hasSchedule'),
      occurrences: row.occurrences.map(item => normalizeOccurrence(item, '用藥時段'))
    };
  });
}

function normalizeRoutines(rows) {
  if (!Array.isArray(rows)) fail('routines 格式不正確');
  return rows.map(row => {
    allowOnly(row, ROUTINE_KEYS, 'routine');
    if (!Array.isArray(row.occurrences)) fail('照護時段格式不正確');
    return {
      id: identifier(row.id, '照護 id'),
      title: text(row.title, 40, '照護名稱'),
      active: boolean(row.active, '照護 active'),
      paused: boolean(row.paused, '照護 paused'),
      hasSchedule: boolean(row.hasSchedule, '照護 hasSchedule'),
      occurrences: row.occurrences.map(item => normalizeOccurrence(item, '照護時段'))
    };
  });
}

function normalizeObservations(value) {
  if (value == null) return { enabled: false, items: [] };
  allowOnly(value, OBSERVATION_KEYS, 'observations');
  if (!Array.isArray(value.items)) fail('觀察項目格式不正確');
  return {
    enabled: boolean(value.enabled, 'observations.enabled'),
    items: value.items.map(item => {
      allowOnly(item, OBS_ITEM_KEYS, 'observation');
      if (!isDate(item.date) || !isTime(item.time)) fail('觀察時間不正確');
      if (!['due', 'taken', 'skipped'].includes(item.status)) fail('觀察狀態不正確');
      return {
        id: identifier(item.id, '觀察 id'),
        label: text(item.label, 40, '觀察名稱'),
        date: item.date,
        time: item.time,
        status: item.status
      };
    })
  };
}

function remindersConfigured(input) {
  const meds = input.medications.some(item => item.active && item.hasSchedule);
  const care = input.routines.some(item => item.active && !item.paused && item.hasSchedule);
  return meds || care || input.observations.enabled;
}

function phaseOf(dueMs, date, today, atMs, kind) {
  if (kind === 'observation') {
    if (date < today) return null;
    if (date > today) return 'upcoming';
    return 'pending';
  }
  if (dueMs <= atMs) return 'overdue';
  if (date === today) return 'pending';
  return 'upcoming';
}

function collectItems(input, atMs) {
  const today = civilDate(atMs, input.utcOffset);
  const items = [];
  const push = item => {
    if (!item || item.status === 'taken' || item.status === 'skipped' || !item.phase) return;
    items.push(item);
  };

  for (const med of input.medications) {
    if (!med.active || !med.hasSchedule) continue;
    for (const slot of med.occurrences) {
      const dueMs = instant(slot.date, slot.time, input.utcOffset);
      const phase = phaseOf(dueMs, slot.date, today, atMs, 'med');
      push({
        id: `med:${med.id}:${slot.date}:${slot.time}`,
        kind: 'med',
        refId: med.id,
        title: med.name,
        date: slot.date,
        time: slot.time,
        dueMs,
        sortMs: dueMs,
        phase,
        status: slot.status
      });
    }
  }

  for (const routine of input.routines) {
    if (!routine.active || routine.paused || !routine.hasSchedule) continue;
    for (const slot of routine.occurrences) {
      const dueMs = instant(slot.date, slot.time, input.utcOffset);
      const phase = phaseOf(dueMs, slot.date, today, atMs, 'care');
      push({
        id: `routine:${routine.id}:${slot.date}:${slot.time}`,
        kind: 'care',
        refId: routine.id,
        title: routine.title,
        date: slot.date,
        time: slot.time,
        dueMs,
        sortMs: dueMs,
        phase,
        status: slot.status
      });
    }
  }

  if (input.observations.enabled) {
    for (const item of input.observations.items) {
      const dueMs = instant(item.date, item.time, input.utcOffset);
      const phase = phaseOf(dueMs, item.date, today, atMs, 'observation');
      push({
        id: `obs:${item.id}:${item.date}`,
        kind: 'observation',
        refId: item.id,
        title: item.label,
        date: item.date,
        time: item.time,
        dueMs,
        sortMs: instant(item.date, '23:59', input.utcOffset),
        phase,
        status: item.status
      });
    }
  }

  items.sort((a, b) => a.phase === b.phase
    ? (a.sortMs - b.sortMs || a.id.localeCompare(b.id))
    : PHASE_RANK[a.phase] - PHASE_RANK[b.phase]);
  return items;
}

function phaseLabel(item) {
  if (item.phase === 'overdue') return `${item.time} 已到時間`;
  if (item.phase === 'pending') return `${item.time} 待提醒`;
  return `${item.date.slice(5)} ${item.time}`;
}

function medicationNames(items, primary) {
  const names = [];
  for (const item of items) {
    if (item.kind === 'med' && (item.phase === 'overdue' || item.phase === 'pending') && !names.includes(item.title)) {
      names.push(item.title);
    }
  }
  if (!names.length && primary?.kind === 'med' && !names.includes(primary.title)) names.push(primary.title);
  return names;
}

function formatNames(names) {
  if (!names.length) return '無藥名';
  if (names.length <= 3) return names.join('、');
  return `${names.slice(0, 3).join('、')} 等 ${names.length} 種藥`;
}

function lockInline(count, names, style, extra) {
  if (style === 'count-only') return `${count} 件`;
  let text = `${count} 件 · ${formatNames(names)}`;
  if (extra) text = `${text} · ${extra}`;
  if ([...text].length > 60 && names.length) {
    text = `${count} 件 · ${names[0]} 等 ${names.length} 種藥`;
    if (extra) text = `${text} · ${extra}`;
  }
  return text;
}

function lockRectangular(count, names, style, extra) {
  if (style === 'count-only') return `${count} 件`;
  const lines = [`${count} 件待提醒`, formatNames(names)];
  if (extra) lines.push(extra);
  return lines.join('\n');
}

function renderView(input, atMs) {
  const today = civilDate(atMs, input.utcOffset);
  const configured = remindersConfigured(input);
  const items = configured ? collectItems(input, atMs) : [];
  const attention = items.filter(item => item.phase === 'overdue' || item.phase === 'pending');
  const primary = items[0] || null;
  const days = companionshipDays(input.pet, today);
  const names = medicationNames(attention, primary);
  const style = input.lockScreenStyle;
  let mode = 'reminder';
  let headline = '今天的提醒已完成';
  let subhead = input.pet.name;
  let extra = null;
  let mediumTail = '今天 0 件';

  if (!configured) {
    mode = 'companionship';
    headline = days > 0 ? `已陪伴 ${days} 天` : '尚未填寫收編日';
    subhead = input.pet.memorial ? `${input.pet.name} · 紀念模式` : input.pet.name;
    extra = headline;
    mediumTail = '尚未設立提醒';
  } else if (primary) {
    headline = primary.title;
    subhead = `${input.pet.name} · ${phaseLabel(primary)}`;
    if (attention.length > 1) mediumTail = `另有 ${attention.length - 1} 件`;
    else if (attention.length === 1) mediumTail = '目前這一件';
    else mediumTail = '今天 0 件，這是下一筆';
  }

  const count = attention.length;
  const primaryLine = primary ? `${primary.title} · ${phaseLabel(primary)}` : headline;
  return {
    mode,
    headline,
    subhead,
    attentionCount: count,
    medicationNames: names,
    companionshipDays: days > 0 ? days : null,
    priority: items.map(item => ({
      id: item.id,
      kind: item.kind,
      title: item.title,
      phase: item.phase,
      date: item.date,
      time: item.time
    })),
    home: {
      smallHeadline: headline,
      smallSubhead: subhead,
      mediumLines: [input.pet.name, primaryLine, mediumTail]
    },
    lockScreen: {
      style,
      inline: lockInline(count, names, style, extra),
      rectangular: lockRectangular(count, names, style, extra)
    },
    deepLink: `${DEEP_LINK_SCHEME}://today?petId=${encodeURIComponent(input.pet.id)}${primary ? `&item=${encodeURIComponent(primary.id)}` : ''}`,
    items
  };
}

function buildTimeline(input, originMs) {
  const horizon = originMs + HORIZON_DAYS * DAY_MS;
  const dueTimes = collectItems(input, originMs)
    .map(item => item.dueMs)
    .filter(ms => ms > originMs && ms <= horizon)
    .sort((a, b) => a - b);
  const unique = [...new Set(dueTimes)];
  const points = [originMs];
  let index = 0;
  while (index < unique.length && points.length < TIMELINE_CAP) {
    const cursor = points[points.length - 1];
    if (unique[index] - cursor >= TIMELINE_MIN_GAP_MS) {
      points.push(unique[index]);
      index += 1;
    } else {
      const slot = cursor + TIMELINE_MIN_GAP_MS;
      while (index < unique.length && unique[index] <= slot) index += 1;
      if (points.length < TIMELINE_CAP) points.push(slot);
    }
  }
  return points.map(ms => {
    const view = renderView(input, ms);
    return {
      at: formatInstant(ms, input.utcOffset),
      headline: view.headline,
      subhead: view.subhead,
      attentionCount: view.attentionCount,
      medicationNames: view.medicationNames,
      mediumLines: view.home.mediumLines,
      lockScreenInline: view.lockScreen.inline,
      lockScreenRectangular: view.lockScreen.rectangular,
      deepLink: view.deepLink
    };
  });
}

function localNotifications(input, originMs, items) {
  const horizon = originMs + HORIZON_DAYS * DAY_MS;
  const upcoming = items
    .filter(item => item.dueMs > originMs && item.dueMs <= horizon)
    .sort((a, b) => a.dueMs - b.dueMs || a.id.localeCompare(b.id));
  const kept = upcoming.slice(0, LOCAL_NOTIFICATION_CAP);
  const generic = {
    med: '有一項用藥提醒',
    care: '有一項照護提醒',
    observation: '有一項今日觀察'
  };
  return {
    cap: LOCAL_NOTIFICATION_CAP,
    dropped: upcoming.length - kept.length,
    requests: kept.map(item => ({
      id: `pawdays.local.v1:${input.pet.id}:${item.kind}:${item.refId}:${item.date}:${item.time}`,
      fireAt: formatInstant(item.dueMs, input.utcOffset),
      title: 'PawDays 提醒',
      body: input.showNotificationDetail ? `${input.pet.name}：${item.title}` : generic[item.kind],
      replaces: true,
      includeDose: false,
      deepLink: `${DEEP_LINK_SCHEME}://today?petId=${encodeURIComponent(input.pet.id)}&item=${encodeURIComponent(item.id)}`
    }))
  };
}

function publicPet(pet) {
  return { id: pet.id, name: pet.name, memorial: pet.memorial };
}

export function normalizeInput(raw) {
  allowOnly(raw, TOP_KEYS, 'snapshot');
  if (!Number.isInteger(raw.revision) || raw.revision < 1) fail('revision 必須是從 1 開始的整數');
  const utcOffset = typeof raw.utcOffset === 'string' ? raw.utcOffset : fail('utcOffset 必須是 +08:00 這種固定偏移');
  parseOffset(utcOffset);
  const nowMs = parseInstant(raw.now);
  const generatedMs = parseInstant(raw.generatedAt);
  if (!isDate(raw.today) || raw.today !== civilDate(nowMs, utcOffset)) fail('today 與 now 的日期不一致');
  const style = raw.lockScreenStyle || 'count-and-names';
  if (!LOCK_SCREEN_STYLES.includes(style)) fail('鎖定畫面樣式不正確');
  return {
    revision: raw.revision,
    generatedAt: formatInstant(generatedMs, utcOffset),
    now: formatInstant(nowMs, utcOffset),
    today: raw.today,
    utcOffset,
    nowMs,
    lockScreenStyle: style,
    showNotificationDetail: raw.showNotificationDetail === undefined ? false : boolean(raw.showNotificationDetail, 'showNotificationDetail'),
    scope: normalizeScope(raw.scope),
    pet: normalizePet(raw.pet),
    medications: normalizeMedications(raw.medications || []),
    routines: normalizeRoutines(raw.routines || []),
    observations: normalizeObservations(raw.observations)
  };
}

export function buildSnapshot(raw) {
  const input = normalizeInput(raw);
  const view = renderView(input, input.nowMs);
  const timeline = buildTimeline(input, input.nowMs);
  const last = timeline[timeline.length - 1];
  const nextMs = timeline.length > 1 ? parseInstant(last.at) : input.nowMs + 15 * 60 * 1000;
  const snapshot = {
    contractVersion: CONTRACT_VERSION,
    revision: input.revision,
    generatedAt: input.generatedAt,
    staleAllowed: true,
    appGroupId: APP_GROUP_ID,
    appGroupRegistered: APP_GROUP_REGISTERED,
    snapshotKey: SNAPSHOT_KEY,
    widgetKind: WIDGET_KIND,
    privacy: { cleared: false, reason: null },
    scope: input.scope,
    mode: view.mode,
    pet: publicPet(input.pet),
    attentionCount: view.attentionCount,
    medicationNames: view.medicationNames,
    companionshipDays: view.companionshipDays,
    headline: view.headline,
    subhead: view.subhead,
    priority: view.priority,
    home: view.home,
    lockScreen: view.lockScreen,
    timeline,
    nextRefreshAt: formatInstant(nextMs, input.utcOffset),
    reloadPolicy: 'after',
    deepLink: view.deepLink,
    localNotifications: localNotifications(input, input.nowMs, view.items)
  };
  return validateSnapshot(snapshot);
}

export function buildClearedSnapshot({ revision, generatedAt, utcOffset, reason, scope }) {
  if (!Number.isInteger(revision) || revision < 1) fail('revision 必須是從 1 開始的整數');
  if (!CLEAR_REASONS.includes(reason)) fail('清空原因不正確');
  const offset = utcOffset || '+08:00';
  parseOffset(offset);
  const at = formatInstant(parseInstant(generatedAt), offset);
  const normalizedScope = normalizeScope(scope || { mode: 'guest', accountId: null });
  const entry = {
    at,
    headline: '請開啟 PawDays',
    subhead: '',
    attentionCount: 0,
    medicationNames: [],
    mediumLines: ['請開啟 PawDays'],
    lockScreenInline: '請開啟 PawDays',
    lockScreenRectangular: '請開啟 PawDays',
    deepLink: `${DEEP_LINK_SCHEME}://today`
  };
  const snapshot = {
    contractVersion: CONTRACT_VERSION,
    revision,
    generatedAt: at,
    staleAllowed: true,
    appGroupId: APP_GROUP_ID,
    appGroupRegistered: APP_GROUP_REGISTERED,
    snapshotKey: SNAPSHOT_KEY,
    widgetKind: WIDGET_KIND,
    privacy: { cleared: true, reason },
    scope: normalizedScope,
    mode: 'cleared',
    pet: null,
    attentionCount: 0,
    medicationNames: [],
    companionshipDays: null,
    headline: '請開啟 PawDays',
    subhead: '',
    priority: [],
    home: { smallHeadline: '請開啟 PawDays', smallSubhead: '', mediumLines: ['請開啟 PawDays'] },
    lockScreen: { style: 'count-and-names', inline: '請開啟 PawDays', rectangular: '請開啟 PawDays' },
    timeline: [entry],
    nextRefreshAt: at,
    reloadPolicy: 'after',
    deepLink: `${DEEP_LINK_SCHEME}://today`,
    localNotifications: { cap: LOCAL_NOTIFICATION_CAP, dropped: 0, requests: [] }
  };
  return validateSnapshot(snapshot);
}

export function validateSnapshot(snapshot) {
  if (!snapshot || typeof snapshot !== 'object') fail('快照格式不正確');
  if (snapshot.contractVersion !== CONTRACT_VERSION) fail('小工具契約版本不正確');
  if (snapshot.staleAllowed !== true) fail('v1 必須允許保留舊資料到下次刷新');
  if (snapshot.appGroupId !== APP_GROUP_ID || snapshot.snapshotKey !== SNAPSHOT_KEY) fail('App Group 契約不一致');
  if (!['reminder', 'companionship', 'cleared'].includes(snapshot.mode)) fail('小工具模式不正確');
  if (snapshot.privacy?.cleared === true) {
    const leaked = snapshot.pet !== null
      || snapshot.medicationNames.length
      || snapshot.headline !== '請開啟 PawDays'
      || snapshot.timeline.some(entry => entry.medicationNames.length || entry.headline !== '請開啟 PawDays');
    if (leaked) fail('清空後的快照仍含毛孩或藥名');
  }
  const encoded = JSON.stringify(snapshot);
  if (encoded.length > MAX_SNAPSHOT_BYTES) fail('小工具快照超過 32KB');
  const forbidden = /"(email|token|password|signedUrl|signedurl|service_role|sb_secret|dosage|doseAmount)"/i;
  if (forbidden.test(encoded)) fail('快照含不允許的敏感欄位');
  return snapshot;
}

export function keepOrReplace(previous, incoming) {
  validateSnapshot(incoming);
  if (!previous) return { kept: 'incoming', reason: 'first', snapshot: incoming };
  validateSnapshot(previous);
  if (incoming.revision > previous.revision) return { kept: 'incoming', reason: 'newer-revision', snapshot: incoming };
  if (incoming.revision === previous.revision && incoming.privacy.cleared && !previous.privacy.cleared) {
    return { kept: 'incoming', reason: 'clear-same-revision', snapshot: incoming };
  }
  return { kept: 'previous', reason: 'stale-until-newer-refresh', snapshot: previous };
}

export function reloadRequest(snapshot) {
  validateSnapshot(snapshot);
  return {
    widgetKind: snapshot.widgetKind,
    reload: 'WidgetCenter.reloadTimelines',
    policy: snapshot.reloadPolicy,
    nextRefreshAt: snapshot.nextRefreshAt,
    guaranteed: false,
    note: 'iOS 不保證照這個時間刷新，也不能寫成固定即時更新。'
  };
}
