"""Health page: the once-a-minute refresh must not move the page, and record-row buttons stay clear of 「＋記一筆」.
Fake data, guest mode. Set PAWDAYS_BROWSER=webkit to run in WebKit."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0;bad=[]
def ok(c,msg):
    global passed
    if c: passed+=1
    else: bad.append(msg);print('FAIL',msg)
SEED="""()=>{const p=currentPet();for(let i=0;i<8;i++){const d=addDays(localDate(),-i),t=new Date(d+'T08:00:00').toISOString();
 meta.state.health_observations.push({id:'o'+i,pet_id:p.id,kind:'water',status:'usual',occurred_at:t,occurred_on:d,utc_offset_minutes:-new Date().getTimezoneOffset(),amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t,updated_at:t});
 if(i<4)meta.state.health_records.push({id:'h'+i,pet_id:p.id,kind:['checkup','weight','vaccine','symptom'][i],weight_kg:i===1?4.2:null,note:i%2?'假資料':'假紀錄很長很長的標題看看會不會換行',occurred_on:d,clinic_name:'',clinic_phone:'',next_visit_at:null,created_at:t})}
 saveGuest();meta.tab='health';render()}"""
POS="""()=>{const s=document.getElementById('screen');return {top:Math.round(s.scrollTop),left:Math.round(s.scrollHeight-s.scrollTop-s.clientHeight),h:s.scrollHeight,pad:s.hasAttribute('data-pd-keep')?'spacer':s.style.paddingBottom}}"""
# buttons in record rows that share a column with the floating button (it can be level with any of them while scrolling)
ROWS="""()=>{const f=document.getElementById('pd-fab').getBoundingClientRect();return [...document.querySelectorAll('#screen .entry>.entry-end button')].filter(b=>b.matches('[data-action=editHealth]')||b.closest('.observation-history')).map(b=>[b.dataset.action,b.getBoundingClientRect()]).filter(([,r])=>r.width).map(([a,r])=>({a,gap:Math.round(f.left-r.right),left:Math.round(r.left),h:Math.round(r.height)}))}"""
HIT="""()=>{const f=document.getElementById('pd-fab').getBoundingClientRect(),z=document.getElementById('screen').getBoundingClientRect();return [...document.querySelectorAll('#screen button')].filter(b=>{const q=b.getBoundingClientRect();return q.width&&q.bottom>z.top&&q.top<z.bottom&&q.right>f.left&&q.left<f.right&&q.bottom>f.top&&q.top<f.bottom}).map(b=>b.textContent.trim().slice(0,14))}"""
engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=td));Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        b=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        for w in (390,320):
            ctx=b.new_context(viewport={'width':w,'height':844},timezone_id='Asia/Taipei');page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
            page.clock.install(time='2026-12-23T09:00:10+08:00');page.goto(f'http://127.0.0.1:{srv.server_port}/index.html');page.wait_for_selector('#screen')
            page.evaluate("handleAction('addPet')");page.locator('form[data-form=pet] [name=name]').fill('假狗');page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===1")
            page.evaluate(SEED);settle=lambda ms=900:page.clock.run_for(ms);settle()
            page.evaluate("window.__n=0;{const r=render;render=function(...a){__n++;return r.apply(this,a)}}")
            for scale in (100,135):
                for lang in ('zh','en'):
                    L=f'{engine} {w} {scale}% {lang}'
                    page.evaluate(f"r29Write({{...r29Now(),size:'{"std" if scale==100 else "custom"}',sizePct:{scale}}});r29Apply();localStorage.setItem('pawdays-locale:'+appearanceScope(),'{lang}');render()");settle()
                    if page.get_attribute('[data-r28-fold]','aria-expanded')!='true':page.locator('[data-r28-fold]').click();settle()
                    ok(page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--r29-zoom').trim()||'1'")==str(scale/100 if scale!=100 else 1),f'{L}: the text size is really applied')
                    rows=page.evaluate(ROWS)
                    ok({r['a'] for r in rows}>={'editHealth','editObservation','observationQuickRepeat'} and all(r['gap']>=4 for r in rows),f'{L}: record-row buttons stay clear of 「＋記一筆」 {rows[:4]}')
                    ok(all(r['left']>=0 and r['h']>=44 for r in rows),f'{L}: those buttons keep their size and stay on screen')
                    ok(page.evaluate("document.documentElement.scrollWidth<=innerWidth&&document.getElementById('screen').scrollWidth<=document.getElementById('screen').clientWidth"),f'{L}: no sideways scroll')
                    for where,y in (('end','s.scrollHeight'),('middle','Math.round(s.scrollHeight/2)')):
                        page.evaluate(f"()=>{{const s=document.getElementById('screen');s.scrollTop={y};__n=0;window.__min=1e9;s.onscroll=()=>{{__min=Math.min(__min,s.scrollTop)}}}}");page.clock.run_for(100);a=page.evaluate(POS)
                        page.clock.fast_forward(61000);page.clock.fast_forward(31000);page.wait_for_timeout(60);settle();z=page.evaluate(POS);page.evaluate("document.getElementById('screen').onscroll=null")
                        ok(page.evaluate('__n')>=1,f'{L} {where}: the minute refresh redrew the page')
                        ok(abs(a['top']-z['top'])<=1 and page.evaluate('__min')>=a['top']-1,f'{L} {where}: the page stays where it was {a} {z}')
                        ok(z['pad']=='' and z['h']==a['h'],f'{L} {where}: no spare room is left behind {a} {z}')
                        if where=='end':ok(z['left']<=1 and not page.evaluate(HIT),f'{L}: still at the end with nothing under 「＋記一筆」 {z} {page.evaluate(HIT)}')
            # right after a redraw the page must not reach past its real end: whatever is brought into view then would jump once the spare room goes away, and a tap on it would miss
            page.evaluate("()=>{const s=document.getElementById('screen');s.scrollTop=Math.round(s.scrollHeight/2)}");settle();a=page.evaluate(POS)
            page.evaluate("()=>{render();const s=document.getElementById('screen');window.__early=null;setTimeout(()=>{s.scrollTop=s.scrollHeight;__early=[s.hasAttribute('data-pd-keep'),s.scrollTop]},40)}");page.clock.run_for(45);early=page.evaluate('__early');settle();z=page.evaluate(POS)
            ok(early[0] and abs(early[1]-z['top'])<=1 and z['left']<=1,f'{engine} {w}: no blank to scroll into right after a redraw {early} {z}')
            # a page that really gets shorter ends at its new end, with no blank left
            page.evaluate("()=>{const s=document.getElementById('screen');s.scrollTop=s.scrollHeight;meta.state.health_observations=meta.state.health_observations.slice(0,1);render()}");settle();z=page.evaluate(POS)
            ok(z['pad']=='' and z['left']<=1,f'{engine} {w}: after records go away the page ends at its new end {z}')
            # another tab, or a code scroll after the redraw, is not pulled back
            page.evaluate("()=>{const s=document.getElementById('screen');s.scrollTop=600;render();s.scrollTop=100}");settle();ok(page.evaluate(POS)['top']==100,f'{engine} {w}: a scroll made right after a redraw wins')
            page.evaluate("()=>{document.getElementById('screen').scrollTop=600}");page.locator('.tabbar [data-tab=fund]').click();settle();z=page.evaluate(POS);ok(z['top']==0 and z['pad']=='',f'{engine} {w}: a new tab starts at its top {z}')
            ok(not errs,f'{engine} {w}: no page errors {errs}');ctx.close()
        b.close()
    srv.shutdown()
if bad: raise SystemExit(f'FAIL health scroll and FAB ({engine}): {len(bad)} failed, {passed} passed')
print(f'PASS health scroll and FAB ({engine}): {passed}')
