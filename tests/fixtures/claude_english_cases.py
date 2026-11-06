"""Claude English-native layer (2026-11-07), fake local data only, Chromium or WebKit.
Checks: generated block in sync; English UI has no Chinese copy on the main tabs and common sheets;
en-US dates / 12-hour times; stored data and typed text never change; switching back restores Chinese;
alert/confirm and canvas text go through the same translator."""
from pathlib import Path
import os, re, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
_start = '/* BEGIN GENERATED CLAUDE ENGLISH NATIVE — edit features/english-native.js */'
_end = '/* END GENERATED CLAUDE ENGLISH NATIVE */'
_app = (ROOT / 'app.js').read_text()
_src = (ROOT / 'features' / 'english-native-strings.js').read_text().rstrip() + '\n' + (ROOT / 'features' / 'english-native.js').read_text().rstrip()
assert _app.count(_start) == 1 and _app.count(_end) == 1, 'English-native markers missing'
assert _app[_app.index(_start):_app.index(_end) + len(_end)] == _start + '\n' + _src + '\n' + _end, 'Run node scripts/sync_english_native.cjs before testing'
print('PASS English-native block in app.js matches features/english-native.js')

CJK = re.compile(r'[㐀-鿿]')
PET = '小橘<&'          # Chinese user data must survive untouched
NOTE = '今天很開心'      # equals a UI phrase on purpose: typed text must not be translated in the editor

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
td = tempfile.TemporaryDirectory(); t = Path(td.name)
for f in ['style.css', 'app.js', 'backup.js', 'sw.js', 'manifest.webmanifest']: shutil.copy(ROOT / f, t / f)
(t / 'index.html').write_text((ROOT / 'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>'))
(t / 'icons').mkdir()
for f in ['icon-192.png', 'icon-512.png', 'apple-touch-icon.png']: shutil.copy(ROOT / 'icons' / f, t / 'icons' / f)
(t / 'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(t))); Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/index.html'

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='America/New_York', locale='en-US')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    dialogs = []
    page.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
    page.goto(url)
    page.wait_for_function("typeof meta==='object'&&typeof PawDaysEnglishNative==='object'")
    ev = page.evaluate
    zh_tab = ev("document.querySelector('.tabbar [data-tab=health] small')?.textContent||''")
    ev("""([pet,note])=>{const p={id:'11111111-1111-4111-8111-111111111111',name:pet,species:'cat',sex:'female',birthday:'2018-03-01',joined_on:'2018-05-01',fund_target_minor:1000000,profile_details:{},created_at:'2024-01-01T00:00:00Z'};
      const s=meta.state;s.pets=[p];
      s.diary_entries.push({id:'dddddddd-0000-4000-8000-000000000001',pet_id:p.id,occurred_on:'2026-11-04',mood:'happy',note:note,created_at:'2026-11-04T03:00:00Z'});
      s.health_records.push({id:'aaaaaaaa-0000-4000-8000-000000000001',pet_id:p.id,kind:'vet',occurred_on:'2026-10-20',note:'假健康',created_at:'2026-10-20T03:00:00Z'});
      s.medications.push({id:'bbbbbbbb-0000-4000-8000-000000000001',pet_id:p.id,name:'假保健品',instructions:'飯後',reminder_time:'20:30',active:true,created_at:'2026-10-01T00:00:00Z'});
      s.fund_transactions.push({id:'ffffffff-0000-4000-8000-000000000001',pet_id:p.id,kind:'deposit',amount_minor:1234500,occurred_on:'2026-11-03',note:'存款',created_at:'2026-11-03T03:00:00Z'});
      s.walk_sessions.push({id:'cccccccc-0000-4000-8000-000000000001',pet_id:p.id,started_at:'2026-11-04T13:00:00Z',ended_at:'2026-11-04T13:30:00Z',duration_seconds:1800,activity_type:'walk',created_at:'2026-11-04T13:30:00Z'});
      saveGuest();meta.currentPet=p.id;meta.tab='home';localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}""", [PET, NOTE])
    before = ev('JSON.stringify(meta.state)')
    user_data = [PET, NOTE, '假健康', '假保健品', '飯後', '存款']

    def visible_text():
        return ev("""()=>[document.querySelector('.topbar'),document.querySelector('#screen'),document.querySelector('.tabbar'),document.querySelector('#overlay'),...document.querySelectorAll('dialog[open]')]
          .filter(Boolean).map(r=>{const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);const out=[];let n;while((n=w.nextNode())){const el=n.parentElement;if(!el||el.closest('script,style,textarea,.locale-choices span')||!el.getClientRects().length)continue;out.push(n.nodeValue)}
          for(const el of r.querySelectorAll('[aria-label],[placeholder],[title]'))for(const a of ['aria-label','placeholder','title']){const v=el.getAttribute(a);if(v)out.push(v)}return out.join('\\n')}).join('\\n')""")

    def no_chinese(where):
        text = visible_text()
        for d in user_data:
            text = text.replace(d, '')
        left = [l for l in text.split('\n') if CJK.search(l)]
        if os.environ.get('EN_COLLECT'):
            print('MISS', where, left)
            return
        assert not left, f'{where}: Chinese UI copy left in English mode: {left[:6]}'

    for tab in ['home', 'diary', 'health', 'walk', 'fund']:
        ev("t=>{close();meta.tab=t;render()}", tab)
        no_chinese('tab ' + tab)
    for action in ['account', 'pets', 'addHealth', 'addMedication', 'fundExpense', 'emergencySheet', 'vetSummary', 'careHandoff']:
        ev("a=>{close();meta.tab='home';render();return handleAction(a)}", action)
        page.wait_for_timeout(80)
        no_chinese('sheet ' + action)
    print('PASS English UI: five tabs and eight common sheets have no Chinese copy (user data excluded)')

    # Dates, times, money read the way a US user expects.
    ev("close();meta.tab='fund';render()")
    fund = visible_text()
    assert 'NT$12,345' in fund, fund[:400]
    ev("close();meta.tab='health';render()")
    health = visible_text()
    assert re.search(r'\b8:30 PM\b', health), 'medication time not shown in 12-hour format'
    assert not re.search(r'\b20:30\b', health), [l for l in health.split('\n') if '20:30' in l]
    tr = lambda s: ev('s=>PawDaysEnglishNative.translate(s)', s)
    assert tr('最近一次就醫：2026-10-20') == 'Last vet visit: Oct 20, 2026'
    assert tr('下次 11/12（四）（還有 7 天）· 每 3 個月 · 上次 8/12（三）') == 'Next Thu, Nov 12 (in 7 days) · every 3 months · last Wed, Aug 12'
    assert tr('1 項') == '1 item' and tr('3 項') == '3 items'
    assert tr('2026/11/5 下午3:20') == 'Nov 5, 2026, 3:20 PM'
    assert tr(PET + ' 的文件') == PET + '’s documents', tr(PET + ' 的文件')
    assert tr('會刪除「' + PET + '」以及下列所有紀錄與這台裝置上的照片：').startswith('This deletes “' + PET + '”')
    print('PASS en-US formats: Oct 20, 2026 · Thu, Nov 12 · 8:30 PM · NT$12,345 · singular/plural · pet names kept')

    # Stored data and typed text never change.
    ev("close();meta.tab='diary';render();handleAction('addDiary')")
    page.wait_for_selector('#overlay textarea')
    page.locator('#overlay textarea').first.fill(NOTE)
    page.wait_for_timeout(120)
    note_value = ev("document.querySelector('#overlay textarea')?.value ?? null")
    assert note_value == NOTE, f'typed note changed in the editor: {note_value!r}'
    assert ev('JSON.stringify(meta.state)') == before, 'English layer changed stored data'
    print('PASS stored data unchanged; typed text in editors is not translated')

    # alert/confirm and canvas text use the same translator.
    ev("confirm('這個動作無法復原。')")
    assert dialogs and dialogs[-1] == 'This can’t be undone.', dialogs
    drawn = ev("""()=>{const c=document.createElement('canvas').getContext('2d');c.font='16px sans-serif';
      const w1=c.measureText('走失協尋海報').width,w2=c.measureText('Lost pet poster').width;return Math.abs(w1-w2)<0.5}""")
    assert drawn, 'canvas text is not translated before drawing'
    print('PASS confirm() and canvas text are shown in English')

    # Switching back restores Chinese everywhere, including static chrome.
    ev("close();localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');meta.tab='home';render()")
    page.wait_for_timeout(50)
    assert ev("document.querySelector('.tabbar [data-tab=health] small')?.textContent||''") == zh_tab
    text = visible_text()
    assert CJK.search(text) and 'Account and data safety' not in text and 'Care fund' not in text, text[:300]
    ev("confirm('這個動作無法復原。')")
    assert dialogs[-1] == '這個動作無法復原。'
    assert ev('JSON.stringify(meta.state)') == before
    print('PASS switching back to 繁體中文 restores every translated node; data still unchanged')
    assert not errors, errors
    browser.close()
srv.shutdown(); td.cleanup()
print('PASS Claude English-native layer')
