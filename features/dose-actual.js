/* Actual administration time and status (PD-08-05).
   Scheduled slot stays on dose_time. actual_time is the clock the owner recorded.
   Status set: taken 已服, skipped 略過, delayed 延後. No log means 未確認.
   This file does not suggest doses or diagnose. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.PawDaysDoseActual = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const STATUSES = ['taken', 'skipped', 'delayed'];
  const STATUS_LABEL = {taken: '已服', skipped: '略過', delayed: '延後'};
  const TIME_RE = /^([01][0-9]|2[0-3]):[0-5][0-9]$/;

  function clockHM(value) {
    const text = String(value ?? '').slice(0, 5);
    return TIME_RE.test(text) ? text : null;
  }

  function recorderLabel(log) {
    if (!log) return '';
    const named = typeof log.recorder_label === 'string' ? log.recorder_label.trim() : '';
    if (named) return [...named].slice(0, 40).join('');
    if (log.recorded_by) return '本人記錄';
    if (log.owner_id) return '雲端紀錄';
    return '本機記錄';
  }

  function taskState(log, slot, now) {
    if (log?.status === 'taken') return 'done';
    if (log?.status === 'skipped') return 'skipped';
    if (log?.status === 'delayed') return 'delayed';
    return slot && slot <= now ? 'overdue' : 'pending';
  }

  function buttonLabel(log, slot, opts) {
    const prefix = opts?.withSlot && slot ? slot + ' ' : '';
    if (!log || !STATUSES.includes(log.status)) return prefix + '待吃藥';
    if (log.status === 'taken') return prefix + '已吃藥 ✅';
    if (log.status === 'skipped') return prefix + '已略過';
    return prefix + '已延後';
  }

  function taskDetail(log, slot) {
    const scheduled = slot || '未指定時間';
    if (!log || !STATUSES.includes(log.status)) return scheduled + ' · 用藥 · 未確認';
    let text = '預定 ' + scheduled + ' · ' + STATUS_LABEL[log.status];
    if (log.status === 'taken' || log.status === 'delayed') {
      const actual = clockHM(log.actual_time);
      text += actual ? ' · 實際 ' + actual : ' · 實際時刻未填';
    }
    return text + ' · ' + recorderLabel(log);
  }

  function factsText(entries) {
    return (entries || []).map(({slot, log}) => {
      const when = slot || '未指定時段';
      if (!log || !STATUSES.includes(log.status)) return when + ' 未確認';
      let text = when + ' ' + STATUS_LABEL[log.status];
      if (log.status === 'taken' || log.status === 'delayed') {
        const actual = clockHM(log.actual_time);
        text += actual ? ' · 實際 ' + actual : ' · 實際時刻未填';
      }
      return text + ' · ' + recorderLabel(log);
    }).join('；');
  }

  function memoryText(log, slot, past) {
    const when = slot || '未指定時段';
    if (!log || !STATUSES.includes(log.status)) return when + ' · ' + (past ? '依目前排程 · 未找到打卡' : '未確認');
    const actual = clockHM(log.actual_time);
    if (log.status === 'taken') return when + ' · 已服' + (actual ? ' · 實際 ' + actual : ' · 實際時刻未填') + ' · ' + recorderLabel(log);
    if (log.status === 'delayed') return when + ' · 延後' + (actual ? ' · ' + actual : '') + ' · ' + recorderLabel(log);
    return when + ' · 略過 · ' + recorderLabel(log);
  }

  function quickFields({mode, schemaReady, date, today, now}) {
    const fields = {};
    const clock = clockHM(now);
    if (date === today && clock && (mode !== 'cloud' || schemaReady === true)) fields.actual_time = clock;
    if (mode !== 'cloud') fields.recorder_label = '本機記錄';
    return fields;
  }

  function parseEditor(v, ctx) {
    const status = STATUSES.includes(v.dose_status) ? v.dose_status : '';
    if (!status) throw Error('請選擇已服、略過或延後');
    if (ctx?.cloudLimited && status === 'delayed') throw Error('雲端尚未開通「延後」狀態；可先記已服或略過');
    let actual = status === 'skipped' ? '' : String(v.actual_time || '').trim();
    if (actual && !TIME_RE.test(actual)) throw Error('實際時刻請用 24 小時制，例如 09:40');
    if (ctx?.cloudLimited && actual) throw Error('雲端尚未開通實際服藥時刻；這次不會把時刻寫進雲端');
    const today = ctx?.today, now = clockHM(ctx?.now);
    if (status === 'taken' && v.dose_on === today && actual && now && actual > now) throw Error('已服的實際時刻不可晚於現在');
    const note = String(v.actual_note || '').trim();
    if ([...note].length > 200) throw Error('備註請在 200 字內');
    if (ctx?.cloudLimited && note) throw Error('雲端尚未開通服藥備註');
    return {status, actual_time: actual || null, actual_note: note || null};
  }

  function validateStoredLog(log) {
    if (!log || typeof log !== 'object') return '用藥打卡格式不正確';
    if (!STATUSES.includes(log.status)) return '用藥狀態須為已服、略過或延後';
    if (log.actual_time != null && !clockHM(log.actual_time)) return '實際服藥時間格式不正確';
    if (log.status === 'skipped' && clockHM(log.actual_time)) return '略過不記錄實際服藥時刻';
    if (log.actual_note != null && (typeof log.actual_note !== 'string' || [...log.actual_note].length > 200)) return '服藥備註格式不正確';
    if (log.recorder_label != null && (typeof log.recorder_label !== 'string' || [...log.recorder_label].length > 40)) return '記錄者格式不正確';
    if (log.recorded_by != null) return '本機用藥紀錄不可夾帶雲端記錄者';
    return null;
  }

  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  }

  function editorHtml(o) {
    const log = o.log || null;
    const status = STATUSES.includes(log?.status) ? log.status : 'taken';
    const options = o.cloudLimited ? [['taken', '已服'], ['skipped', '略過']] : [['taken', '已服'], ['skipped', '略過'], ['delayed', '延後']];
    const actual = status === 'skipped' ? '' : (clockHM(log?.actual_time) || '');
    const note = log?.actual_note || '';
    const limited = o.cloudLimited ? '<p class="card-note">雲端資料庫尚未開通實際時刻、「延後」與備註。現在可記錄已服或略過；時刻請先在本機試用。這不是醫療建議。</p>' : '';
    return '<p class="smallprint">' + esc(o.name) + ' · 預定 ' + esc(o.slot || '未指定時段') + ' · ' + esc(o.date) + '</p>' + limited +
      '<form data-form="doseActual"><input type="hidden" name="scope" value="' + esc(o.scope) + '"><input type="hidden" name="med_id" value="' + esc(o.medId || o.med_id || '') + '"><input type="hidden" name="dose_on" value="' + esc(o.date) + '"><input type="hidden" name="dose_slot" value="' + esc(o.slot) + '">' +
      '<label class="field" for="field-dose_status">狀態</label><select class="input" id="field-dose_status" name="dose_status">' +
      options.map(([k, label]) => '<option value="' + k + '"' + (k === status ? ' selected' : '') + '>' + label + '</option>').join('') + '</select>' +
      (o.cloudLimited ? '' : '<label class="field" for="field-actual_time">實際時刻（可與預定時段不同）</label><input class="input" id="field-actual_time" name="actual_time" type="time" value="' + esc(actual) + '" aria-label="實際服藥時刻">') +
      (o.cloudLimited ? '' : '<label class="field" for="field-actual_note">備註（可略過）</label><input class="input" id="field-actual_note" name="actual_note" type="text" maxlength="200" value="' + esc(note) + '">') +
      '<p class="smallprint">記錄者：' + esc(o.recorder || recorderLabel(log)) + '。修改不改寫原記錄者。未確認表示還沒有這次紀錄。PawDays 不提供劑量建議。</p>' +
      '<button type="submit" class="button wide">儲存實際服藥</button></form>' +
      (log ? '<button type="button" class="button outline wide" data-action="doseClear" data-id="' + esc(o.medId || o.med_id || '') + '" data-slot="' + esc(o.date + '|' + (o.slot || '')) + '">改回未確認</button>' : '');
  }

  function syncEditor(form) {
    const skipped = form.elements.dose_status?.value === 'skipped';
    const time = form.elements.actual_time;
    if (!time) return;
    time.disabled = skipped;
    if (skipped) time.value = '';
  }

  return {STATUSES, STATUS_LABEL, clockHM, recorderLabel, taskState, buttonLabel, taskDetail, factsText, memoryText, quickFields, parseEditor, validateStoredLog, editorHtml, syncEditor};
});
