/* Owner custom tracking. The product switch stays off until this device turns it on.
   No cloud write, no dosing, no diagnosis. */
export const CUSTOM_TRACK_ENABLED = false;
export const LAB_TOKEN = 'features-preview';
export const APP_TOKEN = 'app';
export const PACK = 'pawdays-custom-track-lab';
export const SETTINGS_LIMIT = 8;

export const TYPE_SPECS = Object.freeze([
  Object.freeze({ id: 'number', label: '數量', purpose: '用來記數量，例如喝了幾毫升。可以加上單位。' }),
  Object.freeze({ id: 'choice', label: '選一個', purpose: '從你寫好的幾個說法裡選一個，例如精神好、普通、沒精神。' }),
  Object.freeze({ id: 'toggle', label: '開關', purpose: '用來記有或沒有，例如今天有沒有梳毛。' }),
  Object.freeze({ id: 'text', label: '短文', purpose: '用來留一句文字，最多 80 字。' }),
  Object.freeze({ id: 'time', label: '時間', purpose: '用來記時間，例如幾點開始散步。' })
]);

export const SETTINGS_CATEGORIES = Object.freeze([
  Object.freeze({ id: 'pet', label: '毛孩資料', hint: '名字與照片在首頁毛孩卡片。此原型不搬移正式畫面。' }),
  Object.freeze({ id: 'track', label: '自訂追蹤', hint: '新增、顯示、停用或封存自己的紀錄項目。' }),
  Object.freeze({ id: 'care', label: '照護與提醒', hint: '用藥與例行照護仍在健康頁。' }),
  Object.freeze({ id: 'backup', label: '備份', hint: '完整備份仍在帳號裡。此原型不寫進正式 ZIP。' }),
  Object.freeze({ id: 'look', label: '外觀', hint: '主題仍在帳號裡。此原型不改外觀。' }),
  Object.freeze({ id: 'account', label: '帳號', hint: '登入與匯出仍在右上角。' })
]);

export const MESSAGES = Object.freeze({
  hasData: count => `這項已有 ${count} 筆紀錄，不能直接刪除。請改為封存，舊資料會保留，也可以匯出。`,
  deleted: '已刪除沒有紀錄的項目。',
  archived: '已封存。舊紀錄還在，不會出現在每天要記的清單。',
  restored: '已恢復這個項目。',
  disabled: '已停用。舊紀錄保留，先恢復才能再記。',
  enabled: '已恢復使用。',
  hidden: '已從每天要記的清單隱藏。舊紀錄還在。',
  shown: '已回到每天要記的清單。',
  savedField: '已儲存這個項目。',
  savedValue: '已寫入，並可從清單讀回。',
  updatedValue: '已更新這筆紀錄。',
  deletedValue: '已刪除這筆紀錄。',
  roundtrip: (fields, values) => `讀回成功：${fields} 個項目、${values} 筆紀錄。`,
  emptySeed: '已載入假資料，只存在這台裝置。'
});

const FIELD_KEYS = ['id', 'petId', 'name', 'type', 'unit', 'options', 'visible', 'disabled', 'archived', 'archiveVisible', 'archiveDisabled', 'version', 'history', 'createdAt', 'updatedAt'];
const HISTORY_KEYS = ['version', 'name', 'type', 'unit', 'options'];
const VALUE_KEYS = ['id', 'petId', 'fieldId', 'fieldVersion', 'occurredOn', 'raw', 'type', 'unit', 'name', 'options', 'createdAt', 'updatedAt'];
const MAX_FIELDS = 12;
const MAX_VALUES = 400;
const MAX_VERSION = 20;

export function emptyState() {
  return { version: 1, fields: [], values: [] };
}

export function copyState(state) {
  return cloneState(state);
}

export function readStoredState(raw) {
  if (!raw) return emptyState();
  return cloneState(JSON.parse(raw));
}

export function typeSpec(type) {
  const spec = TYPE_SPECS.find(item => item.id === type);
  if (!spec) throw Error('請選擇數量、選一個、開關、短文或時間');
  return spec;
}

