/**
 * Runnable fake-data demo and contract checks for the PawDays widget.
 * Not wired into GitHub CI. Run: node native/widget/check-widget-contract.mjs
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import {
  APP_GROUP_ID,
  DISPLAY_PRIORITY,
  SNAPSHOT_KEY,
  WIDGET_KIND,
  buildClearedSnapshot,
  buildSnapshot,
  daysTogether,
  keepOrReplace,
  memorialDays,
  reloadRequest
} from './snapshot-contract.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const fixtureDir = path.join(root, 'native/widget/fixtures');
let failed = 0;

function assert(condition, message) {
  if (!condition) {
    failed += 1;
    console.error(`失敗：${message}`);
  } else {
    console.log(`通過：${message}`);
  }
}

function same(actual, expected, message) {
  assert(JSON.stringify(actual) === JSON.stringify(expected), `${message}（實際：${JSON.stringify(actual)}）`);
}

function load(name) {
  return JSON.parse(fs.readFileSync(path.join(fixtureDir, name), 'utf8'));
}

function checkFixture(fileName) {
  const fixture = load(fileName);
  const snapshot = buildSnapshot(fixture.input);
  const expect = fixture.expect;
  assert(snapshot.mode === expect.mode, `${fixture.name} 模式`);
  assert(snapshot.headline === expect.headline, `${fixture.name} 主標題`);
  assert(snapshot.subhead === expect.subhead, `${fixture.name} 副標題`);
  assert(snapshot.attentionCount === expect.attentionCount, `${fixture.name} 件數`);
  same(snapshot.medicationNames, expect.medicationNames, `${fixture.name} 藥名`);
  same(snapshot.priority.map(item => item.title), expect.priorityTitles, `${fixture.name} 優先序`);
  same(snapshot.priority.map(item => item.phase), expect.priorityPhases, `${fixture.name} 狀態`);
  assert(snapshot.lockScreen.inline === expect.lockScreenInline, `${fixture.name} 鎖定畫面單行`);
  assert(snapshot.lockScreen.rectangular === expect.lockScreenRectangular, `${fixture.name} 鎖定畫面方塊`);
  same(snapshot.home.mediumLines, expect.mediumLines, `${fixture.name} 中尺寸`);
  assert(snapshot.companionshipDays === expect.companionshipDays, `${fixture.name} 陪伴天數`);
  assert(snapshot.localNotifications.requests.length === expect.localNotificationCount, `${fixture.name} 本機預排筆數`);
  assert(snapshot.staleAllowed === true, `${fixture.name} 允許留舊資料`);
  assert(!JSON.stringify(snapshot).includes('sb_secret_'), `${fixture.name} 不含密鑰`);
  return snapshot;
}

console.log('PawDays 小工具假資料刷新示範');
console.log(DISPLAY_PRIORITY.map((line, index) => `${index + 1}. ${line}`).join('\n'));
console.log('');

assert(daysTogether('2026-07-01', '2026-11-05') === 128, '收編日到 11/05 含當天是 128 天');
assert(memorialDays('2024-01-01', '2024-01-10') === 10, '紀念天數停在彩虹日');

const before = checkFixture('reminders-priority.json');
const after = checkFixture('reminders-after-refresh.json');
const together = checkFixture('companionship-only.json');
const done = checkFixture('reminders-all-done.json');

console.log('');
console.log('刷新前：' + before.headline + '｜' + before.lockScreen.inline);
console.log('尚未寫入較新版時仍顯示：' + keepOrReplace(after, before).snapshot.headline);
console.log('刷新後：' + after.headline + '｜' + after.lockScreen.inline);
console.log('沒有提醒：' + together.headline + '｜' + together.lockScreen.inline);
console.log('提醒都完成：' + done.headline + '｜' + done.lockScreen.inline);

const stale = keepOrReplace(after, before);
assert(stale.reason === 'stale-until-newer-refresh' && stale.snapshot.headline === '刷牙', '較舊刷新不能蓋掉新資料');
assert(keepOrReplace(before, after).snapshot.revision === 2, '較新 revision 會換上新畫面');

const cleared = buildClearedSnapshot({
  revision: 3,
  generatedAt: '2026-11-05T08:30:00+08:00',
  utcOffset: '+08:00',
  reason: 'logout',
  scope: { mode: 'guest', accountId: null }
});
assert(keepOrReplace(after, cleared).snapshot.mode === 'cleared', '較新的登出清空會換掉藥名');
assert(cleared.headline === '請開啟 PawDays' && cleared.pet === null && cleared.medicationNames.length === 0, '清空後不留毛孩與藥名');
assert(!cleared.lockScreen.inline.includes('心絲蟲') && !cleared.lockScreen.rectangular.includes('麻糬'), '鎖定畫面清空後沒有舊名字');
const oldClear = buildClearedSnapshot({
  revision: 1,
  generatedAt: '2026-11-05T08:00:00+08:00',
  utcOffset: '+08:00',
  reason: 'family-revoke',
  scope: { mode: 'guest', accountId: null }
});
assert(keepOrReplace(after, oldClear).snapshot.headline === '刷牙', '較舊的撤權清空不會蓋掉較新快照');

assert(before.localNotifications.requests.every(item => item.includeDose === false), '本機預排不含劑量');
assert(before.localNotifications.requests.every(item => item.body === '有一項用藥提醒' || item.body === '有一項照護提醒' || item.body === '有一項今日觀察'), '預設通知是通用文字');
assert(!before.localNotifications.requests.some(item => item.id.includes('med-hw:2026-11-05:08:00')), '已經過去的心絲蟲不補排');
assert(before.localNotifications.requests.some(item => item.id.endsWith('med-gut:2026-11-06:08:00')), '明天的腸胃仍在 7 日預排內');
assert(before.priority[3].id.startsWith('obs:') && before.priority[3].phase === 'pending', '今日觀察維持待提醒，不標已到時間');

const detailed = buildSnapshot({ ...load('reminders-priority.json').input, showNotificationDetail: true });
assert(detailed.localNotifications.requests.some(item => item.body === '麻糬：刷牙'), '開啟明細時通知才帶名字，仍然沒有劑量');

const countOnly = buildSnapshot({ ...load('reminders-priority.json').input, lockScreenStyle: 'count-only' });
assert(countOnly.lockScreen.inline === '4 件' && countOnly.medicationNames.join('、') === '心絲蟲、關節保健', '只顯示件數時，資料裡仍保留藥名');

const futureOnly = buildSnapshot({
  ...load('companionship-only.json').input,
  medications: [{
    id: 'med-gut',
    name: '腸胃',
    active: true,
    hasSchedule: true,
    occurrences: [{ date: '2026-11-06', time: '08:00', status: 'due' }]
  }]
});
assert(futureOnly.mode === 'reminder' && futureOnly.attentionCount === 0 && futureOnly.lockScreen.inline === '0 件 · 腸胃', '今天沒有待辦時，鎖定畫面仍寫出下一筆藥名');

const careOnly = buildSnapshot({
  ...load('companionship-only.json').input,
  routines: [{
    id: 'care-brush',
    title: '刷牙',
    active: true,
    paused: false,
    hasSchedule: true,
    occurrences: [{ date: '2026-11-05', time: '09:00', status: 'due' }]
  }]
});
assert(careOnly.headline === '刷牙' && careOnly.lockScreen.inline === '1 件 · 無藥名', '只有照護時，件數與無藥名都要出現');

const memorial = buildSnapshot({
  ...load('companionship-only.json').input,
  pet: { id: 'pet-mochi', name: '麻糬', species: 'dog', joinedOn: '2024-01-01', stoppedOn: '2024-01-10' }
});
assert(memorial.headline === '已陪伴 10 天' && memorial.subhead === '麻糬 · 紀念模式', '沒有提醒的紀念模式天數停在彩虹日');

const sameTime = buildSnapshot({
  ...load('companionship-only.json').input,
  medications: [{ id: 'med-a', name: '心絲蟲', active: true, hasSchedule: true, occurrences: [{ date: '2026-11-05', time: '09:00', status: 'due' }] }],
  routines: [{ id: 'care-a', title: '刷牙', active: true, paused: false, hasSchedule: true, occurrences: [{ date: '2026-11-05', time: '09:00', status: 'due' }] }]
});
assert(sameTime.priority.map(item => item.kind).join(',') === 'med,care', '同一時間用藥排在照護前面');

const folded = buildSnapshot({
  ...load('companionship-only.json').input,
  now: '2026-11-05T08:10:00+08:00',
  generatedAt: '2026-11-05T08:10:00+08:00',
  medications: [
    { id: 'med-a', name: '心絲蟲', active: true, hasSchedule: true, occurrences: [{ date: '2026-11-05', time: '08:12', status: 'due' }] },
    { id: 'med-b', name: '關節保健', active: true, hasSchedule: true, occurrences: [{ date: '2026-11-05', time: '09:00', status: 'due' }] }
  ]
});
same(folded.timeline.map(entry => entry.at.slice(11, 16)), ['08:10', '08:15', '09:00'], '不足 5 分鐘的時間點會併到下一格');
assert(folded.timeline[0].headline === '心絲蟲' && folded.timeline[1].headline === '心絲蟲', '併格後仍顯示當時的第一個提醒');
const reload = reloadRequest(folded);
assert(reload.guaranteed === false && reload.policy === 'after', '刷新要求寫明系統不保證');

function rejects(input, label) {
  try {
    buildSnapshot(input);
    assert(false, label);
  } catch (error) {
    assert(error instanceof Error && error.message.length > 0, label);
  }
}

rejects({ ...load('companionship-only.json').input, group: { id: 'g1' } }, '群組不能進小工具');
rejects({ ...load('companionship-only.json').input, pet: { ...load('companionship-only.json').input.pet, email: 'a@example.com' } }, '快照拒絕 email');
rejects({ ...load('companionship-only.json').input, today: '2026-11-06' }, 'today 與 now 不一致時拒絕');

const swiftFiles = ['PawDaysWidget.swift', 'WidgetSnapshotStore.swift', 'PawDaysWidgetPlugin.swift'];
const swift = swiftFiles.map(name => fs.readFileSync(path.join(root, 'native/ios-widget', name), 'utf8')).join('\n');
assert(swift.includes(APP_GROUP_ID) && swift.includes(SNAPSHOT_KEY) && swift.includes(WIDGET_KIND), 'Swift 骨架使用同一組 App Group 常數');
assert(swift.includes('請開啟 PawDays'), '讀不到快照時 Swift 顯示請開啟 PawDays');
assert(!swift.includes('心絲蟲'), '假資料藥名不寫進 Swift');
assert(swift.includes('syncLocalNotifications') && swift.includes('UNUserNotificationCenter'), '本機預排留有明確未接上的介面');
assert(!swift.includes('push-dispatch') && !swift.includes('v39'), 'Swift 骨架不引用 v39 推播');

const dest = fs.mkdtempSync(path.join(os.tmpdir(), 'pawdays-shell-'));
const sync = spawnSync(process.execPath, [path.join(root, 'native/capacitor/scripts/sync-web-shell.mjs'), '--dest', dest], { encoding: 'utf8' });
assert(sync.status === 0, '網頁殼可以複製進 Capacitor www');
for (const fileName of ['index.html', 'app.js', 'backup.js', 'sw.js', 'style.css', 'config.js', 'manifest.webmanifest', 'pawdays-widget-bridge.js', 'snapshot-contract.mjs']) {
  assert(fs.existsSync(path.join(dest, fileName)), `殼內有 ${fileName}`);
}
for (const icon of ['icon-192.png', 'icon-512.png', 'apple-touch-icon.png']) {
  assert(fs.existsSync(path.join(dest, 'icons', icon)), `殼內有圖示 ${icon}`);
}
const shellHtml = fs.readFileSync(path.join(dest, 'index.html'), 'utf8');
const sourceHtml = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
assert(shellHtml.includes('pawdays-widget-bridge.js') && !sourceHtml.includes('pawdays-widget-bridge.js'), '橋接腳本只加在殼的複本，不改網站首頁');
assert(!fs.existsSync(path.join(dest, 'docs')) && !fs.existsSync(path.join(dest, 'supabase')), '殼沒有複製文件或資料庫草稿');
assert(!/sb_secret_|service_role/.test(fs.readFileSync(path.join(dest, 'config.js'), 'utf8')), '複製的設定沒有特權密鑰');

if (failed) {
  console.error(`\n${failed} 項沒有通過`);
  process.exit(1);
}
console.log('\n小工具契約與網頁殼複製檢查通過。這不是 WidgetKit 真機結果。');
