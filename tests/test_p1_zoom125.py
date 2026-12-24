"""#208 P1-1b at 125% (2026-12-24, Fluffy board #7852): with the whole page enlarged 125% the medicine name next to the
cleared ✏️ fell to about 88px (threshold 130px) at 390 and 320 wide, in Chinese and English. Two ways of enlarging are
checked separately: CSS zoom 1.25 on the page, and page-zoom emulation (viewport W/1.25 CSS px at device scale 1.25,
which is how a 125% browser zoom lays out). A real browser zoom control is not driven here: NOT_RUN.
Also at 100%: nothing that passed before regresses. Two fake pets; Chromium or Safari WebKit (PAWDAYS_BROWSER=webkit)."""
import os,sys,shutil,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1];R=lambda f:(ROOT/f).read_text(encoding='utf-8')
ENG='webkit' if os.environ.get('PAWDAYS_BROWSER')=='webkit' else 'chromium'
bad=[];passed=0
def ok(c,msg):
    global passed
    if c:passed+=1
    else:bad.append(msg);print('FAIL',msg)
STUB="()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}"
SEED="""()=>{const at=new Date().toISOString();meta.state.pets=[{id:'p1',name:'假一號',species:'dog',joined_on:'2025-01-01',created_at:at},{id:'p2',name:'假二號',species:'cat',joined_on:'2025-01-01',created_at:at}];
meta.state.medications=[{id:'m1',pet_id:'p1',name:'假藥一號',instructions:'',reminder_time:'08:00',active:true,created_at:at},{id:'m2',pet_id:'p2',name:'假藥二號',instructions:'',reminder_time:'09:00',active:true,created_at:at}];saveGuest();render()}"""
ROW="""()=>[...document.querySelectorAll('#screen .entry.medicate')].map(e=>{const z=parseFloat(getComputedStyle(document.documentElement).zoom)||1;
 const t=e.querySelector('.entry-text').getBoundingClientRect(),ed=e.querySelector('button.pd-edit'),er=ed.getBoundingClientRect(),r=e.getBoundingClientRect();
 const bs=[...e.querySelectorAll('button')].filter(b=>b.offsetWidth).map(b=>b.getBoundingClientRect());
 const f=document.getElementById('pd-fab'),fr=f&&getComputedStyle(f).display!=='none'?f.getBoundingClientRect():null;
 ed.scrollIntoView({block:'center'});const q=ed.getBoundingClientRect(),hit=ed.contains(document.elementFromPoint(q.left+q.width/2,q.top+q.height/2));
 const fq=fr&&document.getElementById('pd-fab').getBoundingClientRect(),over=fq?!(q.right<=fq.left||q.left>=fq.right||q.bottom<=fq.top||q.top>=fq.bottom):false;
 return {name:e.querySelector('strong')?.textContent,tw:Math.round(t.width/z),edit:[Math.round(er.width/z),Math.round(er.height/z)],minH:Math.round(Math.min(...bs.map(b=>b.height))/z),inside:bs.every(b=>b.left>=r.left-1&&b.right<=r.right+1),hit,over}})"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if ENG=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for mode in ('100%','css-zoom-1.25','page-zoom-emulation-125'):
        for W,H in ((390,844),(320,568)):
            vw,vh,dsf=(W,H,1) if mode!='page-zoom-emulation-125' else (round(W/1.25),round(H/1.25),1.25)
            for loc in ('zh','en'):
                L=f'{ENG} {mode} {W} {loc}'
                c=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=dsf);p=c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
                p.set_content(R('index.html'));p.add_style_tag(content=R('style.css'))
                if mode=='css-zoom-1.25':p.add_style_tag(content='html{zoom:1.25}')
                p.evaluate(STUB);p.add_script_tag(content=R('app.js'));p.wait_for_timeout(400);p.evaluate(SEED)
                for pet in ('p1','p2'):
                    p.evaluate(f"()=>{{localStorage.setItem('pawdays-locale:'+appearanceScope(),'{'en' if loc=='en' else 'zh-TW'}');meta.currentPet='{pet}';close();meta.tab='health';render();document.getElementById('screen').scrollTop=0}}");p.wait_for_timeout(400)
                    m=p.evaluate(ROW)
                    ok(len(m)==1 and ('二號' in m[0]['name'])==(pet=='p2'),f'{L} {pet}: only this pet\'s medicine row {m}')
                    for x in m:
                        ok(x['tw']>=130,f'{L} {pet}: medicine name >=130px ({x["tw"]})')
                        ok(x['edit']==[44,44] and x['minH']>=44 and x['inside'],f'{L} {pet}: ✏️ 44x44, every button >=44px inside the row {x}')
                        ok(x['hit'] and not x['over'],f'{L} {pet}: ✏️ is tappable and not under 「＋記一筆」 {x}')
                ok(not errs,f'{L}: no page errors {errs[:2]}')
                c.close()
    b.close()
print('NOT_RUN real browser zoom control (Ctrl/Cmd +) and iPhone text-size settings: not drivable in this harness')
print(f'p1 zoom125 ({ENG}): {passed} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)