export function parseOptions(text) {
  return normalizeOptionList(String(text ?? '').split(/[,，、\n]/).map(part => part.trim()).filter(Boolean));
}

function normalizeOptionList(options) {
  const list = options.map(option => String(option).trim());
  if (list.length < 2 || list.length > 6) throw Error('請寫 2 到 6 個說法，用逗號分開');
  if (list.some(option => !option || option.length > 12 || /[,，、\r\n]/.test(option))) throw Error('每個說法最多 12 個字');
  if (new Set(list).size !== list.length) throw Error('說法不要重複');
  return list;
}

export function addField(state, input) {
  const next = cloneState(state);
  const draft = normalizeDraft(input);
  const petId = normalizePet(input.petId);
  assertUniqueName(next, petId, draft.name);
  if (next.fields.filter(field => field.petId === petId).length >= MAX_FIELDS) throw Error('每個毛孩最多 12 個自訂項目');
  const now = normalizeStamp(input.at);
  const field = {
    id: makeId('f-', input.id, next),
    petId,
    name: draft.name,
    type: draft.type,
    unit: draft.unit,
    options: draft.options,
    visible: true,
    disabled: false,
    archived: false,
    archiveVisible: null,
    archiveDisabled: null,
    version: 1,
    history: [],
    createdAt: now,
    updatedAt: now
  };
  next.fields.push(field);
  return { state: next, field: cloneField(field) };
}

export function updateField(state, input) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  if (field.archived) throw Error('已封存的項目要先恢復，才能修改');
  const draft = normalizeDraft({ ...input, type: input.type || field.type });
  assertUniqueName(next, field.petId, draft.name, field.id);
  const changed = field.name !== draft.name || field.type !== draft.type || field.unit !== draft.unit || !sameList(field.options, draft.options);
  if (!changed) return { state: next, field: cloneField(field), changed: false };
  if (field.version >= MAX_VERSION) throw Error('這項改過太多次。請封存後另建新項目，舊紀錄會留著');
  field.history.push(snapshot(field));
  field.version += 1;
  field.name = draft.name;
  field.type = draft.type;
  field.unit = draft.unit;
  field.options = draft.options;
  field.updatedAt = normalizeStamp(input.at);
  return { state: next, field: cloneField(field), changed: true };
}

export function setVisible(state, input, visible) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  if (field.archived) throw Error('已封存的項目不會出現在每天的清單。請先恢復');
  field.visible = Boolean(visible);
  field.updatedAt = normalizeStamp(input.at);
  return { state: next, field: cloneField(field), message: field.visible ? MESSAGES.shown : MESSAGES.hidden };
}

export function setDisabled(state, input, disabled) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  if (field.archived) throw Error('已封存的項目要先恢復，才能改停用狀態');
  field.disabled = Boolean(disabled);
  field.updatedAt = normalizeStamp(input.at);
  return { state: next, field: cloneField(field), message: field.disabled ? MESSAGES.disabled : MESSAGES.enabled };
}

export function deleteField(state, input) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  const count = next.values.filter(value => value.fieldId === field.id && value.petId === field.petId).length;
  if (count) return { ok: false, state, count, message: MESSAGES.hasData(count) };
  next.fields = next.fields.filter(item => item.id !== field.id);
  return { ok: true, state: next, message: MESSAGES.deleted };
}

export function archiveField(state, input) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  if (field.archived) return { state: next, field: cloneField(field), message: MESSAGES.archived };
  field.archiveVisible = field.visible;
  field.archiveDisabled = field.disabled;
  field.visible = false;
  field.disabled = true;
  field.archived = true;
  field.updatedAt = normalizeStamp(input.at);
  return { state: next, field: cloneField(field), message: MESSAGES.archived };
}

export function restoreField(state, input) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  if (!field.archived) throw Error('這個項目沒有封存');
  field.visible = field.archiveVisible === true;
  field.disabled = field.archiveDisabled === true;
  field.archived = false;
  field.archiveVisible = null;
  field.archiveDisabled = null;
  field.updatedAt = normalizeStamp(input.at);
  return { state: next, field: cloneField(field), message: MESSAGES.restored };
}

