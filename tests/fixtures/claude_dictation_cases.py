"""Claude batch 14 (2026-11-06), PD-18-05 phase 1: note fields tell people the keyboard's own dictation works, the text stays
editable and typing always works. The app must not request the microphone for this. Fake local data only."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':320,'height':700})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.add_init_script("window.__micAsked=0;if(navigator.mediaDevices){const g=navigator.mediaDevices.getUserMedia?.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=(...a)=>{window.__micAsked++;return g?g(...a):Promise.reject(Error('no'))}}")
            page.goto(url)
            modal=lambda: page.locator('.modal')
            page.evaluate("handleAction('addPet')");modal().locator('[name=name]').fill('假資料阿福');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            for action in ['addDiary','addHealth']:
                page.evaluate(f"handleAction('{action}')");page.wait_for_timeout(50)
                hints=modal().locator('[data-dictation-hint]')
                assert hints.count()==1,(action,hints.count())
                assert '聽寫' in hints.inner_text() and '打字' in hints.inner_text()
                assert page.evaluate("(()=>{const h=document.querySelector('.modal [data-dictation-hint]'),p=h.previousElementSibling;return p.tagName==='TEXTAREA'||p.matches('[data-insight-count]')&&p.previousElementSibling.tagName==='TEXTAREA'})()")
                ow=page.evaluate("document.documentElement.scrollWidth>innerWidth+1");assert not ow,action
                page.evaluate("handleAction('close')")
            # Dictated text is ordinary text: edit it and save; the hint is re-added once, not duplicated, after re-renders.
            page.evaluate("handleAction('addDiary')");f=modal().locator('form[data-form=diary]')
            f.locator('[name=note]').fill('今天散步聽寫的文字');f.locator('[name=note]').fill('今天散步（已修改）')
            page.evaluate("render()");page.wait_for_timeout(50)
            assert modal().locator('[data-dictation-hint]').count()==1
            f.locator('button[type=submit]').click()
            page.wait_for_function("meta.state.diary_entries?.some?.(r=>String(r.note||'').includes('已修改'))||JSON.stringify(meta.state).includes('今天散步（已修改）')")
            assert page.evaluate("window.__micAsked")==0,'microphone must not be requested for dictation hints'
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS dictation hint: diary/health note fields, editable text saved, no microphone request, no overflow at 320px')
print('NOT TESTED: iPhone keyboard dictation itself (system feature); structured voice input awaits spec (PD-18-01)')
