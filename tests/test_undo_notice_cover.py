#!/usr/bin/env python3
"""The floating undo notice (after 再記, a quick weight …) never lies over a button of the page, and its undo button can be tapped.
Fake data, guest mode, blank config, every outside request refused. PAWDAYS_ROOT picks another checkout; PAWDAYS_BROWSER=webkit runs WebKit."""
import functools,http.server,json,os,pathlib,shutil,sys,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(os.environ.get('PAWDAYS_ROOT') or pathlib.Path(__file__).resolve().parents[1]);ENG=os.environ.get('PAWDAYS_BROWSER','chromium')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE=f'http://127.0.0.1:{srv.server_address[1]}/';fails=[];passed=0
APP=(ROOT/'app.js').read_text(encoding='utf-8')+'\nwindow.__qa={meta,render,saveGuest,currentPet,localDate,addDays,pdSnack,PD_SNACK_SEEN,handleAction};'
def ok(c,m):
    global passed
    if c:passed+=1
    else:fails.append(m);print('FAIL',m,flush=True)
def route(r):
    u=r.request.url;f=u.split('?')[0]
    if u.startswith(('blob:','data:')):return r.continue_()
    if not u.startswith(BASE):return r.abort()
    if f.endswith('/config.js'):return r.fulfill(body='window.PAWDAYS_CONFIG={};',content_type='text/javascript')
    if f.endswith('/app.js'):return r.fulfill(body=APP,content_type='text/javascript')
    r.continue_()
# two pets with the same kind of records; the second one must never change
SEED="""()=>{const {meta,render,saveGuest,currentPet,localDate,addDays}=__qa,p=currentPet(),q={...structuredClone(p),id:'pet-two',name:'假貓'};meta.state.pets.push(q);
 for(const x of [p,q])for(let i=0;i<8;i++){const d=addDays(localDate(),-i),t=new Date(d+'T00:10:00').toISOString();meta.state.health_observations.push({id:x.id+i,pet_id:x.id,kind:'water',status:'usual',occurred_at:t,occurred_on:d,utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t,updated_at:t,withdrawn_at:null})}
 saveGuest();meta.tab='health';render()}"""
# scrolls the whole page and reports every control whose visible part is under the notice, controls that can never be scrolled fully into view,
# the room left for the page, and whether undo takes a tap
PROBE="""()=>{const s=document.getElementById('screen'),box=s.querySelector(':scope>.pd-snack');if(!box)return {none:true};const notes=[...box.children].map(n=>n.getBoundingClientRect()),z=s.getBoundingClientRect(),y0=s.scrollTop,covered=new Set(),seen=new Set(),shown=new Set();
 const ctl=[...s.querySelectorAll('button,a[href],input,select,textarea,summary')].filter(b=>!box.contains(b));
 for(let y=0,end=s.scrollHeight-s.clientHeight;;y=Math.min(y+12,end)){s.scrollTop=y;for(const b of ctl){const r=b.getBoundingClientRect(),t=Math.max(r.top,z.top),m=Math.min(r.bottom,z.bottom);if(!r.width||m<=t)continue;
   if(notes.some(n=>r.left<n.right-1&&r.right>n.left+1&&t<n.bottom-1&&m>n.top+1))covered.add(b.dataset.action||b.tagName);shown.add(b);if(r.top>=z.top-1&&r.bottom<=z.bottom+1||r.height>z.height-12)seen.add(b)}if(y>=end)break}
 const undo=[...box.querySelectorAll('button')].map(b=>{const r=b.getBoundingClientRect();return r.height>=44&&[.2,.5,.8].every(i=>[.2,.5,.8].every(j=>b.contains(document.elementFromPoint(r.left+r.width*i,r.top+r.height*j))))});
 const out={covered:[...covered],undo,room:Math.round(z.height),unreachable:[...shown].filter(b=>!seen.has(b)).map(b=>b.dataset.action||b.tagName),sideways:s.scrollWidth>s.clientWidth};s.scrollTop=y0;return out}"""