export function recordValue(state, input) {
  const next = cloneState(state);
  const field = requireActive(next, input.petId, input.fieldId);
  if (next.values.filter(value => value.fieldId === field.id).length >= MAX_VALUES) throw Error('這個項目的紀錄已達上限');
  const now = normalizeStamp(input.at);
  const spec = definition(field, field.version);
  const value = {
    id: makeId('v-', input.id, next),
    petId: field.petId,
    fieldId: field.id,
    fieldVersion: spec.version,
    occurredOn: normalizeDate(input.occurredOn),
    raw: normalizeRaw(spec, input.raw),
    type: spec.type,
    unit: spec.unit,
    name: spec.name,
    options: [...spec.options],
    createdAt: now,
    updatedAt: now
  };
  next.values.push(value);
  return { state: next, value: cloneValue(value), text: formatValue(field, value) };
}

export function updateValue(state, input) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  const value = requireValue(next, field, input.valueId);
  const spec = definition(field, value.fieldVersion);
  value.raw = normalizeRaw(spec, input.raw);
  value.occurredOn = normalizeDate(input.occurredOn);
  value.updatedAt = normalizeStamp(input.at);
  return { state: next, value: cloneValue(value), text: formatValue(field, value) };
}

export function deleteValue(state, input) {
  const next = cloneState(state);
  const field = requireField(next, input.petId, input.fieldId);
  requireValue(next, field, input.valueId);
  next.values = next.values.filter(value => value.id !== input.valueId);
  return { state: next, message: MESSAGES.deletedValue };
}

export function entryFields(state, petId) {
  const id = normalizePet(petId);
  return state.fields.filter(field => field.petId === id && field.visible && !field.disabled && !field.archived).map(cloneField);
}

export function manageFields(state, petId) {
  const id = normalizePet(petId);
  return state.fields.filter(field => field.petId === id && !field.archived).map(cloneField);
}

export function archivedFields(state, petId) {
  const id = normalizePet(petId);
  return state.fields.filter(field => field.petId === id && field.archived).map(cloneField);
}

export function valuesFor(state, petId, fieldId) {
  const field = requireField(state, petId, fieldId);
  return state.values.filter(value => value.fieldId === field.id && value.petId === field.petId).map(cloneValue);
}

export function formatValue(field, value) {
  const spec = definition(field, value.fieldVersion);
  if (spec.type !== value.type || spec.unit !== value.unit || spec.name !== value.name || !sameList(spec.options, value.options || [])) {
    throw Error('紀錄與當時的項目格式不一致');
  }
  if (value.type === 'number') return value.unit ? `${value.raw} ${value.unit}` : value.raw;
  if (value.type === 'toggle') return value.raw === 'yes' ? '有' : '沒有';
  if (value.type === 'choice' || value.type === 'time' || value.type === 'text') return value.raw;
  throw Error('不支援的紀錄格式');
}

export function exportPet(state, petId) {
  const id = normalizePet(petId);
  validateGraph(state);
  const fields = state.fields.filter(field => field.petId === id).map(cloneField);
  const values = state.values.filter(value => value.petId === id).map(value => {
    const field = fields.find(item => item.id === value.fieldId);
    if (!field) throw Error('有紀錄找不到所屬項目');
    return { ...cloneValue(value), text: formatValue(field, value) };
  });
  return { pack: PACK, version: 1, petId: id, fields, values };
}

