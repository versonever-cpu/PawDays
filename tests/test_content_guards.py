"""PD-01-04 / PD-01-05 / PD-24-02 guard rails:
- no dosing, diagnosis or treatment advice anywhere in the shipped app, and the no-advice notice stays visible;
- no ad, analytics or tracking SDK, beacon or cookie; the only external hosts are the pinned Supabase client and sign-in;
- rendered pages (fake data) never show technical leftovers such as undefined / NaN / [object Object] / raw IDs / stack traces."""
from pathlib import Path
import os, re, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PUBLISH=['index.html','app.js','backup.js','sw.js','offline-queue.js','manifest.webmanifest']
src={f:(ROOT/f).read_text() for f in PUBLISH}
# 1) medical advice wording (static, all shipped files)
MEDICAL=[r'\d+(?:\.\d+)?\s*(?:mg|毫克|ml|毫升)\s*/\s*(?:kg|公斤)',r'建議(?:劑量|用量|服用|給藥量)',r'(?:可能|疑似)(?:罹患|患有)',r'診斷(?:結果|為)',r'治療(?:建議|方案)',r'應(?:服用|給予)\s*\d',r'每公斤\s*\d']
for f,t in src.items():
    for pat in MEDICAL:
        m=re.search(pat,t);assert not m,(f,pat,t[max(0,m.start()-40):m.end()+40] if m else '')
assert '不提供任何藥物／劑量建議' in src['app.js']
# 2) tracking / ads (static)
TRACKERS=r'google-analytics|googletagmanager|gtag\(|fbq\(|facebook\.net|connect\.facebook|doubleclick|adsbygoogle|adservice|mixpanel|amplitude|hotjar|segment\.(?:com|io)|clarity\.ms|sentry|bugsnag|datadog|newrelic|posthog|fullstory|logrocket|appsflyer|branch\.io|onesignal'
for f,t in src.items():
    m=re.search(TRACKERS,t,re.I);assert not m,(f,m.group(0) if m else '')
    assert 'sendBeacon' not in t and 'document.cookie' not in t,f
hosts=set()
for t in src.values(): hosts|=set(re.findall(r'https?://([A-Za-z0-9.-]+)',t))
assert hosts<= {'esm.sh','accounts.google.com','cdn.jsdelivr.net'},hosts
for m in re.finditer(r'https://esm\.sh/([^\'"`]+)',src['app.js']): assert re.fullmatch(r'@supabase/supabase-js@\d+\.\d+\.\d+',m.group(1)),m.group(1)
# 3) runtime: requests stay local, rendered text has no technical leftovers
BAD=[r'\bundefined\b',r'\bNaN\b',r'\[object \w+\]',r'\bnull\b',r'TypeError|ReferenceError|SyntaxError|at \w+ \(',r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b',r'\d{4}-\d\d-\d\dT\d\d:\d\d',r'\bRLS\b|\bSQL\b|PostgREST|owner_id|pet_id|diary_id']
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-03T20:30:00+08:00')
    external=[];page.on('request',lambda r:external.append(r.url) if r.url.startswith('http') else None)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('守門');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("""()=>{let n=0;const p=currentPet(),now=new Date().toISOString(),u=()=>'0000000'+(++n)+'-0000-4000-8000-000000000000';
      meta.state.diary_entries.push({id:u(),pet_id:p.id,occurred_on:'2026-11-01',note:'散步很開心',mood:null,created_at:now,updated_at:now});
      meta.state.health_records.push({id:u(),pet_id:p.id,kind:'weight',occurred_on:'2026-11-02',note:'',weight_kg:4.25,clinic_name:null,created_at:now,updated_at:now});
      meta.state.health_records.push({id:u(),pet_id:p.id,kind:'checkup',occurred_on:'2026-10-02',note:'年度健檢',clinic_name:'',created_at:now,updated_at:now});
      meta.state.medications.push({id:u(),pet_id:p.id,name:'心絲蟲預防',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,start_on:'2026-10-20',dose_times:['08:00','20:00'],alarm_offsets:[0],created_at:now});
      saveGuest()}""")
    def visible(): return page.evaluate("[...document.querySelectorAll('#screen, .modal')].map(e=>e.innerText).join('\\n')")
    def check(where):
        text=visible()
        for pat in BAD:
            m=re.search(pat,text);assert not m,(where,pat,text[max(0,m.start()-50):m.end()+50] if m else '')
    for tab in ['home','diary','health','walk','fund','gallery','calendar']:
        page.evaluate(f"meta.tab='{tab}';render()");check(tab)
    mid=page.evaluate('meta.state.medications[0].id');pid=page.evaluate('currentPet().id')
    for action,arg in [('addDiary',None),('addHealth',None),('addMedication',None),('editPet',f"'{pid}'"),('medDoseHistory',f"'{mid}'"),('petProfile',None)]:
        page.evaluate(f"handleAction('{action}'{','+arg if arg else ''})");check(action);page.evaluate('close()')
    # an unexpected failure surfaces as plain Chinese, not a stack trace
    page.evaluate("meta.tab='health';render()")
    err=page.evaluate("handleAction('doseDetail','missing','2026-11-03|08:00').then(()=>'',e=>e.message)")
    assert err and not re.search(r'[A-Za-z]{6,}',err),err
    assert not external,external
    assert not errors,errors
    browser.close()
print('PASS: no medical advice wording, no ad/tracking SDK or beacons, only pinned Supabase/sign-in hosts, no technical leftovers on pages and sheets')
