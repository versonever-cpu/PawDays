/* Static PawDays frontend privacy audit.
   Reads the published browser files only. Does not start a browser,
   contact Supabase, Google, esm.sh or Netlify, or print key material. */
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const PRODUCT = ['index.html', 'app.js', 'backup.js', 'sw.js', 'style.css', 'config.js', 'manifest.webmanifest'];
const ALLOWED_HOSTS = new Set(['accounts.google.com', 'esm.sh']);
const CONSOLE_ALLOW = [
  "console.warn('Avatar links unavailable',error)",
  "console.warn('Uploaded file cleanup could not complete; manual orphan review may be needed',cleanupError)",
  'console.error(e)',
  'console.error(error)',
  "console.warn('Offline app shell unavailable',error)"
];
const OVERCLAIMS = ['照片絕對安全', '一定可完整復原', '立即永久刪除', '完全不會跨境', '無任何第三方'];
const AD_MARKERS = /googletagmanager|google-analytics|gtag\s*\(|doubleclick|googleadservices|adsbygoogle|facebook\.net|connect\.facebook|hotjar|mixpanel|segment\.(?:com|io)|sentry\.io|posthog|amplitude|clarity\.ms|googlesyndication/i;
const SECRET_MARKERS = /sb_secret_|service_role|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|GOCSPX-|supabaseServiceRole|SUPABASE_SERVICE_ROLE/i;

function read(rel) {
  return fs.readFileSync(path.join(root, rel), 'utf8');
}
function stripComments(src) {
  return src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:])\/\/.*$/gm, '$1');
}
function b64url(segment) {
  const padded = segment.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((segment.length + 3) % 4);
  return Buffer.from(padded, 'base64').toString('utf8');
}
function extractCalls(src) {
  const calls = [];
  const re = /console\.(log|debug|info|warn|error|trace|dir|table)\s*\(/g;
  let match;
  while ((match = re.exec(src))) {
    let i = match.index + match[0].length;
    let depth = 1;
    let quote = '';
    while (i < src.length && depth) {
      const ch = src[i];
      if (quote) {
        if (ch === '\\') { i += 2; continue; }
        if (ch === quote) quote = '';
        i++;
        continue;
      }
      if (ch === "'" || ch === '"' || ch === '`') quote = ch;
      else if (ch === '(') depth++;
      else if (ch === ')') depth--;
      i++;
    }
    calls.push(('console.' + match[1] + src.slice(match.index + match[0].length - 1, i)).replace(/\s+/g, ''));
  }
  return calls;
}
function httpsHosts(src) {
  const hosts = [];
  const re = /https:\/\/[^\s'"`)\\]+/g;
  let match;
  while ((match = re.exec(src))) {
    try { hosts.push(new URL(match[0]).host); }
    catch { hosts.push('UNPARSED:' + match[0].slice(0, 80)); }
  }
  return hosts;
}

function auditSources(files) {
  const failures = [];
  const notes = [];
  const fail = message => failures.push(message);
  const note = message => notes.push(message);
  const texts = Object.fromEntries(Object.entries(files).map(([name, text]) => [name, String(text)]));

  for (const name of Object.keys(texts)) {
    if (SECRET_MARKERS.test(texts[name])) fail(name + ' 含管理金鑰或私鑰標記');
    const jwts = texts[name].match(/eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}/g) || [];
    for (const jwt of jwts) {
      let payload = '';
      try { payload = b64url(jwt.split('.')[1]); } catch { payload = ''; }
      if (/service_role/.test(payload)) fail(name + ' 含 service_role JWT');
      else note(name + ' 含 JWT 形狀字串，須確認只是可公開的 anon／publishable 金鑰');
    }
    if (AD_MARKERS.test(texts[name])) fail(name + ' 含廣告或分析 SDK 標記');
    for (const phrase of OVERCLAIMS) if (texts[name].includes(phrase)) fail(name + ' 含過度隱私宣稱：「' + phrase + '」');
  }

  const config = texts['config.js'] || '';
  const urlMatch = config.match(/"supabaseUrl"\s*:\s*"(https:\/\/[a-z0-9]+\.supabase\.co)"/);
  if (!urlMatch) fail('config.js 的 Supabase 網址不是預期的 https://<ref>.supabase.co');
  const keyMatch = config.match(/"supabasePublishableKey"\s*:\s*"(sb_publishable_[A-Za-z0-9_-]+)"/);
  if (!keyMatch) fail('config.js 缺少 sb_publishable_ 公開金鑰，或形狀不符');
  else note('Supabase 公開金鑰前綴 sb_publishable_，長度 ' + keyMatch[1].length + '（未印出完整值）');
  if (!/"googleClientId"\s*:\s*"[0-9]+-[a-z0-9-]+\.apps\.googleusercontent\.com"/.test(config))
    fail('config.js 的 Google Client ID 不是公開網頁用戶端格式');
  else note('Google Client ID 為公開網頁用戶端格式（未印出完整值）');
  note('emailOtpEnabled=' + (/\"emailOtpEnabled\"\s*:\s*true/.test(config) ? 'true' : 'false') +
    '，googleLoginEnabled=' + (/\"googleLoginEnabled\"\s*:\s*true/.test(config) ? 'true' : 'false') +
    '，googleLinkEnabled=' + (/\"googleLinkEnabled\"\s*:\s*true/.test(config) ? 'true' : 'false'));
  if (/"googleLinkEnabled"\s*:\s*true/.test(config)) note('Google 帳號綁定開關為開啟；綁定會多送一次 identity 請求');

  const allowed = new Set(ALLOWED_HOSTS);
  if (urlMatch) allowed.add(new URL(urlMatch[1]).host);
  for (const name of ['index.html', 'app.js', 'backup.js', 'sw.js', 'style.css', 'config.js']) {
    if (!texts[name]) continue;
    for (const host of httpsHosts(stripComments(texts[name]))) {
      if (host.startsWith('UNPARSED:')) fail(name + ' 有無法解析的 https 網址');
      else if (!allowed.has(host)) fail(name + ' 出現允許清單以外的主機：' + host);
    }
  }
  note('允許的外部主機：' + [...allowed].sort().join('、'));

  const html = texts['index.html'] || '';
  if (/<script[^>]+src\s*=\s*["'](?:https?:)?\/\//i.test(html)) fail('index.html 直接載入外部指令稿');
  const app = texts['app.js'] || '';
  if (!app.includes("import('https://esm.sh/@supabase/supabase-js@2.118.0')"))
    fail('Supabase SDK 網址或版本與稽核基準不同');
  else note('Supabase SDK 釘在 esm.sh 的 @supabase/supabase-js@2.118.0，且只在建立客戶端時載入');
  if (!app.includes("script.src='https://accounts.google.com/gsi/client'"))
    fail('找不到 Google Identity Services 指令稿網址');
  else note('Google 指令稿只出現在 loadGoogleLibrary，不是 index.html 的啟動指令稿');
  if (!app.includes('persistSession:true') || !app.includes('detectSessionInUrl:true'))
    fail('Supabase Auth 工作階段設定與稽核基準不同');

  const consoleCalls = [];
  for (const name of ['app.js', 'backup.js', 'sw.js', 'config.js', 'index.html']) {
    const found = extractCalls(stripComments(texts[name] || ''));
    if (name !== 'app.js' && found.length) fail(name + ' 出現 console 呼叫');
    if (name === 'app.js') consoleCalls.push(...found);
  }
  const expected = CONSOLE_ALLOW.map(item => item.replace(/\s+/g, ''));
  if (consoleCalls.join('\n') !== expected.join('\n')) {
    fail('app.js 的 console 呼叫與允許清單不同');
    note('實際 console：' + (consoleCalls.join(' | ') || '（無）'));
  } else note('console 允許清單 5 則皆為 warn／error；其中 5 則都把 Error 物件交給瀏覽器開發者工具，沒有遠端日誌 SDK');

  const sw = texts['sw.js'] || '';
  if (app.includes('?d=') || sw.includes("searchParams.get('d')") || sw.includes('searchParams.get("d")'))
    fail('行事曆網址再次納入 ?d= 內容參數');
  if (!app.includes("'./'+CALENDAR_PATH+'?key='+key")) fail('行事曆連結不再只使用不透明 key');
  if (!app.includes("CALENDAR_PATH+'?probe=1'")) fail('找不到行事曆 probe 請求');
  if (!sw.includes('crypto.randomUUID()') || !sw.includes('5*60*1000') || !sw.includes("'Cache-Control':'no-store'"))
    fail('Service Worker 行事曆草稿的隨機鍵、五分鐘期限或 no-store 與基準不同');
  const calendarFacts = [
    ["用藥標題含毛孩名字、藥名與份量", "title:('💊 '+pet.name+'｜'+m.name+(m.dose?' '+m.dose:''))"],
    ['用藥說明可含獸醫指示', "m.instructions?'獸醫指示：'+m.instructions"],
    ['週期用藥標題含毛孩名字與藥名', "title:('💊 '+pet.name+'｜'+m.name)"],
    ['回診說明可含診所電話', "h.clinic_phone?'診所電話：'+h.clinic_phone"],
    ['回診地點使用診所名稱', 'location:h.clinic_name'],
    ['例行照護標題含毛孩名字與標題', "pet.name+'｜'+r.title"],
    ['每日觀察標題不含毛孩名字', "title:'PawDays｜今日毛孩觀察'"],
    ['每日觀察畫面註記不含健康內容', '內容不含毛孩名字或健康資料'],
    ['紀念日標題不含毛孩名字', "title:'PawDays｜毛孩紀念日'"]
  ];
  for (const [label, snippet] of calendarFacts) {
    if (!app.includes(snippet)) fail('行事曆內容盤點與程式不一致：' + label);
  }
  note('行事曆網址只有 ?probe=1 與 ?key=<隨機 UUID>；用藥、回診、例行照護的 ICS 內文仍含私人內容');

  return {failures, notes};
}

function selfTest() {
  const base = {
    'index.html': '<script src="config.js"></script><script type="module" src="app.js"></script>',
    'backup.js': '/* local zip only */',
    'style.css': '.app{}',
    'manifest.webmanifest': '{"start_url":"./index.html"}',
    'config.js': `{
      "supabaseUrl": "https://exampleproject.supabase.co",
      "supabasePublishableKey": "sb_publishable_example",
      "emailOtpEnabled": false,
      "googleLoginEnabled": true,
      "googleClientId": "1-abc.apps.googleusercontent.com",
      "googleLinkEnabled": false
    }`,
    'app.js': `
      import('https://esm.sh/@supabase/supabase-js@2.118.0');
      script.src='https://accounts.google.com/gsi/client';
      persistSession:true,detectSessionInUrl:true
      console.warn('Avatar links unavailable',error)
      console.warn('Uploaded file cleanup could not complete; manual orphan review may be needed',cleanupError)
      console.error(e);console.error(error)
      console.warn('Offline app shell unavailable',error)
      const href='./'+CALENDAR_PATH+'?key='+key
      fetch('./'+CALENDAR_PATH+'?probe=1')
      title:('💊 '+pet.name+'｜'+m.name+(m.dose?' '+m.dose:''))
      m.instructions?'獸醫指示：'+m.instructions
      title:('💊 '+pet.name+'｜'+m.name)
      h.clinic_phone?'診所電話：'+h.clinic_phone
      location:h.clinic_name
      pet.name+'｜'+r.title
      title:'PawDays｜今日毛孩觀察'
      內容不含毛孩名字或健康資料
      title:'PawDays｜毛孩紀念日'
    `,
    'sw.js': "crypto.randomUUID();5*60*1000;'Cache-Control':'no-store'"
  };
  const clean = auditSources(base);
  if (clean.failures.length) throw new Error('self-test clean fixture failed: ' + clean.failures.join('; '));
  const cases = [
    ['config.js', base['config.js'].replace('sb_publishable_example', 'sb_secret_example'), '管理金鑰'],
    ['app.js', base['app.js'] + "\nfetch('https://evil.example/collect')", '允許清單以外'],
    ['app.js', base['app.js'] + '\nconsole.log(token)', 'console'],
    ['app.js', base['app.js'] + "\nlocation='./pawdays-calendar.ics?d='+payload", '?d='],
    ['index.html', base['index.html'] + '\ngtag(', '廣告或分析']
  ];
  for (const [file, text, expected] of cases) {
    const result = auditSources({...base, [file]: text});
    if (!result.failures.some(item => item.includes(expected)))
      throw new Error('self-test did not catch ' + expected + ': ' + result.failures.join('; '));
  }
  console.log('PASS: privacy audit self-test');
}

function main() {
  if (process.argv.includes('--self-test')) {
    selfTest();
    return;
  }
  const files = Object.fromEntries(PRODUCT.map(name => [name, read(name)]));
  const {failures, notes} = auditSources(files);
  console.log('PawDays 前端隱私靜態稽核');
  console.log('範圍：' + PRODUCT.join('、'));
  for (const item of notes) console.log('[註記] ' + item);
  for (const item of failures) console.log('[失敗] ' + item);
  if (failures.length) {
    console.error('FAIL: ' + failures.length + ' privacy audit check(s)');
    process.exitCode = 1;
    return;
  }
  console.log('PASS: frontend keys, hosts, console inventory and calendar URL shape');
}

main();