export function importPet(state, bundle) {
  if (!bundle || bundle.pack !== PACK || bundle.version !== 1) throw Error('這不是自訂追蹤的匯出內容');
  const petId = normalizePet(bundle.petId);
  if (!Array.isArray(bundle.fields) || !Array.isArray(bundle.values)) throw Error('匯出內容不完整');
  const incoming = {
    version: 1,
    fields: bundle.fields.map(cloneField),
    values: bundle.values.map(value => {
      if (typeof value.text !== 'string') throw Error('匯出缺少可讀文字');
      const stored = cloneValue(value);
      return stored;
    })
  };
  const texts = new Map(bundle.values.map(value => [value.id, value.text]));
  validateGraph(incoming);
  if (incoming.fields.some(field => field.petId !== petId) || incoming.values.some(value => value.petId !== petId)) throw Error('匯出內容夾帶其他毛孩');
  for (const value of incoming.values) {
    const field = incoming.fields.find(item => item.id === value.fieldId);
    if (formatValue(field, value) !== texts.get(value.id)) throw Error('匯出文字和紀錄內容不一致');
  }
  const next = cloneState(state);
  next.fields = next.fields.filter(field => field.petId !== petId).concat(incoming.fields);
  next.values = next.values.filter(value => value.petId !== petId).concat(incoming.values);
  validateGraph(next);
  return { state: next, fieldCount: incoming.fields.length, valueCount: incoming.values.length, message: MESSAGES.roundtrip(incoming.fields.length, incoming.values.length) };
}

export function seedDemo(petId, at = '2026-10-29T00:00:00.000Z') {
  const id = normalizePet(petId);
  let state = emptyState();
  state = addField(state, { petId: id, id: 'field-water', name: '喝水量', type: 'number', unit: '毫升', at }).state;
  state = recordValue(state, { petId: id, fieldId: 'field-water', id: 'value-water', raw: '120', occurredOn: '2026-10-29', at }).state;
  state = addField(state, { petId: id, id: 'field-brush', name: '有梳毛', type: 'toggle', at }).state;
  state = recordValue(state, { petId: id, fieldId: 'field-brush', id: 'value-brush', raw: 'yes', occurredOn: '2026-10-29', at }).state;
  return state;
}

export function plainLanguageBlob() {
  return JSON.stringify({
    types: TYPE_SPECS,
    settings: SETTINGS_CATEGORIES,
    messages: [
      MESSAGES.hasData(2), MESSAGES.deleted, MESSAGES.archived, MESSAGES.restored,
      MESSAGES.disabled, MESSAGES.enabled, MESSAGES.hidden, MESSAGES.shown,
      MESSAGES.savedField, MESSAGES.savedValue, MESSAGES.updatedValue, MESSAGES.deletedValue,
      MESSAGES.roundtrip(1, 1), MESSAGES.emptySeed
    ]
  });
}

function normalizeDraft(input) {
  const name = String(input.name ?? '').trim();
  if (!name || name.length > 20 || /[\r\n]/.test(name)) throw Error('項目名稱請填 1 到 20 個字');
  const spec = typeSpec(input.type);
  let unit = '';
  let options = [];
  if (spec.id === 'number') {
    unit = String(input.unit ?? '').trim();
    if (unit.length > 8 || !/^[\p{L}\p{N}%./]*$/u.test(unit)) throw Error('單位最多 8 個字，例如毫升');
  } else if (String(input.unit ?? '').trim()) throw Error('只有數量可以填單位');
  if (spec.id === 'choice') options = Array.isArray(input.options) ? normalizeOptionList(input.options) : parseOptions(input.options);
  else if (Array.isArray(input.options) ? input.options.length : String(input.options ?? '').trim()) throw Error('只有選一個需要填寫說法');
  return { name, type: spec.id, unit, options };
}

function normalizeRaw(spec, raw) {
  if (spec.type === 'number') return normalizeNumber(raw);
  if (spec.type === 'toggle') {
    const value = String(raw ?? '');
    if (value !== 'yes' && value !== 'no') throw Error('請選擇有或沒有');
    return value;
  }
  if (spec.type === 'choice') {
    const value = String(raw ?? '').trim();
    if (!spec.options.includes(value)) throw Error('請從目前的說法裡選一個');
    return value;
  }
  if (spec.type === 'text') {
    const value = String(raw ?? '').trim();
    if (!value || value.length > 80) throw Error('短文請填 1 到 80 個字');
    return value;
  }
  if (spec.type === 'time') {
    const value = String(raw ?? '');
    if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(value)) throw Error('請選擇幾點幾分');
    return value;
  }
  throw Error('不支援的紀錄格式');
}

