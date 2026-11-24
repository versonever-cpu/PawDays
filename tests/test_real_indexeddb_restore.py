"""End-to-end guest ZIP backup and restore using *real* browser IndexedDB.
The test serves an isolated test directory with an empty config.js and never contacts Supabase.
"""
from pathlib import Path
import base64
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import shutil
import os
import tempfile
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
IMAGE=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')

class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass

with tempfile.TemporaryDirectory() as td:
 temp=Path(td)
 for file in ['index.html','style.css','app.js','backup.js','sw.js','manifest.webmanifest']:
  shutil.copy(ROOT/file,temp/file)
 (temp/'icons').mkdir()
 for file in ['icon-192.png','icon-512.png','apple-touch-icon.png']:
  shutil.copy(ROOT/'icons'/file,temp/'icons'/file)
 (temp/'config.js').write_text("window.PAWDAYS_CONFIG={};\n")
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(temp)))
 thread=Thread(target=server.serve_forever,daemon=True);thread.start()
 url=f'http://127.0.0.1:{server.server_port}/index.html'
 try:
  with sync_playwright() as pw:
   browser=(pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox']))
   c1=browser.new_context(accept_downloads=True)
   p1=c1.new_page()
   errors=[];p1.on('pageerror',lambda e:errors.append(str(e)))
   p1.on('console',lambda msg:errors.append('console: '+msg.text) if msg.type=='error' else None)
   p1.goto(url)
   p1.locator('[data-action=addPet]').click()
   p1.locator('[name=name]').fill('麻糬')
   p1.locator('form[data-form=pet] button:not([type=button])').click()
   pd_nav(p1,'diary')
   p1.locator('[data-action=addDiary]').click()
   p1.locator('[name=note]').fill('IndexedDB 真實相片')
   p1.locator('[name=photo]').set_input_files({'name':'tiny.png','mimeType':'image/png','buffer':IMAGE})
   p1.locator('form[data-form=diary] button:not([type=button])').click()
   try:
    p1.locator('.modal').wait_for(state='detached',timeout=12000)
   except Exception as exc:
    debug=p1.evaluate("""() => ({toast:document.getElementById('toast')?.textContent,hasIndexedDB:Boolean(window.indexedDB),pageError:document.querySelector('.modal')?.getAttribute('aria-label'),storageValue:localStorage.getItem('pawdays-v2-guest')?.length||0})""")
    raise AssertionError(f'Diary form failed to close after photo save: {debug}; browser errors: {errors}') from exc
   p1.locator('#account-btn').click()
   p1.locator('[data-action=exportFull]').click()
   p1.locator('.backup-save-link').wait_for()
   with p1.expect_download(timeout=15000) as d:
    p1.locator('.backup-save-link').click()
   archive_path=temp/'full.zip'
   d.value.save_as(str(archive_path))
   archive=archive_path.read_bytes()
   assert archive.startswith(b'PK'), 'Expected ZIP output'
   c2=browser.new_context(accept_downloads=True)
   p2=c2.new_page();p2.on('pageerror',lambda e:errors.append(str(e)))
   p2.goto(url)
   p2.locator('#account-btn').click()
   p2.locator('[data-action=restoreGuest]').click()
   form=p2.locator('form[data-form=restoreGuest]')
   form.locator('[name=archive]').set_input_files({'name':'full.zip','mimeType':'application/zip','buffer':archive})
   form.locator('[name=accept]').check()
   form.locator('button[type=submit]').click()
   assert p2.locator('.hero h2').inner_text()=='麻糬'
   p2.reload()
   assert p2.locator('.hero h2').inner_text()=='麻糬'
   pd_nav(p2,'diary')
   p2.locator('.memory-nav [data-tab=gallery]').click()
   p2.locator('.gallery-item img').wait_for(timeout=12000)
   p2.wait_for_function('document.querySelector(".gallery-item img")?.naturalWidth===1',timeout=12000)
   assert not errors,errors
   browser.close()
 finally:
  server.shutdown();server.server_close()
print('PASS: real IndexedDB persists restored private PNG and records across page reload')

