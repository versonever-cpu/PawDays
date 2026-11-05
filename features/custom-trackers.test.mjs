import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import {
  CUSTOM_TRACK_ENABLED, SETTINGS_LIMIT, SETTINGS_CATEGORIES, PACK, TYPE_SPECS,
  emptyState, addField, updateField, setVisible, setDisabled, deleteField, archiveField, restoreField,
  recordValue, updateValue, deleteValue, entryFields, valuesFor, formatValue, exportPet, importPet,
  seedDemo, plainLanguageBlob
} from './custom-trackers.mjs';
import { UI_COPY, assertPlainLanguage, mountCustomTrack, LAB_TOKEN, APP_TOKEN } from './custom-trackers-ui.mjs';

const AT = '2026-10-29T01:02:03.000Z';
const LATER = '2026-10-29T02:03:04.000Z';
const PET = 'pet-a';
const FORBIDDEN = /Decimal|Check|Rating|Boolean|Enum|Float|Integer|varchar|schema/i;

function addNumber(state, extra = {}) {
  return addField(state, { petId: PET, name: '喝水量', type: 'number', unit: '毫升', at: AT, ...extra });
}

test('product flag stays off and settings stay within eight categories', () => {
  assert.equal(CUSTOM_TRACK_ENABLED, false);
  assert.deepEqual(TYPE_SPECS.map(item => item.label), ['數量', '選一個', '開關', '短文', '時間']);
  assert.ok(SETTINGS_CATEGORIES.length <= SETTINGS_LIMIT);
  assert.equal(SETTINGS_CATEGORIES.length, 6);
  assert.ok(SETTINGS_CATEGORIES.some(item => item.id === 'track' && item.label === '自訂追蹤'));
  assert.equal(new Set(SETTINGS_CATEGORIES.map(item => item.id)).size, SETTINGS_CATEGORIES.length);
  assertPlainLanguage(plainLanguageBlob());
  assertPlainLanguage(JSON.stringify(UI_COPY));
  assertPlainLanguage(JSON.stringify(SETTINGS_CATEGORIES));
  assert.doesNotMatch(plainLanguageBlob(), FORBIDDEN);
});

test('only app.js reaches the lab, and the publish shell stays untouched', () => {
  const app = readFileSync(new URL('../app.js', import.meta.url), 'utf8');
  assert.match(app, /features\/custom-trackers-ui\.mjs/);
  assert.equal(app.includes('CUSTOM_TRACK_ENABLED = true'), false);
  for (const name of ['index.html', 'sw.js', 'style.css', 'netlify.toml', '.github/workflows/ci.yml', 'docs/STATUS.md', 'docs/COMPLETE_LAUNCH_CHECKLIST.md']) {
    const text = readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');
    assert.equal(text.includes('custom-trackers'), false, name);
  }
});

test('mount stays dark unless the lab token is passed', () => {
  const off = fakeRoot();
  const blocked = mountCustomTrack(off, { enabled: true });
  assert.equal(blocked.enabled, false);
  assert.equal(blocked.productFlag, false);
  assert.equal(off.dataset.customTrack, 'off');
  assert.equal(off.html, '');
  const lab = fakeRoot();
  const opened = mountCustomTrack(lab, { enabled: true, lab: LAB_TOKEN, petName: '麻糬' });
  assert.equal(opened.enabled, true);
  assert.equal(opened.productFlag, false);
  assert.match(lab.html, /產品開關是關閉的/);
  assert.match(lab.html, /data-product-flag="off"/);
  assert.match(lab.html, /data-action="settings">設定</);
  assert.doesNotMatch(lab.html, FORBIDDEN);
  const saved = [];
  const embedded = fakeRoot();
  mountCustomTrack(embedded, { enabled: true, lab: APP_TOKEN, petId: 'lab-pet', petName: '豆豆', state: seedDemo('lab-pet'), onChange: next => saved.push(next) });
  assert.match(embedded.html, /這台裝置已打開/);
  assert.match(embedded.html, /120 毫升/);
  assert.equal(embedded.html.toLowerCase().includes('schema'), false);
  assert.equal(saved.length, 0);
});

