"""2026-12-22 (#6046): the open-app prompt tells people how to turn it off. This follows those words through the
real screens, in Chinese and English at 390 and 320 px: every step it names must be visible, and doing it must stop
the prompt without changing any record. Fake local data only; Chromium, or WebKit with PAWDAYS_BROWSER=webkit."""
from pathlib import Path
import os, re, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2];ENGINE=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
n=0
def ok(c,msg):
    global n
    assert c,f'FAIL {ENGINE} {msg}'
    n+=1
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.webkit.launch() if ENGINE=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            for lang in ('zh-TW','en'):
                for width in (390,320):
                    W=f'{lang} {width}';c=b.new_context(viewport={'width':width,'height':844});p=c.new_page()
                    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
                    p.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
                    for i,name in enumerate(('假資料布丁','假資料麻糬')):
                        if i: p.evaluate("handleAction('addPet')")
                        else: p.locator('[data-action=addPet]').first.click()
                        p.locator('[name=name]').fill(name);p.locator('form[data-form=pet] button[type=submit]').click()
                        p.wait_for_function(f'meta.state.pets.length==={i+1}')
                    p.evaluate("l=>localStorage.setItem('pawdays-locale:'+appearanceScope(),l)",lang)
                    p.evaluate("handleAction('homeLayout')");f=p.locator('form[data-form=homeLaunch]')
                    f.locator('[name=walk]').check();f.locator('button[type=submit]').click()
                    p.reload();p.wait_for_selector('[data-launch-prompt]',timeout=10000)
                    records=p.evaluate('JSON.stringify(meta.state)')
                    hint=p.locator('[data-launch-prompt] .smallprint').inner_text().strip()
                    path=re.search(r'「([^「」]+ › [^「」]+)」' if lang=='zh-TW' else r'go to (.+? › .+?),',hint)
                    ok(path,f'{W}: hint names a settings path: {hint}')
                    page_name,group,entry=path[1].split(' › ')
                    quoted=re.findall(r'「([^「」]+)」',hint)[1:] if lang=='zh-TW' else re.findall(r'“([^”]+)”',hint)
                    ok(len(quoted)==2,f'{W}: hint names the question and the save button {quoted}')
                    ok(p.evaluate("()=>{const e=document.querySelector('[data-launch-prompt] .smallprint');return e.scrollWidth<=e.clientWidth&&document.documentElement.scrollWidth<=innerWidth}"),f'{W}: hint fits the width')
                    p.locator('[data-launch-prompt] [data-action=close]').click()
                    # From here on only the words in the hint are used.
                    p.locator('[data-action=account]:visible').first.click();m=p.locator('.modal')
                    ok(page_name in m.locator('h2,h3').first.inner_text(),f'{W}: settings page is called {page_name}')
                    ok(m.locator('[data-settings-group]',has_text=group).first.is_visible(),f'{W}: group {group} is shown')
                    go=m.get_by_role('button',name=entry,exact=True);ok(go.count()==1,f'{W}: one button called {entry}')
                    ok(go.evaluate("(e,g)=>{let x=e;while(x&&!(x.matches?.('[data-settings-group]')))x=x.previousElementSibling||x.parentElement;return x?.textContent.trim()===g}",group),f'{W}: {entry} is under {group}')
                    go.click();f=p.locator('form[data-form=homeLaunch]')
                    ok(f.locator('h4').inner_text().strip()==quoted[0],f'{W}: question reads {quoted[0]}')
                    ok(f.locator('input:checked').count()==1,f'{W}: walk is the only one ticked');f.locator('input:checked').uncheck()
                    f.get_by_role('button',name=quoted[1],exact=True).click()
                    p.reload();p.wait_for_function('meta.state.pets.length===2');p.wait_for_timeout(1200)
                    ok(p.locator('[data-launch-prompt]').count()==0,f'{W}: prompt stays off after reopening')
                    ok(p.evaluate('JSON.stringify(meta.state)')==records,f'{W}: no record changed')
                    ok(not errors,f'{W}: page errors {errors}');c.close()
            b.close()
    finally: srv.shutdown()
print(f'PASS launch prompt hint ({ENGINE}): {n} checks, zh/en at 390 and 320 px')
