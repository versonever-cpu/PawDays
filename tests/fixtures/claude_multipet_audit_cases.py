"""Claude multi-pet audit: touch sizes, equal-width rows and rainbow-pet wording across several fake pets.
Fake data only. Pets: a cat with records, a dog without a birthday, a rainbow (memorial) cat, a USD dog and an empty pet."""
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
SEED=r"""()=>{const s=meta.state,t=localDate(),d=n=>addDays(t,-n);
 const P=[{id:'11111111-1111-4111-8111-111111111111',name:'假資料小白',species:'cat',sex:'female',birthday:'2018-03-01',joined_on:'2018-05-01',created_at:'2024-01-01T00:00:00Z',profile_details:{}},
  {id:'22222222-2222-4222-8222-222222222222',name:'假資料阿黃',species:'dog',joined_on:'2020-01-01',created_at:'2024-01-02T00:00:00Z',profile_details:{}},
  {id:'33333333-3333-4333-8333-333333333333',name:'假資料彩虹小花',species:'cat',sex:'male',birthday:'2010-04-04',joined_on:'2010-06-01',created_at:'2024-01-03T00:00:00Z',profile_details:{stopped_on:d(120),memorial_words:'謝謝你'}},
  {id:'44444444-4444-4444-8444-444444444444',name:'假資料Lucky',species:'dog',created_at:'2024-01-04T00:00:00Z',profile_details:{currency:'USD'}},
  {id:'55555555-5555-4555-8555-555555555555',name:'假資料新來的',species:'other',created_at:'2024-01-05T00:00:00Z',profile_details:{}}];
 s.pets=P;let k=0;const id=()=>'aaaaaaaa-0000-4000-8000-'+String(++k).padStart(12,'0');
 for(const [pid,off] of [[P[0].id,0],[P[1].id,0],[P[2].id,125],[P[3].id,0]]){
  for(let i=0;i<5;i++)s.health_records.push({id:id(),pet_id:pid,kind:['visit','weight','vaccine','weight','test'][i],occurred_on:d(off+i*20),weight_kg:i%2?4+i/10:null,note:'假健康 '+i,created_at:d(off+i*20)+'T03:00:00Z'});
  for(let i=0;i<4;i++)s.walk_sessions.push({id:id(),pet_id:pid,started_at:d(off+i*3)+'T01:00:00Z',ended_at:d(off+i*3)+'T01:30:00Z',duration_seconds:1200+i*300,activity_type:i%2?'play':'walk',created_at:d(off+i*3)+'T01:30:00Z'})}
 saveGuest();meta.currentPet=P[0].id;meta.tab='home';render();return P.map(p=>p.id)}"""
