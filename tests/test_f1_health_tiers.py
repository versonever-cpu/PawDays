"""F1 / UX S1 (2026-12-22): health tab in two layers. "Daily records" heading, three fixed quick actions,
care tools folded behind one toggle with focus kept on the toggle when closing. Fake local data only.
Chromium by default, WebKit with PAWDAYS_BROWSER=webkit; widths 390 and 320, Traditional Chinese and English."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(c,msg):
    global passed
    assert c,'FAIL '+str(msg)
    passed+=1
VIS="""(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&!e.closest('[hidden]')})"""
def serve(t):
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    return srv,f'http://127.0.0.1:{srv.server_port}/index.html'
def launch(pw,engine):
    return pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
def no_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth<=innerWidth")
def set_english(page,url):
    page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')");page.goto(url)

engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
with tempfile.TemporaryDirectory() as td:
    srv,url=serve(Path(td))
    try:
        with sync_playwright() as pw:
            browser=launch(pw,engine)
            for width in (390,320):
                for lang in ('zh','en'):
                    page=browser.new_page(viewport={'width':width,'height':844})
                    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(url)
                    if lang=='en': set_english(page,url)
                    W=f'{engine} {width} {lang}'
                    page.evaluate("handleAction('addPet')")
                    page.locator('form[data-form=pet] [name=name]').fill('假資料甲');page.locator('form[data-form=pet] button[type=submit]').click()
                    page.wait_for_function("meta.state.pets.length===1")
                    page.evaluate("meta.tab='health';render()");page.wait_for_selector('#screen [data-pd-tier=health]')
                    ok(page.locator('#screen .pd-daily-title').count()==1,f'{W}: one daily records heading')
                    ok(page.locator('#screen .pd-daily-title').inner_text()==('日常記錄' if lang=='zh' else 'Daily records'),f'{W}: heading text')
                    quick=page.evaluate("[...document.querySelectorAll('[data-r18-panel=health] > .cl-tools:not(#pd-care-tools) > button[data-action]')].map(b=>b.dataset.action)")
                    ok(quick==['r17Hold','r17Contacts','r17Breath'],f'{W}: three quick actions {quick}')
                    t=page.locator('#screen [data-pd-tier=health]')
                    ok(t.get_attribute('aria-expanded')=='false' and page.locator('#pd-care-tools').is_hidden(),f'{W}: care tools start folded')
                    ok(t.bounding_box()['height']>=44,f'{W}: toggle at least 44px')
                    ok(no_overflow(page),f'{W}: no horizontal scroll folded')
                    n=page.locator('#pd-care-tools > button').count()
                    ok(n>=1 and str(n) in t.inner_text(),f'{W}: toggle names the hidden count {t.inner_text()}')
                    t.click()
                    ok(t.get_attribute('aria-expanded')=='true' and page.locator('#pd-care-tools').is_visible(),f'{W}: toggle opens care tools')
                    ok(page.evaluate("document.activeElement?.closest('#pd-care-tools')!==null"),f'{W}: focus moves to first care tool')
                    ok(no_overflow(page),f'{W}: no horizontal scroll open')
                    small=page.evaluate("[...document.querySelectorAll('#pd-care-tools > button')].filter(b=>b.getBoundingClientRect().height<44).length")
                    ok(small==0,f'{W}: care tools at least 44px')
                    t.click()
                    ok(t.get_attribute('aria-expanded')=='false' and page.locator('#pd-care-tools').is_hidden(),f'{W}: toggle closes care tools')
                    ok(page.evaluate("document.activeElement?.dataset?.pdTier==='health'"),f'{W}: focus returns to toggle')
                    page.evaluate("meta.tab='home';render()");page.evaluate("meta.tab='health';render()");page.wait_for_selector('#screen [data-pd-tier=health]')
                    ok(page.locator('#screen .pd-daily-title').count()==1 and page.locator('#screen [data-pd-tier=health]').count()==1,f'{W}: no duplicate heading or toggle after tab switch')
                    page.locator('#screen [data-pd-tier=health]').click();page.locator('#pd-care-tools > button').first.click()
                    ok(page.locator('#overlay .modal').count()>=1,f'{W}: a folded care tool still opens')
                    ok(not errors,f'{W}: no page errors {errors}')
                    page.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'F1 S1 health tiers cases passed ({engine}): {passed}')
