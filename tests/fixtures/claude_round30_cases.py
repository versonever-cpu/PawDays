"""Claude 2026-11-24: site-wide polish — line icons drawn over interface emoji (text kept for screen readers/tests), lone entry
blocks merged into equal-row groups (home 今天的摘要, health 照護跟進, fund 帳本工具, diary add+search pair), a single thin sheet
close ring, a quiet 必填 marker, and no second 今天／昨天 row under date fields that already have their own chips or look ahead.
Fake data, guest mode, Chromium only."""
from pathlib import Path
import shutil, tempfile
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
import subprocess
GRID="""()=>[...document.querySelectorAll('[data-pd-group]')].map(g=>{const grid=g.querySelector('.pd-grid')||g;const gr=grid.getBoundingClientRect();
 const ts=[...g.querySelectorAll('.pd-tile')].filter(t=>t.offsetParent).map(t=>t.getBoundingClientRect());const rows={};ts.forEach(r=>{const k=Math.round(r.top);(rows[k]=rows[k]||[]).push(r)});
 return {key:g.dataset.pdGroup,n:ts.length,minH:Math.min(...ts.map(r=>r.height)),gaps:Object.values(rows).map(rs=>Math.round(gr.right-Math.max(...rs.map(r=>r.right)))),
 clip:[...g.querySelectorAll('.pd-tile')].some(t=>t.scrollWidth>t.clientWidth+1)}})"""
ok(subprocess.run(['node','scripts/sync_claude_round30.cjs','--check'],cwd=ROOT).returncode==0,'polish block in sync with app.js')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium') or '/opt/pw-browsers/chromium',args=['--no-sandbox'])
    for W in (390,320):
        ctx=b.new_context(viewport={'width':W,'height':844},is_mobile=True,has_touch=True)
        p=ctx.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{srv.server_port}/index.html');p.wait_for_timeout(700)
        p.locator('[data-action=addPet]').first.tap();p.locator('.modal [name=name]').fill('假資料小花')
        p.locator('.modal form[data-form=pet] button[type=submit]').tap();p.wait_for_timeout(500)
        want={'home':'home-today','health':'health-more','fund':'fund-more'}
        for tab in ['home','diary','health','walk','fund']:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(500)
            ok(p.evaluate('document.documentElement.scrollWidth')<=W,f'{W} {tab}: no sideways scroll')
            ic=p.evaluate("""()=>{const a=[...document.querySelectorAll('#screen .pd-ic')];return {n:a.length,hidden:a.every(i=>i.getAttribute('aria-hidden')==='true'),kept:a.every(i=>i.textContent.trim().length>0)}}""")
            ok(ic['n']>0 and ic['hidden'] and ic['kept'],f'{W} {tab}: line icons drawn, decorative, original text kept {ic}')
            if tab in want:
                gs=p.evaluate(GRID);g=[x for x in gs if x['key']==want[tab]]
                ok(len(g)==1 and g[0]['n']>=2,f'{W} {tab}: merged group {want[tab]} present {gs}')
                for x in gs:
                    ok(x['minH']>=44,f'{W} {tab}/{x["key"]}: tiles at least 44px {x}')
                    ok(all(abs(v)<=2 for v in x['gaps']),f'{W} {tab}/{x["key"]}: every row reaches the right edge {x}')
                    ok(not x['clip'],f'{W} {tab}/{x["key"]}: no clipped tile text')
            if tab=='home':
                ok(p.evaluate("[...document.querySelectorAll('#screen .section-row')].filter(r=>r.offsetParent&&r.textContent.includes('今天的摘要')).length")==0,f'{W}: old separate 今天的摘要 heading folded into the group')
            if tab=='diary':
                pr=p.evaluate("(()=>{const r=document.querySelector('.pd-pair');const bs=[...r.children].filter(c=>c.offsetParent).map(c=>c.getBoundingClientRect());return {n:bs.length,w:bs.map(b=>Math.round(b.width)),top:new Set(bs.map(b=>Math.round(b.top))).size}})()")
                ok(pr['n']==2 and pr['top']==1 and abs(pr['w'][0]-pr['w'][1])<=2,f'{W}: diary add/search pair is two equal columns {pr}')
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
        p.locator('[data-action=addHealth]').first.tap();p.wait_for_timeout(400)
        c=p.evaluate("(()=>{const c=document.querySelector('.modal .close'),s=getComputedStyle(c),r=c.getBoundingClientRect();return {w:r.width,h:r.height,sh:s.boxShadow,bw:s.borderTopWidth}})()")
        ok(c['w']>=44 and c['h']>=44 and c['sh']=='none' and c['bw']=='1px',f'{W}: sheet close is one thin 44px ring {c}')
        req=p.evaluate("(()=>{const l=document.querySelector('.modal label[data-b20-req]');if(!l)return null;const s=getComputedStyle(l,'::after');return {bw:s.borderTopWidth,content:s.content}})()")
        ok(req is None or (req['bw']=='0px' and '必填' in req['content']),f'{W}: 必填 marker is quiet text, still says 必填 {req}')
        p.evaluate('close()');p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300)
        p.evaluate("handleAction('addRoutine')");p.wait_for_timeout(500)
        d=p.evaluate("""(()=>{const i=document.querySelector('.modal [name=next_due_on]');if(!i)return null;const out=[];let e=i.nextElementSibling;for(let k=0;k<3&&e;k++,e=e.nextElementSibling)out.push(e.dataset.r29Quick?'r29':(e.dataset.b19For!==undefined?'own':'other'));
          return {sibs:out,today:[...document.querySelectorAll('.modal button')].filter(b=>b.textContent.trim()==='今天'&&(b.closest('[data-r29-quick]')||b.closest('[data-b19-for]'))?.previousElementSibling===i).length}})()""")
        ok(d is not None and 'r29' not in d['sibs'][:2] and d['today']<=1,f'{W}: next-due date shows only its own shortcut row, 今天 once {d}')
        ok(not errs,f'{W}: no page errors {errs}')
        ctx.close()
    b.close()
srv.shutdown()
print('claude polish cases passed:',passed)
