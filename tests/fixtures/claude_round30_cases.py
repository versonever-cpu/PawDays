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
        # ---- owner 11/24 (2nd round) ----
        p.evaluate('close()');p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300)
        em=p.evaluate("(()=>{const b=document.querySelector('#screen [data-action=emergencySheet]');if(!b)return null;const m=getComputedStyle(b).color.match(/\\d+/g).map(Number);return m})()")
        ok(em is not None and em[0]>em[1]+40 and em[0]>em[2]+40,f'{W}: 緊急／走失 is drawn in a warning red {em}')
        ch=p.evaluate("[...document.querySelectorAll('#screen .pd-group .pd-chip')].map(c=>c.dataset.tone)")
        ok(len(ch)>=3 and len(set(ch))>=2,f'{W}: tool tiles carry tinted badges of more than one tone {ch}')
        ov=p.evaluate("""[...document.querySelectorAll('#screen button:has(.pd-chip)')].filter(b=>b.offsetParent).some(b=>{const c=b.querySelector('.pd-chip').getBoundingClientRect();const l=[...b.childNodes].map(n=>n.nodeType===3?(()=>{const r=document.createRange();r.selectNodeContents(n);return r.getBoundingClientRect()})():n.contains?.(b.querySelector('.pd-chip'))?null:n.getBoundingClientRect?.()).filter(r=>r&&r.height>0);return l.some(r=>r.top<c.bottom-1&&r.bottom>c.top+1&&r.left<c.right-1&&r.right>c.left+1)})""")
        ok(not ov,f'{W}: no badge overlaps its tile label')
        p.evaluate("groupedObservationMenu('diet')");p.wait_for_timeout(500)
        order=p.evaluate("""(()=>{const f=document.querySelector('.modal form[data-form=observationBatch]');const rep=f.querySelector('[data-action=observationBatchRepeat]'),date=f.querySelector('[name=occurred_on]'),save=f.querySelector('[data-batch-submit]'),last=[...f.querySelectorAll('fieldset.batch-row')].at(-1);
          const between=[...f.querySelectorAll('button')].filter(b=>b!==save&&(last.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)&&!last.contains(b));
          return {repFirst:!!(rep.compareDocumentPosition(date)&Node.DOCUMENT_POSITION_FOLLOWING),between:between.map(b=>b.textContent.trim())}})()""")
        ok(order['repFirst'] and order['between']==[],f'{W}: 帶入上次狀態 sits above the form; nothing between the last choice and 儲存 {order}')
        p.evaluate('close()')
        p.evaluate("(()=>{const pet=currentPet();meta.state.walk_sessions.push({id:'r30-w1',pet_id:pet.id,started_at:new Date(Date.now()-86400000).toISOString(),duration_seconds:25398,activity_type:'play',entry_mode:'manual'},{id:'r30-w2',pet_id:pet.id,started_at:new Date(Date.now()-90000000).toISOString(),duration_seconds:24,activity_type:'walk'});meta.tab='walk';render()})()");p.wait_for_timeout(400)
        hist=p.locator('#screen').inner_text()
        ok('7 小時 3 分' in hist and '不到 1 分' in hist and '423.3 分' not in hist,f'{W}: history durations read 7 小時 3 分 / 不到 1 分')
        al=p.evaluate("(()=>{const e=[...document.querySelectorAll('#screen .entry .entry-end')].find(x=>x.querySelector('button'));const b=e.querySelector('button').getBoundingClientRect(),t=e.firstChild.nodeType===3?(()=>{const r=document.createRange();r.selectNodeContents(e.firstChild);return r.getBoundingClientRect()})():e.firstElementChild.getBoundingClientRect();return Math.abs((b.top+b.bottom)/2-(t.top+t.bottom)/2)})()")
        ok(W<360 or al<=3,f'{W}: duration and edit button share one centre line ({al}px)')
        p.evaluate("(()=>{const pet=currentPet();pet.profile_details={...(pet.profile_details||{}),stopped_on:'2026-10-01'};meta.tab='home';render()})()");p.wait_for_timeout(400)
        mem=p.evaluate("(()=>{const s=document.getElementById('screen'),mc=s.querySelector(':scope>[data-mc-home]'),r=s.querySelector(':scope>[data-r17-home]'),h=s.querySelector(':scope>.pet-overview');return {memorial:!!s.querySelector('.memorial-home'),mcShown:!!(mc&&mc.offsetParent),afterHero:!r||h?.nextElementSibling===r,first:[...s.children].find(c=>c.offsetParent)?.className}})()")
        ok(mem['memorial'] and not mem['mcShown'] and mem['afterHero'] and 'heading' in mem['first'],f'{W}: memorial mode opens with the heading, no daily shortcuts, toolbox after the profile {mem}')
        p.evaluate("(()=>{const pet=currentPet();delete pet.profile_details.stopped_on;render()})()")
        ok(not errs,f'{W}: no page errors {errs}')
        ctx.close()
    b.close()
srv.shutdown()
print('claude polish cases passed:',passed)