test('writes and reads every supported kind without technical type labels', () => {
  let state = emptyState();
  state = addNumber(state).state;
  state = recordValue(state, { petId: PET, fieldId: state.fields[0].id, raw: '120.50', occurredOn: '2026-10-29', at: AT }).state;
  state = addField(state, { petId: PET, name: '精神', type: 'choice', options: '好、普通、沒精神', at: AT }).state;
  state = recordValue(state, { petId: PET, fieldId: state.fields[1].id, raw: '好', occurredOn: '2026-10-29', at: AT }).state;
  state = addField(state, { petId: PET, name: '有梳毛', type: 'toggle', at: AT }).state;
  state = recordValue(state, { petId: PET, fieldId: state.fields[2].id, raw: 'yes', occurredOn: '2026-10-29', at: AT }).state;
  state = addField(state, { petId: PET, name: '今日一句', type: 'text', at: AT }).state;
  state = recordValue(state, { petId: PET, fieldId: state.fields[3].id, raw: '曬到太陽', occurredOn: '2026-10-29', at: AT }).state;
  state = addField(state, { petId: PET, name: '散步時刻', type: 'time', at: AT }).state;
  state = recordValue(state, { petId: PET, fieldId: state.fields[4].id, raw: '08:30', occurredOn: '2026-10-29', at: AT }).state;
  const texts = state.fields.map(field => formatValue(field, valuesFor(state, PET, field.id)[0]));
  assert.deepEqual(texts, ['120.5 毫升', '好', '有', '曬到太陽', '08:30']);
  assert.equal(entryFields(state, PET).length, 5);
});

test('hide and disable keep old rows and block or restore entry', () => {
  let state = addNumber(emptyState()).state;
  const fieldId = state.fields[0].id;
  state = recordValue(state, { petId: PET, fieldId, raw: '10', occurredOn: '2026-10-28', at: AT }).state;
  state = setVisible(state, { petId: PET, fieldId, at: LATER }, false).state;
  assert.equal(entryFields(state, PET).length, 0);
  assert.equal(valuesFor(state, PET, fieldId).length, 1);
  state = recordValue(state, { petId: PET, fieldId, raw: '11', occurredOn: '2026-10-29', at: LATER }).state;
  state = setVisible(state, { petId: PET, fieldId, at: LATER }, true).state;
  state = setDisabled(state, { petId: PET, fieldId, at: LATER }, true).state;
  assert.throws(() => recordValue(state, { petId: PET, fieldId, raw: '12', occurredOn: '2026-10-29', at: LATER }), /已停用/);
  assert.equal(valuesFor(state, PET, fieldId).length, 2);
  state = setDisabled(state, { petId: PET, fieldId, at: LATER }, false).state;
  state = recordValue(state, { petId: PET, fieldId, raw: '12', occurredOn: '2026-10-29', at: LATER }).state;
  assert.equal(valuesFor(state, PET, fieldId).length, 3);
});

test('delete refuses rows that exist and archive keeps them readable', () => {
  let state = addNumber(emptyState()).state;
  const fieldId = state.fields[0].id;
  state = recordValue(state, { petId: PET, fieldId, raw: '120', occurredOn: '2026-10-29', at: AT }).state;
  const refused = deleteField(state, { petId: PET, fieldId });
  assert.equal(refused.ok, false);
  assert.equal(refused.count, 1);
  assert.match(refused.message, /不能直接刪除/);
  assert.equal(refused.state, state);
  assert.equal(state.fields.length, 1);
  assert.equal(state.values.length, 1);
  const archived = archiveField(state, { petId: PET, fieldId, at: LATER });
  state = archived.state;
  assert.equal(entryFields(state, PET).length, 0);
  assert.match(formatValue(state.fields[0], state.values[0]), /120 毫升/);
  const bundle = exportPet(state, PET);
  assert.equal(bundle.values[0].text, '120 毫升');
  assert.equal(bundle.fields[0].archived, true);
  const empty = addField(emptyState(), { petId: PET, name: '空白', type: 'text', at: AT });
  const removed = deleteField(empty.state, { petId: PET, fieldId: empty.field.id });
  assert.equal(removed.ok, true);
  assert.equal(removed.state.fields.length, 0);
});

