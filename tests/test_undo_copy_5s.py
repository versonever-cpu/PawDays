"""id139 (2026-12-17): H25 / UX S4 copy alignment. The local-trial delete undo stays 5 seconds;
every visible line about it must say 5 seconds, and cloud mode (no undo) keeps 「無法復原」.
Fake local data only; Chromium or WebKit (PAWDAYS_BROWSER=webkit)."""
from pathlib import Path
import os, shutil, tempfile, time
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
    assert c,msg
    passed+=1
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
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料小米');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")

            def add_health(note):
                page.evaluate("handleAction('addHealth')")
                page.locator('form[data-form=health] [name=note]').fill(note)
                page.locator('form[data-form=health] button:not([type=button])').first.click()
                page.wait_for_function(f"meta.state.health_records.some(r=>r.note==={note!r})")
                return page.evaluate(f"meta.state.health_records.find(r=>r.note==={note!r}).id")

            # 1. Guest confirm text promises the real 5-second undo, never 「無法復原」.
            hid=add_health('假資料健檢A')
            page.evaluate(f"handleAction('editHealth','{hid}')")
            btn=page.locator('.modal [data-action=recordDelete]');btn.click()
            txt=btn.inner_text()
            ok('5 秒內可復原' in txt and '無法復原' not in txt,f'guest confirm says 5 seconds: {txt}')
            ok(page.evaluate("meta.state.health_records.length")==1,'first tap does not delete')

            # 2. Second tap deletes; the undo chip says 5 seconds and the timer is the same 5 seconds.
            btn.click();t0=time.monotonic()
            page.wait_for_function("meta.state.health_records.length===0")
            chip=page.locator('#pd-undo .pd-undo-btn')
            ok(chip.count()==1 and '5 秒內' in chip.inner_text(),f'undo chip shows 5 seconds: {chip.inner_text() if chip.count() else None}')
            ok(page.evaluate("PD_UNDO_MS")==5000,'timer constant is 5000 ms')
            page.wait_for_timeout(max(0,3500-int((time.monotonic()-t0)*1000)))
            ok(page.locator('#pd-undo').count()==1,'chip still there before 5 seconds')
            page.wait_for_function("!document.getElementById('pd-undo')",timeout=4000)
            gone=time.monotonic()-t0
            ok(4.0<=gone<=7.5,f'chip leaves at about 5 seconds ({gone:.2f}s)')
            ok(page.evaluate("meta.state.health_records.length")==0,'delete stays after the chip leaves')

            # 3. Undo within 5 seconds restores the record (behaviour unchanged).
            hid=add_health('假資料健檢B')
            page.evaluate(f"handleAction('editHealth','{hid}')")
            b2=page.locator('.modal [data-action=recordDelete]');b2.click();b2.click()
            page.wait_for_function("meta.state.health_records.length===0")
            page.locator('#pd-undo .pd-undo-btn').click()
            page.wait_for_function("meta.state.health_records.some(r=>r.note==='假資料健檢B')")
            ok(True,'undo restores within 5 seconds')

            # 4. Activity edit caption in guest mode names the 5-second undo.
            page.evaluate("""(()=>{const p=currentPet();meta.state.walk_sessions.push({id:'id139-walk',pet_id:p.id,started_at:new Date(Date.now()-3600e3).toISOString(),ended_at:new Date().toISOString(),duration_seconds:1200,activity_type:'walk',created_at:new Date().toISOString()});saveGuest();render();handleAction('activityEdit','id139-walk')})()""")
            page.wait_for_selector('.modal form[data-form=activityEdit]')
            cap=page.locator('.modal').inner_text()
            ok('5 秒內可按「復原剛剛的刪除」' in cap and '無法復原' not in cap,f'activity caption says 5 seconds: {cap[-120:]}')
            page.evaluate("handleAction('close')")

            # 5. English copy matches too.
            page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
            ok(page.evaluate("currentLocale()")=='en','English locale set')
            hid=page.evaluate("meta.state.health_records[0].id")
            page.evaluate(f"handleAction('editHealth','{hid}')")
            b3=page.locator('.modal [data-action=recordDelete]');b3.click()
            ok('undo for 5 seconds' in b3.inner_text() and 'cannot be undone' not in b3.inner_text(),f'English confirm: {b3.inner_text()}')
            b3.click();page.wait_for_function("meta.state.health_records.length===0")
            ok('Undo that delete (5 s)' in page.locator('#pd-undo .pd-undo-btn').inner_text(),'English undo chip says 5 s')
            page.locator('#pd-undo .pd-undo-btn').click();page.wait_for_function("meta.state.health_records.length===1")
            page.evaluate("localStorage.removeItem('pawdays-locale:'+appearanceScope())")

            # 6. Cloud mode has no undo, so the first-tap text keeps 「無法復原」 (first tap only arms; nothing is written).
            page.evaluate(f"meta.mode='cloud';handleAction('editHealth','{hid}')")
            b4=page.locator('.modal [data-action=recordDelete]');b4.click()
            ok('無法復原' in b4.inner_text() and '5 秒' not in b4.inner_text(),f'cloud confirm keeps 無法復原: {b4.inner_text()}')
            page.evaluate("meta.mode='guest';handleAction('close')")
            ok(page.evaluate("meta.state.health_records.length")==1,'cloud first tap deleted nothing')

            ok(not errors,errors)
            browser.close()
    finally:
        srv.shutdown()
print(f'id139 undo copy cases passed ({engine}):',passed)
