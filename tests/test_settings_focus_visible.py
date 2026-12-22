"""S10 / R10 (2026-12-17): keyboard focus in the Settings sheet (帳號與資料安全) must never sit under the sticky
title bar. Tab and Shift+Tab through the sheet; every focused control must be fully visible and its centre hit.
Board #3136 found 5 controls hidden on Shift+Tab at 390×780 English. Fake guest data only."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
PROBE="""(()=>{const a=document.activeElement;if(!a||a===document.body)return null;const sheet=a.closest('.modal');if(!sheet)return {out:true};
 const r=a.getBoundingClientRect(),bar=sheet.querySelector(':scope>.modal-top'),top=bar&&!bar.contains(a)?bar.getBoundingClientRect().bottom:0;
 const hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
 return {t:(a.textContent||a.getAttribute('aria-label')||a.name||'').trim().slice(0,30),ok:r.top>=top-0.5&&r.bottom<=innerHeight+0.5&&!!hit&&(a===hit||a.contains(hit))}})()"""
passed=0
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            for w,h in ((390,780),(320,640)):
                for loc in ('en','zh-TW'):
                    page=browser.new_page(viewport={'width':w,'height':h})
                    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(url)
                    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料QA');page.locator('form[data-form=pet] button[type=submit]').click()
                    page.wait_for_function("meta.state.pets.length===1")
                    if loc=='en': page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
                    page.evaluate("handleAction('account')");page.wait_for_selector('.modal .modal-top')
                    W=f'{engine} {w}x{h} {loc}'
                    for key in ('Tab','Shift+Tab'):
                        bad=[];seen=set()
                        for _ in range(45):
                            page.keyboard.press(key);page.wait_for_timeout(50)
                            r=page.evaluate(PROBE)
                            if not r: continue
                            assert not r.get('out'),f'{W}: focus left the sheet on {key}'
                            seen.add(r['t'])
                            if not r['ok']: bad.append(r['t'])
                        assert len(seen)>=10,f'{W}: too few controls reached on {key}: {len(seen)}'
                        assert not bad,f'{W}: focused control hidden under the title bar on {key}: {sorted(set(bad))}'
                        passed+=1
                    page.keyboard.press('Escape');page.wait_for_timeout(200)
                    assert page.locator('.modal').count()==0,f'{W}: Esc closes Settings'
                    passed+=1
                    assert not errors,errors
                    page.close()
            browser.close()
    finally:
        srv.shutdown()
print(f'S10 settings focus visible cases passed ({engine}):',passed)
