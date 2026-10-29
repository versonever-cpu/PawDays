/* PawDays splash timing skeleton. Not loaded by index.html or sw.js.
   Suggested duration 1.5–2.5s. Hard maximum 3s. Recording cannot outlast the animation. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.PawDaysSplash = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const SUGGESTED_MIN_MS = 1500;
  const SUGGESTED_MAX_MS = 2500;
  const HARD_MAX_MS = 3000;
  const DEFAULT_MS = 2000;
  const MAX_CLIP_BYTES = 1048576;
  const STORAGE_KEY = 'pawdays-splash-sound:v1';

  function assessDuration(ms) {
    if (!Number.isInteger(ms)) return { ok: false, code: 'not-integer' };
    if (ms <= 0) return { ok: false, code: 'non-positive' };
    if (ms > HARD_MAX_MS) return { ok: false, code: 'over-3s' };
    return { ok: true, ms, inSuggestedBand: ms >= SUGGESTED_MIN_MS && ms <= SUGGESTED_MAX_MS };
  }

  function normalizeDuration(ms) {
    if (ms == null) return DEFAULT_MS;
    const assessed = assessDuration(ms);
    if (!assessed.ok) {
      const error = new Error(assessed.code === 'over-3s' ? '進場超過 3 秒不宜' : '進場秒數不正確');
      error.code = assessed.code;
      throw error;
    }
    return ms;
  }

  function defaultPrefs() {
    return { version: 1, enabled: true, muted: false, durationMs: DEFAULT_MS, clip: null };
  }

  function clipMeta(clip, durationMs) {
    if (clip == null) return null;
    if (!Number.isInteger(clip.durationMs) || clip.durationMs <= 0) {
      const error = new Error('錄音秒數不正確');
      error.code = 'bad-clip';
      throw error;
    }
    if (clip.durationMs > durationMs) {
      const error = new Error('錄音不可長過動畫');
      error.code = 'clip-longer-than-animation';
      throw error;
    }
    const byteLength = clip.byteLength == null ? 0 : clip.byteLength;
    if (!Number.isInteger(byteLength) || byteLength < 0 || byteLength > MAX_CLIP_BYTES) {
      const error = new Error('錄音檔過大或大小不正確');
      error.code = 'clip-size';
      throw error;
    }
    return { durationMs: clip.durationMs, byteLength, mime: typeof clip.mime === 'string' ? clip.mime : '' };
  }

  function normalizePrefs(value) {
    const base = defaultPrefs();
    if (!value || typeof value !== 'object') return base;
    let durationMs = base.durationMs;
    try { durationMs = normalizeDuration(value.durationMs); } catch { durationMs = base.durationMs; }
    let clip = null;
    try { clip = clipMeta(value.clip, durationMs); } catch { clip = null; }
    return {
      version: 1,
      enabled: value.enabled !== false,
      muted: value.muted === true,
      durationMs,
      clip
    };
  }

  function memoryStorage() {
    const map = new Map();
    return {
      getItem(key) { return map.has(key) ? map.get(key) : null; },
      setItem(key, value) { map.set(key, String(value)); }
    };
  }

  function loadPrefs(storage) {
    try {
      const raw = storage.getItem(STORAGE_KEY);
      if (!raw) return defaultPrefs();
      return normalizePrefs(JSON.parse(raw));
    } catch {
      return defaultPrefs();
    }
  }

  function savePrefs(storage, prefs) {
    const source = prefs && typeof prefs === 'object' ? prefs : {};
    const durationMs = normalizeDuration(source.durationMs);
    const clean = {
      version: 1,
      enabled: source.enabled !== false,
      muted: source.muted === true,
      durationMs,
      clip: clipMeta(source.clip, durationMs)
    };
    storage.setItem(STORAGE_KEY, JSON.stringify(clean));
    return clean;
  }

  function recordingLimitMs(prefs) {
    return normalizeDuration(prefs && prefs.durationMs);
  }

  function presentation(prefs, options) {
    const clean = normalizePrefs(prefs);
    const skipped = !!(options && options.skipped);
    const reduceMotion = !!(options && options.reduceMotion);
    if (!clean.enabled || skipped || reduceMotion) {
      return { animation: false, sound: false, durationMs: 0, blocking: false };
    }
    const sound = !clean.muted && !!clean.clip;
    return { animation: true, sound, durationMs: clean.durationMs, blocking: true };
  }

  function capRecorder(recorder, durationMs, schedule) {
    const limitMs = normalizeDuration(durationMs);
    if (!recorder || typeof recorder.stop !== 'function') {
      const error = new Error('沒有可停止的錄音器');
      error.code = 'no-recorder';
      throw error;
    }
    if (typeof schedule !== 'function') {
      const error = new Error('沒有計時器');
      error.code = 'no-timer';
      throw error;
    }
    let stoppedByLimit = false;
    const handle = schedule(function () {
      stoppedByLimit = true;
      try { recorder.stop(); } catch { /* already stopped */ }
    }, limitMs);
    return {
      limitMs,
      stop() {
        if (handle && typeof handle.clear === 'function') handle.clear();
        try { recorder.stop(); } catch { /* already stopped */ }
      },
      get stoppedByLimit() { return stoppedByLimit; }
    };
  }

  return {
    SUGGESTED_MIN_MS,
    SUGGESTED_MAX_MS,
    HARD_MAX_MS,
    DEFAULT_MS,
    MAX_CLIP_BYTES,
    STORAGE_KEY,
    assessDuration,
    normalizeDuration,
    defaultPrefs,
    memoryStorage,
    loadPrefs,
    savePrefs,
    recordingLimitMs,
    presentation,
    capRecorder
  };
});