test('edits keep the original unit and format on old rows', () => {
  let state = addNumber(emptyState()).state;
  const fieldId = state.fields[0].id;
  state = recordValue(state, { petId: PET, fieldId, raw: '120', occurredOn: '2026-10-28', at: AT }).state;
  state = updateField(state, { petId: PET, fieldId, name: '飲水', type: 'number', unit: 'cc', at: LATER }).state;
  const field = state.fields[0];
  assert.equal(field.version, 2);
  assert.equal(field.history[0].unit, '毫升');
  assert.equal(formatValue(field, state.values[0]), '120 毫升');
  state = recordValue(state, { petId: PET, fieldId, raw: '30', occurredOn: '2026-10-29', at: LATER }).state;
  assert.equal(formatValue(field, state.values[1]), '30 cc');
  assert.throws(() => updateValue(state, { petId: PET, fieldId, valueId: state.values[0].id, raw: '很多', occurredOn: '2026-10-28', at: LATER }), /數量/);
  state = updateField(state, { petId: PET, fieldId, name: '飲水', type: 'text', at: LATER }).state;
  assert.equal(formatValue(state.fields[0], state.values[0]), '120 毫升');
  assert.equal(formatValue(state.fields[0], state.values[1]), '30 cc');
  state = recordValue(state, { petId: PET, fieldId, raw: '今天有喝', occurredOn: '2026-10-29', at: LATER }).state;
  assert.equal(formatValue(state.fields[0], state.values.at(-1)), '今天有喝');
  state = updateValue(state, { petId: PET, fieldId, valueId: state.values[0].id, raw: '90', occurredOn: '2026-10-27', at: LATER }).state;
  assert.equal(formatValue(state.fields[0], state.values[0]), '90 毫升');
});

test('export roundtrip is exact and ignores another pet', () => {
  let state = seedDemo(PET);
  const bundle = exportPet(state, PET);
  assert.equal(bundle.pack, PACK);
  assert.equal(JSON.stringify(bundle).toLowerCase().includes('schema'), false);
  assert.equal(bundle.values.map(value => value.text).join('|'), '120 毫升|有');
  const other = addField(emptyState(), { petId: 'pet-b', name: '體溫', type: 'number', unit: '度', at: AT }).state;
  const imported = importPet(other, bundle);
  assert.equal(imported.fieldCount, 2);
  assert.equal(imported.valueCount, 2);
  assert.equal(imported.state.fields.filter(field => field.petId === 'pet-b').length, 1);
  assert.deepEqual(exportPet(imported.state, PET), bundle);
  const tampered = structuredClone(bundle);
  tampered.values[0].text = '0 毫升';
  assert.throws(() => importPet(other, tampered), /不一致/);
  assert.equal(other.values.length, 0);
  assert.throws(() => importPet(emptyState(), { pack: 'pawdays-v2', version: 1, petId: PET, fields: [], values: [] }), /不是自訂追蹤/);
});

test('restore returns the previous visibility and pets stay apart', () => {
  let state = addNumber(emptyState()).state;
  const fieldId = state.fields[0].id;
  state = setVisible(state, { petId: PET, fieldId, at: AT }, false).state;
  state = archiveField(state, { petId: PET, fieldId, at: LATER }).state;
  state = restoreField(state, { petId: PET, fieldId, at: LATER }).state;
  assert.equal(state.fields[0].visible, false);
  assert.equal(state.fields[0].archived, false);
  state = addField(state, { petId: 'pet-b', name: '喝水量', type: 'number', unit: '毫升', at: AT }).state;
  assert.equal(entryFields(state, 'pet-b').length, 1);
  assert.equal(entryFields(state, PET).length, 0);
  assert.throws(() => deleteValue(state, { petId: 'pet-b', fieldId, valueId: 'missing' }), /找不到這個項目/);
});

test('rejects a thirteenth field and a direct delete is only for empty items', () => {
  let state = emptyState();
  for (let index = 0; index < 12; index += 1) state = addField(state, { petId: PET, name: `項目${index}`, type: 'toggle', at: AT }).state;
  assert.throws(() => addField(state, { petId: PET, name: '超過', type: 'toggle', at: AT }), /12/);
  assert.throws(() => recordValue(state, { petId: PET, fieldId: state.fields[0].id, raw: 'maybe', occurredOn: '2026-10-29', at: AT }), /有或沒有/);
});

function fakeRoot() {
  return {
    nodeType: 1,
    dataset: {},
    html: '',
    replaceChildren() {},
    set innerHTML(value) { this.html = value; },
    addEventListener() {},
    querySelector() { return null; },
    contains() { return false; },
    setAttribute() {}
  };
}
