"""PD-21-03: guest "delete all data on this device".
- the sheet previews counts, recommends a backup first and says a cloud account is not affected;
- nothing is deleted on a wrong phrase, an unticked box, a running timer, a busy app, or data that changed after opening;
- the right confirmation clears every pawdays* localStorage key and the photo, document and custom-tracker IndexedDB
  stores, reloads to an empty app and says so; other sites' keys on the same origin are left alone;
- a signed-in cloud account only gets an honest note (account deletion is not available yet).
Real IndexedDB on a local origin; fake data only."""
from pathlib import Path
import base64, os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=list(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def launch(pw):
    return pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
PUT="""async ([db,store,key])=>new Promise((res,rej)=>{const r=indexedDB.open(db,1);r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains(store))r.result.createObjectStore(store)};
 r.onsuccess=()=>{const t=r.result.transaction(store,'readwrite');t.objectStore(store).put('fake-bytes',key);t.oncomplete=()=>{r.result.close();res()};t.onerror=t.onabort=()=>rej(Error('idb put failed: '+(t.error&&t.error.name)))};r.onerror=()=>rej(Error('idb open failed: '+(r.error&&r.error.name)))})"""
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
            browser=launch(pw);ctx=browser.new_context(viewport={'width':390,'height':844});page=ctx.new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.evaluate("handleAction('addPet')");page.locator('[name=name]').fill('清除測試');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            page.evaluate("""async png=>{const p=currentPet(),now=new Date().toISOString(),b=new Uint8Array(png);
              meta.state.diary_entries.push({id:'d1',pet_id:p.id,occurred_on:'2026-11-01',note:'假日記',mood:null,created_at:now,updated_at:now});
              meta.state.health_records.push({id:'h1',pet_id:p.id,kind:'weight',occurred_on:'2026-11-01',value:4.2,note:'體重',created_at:now,updated_at:now});
              meta.state.media_assets.push({id:'ph1',pet_id:p.id,diary_id:'d1',object_path:'local:ph1',mime_type:'image/png',size_bytes:b.length,created_at:now});
              await photosTransaction([{id:'ph1',blob:new Blob([b],{type:'image/png'})}],'add');saveGuest();
              localStorage.setItem('pawdays-local-preferences','{"x":1}');localStorage.setItem('other-site-key','keep me')}""",PNG)
            page.evaluate(PUT,[ 'pawdays-docs-v1','files','doc-orphan'])
            page.evaluate(PUT,[ 'pawdays-custom-tracker-data-v1','scopes','guest-scope'])
            # the entry point lives in the account sheet
            page.evaluate("handleAction('account')")
            assert page.locator('.modal [data-action=eraseGuest]').count()==1
            page.locator('.modal [data-action=eraseGuest]').click()
            counts=page.locator('[data-erase-counts]').inner_text()
            assert '毛孩 1 隻' in counts and '紀錄 2 筆' in counts and '照片 1 張' in counts,counts
            body=page.locator('.modal').inner_text()
            assert '無法復原' in body and '先下載完整備份' in body and '雲端帳號' in body,body
            assert page.locator('.modal [data-action=exportFull]').count()==1
            form=page.locator('form[data-form=eraseGuest]');page.evaluate("document.querySelector('form[data-form=eraseGuest]').noValidate=true")
            def submit(phrase,tick=True):
                form.locator('[name=understand]').set_checked(tick);form.locator('[name=confirm_phrase]').fill(phrase)
                form.locator('button[type=submit]').click();page.wait_for_timeout(250)
            keys=lambda: page.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('pawdays')).length")
            k0=keys();assert k0>=2
            submit('刪除');assert '不相符' in page.locator('#toast').inner_text();assert keys()==k0
            submit('刪除全部資料',tick=False);assert keys()==k0 and page.evaluate('meta.state.pets.length')==1
            page.evaluate('meta.activeWalk=Date.now()');submit('刪除全部資料');assert '計時' in page.locator('#toast').inner_text();page.evaluate('meta.activeWalk=null')
            page.evaluate('meta.exporting=true');submit('刪除全部資料');assert '其他資料操作' in page.locator('#toast').inner_text();page.evaluate('meta.exporting=false')
            # data changed after the sheet opened (e.g. another tab): refused
            page.evaluate("meta.state.diary_entries.push({...meta.state.diary_entries[0],id:'d2'})")
            submit('刪除全部資料');assert '有變動' in page.locator('#toast').inner_text();assert keys()==k0
            assert page.evaluate("idbKeys('pawdays-v2-photos','images')")==['ph1']
            # reopen and confirm for real
            page.evaluate("meta.state.diary_entries=meta.state.diary_entries.filter(x=>x.id!=='d2');close();handleAction('eraseGuest')")
            form=page.locator('form[data-form=eraseGuest]')
            form.locator('[name=understand]').check();form.locator('[name=confirm_phrase]').fill('刪除全部資料')
            with page.expect_navigation(): form.locator('button[type=submit]').click()
            page.wait_for_function("typeof handleAction==='function'")
            page.wait_for_function("document.querySelector('#toast').textContent.includes('已全部刪除')",timeout=5000)
            assert page.evaluate('meta.state.pets.length')==0
            assert keys()==0,page.evaluate("Object.keys(localStorage)")
            assert page.evaluate("localStorage.getItem('other-site-key')")=='keep me'
            for db,store in [('pawdays-v2-photos','images'),('pawdays-docs-v1','files'),('pawdays-custom-tracker-data-v1','scopes')]:
                assert page.evaluate("([d,s])=>idbKeys(d,s)",[db,store])==[],db
            # the toast shows once only
            page.reload();page.wait_for_function("typeof handleAction==='function'");page.wait_for_timeout(600)
            assert '已全部刪除' not in page.locator('#toast').inner_text()
            # cloud account: nothing to delete here, honest note
            page.evaluate("meta.mode='cloud';meta.user={id:'u1',email:'u1@example.invalid'};handleAction('eraseGuest')")
            assert '刪除雲端帳號' in page.locator('[data-erase-cloud]').inner_text()
            assert page.locator('form[data-form=eraseGuest]').count()==0
            assert not errors,errors
            browser.close()
    finally: srv.shutdown()
print('PASS: guest erase-all previews counts, refuses unsafe or unconfirmed requests, clears every on-device store, leaves cloud accounts alone')
