"""PD-10-08: the album shows 48 photos at a time and only reads those from IndexedDB; 顯示更多 loads the next page;
switching pets never shows the other pet's thumbnails.
PD-21-04: 本機空間檢查 finds photo/document bytes no record uses, needs two taps, re-checks before removing,
never removes bytes still in use, and refuses while another data task runs. Real IndexedDB on a local origin."""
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
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            for name in ['大福','小白']:
                page.evaluate("handleAction('addPet')");page.locator('[name=name]').fill(name);page.locator('form[data-form=pet] button[type=submit]').click()
                page.wait_for_function(f"meta.state.pets.some(p=>p.name==='{name}')")
            # 130 photos for 大福, 3 for 小白; bytes written straight to the real photo store
            page.evaluate("""async png=>{const [a,b]=meta.state.pets,bytes=new Uint8Array(png),rows=[];
              const add=(pet,i)=>{const id='ph-'+pet.name+'-'+String(i).padStart(3,'0');rows.push({id,blob:new Blob([bytes],{type:'image/png'})});
                meta.state.media_assets.push({id,pet_id:pet.id,diary_id:null,object_path:'local:'+id,mime_type:'image/png',size_bytes:bytes.length,created_at:new Date(Date.UTC(2026,9,1,0,i)).toISOString()})};
              for(let i=0;i<130;i++)add(a,i);for(let i=0;i<3;i++)add(b,i);
              await photosTransaction(rows,'add');saveGuest()}""",PNG)
            # count IndexedDB reads made by the album
            page.evaluate("window.__reads=0;const real=idbGet;idbGet=async id=>{window.__reads++;return real(id)};0")
            page.evaluate("meta.currentPet=meta.state.pets[0].id;meta.tab='gallery';render()")
            page.evaluate('renderLocalPhotos()');page.wait_for_function("Object.keys(meta.photoUrls).length>=48")
            assert page.locator('#screen .gallery-item').count()==48
            assert page.evaluate('window.__reads')==48,page.evaluate('window.__reads')
            assert page.evaluate("document.querySelectorAll('#screen .gallery img[loading=lazy]').length")==48
            more=page.locator('[data-action=listMore][data-id=gallery]');assert '還有 82' in more.inner_text(),more.inner_text()
            # newest first
            first=page.evaluate("document.querySelector('#screen .gallery-item').dataset.id");assert first=='ph-大福-129',first
            more.click();page.wait_for_function("Object.keys(meta.photoUrls).length>=96")
            assert page.locator('#screen .gallery-item').count()==96 and page.evaluate('window.__reads')==96
            more.click();page.wait_for_function("Object.keys(meta.photoUrls).length>=130")
            assert page.locator('[data-action=listMore][data-id=gallery]').count()==0
            # pet switch: only the other pet's photos, never 大福's thumbnails
            page.evaluate("changePet(meta.state.pets[1].id);meta.tab='gallery';render();renderLocalPhotos()")
            page.wait_for_function("document.querySelectorAll('#screen .gallery img').length===3")
            ids=page.evaluate("[...document.querySelectorAll('#screen .gallery-item')].map(b=>b.dataset.id)")
            assert all(i.startswith('ph-小白') for i in ids),ids
            # ---- orphan check: leave bytes behind (photo row and a document row removed without their files)
            page.evaluate("""async png=>{const bytes=new Uint8Array(png);
              await photosTransaction([{id:'orphan-photo-1',blob:new Blob([bytes],{type:'image/png'})},{id:'orphan-photo-2',blob:new Blob([bytes],{type:'image/png'})}],'add');
              await docPutMany([{id:'orphan-doc-1',mime:'application/pdf',bytes:new Uint8Array([37,80,68,70])}])}""",PNG)
            page.evaluate("close();handleAction('account')")
            page.locator('.modal [data-action=storageCheck]').click();page.wait_for_timeout(500)
            if not page.locator('[data-orphans]').count(): raise AssertionError(('storage check did not open',page.locator('#toast').inner_text(),errors))
            note=page.locator('[data-orphans]');assert note.get_attribute('data-orphans')=='3',note.inner_text()
            assert '2 張照片' in note.inner_text() and '1 份文件' in note.inner_text(),note.inner_text()
            # refused while another data task is running
            page.evaluate("meta.busy=true")
            err=page.evaluate("cleanOrphans(null).then(()=>'',e=>e.message)");assert '其他資料操作' in err,err
            page.evaluate("meta.busy=false")
            # one of the leftovers gets used again between the scans -> it must survive
            page.evaluate("const p=currentPet();meta.state.media_assets.push({id:'orphan-photo-2',pet_id:p.id,diary_id:null,object_path:'local:orphan-photo-2',mime_type:'image/png',size_bytes:68,created_at:new Date().toISOString()});saveGuest()")
            btn=page.locator('[data-action=orphanClean]');btn.click();assert '再按一次' in btn.inner_text()
            assert page.evaluate("idbKeys('pawdays-v2-photos','images').then(k=>k.includes('orphan-photo-1'))"),'first tap must not delete'
            btn.click();page.wait_for_function("!document.querySelector('.modal')")
            keys=page.evaluate("idbKeys('pawdays-v2-photos','images')");docs=page.evaluate("idbKeys(DOC_DB,'files')")
            assert 'orphan-photo-1' not in keys and 'orphan-photo-2' in keys and 'orphan-doc-1' not in docs,(keys[-3:],docs)
            assert len([k for k in keys if k.startswith('ph-')])==133,'photos in use must never be removed'
            # a fresh check now finds nothing
            page.evaluate("handleAction('storageCheck')");assert page.locator('[data-orphans]').get_attribute('data-orphans')=='0'
            assert not errors,errors
            browser.close()
    finally: srv.shutdown()
print('PASS: album pages 48 photos at a time with matching IndexedDB reads, pet isolation; storage check removes only leftovers after two taps and a re-check')
