import {
  CUSTOM_TRACK_ENABLED, LAB_TOKEN, APP_TOKEN, SETTINGS_LIMIT, SETTINGS_CATEGORIES, TYPE_SPECS, MESSAGES,
  emptyState, copyState, readStoredState, addField, updateField, setVisible, setDisabled, deleteField, archiveField, restoreField,
  recordValue, updateValue, deleteValue, entryFields, manageFields, archivedFields, valuesFor,
  formatValue, exportPet, importPet, seedDemo, typeSpec
} from './custom-trackers.mjs';

export { CUSTOM_TRACK_ENABLED, LAB_TOKEN, APP_TOKEN, SETTINGS_CATEGORIES, SETTINGS_LIMIT, readStoredState };

export const UI_COPY = Object.freeze({
  productOff: '產品開關是關閉的。這頁只給單獨預覽。',
  labOn: '麻糬是假資料，不會寫進日記、備份或雲端。',
  embeddedKicker: '產品預設是關的。這台裝置已打開，只為了試用。',
  embeddedOn: '內容留在這台裝置，依帳號分開。尚未寫進雲端或正式備份。',
  settings: '設定',
  settingsTitle: '設定',
  settingsLead: '主要分類集中在這裡，細節進下一頁。',
  trackTitle: '自訂追蹤',
  trackLead: '名稱用你自己的說法。下面用中文說明每種填法，不使用英文型別名稱。',
  entryTitle: '記一筆',
  archiveTitle: '已封存',
  archiveLead: '封存後不會出現在每天要記的清單，舊紀錄仍可讀、可匯出。',
  noEntry: '還沒有要顯示的項目。請到設定裡的自訂追蹤新增。',
  noFields: '還沒有自訂項目。',
  name: '項目名稱',
  kind: '怎麼填',
  unit: '單位（可留空）',
  options: '可以選的說法',
  optionsHint: '2 到 6 個，用逗號分開。例如：好、普通、沒精神',
  saveField: '儲存項目',
  saveValue: '寫入這筆',
  back: '返回',
  add: '記一筆',
  edit: '修改',
  hide: '隱藏',
  show: '顯示',
  disable: '停用',
  enable: '恢復使用',
  remove: '刪除',
  archive: '封存',
  unarchive: '恢復這個項目',
  seed: '載入假資料',
  export: '產生匯出',
  reread: '用上方內容讀回',
  exportLead: '匯出含單位、當時的填法、舊版本與可讀文字。讀回會核對是否一致。',
  caution: '這是飼主自己記的內容，不是診斷，也不會計算劑量。',
  limit: `${SETTINGS_CATEGORIES.length} 個分類，上限 ${SETTINGS_LIMIT} 個。`
});

const FORBIDDEN = /Decimal|Check|Rating|Boolean|Enum|Float|Integer|varchar|schema/i;

export function assertPlainLanguage(text) {
  if (FORBIDDEN.test(String(text))) throw Error('畫面上出現不該顯示的技術詞');
}