function normalizeNumber(raw) {
  const text = String(raw ?? '').trim().replace(/．/g, '.');
  if (!/^-?\d{1,7}(\.\d{1,2})?$/.test(text)) throw Error('數量最多到小數兩位，例如 120 或 3.5');
  const negative = text.startsWith('-');
  let [whole, fraction = ''] = text.slice(negative ? 1 : 0).split('.');
  whole = whole.replace(/^0+(?=\d)/, '');
  fraction = fraction.replace(/0+$/, '');
  const digits = `${whole}${fraction}`;
  if (negative && /^0+$/.test(digits)) return '0';
  const number = Number(`${negative ? '-' : ''}${whole}${fraction ? '.' + fraction : ''}`);
  if (!Number.isFinite(number) || Math.abs(number) > 1000000) throw Error('數量超出可記錄範圍');
  return `${negative ? '-' : ''}${whole}${fraction ? '.' + fraction : ''}`;
}

function normalizeDate(value) {
  const text = String(value ?? '');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) throw Error('請選擇有效日期');
  const [year, month, day] = text.split('-').map(Number);
  if (year < 2000 || year > 2100) throw Error('日期需介於 2000 到 2100 年');
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) throw Error('請選擇有效日期');
  return text;
}

function normalizePet(petId) {
  const id = String(petId ?? '');
  if (!/^[a-zA-Z0-9_-]{1,64}$/.test(id)) throw Error('找不到這隻毛孩');
  return id;
}

function normalizeStamp(value) {
  const text = String(value ?? '');
  if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,3})?Z$/.test(text) || Number.isNaN(Date.parse(text))) throw Error('儲存時間不正確');
  return text;
}

function definition(field, version) {
  const source = version === field.version ? field : field.history.find(item => item.version === version);
  if (!source) throw Error('找不到這筆紀錄當時的格式');
  return { version: source.version, name: source.name, type: source.type, unit: source.unit || '', options: [...(source.options || [])] };
}

function snapshot(field) {
  return { version: field.version, name: field.name, type: field.type, unit: field.unit, options: [...field.options] };
}

function requireField(state, petId, fieldId) {
  const id = normalizePet(petId);
  const field = state.fields.find(item => item.id === fieldId && item.petId === id);
  if (!field) throw Error('找不到這個項目');
  return field;
}

function requireActive(state, petId, fieldId) {
  const field = requireField(state, petId, fieldId);
  if (field.archived) throw Error('已封存的項目不能再記新資料');
  if (field.disabled) throw Error('這項已停用，請先恢復後再記');
  return field;
}

function requireValue(state, field, valueId) {
  const value = state.values.find(item => item.id === valueId && item.fieldId === field.id && item.petId === field.petId);
  if (!value) throw Error('找不到這筆紀錄');
  return value;
}

function assertUniqueName(state, petId, name, exceptId = '') {
  if (state.fields.some(field => field.petId === petId && field.id !== exceptId && field.name === name)) throw Error('已經有同名項目');
}

function makeId(prefix, given, state) {
  const id = given == null ? prefix + crypto.randomUUID() : String(given);
  if (!/^[a-zA-Z0-9_-]{1,40}$/.test(id)) throw Error('編號格式不正確');
  if (state.fields.some(field => field.id === id) || state.values.some(value => value.id === id)) throw Error('編號重複');
  return id;
}

function sameList(left, right) {
  return left.length === right.length && left.every((item, index) => item === right[index]);
}

function cloneState(state) {
  validateGraph(state);
  return {
    version: 1,
    fields: state.fields.map(cloneField),
    values: state.values.map(cloneValue)
  };
}

function cloneField(field) {
  assertKeys(field, FIELD_KEYS, '項目格式不正確');
  return {
    id: field.id,
    petId: field.petId,
    name: field.name,
    type: field.type,
    unit: field.unit,
    options: [...field.options],
    visible: field.visible,
    disabled: field.disabled,
    archived: field.archived,
    archiveVisible: field.archiveVisible,
    archiveDisabled: field.archiveDisabled,
    version: field.version,
    history: field.history.map(item => {
      assertKeys(item, HISTORY_KEYS, '舊版格式不正確');
      return { version: item.version, name: item.name, type: item.type, unit: item.unit, options: [...item.options] };
    }),
    createdAt: field.createdAt,
    updatedAt: field.updatedAt
  };
}