good=lambda m:not m.get('none') and not m['covered'] and all(m['undo']) and m['undo'] and m['room']>=150 and not m['unreachable'] and not m['sideways']
SHRINK="()=>{for(const k of __qa.PD_SNACK_SEEN.keys())__qa.PD_SNACK_SEEN.set(k,Date.now()-7000);__qa.pdSnack()}"
ROWS="id=>__qa.meta.state.health_observations.filter(r=>r.pet_id===id&&!r.withdrawn_at)"
def css(p,t):p.evaluate("t=>{document.getElementById('qa-css')?.remove();if(t){const e=document.createElement('style');e.id='qa-css';e.textContent=t;document.head.append(e)}}",t)
with sync_playwright() as pw:
    b=pw.webkit.launch() if ENG=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    for w,h in ((390,844),(375,667),(320,568)):
        for lang in ('zh-TW','en'):
            L=f'{ENG} {w} {lang}';errs=[];c=b.new_context(viewport={'width':w,'height':h},locale='zh-TW',timezone_id='Asia/Taipei',service_workers='block');c.route('**/*',route);p=c.new_page();p.set_default_timeout(20000);p.on('pageerror',lambda e:errs.append(str(e)[:200]))
            p.goto(BASE+'index.html');p.evaluate("l=>localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),l)",lang);p.goto('about:blank');p.goto(BASE+'index.html');p.wait_for_selector('.tabbar button')
            p.locator('#screen [data-action=addPet]').first.click();p.locator('.modal [name=name]').fill('假狗');p.locator('.modal form').evaluate('f=>f.requestSubmit()');p.wait_for_function("__qa.meta.state.pets.length===1")
            p.wait_for_timeout(300);p.evaluate(SEED);p.wait_for_timeout(500);pet=p.evaluate("__qa.currentPet().id");two=json.dumps(p.evaluate(ROWS,'pet-two'));before=p.evaluate(ROWS,pet);gap=lambda:p.evaluate("getComputedStyle(document.getElementById('screen')).marginBottom")
            ok(gap()=='0px',f'{L}: no notice, no gap ({gap()})')
            fold=p.locator('[data-r28-fold]').first
            if fold.get_attribute('aria-expanded')!='true':fold.click();p.wait_for_timeout(300)
            again=p.locator('#screen [data-action=observationQuickRepeat]').nth(2);again.scroll_into_view_if_needed();again.click();p.locator('.pd-snack [data-action=observationUndo]').wait_for();p.wait_for_timeout(400)
            after=p.evaluate(ROWS,pet);ok(len(after)==len(before)+1,f'{L}: 再記 adds one record')
            m=p.evaluate(PROBE);ok(good(m),f'{L}: full notice covers no control and undo takes taps {m}')
            # the check must notice both kinds of breakage
            css(p,'html:not(#x) body #screen#screen{margin-bottom:0!important}');m=p.evaluate(PROBE);ok(bool(m['covered']),f'{L}: counterexample, page running under the notice, is reported {m}')
            css(p,'#screen>.pd-snack button{pointer-events:none!important}');m=p.evaluate(PROBE);ok(not all(m['undo']),f'{L}: counterexample, undo that takes no taps, is reported {m}');css(p,'')
            p.evaluate(SHRINK);p.wait_for_timeout(100);ok(p.locator('.pd-snack-min').count()==1,f'{L}: the notice shrinks');m=p.evaluate(PROBE);ok(good(m),f'{L}: small undo chip covers no control {m}')
            # a weight saved on top of it: two notices at once
            p.evaluate("__qa.handleAction('quickWeight')");p.locator('.modal [name=weight_value]').fill('4.2');p.locator('.modal form[data-form=quickWeight] button[type=submit]').click();p.locator('.pd-snack [data-action=weightUndo]').wait_for();p.wait_for_timeout(400)
            m=p.evaluate(PROBE);ok(good(m) and len(m['undo'])==2,f'{L}: two notices cover no control {m}')
            p.locator('.tabbar [data-tab=home]').click();p.wait_for_timeout(400);m=p.evaluate(PROBE);ok(good(m),f'{L}: on the home page neither {m}')
            p.locator('.pd-snack [data-action=weightUndo]').click();p.locator('.pd-snack [data-action=weightUndo]').wait_for(state='detached')
            p.locator('.tabbar [data-tab=health]').click();p.wait_for_timeout(300);p.locator('.pd-snack [data-action=observationUndo]').click();p.locator('.pd-snack').wait_for(state='detached');p.wait_for_timeout(200)
            ok(p.evaluate(ROWS,pet)==before,f'{L}: undo takes back exactly the new record');ok(json.dumps(p.evaluate(ROWS,'pet-two'))==two,f'{L}: the other pet is untouched')
            ok(gap()=='0px',f'{L}: the page gets its full height back ({gap()})');ok(not errs,f'{L}: no page errors {errs}');c.close()
    b.close()
print(f'Undo notice cover ({ENG}):',f'FAIL {len(fails)}, {passed} passed' if fails else f'PASS {passed}');sys.exit(1 if fails else 0)
