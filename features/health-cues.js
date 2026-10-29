/* Record-change reminders from observations and weights already saved by the owner.
   Not a diagnosis, score, dose, or breed/age recommendation (PD-01-04). */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.PawDaysHealthCues = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const DISCLAIMER = '以下只依你已保存的紀錄整理，不是診斷、不是健康分數，也不會建議劑量或處置。若要醫療判斷，請把紀錄交給獸醫。';
  const IDS = ['appetite', 'toilet', 'weight'];

  function defaults() {
    return {
      version: 1,
      enabled: true,
      appetite: {enabled: true, days: 2},
      toilet: {enabled: true, dropPercent: 50, recentDays: 3, baselineDays: 7},
      weight: {enabled: true, percent: 10}
    };
  }

  function clampInt(value, min, max) {
    const n = Number(value);
    return Number.isInteger(n) && n >= min && n <= max ? n : null;
  }

  function normalize(raw) {
    const base = defaults();
    let parsed = null;
    try { parsed = typeof raw === 'string' ? JSON.parse(raw) : raw; } catch { parsed = null; }
    if (!parsed || typeof parsed !== 'object') return base;
    const days = clampInt(parsed.appetite?.days, 1, 7);
    const drop = clampInt(parsed.toilet?.dropPercent, 20, 90);
    const percent = clampInt(parsed.weight?.percent, 5, 30);
    return {
      version: 1,
      enabled: parsed.enabled !== false,
      appetite: {enabled: parsed.appetite?.enabled !== false, days: days ?? base.appetite.days},
      toilet: {enabled: parsed.toilet?.enabled !== false, dropPercent: drop ?? base.toilet.dropPercent, recentDays: 3, baselineDays: 7},
      weight: {enabled: parsed.weight?.enabled !== false, percent: percent ?? base.weight.percent}
    };
  }

  function parseSettings(v) {
    const days = clampInt(v.appetite_days, 1, 7);
    const drop = clampInt(v.toilet_drop, 20, 90);
    const percent = clampInt(v.weight_percent, 5, 30);
    if (days == null) throw Error('連續沒吃的天數請填 1 到 7');
    if (drop == null) throw Error('如廁下降比例請填 20 到 90');
    if (percent == null) throw Error('體重差距比例請填 5 到 30');
    const on = value => value === 'on' || value === true || value === 'true';
    return {
      version: 1,
      enabled: on(v.enabled),
      appetite: {enabled: on(v.appetite_on), days},
      toilet: {enabled: on(v.toilet_on), dropPercent: drop, recentDays: 3, baselineDays: 7},
      weight: {enabled: on(v.weight_on), percent}
    };
  }

  function addDays(date, n) {
    return new Date(Date.parse(date + 'T00:00:00Z') + n * 86400000).toISOString().slice(0, 10);
  }

  function validDay(date) {
    return typeof date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(date) && new Date(date + 'T00:00:00Z').toISOString().slice(0, 10) === date;
  }

  function shortDay(date) {
    return Number(date.slice(5, 7)) + '/' + Number(date.slice(8, 10));
  }

  function appetiteKind(rows, date) {
    const day = rows.filter(r => r.kind === 'appetite' && r.occurred_on === date);
    if (!day.length) return 'missing';
    if (day.some(r => r.status === 'finished' || r.status === 'left')) return 'ate';
    if (day.some(r => r.status === 'refused')) return 'refused';
    return 'unknown';
  }

  function appetiteStreak(rows, today) {
    if (!validDay(today)) return {days: 0, dates: []};
    let cursor = today;
    if (appetiteKind(rows, today) !== 'refused') {
      if (appetiteKind(rows, today) === 'ate') return {days: 0, dates: []};
      cursor = addDays(today, -1);
    }
    const dates = [];
    for (let i = 0; i < 14; i++) {
      if (appetiteKind(rows, cursor) !== 'refused') break;
      dates.push(cursor);
      cursor = addDays(cursor, -1);
    }
    return {days: dates.length, dates: dates.reverse()};
  }

  function toiletCount(row) {
    if (row.kind !== 'stool' && row.kind !== 'urine') return null;
    if (row.status === 'unobserved' || row.status === 'unknown') return null;
    if (row.event_count != null && row.event_count !== '') {
      const n = Number(row.event_count);
      if (!Number.isInteger(n) || n < 0 || n > 100) return null;
      return n;
    }
    return row.status === 'none' ? 0 : 1;
  }

  function windowTotals(rows, from, to) {
    const map = new Map();
    for (const row of rows) {
      if (!validDay(row.occurred_on) || row.occurred_on < from || row.occurred_on > to) continue;
      const count = toiletCount(row);
      if (count == null) continue;
      const item = map.get(row.occurred_on) || {sum: 0};
      item.sum += count;
      map.set(row.occurred_on, item);
    }
    return map;
  }

  function average(map) {
    const values = [...map.values()];
    if (!values.length) return null;
    return values.reduce((sum, item) => sum + item.sum, 0) / values.length;
  }

  function oneDecimal(n) {
    return (Math.round(n * 10) / 10).toString();
  }

  function kgText(n) {
    return (Math.round(Number(n) * 100) / 100).toString();
  }

  function median(values) {
    const sorted = [...values].sort((a, b) => a - b);
    const mid = Math.floor(sorted.length / 2);
    return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
  }

  function weightBaseline(weights) {
    const rows = (weights || []).filter(r => validDay(r.occurred_on) && Number.isFinite(Number(r.weight_kg)) && Number(r.weight_kg) > 0);
    if (rows.length < 2) return null;
    const latest = rows[rows.length - 1];
    const prior = rows.slice(0, -1).map(r => Number(r.weight_kg));
    const baseline = median(prior);
    if (!(baseline > 0)) return null;
    return {latest, baseline, priorCount: prior.length, ratio: Math.abs(Number(latest.weight_kg) - baseline) / baseline};
  }

  function evaluate(input, settings) {
    const today = input.today;
    const rows = Array.isArray(input.observations) ? input.observations : [];
    const cues = [];
    if (settings.appetite.enabled && validDay(today)) {
      const streak = appetiteStreak(rows, today);
      if (streak.days >= settings.appetite.days) {
        cues.push({
          id: 'appetite',
          title: '連續 ' + streak.days + ' 天記錄為沒吃',
          body: '食慾紀錄在 ' + streak.dates.map(shortDay).join('、') + ' 都是「沒吃」。沒有填、未觀察或不確定的日子不算。這只說明你選了「沒吃」，不是醫療結論。',
          action: 'observation',
          actionId: 'appetite',
          actionLabel: '補記食慾'
        });
      }
    }
    if (settings.toilet.enabled && validDay(today)) {
      const recentDays = settings.toilet.recentDays || 3;
      const baselineDays = settings.toilet.baselineDays || 7;
      const recentFrom = addDays(today, -(recentDays - 1));
      const baseTo = addDays(recentFrom, -1);
      const baseFrom = addDays(baseTo, -(baselineDays - 1));
      const recent = windowTotals(rows, recentFrom, today);
      const baseline = windowTotals(rows, baseFrom, baseTo);
      const recentAvg = average(recent);
      const baseAvg = average(baseline);
      if (recentAvg != null && baseAvg > 0 && baseline.size >= 3 && (baseAvg - recentAvg) / baseAvg >= settings.toilet.dropPercent / 100) {
        const pct = oneDecimal((baseAvg - recentAvg) / baseAvg * 100);
        cues.push({
          id: 'toilet',
          title: '如廁次數比前一段少',
          body: '最近 ' + recentDays + ' 天裡，有填次數的 ' + recent.size + ' 天平均每天 ' + oneDecimal(recentAvg) + ' 次；再往前 ' + baselineDays + ' 天裡，有填次數的 ' + baseline.size + ' 天平均每天 ' + oneDecimal(baseAvg) + ' 次，約少了 ' + pct + '%。只加總你填過的便便與尿尿次數，沒填的日子不當成零次。這不是診斷。',
          action: 'observationGroup',
          actionId: 'elimination',
          actionLabel: '補記如廁'
        });
      }
    }
    if (settings.weight.enabled) {
      const found = weightBaseline(input.weights);
      if (found && found.ratio + 1e-9 >= settings.weight.percent / 100) {
        const pct = oneDecimal(found.ratio * 100);
        cues.push({
          id: 'weight',
          title: '體重和先前紀錄差距較大',
          body: '最近一筆 ' + kgText(found.latest.weight_kg) + ' kg（' + shortDay(found.latest.occurred_on) + '），先前 ' + found.priorCount + ' 筆的中位數約 ' + kgText(found.baseline) + ' kg，差距約 ' + pct + '%（你設定的門檻是 ' + settings.weight.percent + '%）。請再核對小數點與單位。這只是紀錄對照，不是健康判斷。',
          action: 'quickWeight',
          actionId: '',
          actionLabel: '核對體重'
        });
      }
    }
    return cues;
  }

  function hiddenIds(raw, today) {
    try {
      const parsed = JSON.parse(raw || 'null');
      if (parsed?.on === today && Array.isArray(parsed.ids)) return new Set(parsed.ids.filter(id => IDS.includes(id)));
    } catch { /* ignore broken device storage */ }
    return new Set();
  }

  function dismiss(raw, today, id) {
    if (!IDS.includes(id) || !validDay(today)) throw Error('提醒項目不正確');
    const ids = hiddenIds(raw, today);
    ids.add(id);
    return {on: today, ids: [...ids]};
  }

  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  }

  function render(place, input) {
    const settings = normalize(input.settingsRaw);
    const hidden = hiddenIds(input.hiddenRaw, input.today);
    const cues = settings.enabled ? evaluate(input, settings).filter(cue => !hidden.has(cue.id)) : [];
    if (place === 'home' && !cues.length) return '';
    const items = cues.map(cue => '<div class="entry" data-health-cue="' + cue.id + '"><div class="entry-text"><strong>' + esc(cue.title) + '</strong><small>' + esc(cue.body) + '</small></div><div class="health-cue-actions"><button type="button" class="mini-button" data-action="' + cue.action + '"' + (cue.actionId ? ' data-id="' + esc(cue.actionId) + '"' : '') + '>' + esc(cue.actionLabel) + '</button><button type="button" class="mini-button" data-action="dismissHealthCue" data-id="' + cue.id + '">今天先不顯示</button></div></div>').join('');
    return '<section class="health-cues" aria-label="紀錄變化提醒"><div class="section-row"><h3>紀錄變化提醒</h3><button type="button" class="mini-button" data-action="healthCueSettings">調整提醒</button></div><p class="smallprint">' + esc(DISCLAIMER) + '</p>' +
      (cues.length ? items : '<p class="caption">目前沒有達到你設定的紀錄對照。</p>') + '</section>';
  }

  function settingsHtml(raw, scope) {
    const s = normalize(raw);
    const box = (name, label, on) => '<label class="reminder-toggle"><span>' + label + '</span><input type="checkbox" role="switch" name="' + name + '"' + (on ? ' checked' : '') + '></label>';
    return '<p class="smallprint">開關只存在這台裝置，依帳號與毛孩分開。關閉後不再提示，紀錄仍保留。門檻由你設定。App 不會依品種、年齡或體重推算用藥或處置。</p><form data-form="healthCues"><input type="hidden" name="scope" value="' + esc(scope) + '">' +
      box('enabled', '啟用紀錄變化提醒', s.enabled) +
      box('appetite_on', '連續記錄為沒吃', s.appetite.enabled) +
      '<label class="field" for="field-appetite_days">連續幾天</label><input class="input" id="field-appetite_days" name="appetite_days" type="number" min="1" max="7" step="1" inputmode="numeric" required value="' + s.appetite.days + '">' +
      box('toilet_on', '如廁次數比前一段少', s.toilet.enabled) +
      '<label class="field" for="field-toilet_drop">下降至少百分之</label><input class="input" id="field-toilet_drop" name="toilet_drop" type="number" min="20" max="90" step="1" inputmode="numeric" required value="' + s.toilet.dropPercent + '">' +
      '<p class="caption">如廁以最近 3 天對照再往前 7 天，只計算有填次數的日子。</p>' +
      box('weight_on', '體重相對先前基準', s.weight.enabled) +
      '<label class="field" for="field-weight_percent">差距至少百分之</label><input class="input" id="field-weight_percent" name="weight_percent" type="number" min="5" max="30" step="1" inputmode="numeric" required value="' + s.weight.percent + '">' +
      '<p class="caption">基準是最近一筆以前各筆體重的中位數。只有兩筆時，基準就是較早那一筆。與上一筆相差 20% 的輸入確認仍然分開，那個確認只核對打字。</p>' +
      '<p class="smallprint">' + esc(DISCLAIMER) + '</p><button type="submit" class="button wide">儲存提醒設定</button></form>';
  }

  return {DISCLAIMER, defaults, normalize, parseSettings, appetiteStreak, weightBaseline, evaluate, hiddenIds, dismiss, render, settingsHtml};
});
