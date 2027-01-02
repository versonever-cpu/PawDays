"""Claude 2026-11-24: owner report "生理週期紀錄沒有反應". Saving a heat-cycle record did save it, but the save message was
cleared at once because the same sheet is reopened right after the message (modal() hides old messages). Fake pet only,
guest mode, Chromium with touch at 390px. WebKit and a real iPhone are NOT covered here."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(cond,label):
    global passed
    assert cond,'FAIL '+label
    passed+=1
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
            page.locator('[data-action=addPet]').first.tap();page.locator('.modal [name=name]').fill('假資料小花')
            page.locator('.modal form[data-form=pet] button[type=submit]').tap();page.wait_for_function("meta.state.pets.length===1")
            shown=lambda: page.evaluate("document.getElementById('toast').classList.contains('show')&&getComputedStyle(document.getElementById('toast')).visibility==='visible'")
            text=lambda: page.locator('#toast').text_content()
            page.evaluate("close()");page.locator('[data-tab=health]').first.tap()
            # round 2: 生理週期 sits behind 「更多工具（N）」 on the health page
            if page.locator('#screen [data-pd-tier][aria-expanded=false]').count(): page.locator('#screen [data-pd-tier]').first.tap()
            page.locator('#screen [data-action=r17Heat]').first.tap()
            page.locator('.modal form[data-form=r17Heat] button[type=submit]').tap()
            page.wait_for_function("meta.state.health_records.length===1")
            page.wait_for_timeout(300)
            ok(page.locator('.modal form[data-form=r17Heat]').count()==1,'heat sheet reopens after saving a start')
            ok(shown() and '已存到健康紀錄' in text(),'save message stays visible over the reopened heat sheet')
            ok(page.locator('.modal [data-r17-history] .entry').count()==1,'the new start is listed in the reopened sheet')
            page.locator('.modal .r17-chip:has(input[value=end]) span').first.tap()
            page.locator('.modal form[data-form=r17Heat] button[type=submit]').tap()
            page.wait_for_function("meta.state.health_records.length===2");page.wait_for_timeout(300)
            ok(shown(),'save message also stays visible after recording the end')
            # Opening another sheet later by hand still clears an old message (original behaviour kept).
            page.evaluate("close()");page.wait_for_timeout(100);page.evaluate("toast('假資料舊提示')");page.wait_for_timeout(50)
            page.locator('#screen [data-action=r17Heat]').first.tap();page.wait_for_timeout(100)
            ok(not shown(),'an old message is still cleared when a different sheet is opened later')
            ok(not errors,'no page errors: '+'; '.join(errors))
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude toast-after-reopen cases ({passed} checks)')
