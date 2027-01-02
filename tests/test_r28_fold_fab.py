from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(c,msg):
    global passed
    assert c,'FAIL '+str(msg)
    passed+=1
VIS="""(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&!e.closest('[hidden]')})"""
def serve(t):
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    return srv,f'http://127.0.0.1:{srv.server_port}/index.html'
def launch(pw,engine):
    return pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
def no_overflow(page):
    return page.evaluate("document.documentElement.scrollWidth<=innerWidth")
def set_english(page,url):
    page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')");page.goto(url)
engine=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
SEED="""()=>{const p=currentPet();for(let i=0;i<8;i++){const d=addDays(localDate(),-i),t=new Date(d+'T08:00:00').toISOString();meta.state.health_observations.push({id:'o'+i,pet_id:p.id,kind:'water',status:'usual',occurred_at:t,occurred_on:d,utc_offset_minutes:-new Date().getTimezoneOffset(),amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1,recorded_by:null,created_at:t,updated_at:t})}saveGuest();meta.tab='health';render()}"""
# Scrolling down hides 「＋記一筆」, so go past the spot and come back up: it must be showing, at its resting place, level with the button.
# At text sizes above standard the page ends above 「＋記一筆」, so the lowest the fold button can be seen is the end of the page.
ROW="(document.getElementById('screen').getBoundingClientRect().bottom<=document.getElementById('pd-fab').getBoundingClientRect().top)"
FOLD_Y="document.querySelector('[data-r28-fold]').getBoundingClientRect().bottom-Math.min(document.querySelector('.tabbar').getBoundingClientRect().top-16,document.getElementById('screen').getBoundingClientRect().bottom-2)"
ALIGN="(d)=>{const s=document.getElementById('screen');s.scrollTop+="+FOLD_Y+"+d}"
FAB_SHOWN="(()=>{const q=document.getElementById('pd-fab').getBoundingClientRect(),e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return !!e&&!!e.closest('#pd-fab')})()"
MEASURE="""(()=>{const f=document.querySelector('[data-r28-fold]'),fab=document.getElementById('pd-fab').getBoundingClientRect(),b=f.getBoundingClientRect();const hit=b.right>fab.left&&b.left<fab.right&&b.bottom>fab.top&&b.top<fab.bottom;const vert=b.bottom>fab.top&&b.top<fab.bottom;const e=document.elementFromPoint(b.right-4,b.top+b.height/2);return {hit,vert,clear:fab.left-b.right,topAtRightEdge:e===f||f.contains(e),text:f.textContent}})()"""
with tempfile.TemporaryDirectory() as td:
    srv,url=serve(Path(td))
    with sync_playwright() as pw:
        b=launch(pw,engine)
        for w in (390,320):
            ctx=b.new_context(viewport={'width':w,'height':844});page=ctx.new_page();page.goto(url);page.wait_for_selector('#screen')
            page.evaluate("handleAction('addPet')");page.locator('form[data-form=pet] [name=name]').fill('假狗');page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===1")
            page.evaluate(SEED);page.wait_for_timeout(400);level=0
            for scale in (100,125,135):
                for lang in ('zh','en'):
                    L=f'{engine} {w} {scale}% {lang}'
                    page.evaluate(f"r29Write({{...r29Now(),size:'{"std" if scale==100 else "custom"}',sizePct:{scale}}});r29Apply();localStorage.setItem('pawdays-locale:'+appearanceScope(),'{lang}');render()");page.wait_for_timeout(300)
                    ok(page.locator('[data-r28-fold]').count()==1,f'{L}: health history shows the fold button')
                    if page.get_attribute('[data-r28-fold]','aria-expanded')!='true':page.locator('[data-r28-fold]').click();page.wait_for_timeout(200)
                    ok(page.get_attribute('[data-r28-fold]','aria-expanded')=='true',f'{L}: fold button is open (shows ▲ fold back)')
                    page.evaluate(ALIGN,120);page.wait_for_timeout(120);page.evaluate(ALIGN,0);page.wait_for_timeout(350)
                    r=page.evaluate(MEASURE);row=page.evaluate(ROW)
                    ok(row==(scale>100),f'{L}: 「＋記一筆」 has its own row only when the text is larger than standard')
                    ok(page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--r29-zoom').trim()||'1'")==str(scale/100 if scale!=100 else 1),f'{L}: the text size is really applied')
                    ok(r['vert']!=row and page.evaluate(FAB_SHOWN),f'{L}: 「＋記一筆」 is showing, level with the fold button (or in its own row below it) {r}')
                    level+=r['vert'] or row
                    ok(not r['hit'] and r['clear']>=4,f'{L}: 「＋記一筆」 does not cover 「{r["text"]}」 {r}')
                    ok(r['topAtRightEdge'],f'{L}: the fold button right edge takes the tap, not the FAB {r}')
                    ok(no_overflow(page),f'{L}: no horizontal scroll')
            ok(level==6,f'{engine} {w}: the fold button was level with 「＋記一筆」, or right above its row, in every case ({level}/6)')
            page.locator('[data-r28-fold]').click();page.wait_for_timeout(200)
            ok(page.get_attribute('[data-r28-fold]','aria-expanded')=='false',f'{engine} {w}: tapping fold still folds the list')
            ctx.close()
        b.close()
    srv.shutdown()
print(f'r28 fold vs FAB passed ({engine}): {passed}')
