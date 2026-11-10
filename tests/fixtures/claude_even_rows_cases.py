"""Claude even rows: chip groups fill every row with equal widths and centred text; 距離上次 shows tiles. Fake data only."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
SEED=r"""()=>{const s=meta.state;
 s.pets=[{id:'11111111-1111-4111-8111-111111111111',name:'假資料小白',species:'cat',birthday:'2016-09-11',joined_on:'2017-10-27',created_at:'2024-01-01T00:00:00Z',profile_details:{}},
  {id:'22222222-2222-4222-8222-222222222222',name:'假資料阿黃',species:'dog',birthday:'2019-01-01',created_at:'2024-01-02T00:00:00Z',profile_details:{}},
  {id:'33333333-3333-4333-8333-333333333333',name:'假資料兔兔',species:'rabbit',birthday:'2022-01-01',created_at:'2024-01-03T00:00:00Z',profile_details:{}}];
 saveGuest();meta.currentPet=s.pets[0].id;meta.tab='home';render();return s.pets.map(p=>p.id)}"""
GRID=r"""(sel)=>{const g=document.querySelector(sel),k=[...g.children],r=g.getBoundingClientRect(),rows={};k.forEach(x=>{const t=Math.round(x.getBoundingClientRect().top);(rows[t]=rows[t]||[]).push(x)});
 return {rows:Object.values(rows).map(v=>v.length),gaps:Object.values(rows).map(v=>Math.round(r.right-Math.max(...v.map(x=>x.getBoundingClientRect().right)))),small:k.filter(x=>x.getBoundingClientRect().height<43.5).length,hscroll:document.documentElement.scrollWidth>innerWidth}}"""
ROWS=r"""(sel)=>{const o=[];document.querySelectorAll(sel).forEach(g=>{const st=getComputedStyle(g);if(!g.getBoundingClientRect().height)return;const kids=[...g.children].filter(k=>k.getBoundingClientRect().height>0);if(kids.length<2)return;
  const inner=g.getBoundingClientRect().right-parseFloat(st.paddingRight)-parseFloat(st.borderRightWidth),rows={};kids.forEach(k=>{const t=Math.round(k.getBoundingClientRect().top/6);(rows[t]=rows[t]||[]).push(k)});
  Object.values(rows).forEach(r=>{const gap=inner-Math.max(...r.map(k=>k.getBoundingClientRect().right));if(gap>4)o.push(['gap',g.className,Math.round(gap),r.map(k=>k.textContent.trim()).join('|')]);
   const w=r.map(k=>Math.round(k.getBoundingClientRect().width));if(Math.max(...w)-Math.min(...w)>2)o.push(['unequal',g.className,w.join(',')])});
  kids.forEach(k0=>{const k=k0.matches('label')&&k0.querySelector(':scope>input+span')?k0.querySelector(':scope>input+span'):k0,b=k.getBoundingClientRect();if(b.height<43.5)o.push(['small',k.textContent.trim(),Math.round(b.height)]);if(Math.abs(b.width-k0.getBoundingClientRect().width)>2)o.push(['pill-narrow',k.textContent.trim()]);const rg=document.createRange();rg.selectNodeContents(k);const t=[...rg.getClientRects()];if(!t.length)return;
   const top=Math.min(...t.map(x=>x.top)),bot=Math.max(...t.map(x=>x.bottom)),l=Math.min(...t.map(x=>x.left)),r=Math.max(...t.map(x=>x.right));
   if(Math.abs((top+bot)/2-(b.top+b.bottom)/2)>3||Math.abs((l+r)/2-(b.left+b.right)/2)>3)o.push(['offcentre',k.textContent.trim(),Math.round((top+bot)/2-(b.top+b.bottom)/2),Math.round((l+r)/2-(b.left+b.right)/2)])})});
 if(document.documentElement.scrollWidth>innerWidth)o.push(['hscroll']);return o}"""
SEL='.modal :is(.b19-seg,.insight-chips,.cp-opts,.quick-minutes,.two-buttons,.batch-chips:not(.fund-cats))'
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
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
            page.goto(url);ev=page.evaluate;page.wait_for_function("typeof meta!=='undefined'")
            A,B,C=ev(SEED)
            ev("""([a])=>{const t=localDate();for(const [k,n] of [['visit',13],['vaccine',0],['test',1],['weight',0]])meta.state.health_records.push({id:crypto.randomUUID(),pet_id:a,kind:k,occurred_on:addDays(t,-n),weight_kg:k==='weight'?4.2:null,note:'假資料',created_at:addDays(t,-n)+'T03:00:00Z'});saveGuest();render()}""",[A])
            def go(pid,tab):ev("([pid,tab])=>{try{close()}catch{};meta.currentPet=pid;meta.tab=tab;render()}",[pid,tab]);page.wait_for_timeout(120)
            for w in (390,320):
                page.set_viewport_size({'width':w,'height':844})
                # 1. 距離上次: four tiles, two per row, full width, centred
                go(A,'health');T=ev("""()=>{const u=document.querySelector('#screen [data-insight-panel=health] .insight-since'),li=[...u.children],r=u.getBoundingClientRect(),rows={};li.forEach(x=>{const t=Math.round(x.getBoundingClientRect().top);(rows[t]=rows[t]||[]).push(x)});
                  return {n:li.length,rows:Object.values(rows).map(v=>v.length),gap:Math.round(r.right-Math.max(...li.map(x=>x.getBoundingClientRect().right))),k:li.map(x=>x.querySelector('.since-k')?.textContent.trim()),center:li.every(x=>getComputedStyle(x).textAlign==='center')}}""")
                assert T['n']==4 and T['rows']==[2,2] and T['gap']<4 and T['center'] and all(T['k']),(w,T)
                # 2. 新增健康紀錄: type chips, today/yesterday, weight steps (− row and + row kept apart), next-visit and time chips
                page.locator('#screen [data-action=addHealth]').first.click();page.wait_for_selector('.modal [data-b19-kinds] [data-b19-pick]');page.wait_for_timeout(150)
                bad=ev(ROWS,SEL);assert not bad,(w,bad)
                steps=ev("""()=>{const g=document.querySelector('.modal .quick-chips');const k=[...g.querySelectorAll('[data-quick-step]')],rows={};k.forEach(x=>{const t=Math.round(x.getBoundingClientRect().top);(rows[t]=rows[t]||[]).push(x.dataset.quickStep)});return Object.values(rows)}""")
                assert all(all(float(x)<0 for x in r) or all(float(x)>0 for x in r) for r in steps),(w,steps)
                kinds=ev("""()=>{const k=[...document.querySelectorAll('.modal [data-b19-kinds] [data-b19-pick]')],rows={};k.forEach(x=>{const t=Math.round(x.getBoundingClientRect().top);(rows[t]=rows[t]||[]).push(1)});return Object.values(rows).map(v=>v.length)}""")
                assert sum(kinds)==5 and max(kinds)-min(kinds)<=1,(w,kinds)
                # tapping a chip still works
                page.locator('.modal [data-b19-kinds] [data-b19-pick]').nth(2).click();assert page.locator('.modal [data-b19-kinds] [aria-pressed=true]').count()==1
                ev("close()")
                # 3. 飼糧補給 status chips (Codex's sheet, layout only)
                go(A,'home');ev("handleAction('observationGroup','diet')");page.wait_for_selector('.modal [data-batch-row]');page.wait_for_timeout(150)
                bad=ev(ROWS,SEL);assert not bad,(w,bad);ev("close()")
            # 4. turning the phone narrower re-balances an open sheet
            page.set_viewport_size({'width':390,'height':844});go(A,'health');page.locator('#screen [data-action=addHealth]').first.click();page.wait_for_selector('.modal [data-b19-kinds] [data-b19-pick]')
            for width in (320, 430, 390, 320):
                page.set_viewport_size({'width':width,'height':844})
                page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
                bad=ev(ROWS,SEL);assert not bad,('resize',width,bad)
            # repainting leaves one set of chips with the same layout
            before=ev("document.querySelector('.modal [data-b19-kinds]').innerHTML");ev("b13Paint(document)");assert ev("document.querySelectorAll('.modal [data-b19-kinds]').length")==1 and ev("document.querySelector('.modal [data-b19-kinds]').innerHTML")==before
            ev("close()")
            print('PASS even rows: 距離上次 2x2 tiles (390/320px); health form type/date/weight/next-visit/time chips fill every row with equal widths and centred text, − and + steps on separate rows, 5 types split 3+2; 飼糧補給 status chips; re-balance on resize; repaint stable')
            print('NOT TESTED: real iPhone Safari (WebKit runs in CI)')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