# Rows of two or more buttons must fill their row (no empty strip on the right); every control is at least 44px to tap.
CHECK=r"""()=>{const root=document.querySelector('.modal')||document.getElementById('screen'),o=[],vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
 for(const b of root.querySelectorAll('button,input:not([type=hidden]),select,textarea')){if(!vis(b)||b.closest('.tabbar')||b.getAttribute('aria-hidden')==='true')continue;
  let h=b.getBoundingClientRect().height;if(b.matches('input[type=checkbox],input[type=radio]')){const l=b.closest('label');if(l)h=l.getBoundingClientRect().height}
  if(h<43.5)o.push('small '+(b.name||b.textContent.trim().slice(0,20))+' '+Math.round(h))}
 const seen=new Set();for(const b of root.querySelectorAll('button')){const p=b.parentElement;if(!p||seen.has(p)||!vis(p))continue;seen.add(p);const kids=[...p.children].filter(vis);
  if(kids.length<2||!kids.every(k=>k.matches('button,.chip-button')))continue;const cs=getComputedStyle(p),inner=p.getBoundingClientRect().right-parseFloat(cs.paddingRight)-parseFloat(cs.borderRightWidth);
  const top=kids[0].getBoundingClientRect().top,row=kids.filter(k=>Math.abs(k.getBoundingClientRect().top-top)<6),gap=inner-Math.max(...row.map(k=>k.getBoundingClientRect().right));
  if(gap>24)o.push('gap '+(p.className||p.tagName)+' '+Math.round(gap))}
 if(document.documentElement.scrollWidth>innerWidth)o.push('hscroll');return o}"""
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
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.dismiss())
            page.goto(url);ev=page.evaluate;page.wait_for_function("typeof meta!=='undefined'")
            A,B,C,D,E=ev(SEED)
            def go(pid,tab,act=None,i=None,click=None):
                ev("([pid,tab])=>{try{close()}catch{};meta.currentPet=pid;meta.tab=tab;render()}",[pid,tab]);page.wait_for_timeout(80)
                if act:ev("([a,i])=>{const r=handleAction(a,i||undefined);return r&&r.catch?r.catch(()=>0):0}",[act,i]);page.wait_for_selector('.modal')
                if click:page.locator(f'.modal [data-action={click}]').first.click();page.wait_for_timeout(120)
            SHEETS=[('home','addRoutine',None,None),('home','dailyReminder',None,None),('home','trackerSettings',None,None),('diary','anniversarySettings','birthday',None),
                    ('health','vetQuestions',None,None),('health','supplyOpen',None,'supplyAdd'),('walk','insightGoal',None,None),('home','observationGroup','diet',None),('health',None,None,None)]
            for width in (390,320):
                page.set_viewport_size({'width':width,'height':844})
                for pid in (A,B,D):
                    for tab,act,i,click in SHEETS:
                        if pid!=A and act in ('supplyOpen','anniversarySettings'):continue
                        go(pid,tab,act,i,click);bad=ev(CHECK);assert not bad,(width,pid[:2],tab,act,bad)
            # Odd chip counts may split across balanced rows. Check the layout rather than the row count.
            go(A,'health','vetQuestions')
            widths=ev("""()=>{
              const group=document.querySelector('.modal [data-vq-suggest]');
              const bounds=group.getBoundingClientRect(),style=getComputedStyle(group),rows=new Map();
              const left=bounds.left+parseFloat(style.paddingLeft)+parseFloat(style.borderLeftWidth);
              const right=bounds.right-parseFloat(style.paddingRight)-parseFloat(style.borderRightWidth);
              for(const button of group.querySelectorAll('button')){
                const rect=button.getBoundingClientRect(),line=Math.round(rect.top);
                if(!rows.has(line))rows.set(line,[]);
                rows.get(line).push(rect);
              }
              return [...rows.values()].map(line=>[
                Math.abs(line[0].left-left),Math.abs(line.at(-1).right-right),
                Math.max(...line.map(rect=>rect.width))-Math.min(...line.map(rect=>rect.width))
              ]);
            }""")
            assert widths and all(max(row)<=4 for row in widths),widths
            # rainbow pet: totals instead of "last 7 days", no "today's count" on the health page
            go(C,'walk');g=page.locator('#screen [data-m27-walk]').inner_text();assert '4 次' in g and '一起活動的全部紀錄' in g and '最近 7 天' not in g,g
            assert '在紀念模式中' in page.locator('#screen').inner_text()
            go(C,'health');o=page.locator('#screen [data-m27-obs]').inner_text();assert '今天已有填報' not in o and '今日尚未記錄' not in o and '想補記以前的觀察' in o,o
            ev("render()");assert page.locator('#screen [data-m27-obs] .caption:has-text(\"想補記\")').count()==1
            for pid in (A,B,E):
                go(pid,'walk');assert page.locator('#screen [data-m27-walk]').count()==0 and '最近 7 天' in page.locator('#screen').inner_text()
                go(pid,'health');assert page.locator('#screen [data-m27-obs]').count()==0
            # date fields refuse dates before 1990, like the rest of the app (native min and on submit)
            REJECT=r"""async ([sel,name,val])=>{const f=document.querySelector(sel);f.elements[name].value=val;const native=f.elements[name].checkValidity();const before=JSON.stringify(meta.state)+localStorage.length;let msg='';try{await handleSubmit(f)}catch(e){msg=String(e.message)}return [native,msg,JSON.stringify(meta.state)+localStorage.length===before]}"""
            go(A,'health','supplyOpen',None,'supplyAdd');page.locator('.modal form[data-form=supply] [name=name]').fill('假資料飼料')
            n,msg,same=ev(REJECT,['.modal form[data-form=supply]','opened_on','1900-01-01']);assert not n and '1990' in msg and same,(n,msg,same)
            wid=ev(f"meta.state.walk_sessions.find(x=>x.pet_id==='{A}').id");go(A,'walk','activityEdit',wid)
            n,msg,same=ev(REJECT,['.modal form[data-form=activityEdit]','occurred_on','1900-01-01']);assert not n and msg and same,(n,msg,same)
            # English
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');0");go(C,'walk');assert 'Everything you did together' in page.locator('#screen [data-m27-walk]').inner_text()
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS multi-pet audit: 44px switches and checkbox rows, equal-width chip and button rows (390/320px, three pets), odd chip counts fill every row, rainbow-pet walk totals and health wording, other pets unchanged, pre-1990 dates refused in supply and activity edit, English')
            print('NOT TESTED: real iPhone, cloud accounts and WebKit locally (CI)')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