function cloneValue(value) {
  assertKeys(value, VALUE_KEYS, '紀錄格式不正確', ['text']);
  return {
    id: value.id,
    petId: value.petId,
    fieldId: value.fieldId,
    fieldVersion: value.fieldVersion,
    occurredOn: value.occurredOn,
    raw: value.raw,
    type: value.type,
    unit: value.unit,
    name: value.name,
    options: [...value.options],
    createdAt: value.createdAt,
    updatedAt: value.updatedAt
  };
}

function assertKeys(value, keys, message, optional = []) {
  if (!value || Array.isArray(value) || typeof value !== 'object') throw Error(message);
  const allowed = new Set([...keys, ...optional]);
  if (Object.keys(value).some(key => !allowed.has(key)) || keys.some(key => !Object.hasOwn(value, key))) throw Error(message);
}

function validateGraph(state) {
  if (!state || state.version !== 1 || !Array.isArray(state.fields) || !Array.isArray(state.values)) throw Error('追蹤資料格式不正確');
  const ids = new Set();
  const perPet = new Map();
  for (const field of state.fields) {
    const copy = cloneField(field);
    if (!/^[a-zA-Z0-9_-]{1,40}$/.test(copy.id) || ids.has(copy.id)) throw Error('項目編號不正確');
    ids.add(copy.id);
    normalizePet(copy.petId);
    typeSpec(copy.type);
    if (typeof copy.name !== 'string' || typeof copy.unit !== 'string' || !Array.isArray(copy.options)) throw Error('項目格式不正確');
    if (![copy.visible, copy.disabled, copy.archived].every(item => typeof item === 'boolean')) throw Error('項目狀態不正確');
    if (copy.archived) {
      if (typeof copy.archiveVisible !== 'boolean' || typeof copy.archiveDisabled !== 'boolean' || copy.visible || !copy.disabled) throw Error('封存狀態不正確');
    } else if (copy.archiveVisible !== null || copy.archiveDisabled !== null) throw Error('封存狀態不正確');
    if (!Number.isInteger(copy.version) || copy.version < 1 || copy.version > MAX_VERSION || copy.history.length !== copy.version - 1) throw Error('項目版本不正確');
    copy.history.forEach((item, index) => {
      if (item.version !== index + 1) throw Error('項目版本不正確');
      typeSpec(item.type);
    });
    normalizeStamp(copy.createdAt);
    normalizeStamp(copy.updatedAt);
    perPet.set(copy.petId, (perPet.get(copy.petId) || 0) + 1);
  }
  for (const count of perPet.values()) if (count > MAX_FIELDS) throw Error('自訂項目過多');
  const valueCounts = new Map();
  for (const value of state.values) {
    const copy = cloneValue(value);
    if (!/^[a-zA-Z0-9_-]{1,40}$/.test(copy.id) || ids.has(copy.id)) throw Error('紀錄編號不正確');
    ids.add(copy.id);
    const field = state.fields.find(item => item.id === copy.fieldId && item.petId === copy.petId);
    if (!field) throw Error('有紀錄找不到所屬項目');
    const spec = definition(field, copy.fieldVersion);
    if (copy.type !== spec.type || copy.unit !== spec.unit || copy.name !== spec.name || !sameList(copy.options, spec.options)) throw Error('紀錄與當時的項目格式不一致');
    if (copy.raw !== normalizeRaw(spec, copy.raw) || copy.occurredOn !== normalizeDate(copy.occurredOn)) throw Error('紀錄內容與格式不符');
    normalizeStamp(copy.createdAt);
    normalizeStamp(copy.updatedAt);
    valueCounts.set(copy.fieldId, (valueCounts.get(copy.fieldId) || 0) + 1);
  }
  for (const count of valueCounts.values()) if (count > MAX_VALUES) throw Error('紀錄筆數超出上限');
}
