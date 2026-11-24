"""Verify photos stored by earlier PawDays versions as Blob still load after the byte-storage upgrade."""
from pathlib import Path
import shutil
import tempfile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 for file in ('index.html','app.js','backup.js','style.css','config.js','sw.js','manifest.webmanifest'):
  shutil.copy(ROOT/file,root/file)
 (root/'icons').mkdir()
 for file in ('icon-192.png','icon-512.png','apple-touch-icon.png'):
  shutil.copy(ROOT/'icons'/file,root/'icons'/file)
 (root/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
 Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
   page=browser.new_page()
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
   page.locator('[data-action=addPet]').click()
   page.locator('[name=name]').fill('舊照片')
   page.locator('form[data-form=pet] button:not([type=button])').click()
   pd_nav(page,'diary')
   page.locator('[data-action=addDiary]').click()
   page.locator('[name=note]').fill('舊版檔案')
   page.locator('form[data-form=diary] button:not([type=button])').click()
   page.evaluate("""async () => {
    const key='pawdays-v2-guest',saved=JSON.parse(localStorage.getItem(key));
    const pet=saved.state.pets[0],diary=saved.state.diary_entries[0],id='legacy-image-1';
    saved.state.media_assets.push({id,pet_id:pet.id,diary_id:diary.id,object_path:'local:'+id,mime_type:'image/png',size_bytes:68,created_at:new Date().toISOString()});
    localStorage.setItem(key,JSON.stringify(saved));
    const bytes=Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='),x=>x.charCodeAt(0));
    await new Promise((resolve,reject)=>{
     const req=indexedDB.open('pawdays-v2-photos',1);
     req.onupgradeneeded=()=>req.result.createObjectStore('images');
     req.onerror=()=>reject(req.error);
     req.onsuccess=()=>{
      const db=req.result,tx=db.transaction('images','readwrite');
      tx.objectStore('images').put(new Blob([bytes],{type:'image/png'}),id);
      tx.oncomplete=()=>{db.close();resolve()};
      tx.onerror=()=>reject(tx.error||Error('Blob legacy seed failed'));
     };
    });
   }""")
   page.reload()
   pd_nav(page,'diary')
   page.locator('.memory-nav [data-tab=gallery]').click()
   page.wait_for_function('document.querySelector(".gallery-item img")?.naturalWidth===1',timeout=12000)
   assert not errors,errors
   browser.close()
 finally:
  server.shutdown();server.server_close()
print('PASS: historical Blob photos stay readable after byte-format IndexedDB update')

