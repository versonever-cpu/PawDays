"""Claude 2026-11-24: stage-2 fix — the diet/observation batch form showed two time-shortcut rows (r29's 現在／15 分鐘前／1 小時前
under the form's own 剛剛／30 分鐘前／1 小時前／2 小時前, so 1 小時前 twice) and r29 rows wrapped unevenly (前天 alone with a gap).
Fake data, guest mode, Chromium only."""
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
td=Path(tempfile.mkdtemp())
for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest','offline-queue.js']:
    if (ROOT/f).exists(): shutil.copy(ROOT/f,td/f)
(td/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
shutil.copytree(ROOT/'icons',td/'icons'); (td/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(td)));Thread(target=srv.serve_forever,daemon=True).start()
ROWS="""[...document.querySelectorAll('.modal [data-r29-quick]')].map(r=>{const bs=[...r.querySelectorAll('button')].map(b=>b.getBoundingClientRect());const rr=r.getBoundingClientRect();
 return {kind:r.dataset.r29Quick,tops:new Set(bs.map(b=>Math.round(b.top))).size,widths:bs.map(b=>Math.round(b.width)),gap:Math.round(rr.right-bs[bs.length-1].right),
 minH:Math.min(...bs.map(b=>b.height)),clip:[...r.querySelectorAll('button')].some(b=>b.scrollWidth>b.clientWidth+1||b.scrollHeight>b.clientHeight+1)}})"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or '/opt/pw-browsers/chromium',args=['--no-sandbox'])
    for W in (390,320):
        ctx=b.new_context(viewport={'width':W,'height':844},is_mobile=True,has_touch=True)
        p=ctx.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{srv.server_port}/index.html');p.wait_for_timeout(700)
        p.locator('[data-action=addPet]').first.tap();p.locator('.modal [name=name]').fill('假資料小花')
        p.locator('.modal form[data-form=pet] button[type=submit]').tap();p.wait_for_timeout(500)
        p.evaluate("close();groupedObservationMenu('diet')");p.wait_for_timeout(400)
        txt=p.evaluate("[...document.querySelectorAll('.modal form button,.modal form [role=button]')].map(b=>b.textContent.trim())")
        ok(txt.count('1 小時前')==1,f'{W}: 1 小時前 once, got {txt}')
        ok(p.locator('.modal [data-r29-quick=time]').count()==0,f'{W}: no r29 time row beside the form\'s own chips')
        rows=p.evaluate(ROWS)
        ok(any(r['kind']=='date' for r in rows),f'{W}: date shortcuts still offered')
        for r in rows:
            ok(r['tops']==1,f'{W}: {r} one row');ok(max(r['widths'])-min(r['widths'])<=1,f'{W}: {r} equal widths')
            ok(abs(r['gap'])<=1,f'{W}: {r} no right gap');ok(r['minH']>=44,f'{W}: {r} >=44px');ok(not r['clip'],f'{W}: {r} no clipped text')
        ok(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),f'{W}: no sideways scroll')
        # a form without its own time chips still gets r29's row, also even and unclipped
        p.evaluate("close();modal('假時間','<form><label>時間<input type=time name=fake_t></label></form>')");p.wait_for_timeout(400)
        rows=p.evaluate(ROWS)
        ok([r['kind'] for r in rows]==['time'],f'{W}: plain time field keeps r29 row {rows}')
        r=rows[0];ok(r['tops']==1 and abs(r['gap'])<=1 and not r['clip'] and r['minH']>=44,f'{W}: plain time row even {r}')
        p.locator('.modal [data-r29-ago="60"]').tap();ok(p.evaluate("document.querySelector('.modal [name=fake_t]').value")!='',f'{W}: 1 小時前 fills the field')
        ok(not errs,f'{W}: no page errors {errs}')
        ctx.close()
    b.close()
srv.shutdown()
print(f'claude_r29_quick_rows_cases: {passed} checks passed')
