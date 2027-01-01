"""Offline PWA guest app shell: no private API caching, guests can reopen and save locally."""
from pathlib import Path
import base64
import re
import shutil
import tempfile
import os
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import Error as PlaywrightError, sync_playwright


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
SHELL_CACHE=re.search(r"const SHELL_CACHE='([^']+)'",(ROOT/'sw.js').read_text()).group(1)
assert "const OFFLINE_SHELL_CACHE='"+SHELL_CACHE+"'" in (ROOT/'app.js').read_text(), 'App diagnostics and worker must repair the same cache'
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):
  # Mirror netlify.toml: these files are always revalidated (no heuristic HTTP caching).
  if self.path.split('?')[0].rstrip('/').rsplit('/',1)[-1] in ('','index.html','app.js','config.js','sw.js'):
   self.send_header('Cache-Control','no-cache, max-age=0, must-revalidate')
  super().end_headers()

with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 for name in ['index.html','app.js','backup.js','sw.js','style.css','manifest.webmanifest','config.js']:
  shutil.copy(ROOT/name,root/name)
 (root/'icons').mkdir()
 for name in ('icon-192.png','icon-512.png','apple-touch-icon.png'):
  shutil.copy(ROOT/'icons'/name,root/'icons'/name)
 (root/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
 script=(root/'app.js').read_text()
 (root/'app.js').write_text(script+"\nwindow.__pwaBuildMarker='first';\n")
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root)))
 thread=Thread(target=server.serve_forever,daemon=True);thread.start()
 try:
  with sync_playwright() as pw:
   browser=(pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit'
            else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
   ctx=browser.new_context(service_workers='allow')
   page=ctx.new_page()
   errs=[];page.on('pageerror',lambda error:errs.append(str(error)))
   url=f'http://127.0.0.1:{server.server_port}/index.html'
   page.goto(url)
   page.wait_for_function('navigator.serviceWorker?.controller !== null',timeout=20000)
   assert page.evaluate('window.__pwaBuildMarker')=='first'
   # Subsequent online opens must update the app shell instead of showing obsolete cache.
   (root/'app.js').write_text(script+"\nwindow.__pwaBuildMarker='second';\n")
   # SimpleHTTPRequestHandler's Last-Modified has 1-second resolution: without moving the
   # timestamp forward, a rewrite within the same second is answered 304 (stale) by revalidation.
   bumped=(root/'app.js').stat().st_mtime+5;os.utime(root/'app.js',(bumped,bumped))
   page.reload(wait_until='domcontentloaded')
   assert page.evaluate('window.__pwaBuildMarker')=='second'
   page.locator('[data-action=addPet]').click()
   page.locator('[name=name]').fill('離線仍在')
   page.locator('form[data-form=pet] button:not([type=button])').click()
   assert page.locator('.hero h2').inner_text()=='離線仍在'
   # Simulate an incomplete first install. An owner-tapped diagnostic repairs only
   # the missing public file; it must never overwrite IndexedDB or pet records.
   page.evaluate("""async name => {
    const c=await caches.open(name);
    await c.delete(new URL('icons/icon-512.png',location.href).href);
   }""",SHELL_CACHE)
   page.locator('#account-btn').click()
   page.locator('[data-action=offlineCheck]').click()
   page.get_by_text('iPhone 離線準備結果',exact=True).wait_for(timeout=20000)
   assert '公開程式檔快取 9/9' in page.locator('.modal').inner_text()
   assert '✅ 已備妥' in page.locator('.modal').inner_text()
   assert page.evaluate("""async name => {
     const c=await caches.open(name);
     return Boolean(await c.match(new URL('icons/icon-512.png',location.href).href));
   }""",SHELL_CACHE), 'The missing public file was not restored'
   page.locator('[data-action=close]').click()
   assert page.locator('.hero h2').inner_text()=='離線仍在'
   # Preview links and email redirects can append a query to the same page.
   # Diagnostics must still work, but queries and token-bearing responses
   # must NEVER become entries in Service Worker Cache Storage.
   sample_query='?code=NOT_A_REAL_AUTH_TOKEN_123&preview=1'
   page.goto(url+sample_query,wait_until='domcontentloaded')
   assert page.locator('.hero h2').inner_text()=='離線仍在'
   page.locator('#account-btn').click()
   page.locator('[data-action=offlineCheck]').click()
   page.get_by_text('iPhone 離線準備結果',exact=True).wait_for(timeout=20000)
   assert '✅ 已備妥' in page.locator('.modal').inner_text()
   assert '網址參數' in page.locator('.modal').inner_text()
   page.locator('[data-action=close]').click()
   query_cache=page.evaluate("""async () => {
     let all=[];
     for(const key of await caches.keys()){
       const cache=await caches.open(key);
       all.push(...(await cache.keys()).map(request=>request.url));
     }
     return all;
   }""")
   assert not any('NOT_A_REAL_AUTH_TOKEN' in path or '?' in path for path in query_cache),query_cache
   # Cached files are fetched only from this origin. Do not cache private URLs.
   cached=page.evaluate("""async () => {
    const keys=await caches.keys();const paths=[];
    for(const key of keys){const c=await caches.open(key);paths.push(...(await c.keys()).map(k=>new URL(k.url).pathname))}
    return paths
   }""")
   assert any(p.endswith('/app.js') for p in cached),cached
   assert all('/auth/' not in p and '/rest/' not in p and '/storage/v1/' not in p for p in cached),cached
   # Retain the exact preview/callback URL with query while offline: the
   # cached generic index.html (not the callback) must let guest data reopen.
   assert page.url.endswith(sample_query)
   ctx.set_offline(True)
   try:
    page.reload(wait_until='domcontentloaded',timeout=20000)
   except PlaywrightError as error:
    # Playwright 1.63's WebKit fails set_offline + reload even on a bare page whose worker answers from cache.
    # CI's pinned 1.64.1 does not. Still a failure, never a skip: rerun on the CI version before blaming the app.
    if 'WebKit encountered an internal error' in str(error):
     raise AssertionError(f'WebKit {browser.version} could not reload under set_offline; rerun with the Playwright version pinned in ci.yml') from error
    raise
   assert page.evaluate('window.__pwaBuildMarker')=='second'
   assert page.locator('.hero h2').inner_text()=='離線仍在'
   assert '離線' in page.locator('#connection-banner').text_content()
   pd_nav(page,'diary')
   page.locator('[data-action=addDiary]').click()
   page.locator('[name=note]').fill('手機離線測試')
   page.locator('[name=photo]').set_input_files({'name':'offline.png','mimeType':'image/png','buffer':base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')})
   page.locator('form[data-form=diary] button:not([type=button])').click()
   page.locator('.modal').wait_for(state='detached',timeout=15000)
   assert page.get_by_text('手機離線測試').count()>=1
   pd_nav(page,'diary')
   page.locator('.memory-nav [data-tab=gallery]').click()
   page.locator('.gallery-item img').wait_for(timeout=15000)
   page.wait_for_function('document.querySelector(".gallery-item img")?.naturalWidth===1',timeout=15000)
   page.reload(wait_until='domcontentloaded',timeout=20000)
   pd_nav(page,'diary')
   page.locator('.memory-nav [data-tab=gallery]').click()
   page.wait_for_function('document.querySelector(".gallery-item img")?.naturalWidth===1',timeout=15000)
   assert not errs,errs
   browser.close()
 finally:
  server.shutdown();server.server_close()
print('PASS: cached PawDays PWA reopens offline; user-created guest records persist and stay local')