export function mountCustomTrack(root, options = {}) {
  if (!root || root.nodeType !== 1) throw Error('找不到原型畫面');
  root.replaceChildren();
  const opened = options.enabled === true && (options.lab === LAB_TOKEN || options.lab === APP_TOKEN);
  if (!opened) {
    root.dataset.customTrack = 'off';
    return { enabled: false, productFlag: CUSTOM_TRACK_ENABLED };
  }
  ensureStyles();
  const embedded = options.lab === APP_TOKEN;
  const petId = options.petId || 'lab-pet';
  const petName = options.petName || '麻糬';
  const now = options.now || (() => new Date());
  const view = { screen: 'home', state: options.state ? copyState(options.state) : emptyState(), status: '', promptId: '', promptMessage: '', editingId: '', entryId: '', editingValueId: '', exportText: '', detailId: '', screenFrom: 'home', draft: null };
  root.dataset.customTrack = embedded ? 'app' : 'lab';
  root.setAttribute('data-custom-track-root', '');
  function commit(state) {
    view.state = state;
    if (typeof options.onChange === 'function') options.onChange(copyState(state));
  }

  function stamp() {
    return now().toISOString();
  }
  function today() {
    const date = now();
    return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-');
  }
  function say(message) {
    view.status = message;
    assertPlainLanguage(message);
  }
  function run(work) {
    try {
      work();
    } catch (error) {
      say(error.message || '這次沒有寫入');
    }
    paint();
  }
  function fieldById(id) {
    return view.state.fields.find(field => field.id === id && field.petId === petId);
  }
  function latestText(field) {
    const rows = valuesFor(view.state, petId, field.id);
    if (!rows.length) return '還沒有紀錄';
    const row = rows[rows.length - 1];
    return `${row.occurredOn} · ${formatValue(field, row)}`;
  }

  function paint() {
    const status = view.status ? `<p class="ct-status" data-status role="status">${esc(view.status)}</p>` : '<p class="ct-status" data-status role="status"></p>';
    root.innerHTML = `<section class="ct" data-screen="${esc(view.screen)}" data-product-flag="${CUSTOM_TRACK_ENABLED ? 'on' : 'off'}">${status}${screen()}</section>`;
  }

  function screen() {
    if (view.screen === 'settings') return settingsScreen();
    if (view.screen === 'track') return trackScreen();
    if (view.screen === 'entry') return entryScreen();
    return homeScreen();
  }

  function homeScreen() {
    const rows = entryFields(view.state, petId);
    const list = rows.length ? rows.map(field => `<article class="ct-card" data-field-id="${esc(field.id)}"><h3>${esc(field.name)}</h3><p>${esc(latestText(field))}</p><button type="button" class="ct-button" data-action="entry" data-id="${esc(field.id)}">${esc(UI_COPY.add)}</button></article>`).join('') : `<p class="ct-empty">${esc(UI_COPY.noEntry)}</p>`;
    return `<div class="ct-home"><p class="ct-kicker">${esc(embedded ? UI_COPY.embeddedKicker : UI_COPY.productOff)}</p><h2>${esc(petName)}的紀錄</h2><p>${esc(embedded ? UI_COPY.embeddedOn : UI_COPY.labOn)}</p><button type="button" class="ct-button ct-wide" data-action="settings">${esc(UI_COPY.settings)}</button>${list}<button type="button" class="ct-button ct-secondary ct-wide" data-action="seed">${esc(UI_COPY.seed)}</button><p class="ct-note">${esc(UI_COPY.caution)}</p></div>`;
  }

  function settingsScreen() {
    const items = SETTINGS_CATEGORIES.map(item => `<button type="button" class="ct-link" data-settings-item="${esc(item.id)}" data-action="setting" data-id="${esc(item.id)}"><strong>${esc(item.label)}</strong><small>${esc(item.hint)}</small></button>`).join('');
    const detail = view.detailId ? SETTINGS_CATEGORIES.find(item => item.id === view.detailId) : null;
    const extra = detail && detail.id !== 'track' ? `<p class="ct-note" data-settings-detail>${esc(detail.hint)}</p>` : '';
    return `<div class="ct-page"><button type="button" class="ct-text" data-action="home">${esc(UI_COPY.back)}</button><h2>${esc(UI_COPY.settingsTitle)}</h2><p data-settings-count>${esc(UI_COPY.limit)}</p><p>${esc(UI_COPY.settingsLead)}</p><div class="ct-links">${items}</div>${extra}</div>`;
  }

  function trackScreen() {
    const editing = view.editingId ? fieldById(view.editingId) : null;
    const active = manageFields(view.state, petId);
    const archived = archivedFields(view.state, petId);
    const cards = active.length ? active.map(field => fieldCard(field)).join('') : `<p class="ct-empty">${esc(UI_COPY.noFields)}</p>`;
    const archivedCards = archived.map(field => `<article class="ct-card" data-archived-id="${esc(field.id)}"><h3>${esc(field.name)}</h3><p>${esc(valuesFor(view.state, petId, field.id).map(value => `${value.occurredOn} ${formatValue(field, value)}`).join('、') || '沒有舊紀錄')}</p><button type="button" class="ct-button ct-secondary" data-action="restore" data-id="${esc(field.id)}">${esc(UI_COPY.unarchive)}</button></article>`).join('');
    return `<div class="ct-page"><button type="button" class="ct-text" data-action="settings">${esc(UI_COPY.back)}</button><h2>${esc(UI_COPY.trackTitle)}</h2><p>${esc(UI_COPY.trackLead)}</p>${fieldForm(editing)}<div class="ct-list">${cards}</div><section><h3>${esc(UI_COPY.archiveTitle)}</h3><p>${esc(UI_COPY.archiveLead)}</p>${archivedCards || '<p class="ct-empty">沒有封存項目。</p>'}</section>${exportBox()}</div>`;
  }

  function fieldForm(editing) {
    const source = editing || view.draft;
    const current = source?.type || 'number';
    const kinds = TYPE_SPECS.map(spec => `<label class="ct-kind"><input type="radio" name="type" value="${esc(spec.id)}"${spec.id === current ? ' checked' : ''}><span><strong>${esc(spec.label)}</strong><small>${esc(spec.purpose)}</small></span></label>`).join('');
    const optionText = Array.isArray(source?.options) ? source.options.join('、') : (source?.options || '');
    return `<form data-form="field" data-editing="${esc(editing?.id || '')}"><h3>${editing ? '修改項目' : '新增項目'}</h3><label>${esc(UI_COPY.name)}<input name="name" maxlength="20" required value="${esc(source?.name || '')}"></label><fieldset><legend>${esc(UI_COPY.kind)}</legend>${kinds}</fieldset><label data-unit-field ${current === 'number' ? '' : 'hidden'}>${esc(UI_COPY.unit)}<input name="unit" maxlength="8" value="${esc(current === 'number' ? source?.unit || '' : '')}" placeholder="例如毫升"></label><label data-options-field ${current === 'choice' ? '' : 'hidden'}>${esc(UI_COPY.options)}<input name="options" value="${esc(current === 'choice' ? optionText : '')}" placeholder="${esc(UI_COPY.optionsHint)}"></label><button type="submit" class="ct-button">${esc(UI_COPY.saveField)}</button></form>`;
  }

  function fieldCard(field) {
    const spec = typeSpec(field.type);
    const rows = valuesFor(view.state, petId, field.id);
    const prompt = view.promptId === field.id ? `<p class="ct-warn" data-delete-prompt>${esc(view.promptMessage || '')}</p><button type="button" class="ct-button" data-action="archive" data-id="${esc(field.id)}">${esc(UI_COPY.archive)}</button>` : '';
    const values = rows.map(value => `<li data-value-id="${esc(value.id)}"><span>${esc(value.occurredOn)} · ${esc(formatValue(field, value))}</span><button type="button" class="ct-text" data-action="edit-value" data-id="${esc(field.id)}" data-value="${esc(value.id)}">${esc(UI_COPY.edit)}</button><button type="button" class="ct-text" data-action="delete-value" data-id="${esc(field.id)}" data-value="${esc(value.id)}">刪掉這筆</button></li>`).join('');
    return `<article class="ct-card" data-field-id="${esc(field.id)}"><h3>${esc(field.name)}</h3><p>${esc(spec.label)} · ${field.visible ? '顯示中' : '已隱藏'}${field.disabled ? ' · 已停用' : ''}</p><p>版本 ${field.version}${field.unit ? ' · 單位 ' + esc(field.unit) : ''}</p><div class="ct-row"><button type="button" class="ct-button ct-secondary" data-action="visible" data-id="${esc(field.id)}">${esc(field.visible ? UI_COPY.hide : UI_COPY.show)}</button><button type="button" class="ct-button ct-secondary" data-action="disable" data-id="${esc(field.id)}">${esc(field.disabled ? UI_COPY.enable : UI_COPY.disable)}</button><button type="button" class="ct-button ct-secondary" data-action="edit-field" data-id="${esc(field.id)}">${esc(UI_COPY.edit)}</button>${field.disabled ? '' : `<button type="button" class="ct-button" data-action="entry" data-id="${esc(field.id)}">${esc(UI_COPY.add)}</button>`}<button type="button" class="ct-button ct-danger" data-action="delete" data-id="${esc(field.id)}">${esc(UI_COPY.remove)}</button></div>${prompt}<ul class="ct-values">${values}</ul></article>`;
  }

  function entryScreen() {
    const field = fieldById(view.entryId);
    if (!field || field.archived || field.disabled) return `<div class="ct-page"><button type="button" class="ct-text" data-action="home">${esc(UI_COPY.back)}</button><p>這個項目現在不能記。</p></div>`;
    const editing = view.editingValueId ? valuesFor(view.state, petId, field.id).find(value => value.id === view.editingValueId) : null;
    const spec = editing ? { type: editing.type, unit: editing.unit, options: editing.options, name: editing.name } : field;
    return `<div class="ct-page"><button type="button" class="ct-text" data-action="${view.screenFrom || 'home'}">${esc(UI_COPY.back)}</button><h2>${esc(UI_COPY.entryTitle)} · ${esc(spec.name)}</h2><p>${esc(typeSpec(spec.type).purpose)}</p><form data-form="value" data-field="${esc(field.id)}" data-value="${esc(editing?.id || '')}">${valueInputs(spec, editing)}<button type="submit" class="ct-button">${esc(UI_COPY.saveValue)}</button></form></div>`;
  }

  function valueInputs(spec, editing) {
    const date = `<label>日期<input type="date" name="occurredOn" required value="${esc(editing?.occurredOn || today())}" min="2000-01-01" max="2100-12-31"></label>`;
    if (spec.type === 'number') return `${date}<label>數量<input name="raw" inputmode="decimal" required value="${esc(editing?.raw || '')}" placeholder="例如 120"></label>${spec.unit ? `<p>單位：${esc(spec.unit)}</p>` : ''}`;
    if (spec.type === 'choice') return `${date}<label>選一個<select name="raw">${spec.options.map(option => `<option value="${esc(option)}"${editing?.raw === option ? ' selected' : ''}>${esc(option)}</option>`).join('')}</select></label>`;
    if (spec.type === 'toggle') return `${date}<fieldset><legend>有或沒有</legend><label><input type="radio" name="raw" value="yes" ${editing?.raw === 'no' ? '' : 'checked'}>有</label><label><input type="radio" name="raw" value="no" ${editing?.raw === 'no' ? 'checked' : ''}>沒有</label></fieldset>`;
    if (spec.type === 'time') return `${date}<label>時間<input type="time" name="raw" required value="${esc(editing?.raw || '09:00')}"></label>`;
    return `${date}<label>一句話<input name="raw" maxlength="80" required value="${esc(editing?.raw || '')}"></label>`;
  }

  function exportBox() {
    return `<section class="ct-export"><h3>匯出與讀回</h3><p>${esc(UI_COPY.exportLead)}</p><textarea data-export rows="6" aria-label="匯出內容">${esc(view.exportText)}</textarea><div class="ct-row"><button type="button" class="ct-button ct-secondary" data-action="export">${esc(UI_COPY.export)}</button><button type="button" class="ct-button" data-action="reread">${esc(UI_COPY.reread)}</button></div></section>`;
  }

  root.addEventListener('click', event => {
    const button = event.target.closest('[data-action]');
    if (!button || !root.contains(button)) return;
    const action = button.dataset.action;
    const id = button.dataset.id || '';
    if (action === 'settings') { view.screen = 'settings'; view.promptId = ''; paint(); return; }
    if (action === 'home') { view.screen = 'home'; view.promptId = ''; view.editingValueId = ''; paint(); return; }
    if (action === 'setting') {
      if (id === 'track') { view.screen = 'track'; view.editingId = ''; view.promptId = ''; paint(); return; }
      view.detailId = id;
      paint();
      return;
    }
    if (action === 'seed') return run(() => {
      if (view.state.fields.some(field => field.petId === petId)) throw Error('已經有項目，假資料不會覆蓋');
      commit(seedDemo(petId, stamp()));
      say(MESSAGES.emptySeed);
      view.screen = 'home';
    });
    if (action === 'visible') return run(() => {
      const field = fieldById(id);
      const result = setVisible(view.state, { petId, fieldId: id, at: stamp() }, !field.visible);
      commit(result.state);
      say(result.message);
    });
    if (action === 'disable') return run(() => {
      const field = fieldById(id);
      const result = setDisabled(view.state, { petId, fieldId: id, at: stamp() }, !field.disabled);
      commit(result.state);
      say(result.message);
    });
    if (action === 'delete') return run(() => {
      const result = deleteField(view.state, { petId, fieldId: id });
      if (!result.ok) { view.promptId = id; view.promptMessage = result.message; say(result.message); return; }
      commit(result.state);
      view.promptId = '';
      view.promptMessage = '';
      say(result.message);
    });
    if (action === 'archive') return run(() => {
      const result = archiveField(view.state, { petId, fieldId: id, at: stamp() });
      commit(result.state);
      view.promptId = '';
      view.promptMessage = '';
      say(result.message);
    });
    if (action === 'restore') return run(() => {
      const result = restoreField(view.state, { petId, fieldId: id, at: stamp() });
      commit(result.state);
      say(result.message);
    });
    if (action === 'edit-field') { view.editingId = id; view.screen = 'track'; paint(); return; }
    if (action === 'entry') { view.entryId = id; view.editingValueId = ''; view.screenFrom = view.screen === 'track' ? 'track-back' : 'home'; view.screen = 'entry'; paint(); return; }
    if (action === 'track-back') { view.screen = 'track'; paint(); return; }
    if (action === 'edit-value') { view.entryId = id; view.editingValueId = button.dataset.value; view.screenFrom = 'track-back'; view.screen = 'entry'; paint(); return; }
    if (action === 'delete-value') return run(() => {
      commit(deleteValue(view.state, { petId, fieldId: id, valueId: button.dataset.value }).state);
      say(MESSAGES.deletedValue);
    });
    if (action === 'export') return run(() => {
      view.exportText = JSON.stringify(exportPet(view.state, petId), null, 2);
      say('已產生匯出。可讀文字與當時的單位、填法放在同一份內容。');
    });
    if (action === 'reread') return run(() => {
      const box = root.querySelector('[data-export]');
      if (!box?.value.trim()) throw Error('請先產生匯出');
      let parsed;
      try { parsed = JSON.parse(box.value); } catch { throw Error('匯出內容無法讀取'); }
      const result = importPet(view.state, parsed);
      commit(result.state);
      view.exportText = box.value;
      say(result.message);
    });
  });

  root.addEventListener('change', event => {
    const input = event.target;
    if (input.name !== 'type' || !input.form) return;
    const form = input.form;
    form.querySelector('[data-unit-field]').hidden = input.value !== 'number';
    form.querySelector('[data-options-field]').hidden = input.value !== 'choice';
  });

  root.addEventListener('submit', event => {
    const form = event.target;
    if (!root.contains(form)) return;
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (form.dataset.form === 'field') return run(() => {
      const payload = { petId, name: data.name, type: data.type, unit: data.type === 'number' ? data.unit : '', options: data.type === 'choice' ? data.options : '', at: stamp() };
      view.draft = payload;
      if (form.dataset.editing) {
        const result = updateField(view.state, { ...payload, fieldId: form.dataset.editing });
        commit(result.state);
        view.editingId = '';
        view.draft = null;
        say(result.changed ? '已更新項目。舊紀錄仍用當時的填法。' : '內容沒有改變。');
      } else {
        commit(addField(view.state, payload).state);
        view.draft = null;
        say(MESSAGES.savedField);
      }
    });
    if (form.dataset.form === 'value') return run(() => {
      const payload = { petId, fieldId: form.dataset.field, raw: data.raw, occurredOn: data.occurredOn, at: stamp() };
      if (form.dataset.value) {
        const result = updateValue(view.state, { ...payload, valueId: form.dataset.value });
        commit(result.state);
        say(MESSAGES.updatedValue);
      } else {
        const result = recordValue(view.state, payload);
        commit(result.state);
        say(`${MESSAGES.savedValue} ${result.text}`);
      }
      view.editingValueId = '';
      view.screen = view.screenFrom === 'track-back' ? 'track' : 'home';
    });
  });

  paint();
  return { enabled: true, productFlag: CUSTOM_TRACK_ENABLED, petId };
}

function ensureStyles() {
  if (typeof document === 'undefined' || document.getElementById('custom-track-style')) return;
  const link = document.createElement('link');
  link.id = 'custom-track-style';
  link.rel = 'stylesheet';
  link.href = new URL('./custom-trackers.css', import.meta.url).href;
  document.head.append(link);
}

function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
}
