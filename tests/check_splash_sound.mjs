import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const splash = require('../features/splash-sound.js');

function assert(cond, message) {
  if (!cond) throw new Error(message);
}

assert(splash.DEFAULT_MS === 2000, 'default is 2.0s');
assert(splash.assessDuration(2000).inSuggestedBand === true, '2.0s is inside 1.5–2.5s');
assert(splash.assessDuration(1500).inSuggestedBand === true, '1.5s is suggested');
assert(splash.assessDuration(2500).inSuggestedBand === true, '2.5s is suggested');
assert(splash.assessDuration(3000).ok === true && splash.assessDuration(3000).inSuggestedBand === false, '3.0s is the hard cap, outside the suggested band');
assert(splash.assessDuration(3001).ok === false && splash.assessDuration(3001).code === 'over-3s', 'over 3s is rejected');
let threw = false;
try { splash.normalizeDuration(4000); } catch (error) { threw = error.code === 'over-3s'; }
assert(threw, 'normalize rejects over 3s');
threw = false;
try { splash.savePrefs(splash.memoryStorage(), { durationMs: 4000 }); } catch (error) { threw = error.code === 'over-3s'; }
assert(threw, 'save rejects over 3s');

const store = splash.memoryStorage();
let prefs = splash.loadPrefs(store);
assert(prefs.durationMs === 2000 && prefs.enabled === true && prefs.muted === false && prefs.clip === null, 'fresh prefs');
prefs = splash.savePrefs(store, { ...prefs, muted: true });
assert(splash.loadPrefs(store).muted === true, 'mute switch persists on this device');
prefs = splash.savePrefs(store, { ...prefs, enabled: false });
assert(splash.presentation(prefs, {}).durationMs === 0 && splash.presentation(prefs, {}).blocking === false, 'off means no splash time');
prefs = splash.savePrefs(store, { ...prefs, enabled: true, muted: false });
assert(splash.presentation(prefs, { skipped: true }).durationMs === 0, 'skip ends the splash immediately');
assert(splash.presentation(prefs, { reduceMotion: true }).animation === false, 'reduced motion skips the animation');

const limit = splash.recordingLimitMs(prefs);
assert(limit === prefs.durationMs, 'recording limit equals animation duration');
let tooLong = false;
try {
  splash.savePrefs(store, { ...prefs, clip: { durationMs: limit + 1, byteLength: 10, mime: 'audio/webm' } });
} catch (error) { tooLong = error.code === 'clip-longer-than-animation'; }
assert(tooLong, 'clip longer than the animation is refused');
prefs = splash.savePrefs(store, { ...prefs, clip: { durationMs: limit, byteLength: 10, mime: 'audio/webm' } });
assert(splash.loadPrefs(store).clip.durationMs === limit, 'matching clip is stored locally');
assert(splash.presentation(prefs, {}).sound === true, 'unmuted saved clip may play');
prefs = splash.savePrefs(store, { ...prefs, muted: true });
assert(splash.presentation(prefs, {}).sound === false && splash.presentation(prefs, {}).animation === true, 'mute keeps the animation and drops sound');

let stopped = 0;
const recorder = { stop() { stopped += 1; } };
let fire;
const cap = splash.capRecorder(recorder, prefs.durationMs, (fn, ms) => {
  assert(ms === prefs.durationMs, 'timer uses the animation duration');
  fire = fn;
  return { clear() { fire = null; } };
});
assert(cap.limitMs === prefs.durationMs, 'cap reports the same limit');
fire();
assert(stopped === 1 && cap.stoppedByLimit === true, 'timer stops the recorder at the limit');

console.log('splash-sound checks passed');
