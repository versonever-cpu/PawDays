"""F1 (2026-12-24): a success message with a long unbroken word (a 180-letter English medicine name) ran off both
sides of the screen at 390 and 320, because the message box never broke a word. Every message must now fit inside
the box and the screen, in Chinese and English, for a direct message and for the real take-medicine success message.
Fake data only; Chromium or Safari WebKit (PAWDAYS_BROWSER=webkit)."""
import os,sys,shutil,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1];R=lambda f:(ROOT/f).read_text(encoding='utf-8')
ENG='webkit' if os.environ.get('PAWDAYS_BROWSER')=='webkit' else 'chromium'
bad=[];passed=0
def ok(c,msg):
    global passed
    if c:passed+=1
    else:bad.append(msg);print('FAIL',msg)
LONG='Amoxicillinclavulanate'*8+'Ab'  # 178 letters, no space
STUB="()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}"
SEED="""(name)=>{const at=new Date().toISOString();meta.state.pets=[{id:'p1',name:'假一號',species:'dog',joined_on:'2025-01-01',created_at:at},{id:'p2',name:'假二號',species:'cat',joined_on:'2025-01-01',created_at:at}];
meta.state.medications=[{id:'m1',pet_id:'p1',name,instructions:'',reminder_time:'08:00',active:true,created_at:at},{id:'m2',pet_id:'p2',name:'假藥二號',instructions:'',reminder_time:'09:00',active:true,created_at:at}];
meta.currentPet='p1';saveGuest();render()}"""
FIT="""()=>{const t=document.getElementById('toast'),r=t.getBoundingClientRect(),cs=getComputedStyle(t);
return {shown:t.classList.contains('show')&&cs.visibility!=='hidden',left:Math.round(r.left),right:Math.round(r.right),vw:innerWidth,sw:t.scrollWidth,cw:t.clientWidth,h:Math.round(r.height),text:t.textContent}}"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if ENG=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for W,H in ((390,844),(320,568)):
        for loc in ('zh','en'):
            L=f'{ENG} {W} {loc}'
            p=b.new_page(viewport={'width':W,'height':H});errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
            p.set_content(R('index.html'));p.add_style_tag(content=R('style.css'));p.evaluate(STUB)
            p.add_script_tag(content=R('app.js'));p.wait_for_timeout(400);p.evaluate(SEED,LONG)
            p.evaluate(f"()=>{{localStorage.setItem('pawdays-locale:'+appearanceScope(),'{'en' if loc=='en' else 'zh-TW'}');render()}}");p.wait_for_timeout(300)
            for kind,msg in (('long word',('Saved '+LONG) if loc=='en' else ('已儲存 '+LONG)),('short',('Saved' if loc=='en' else '已儲存'))):
                p.evaluate("m=>toast(m,'success')",msg);p.wait_for_timeout(300);f=p.evaluate(FIT)
                ok(f['shown'],f'{L} {kind}: message is shown {f["text"][:30]}')
                ok(f['sw']<=f['cw']+1,f'{L} {kind}: text stays inside the message box (scroll {f["sw"]} / box {f["cw"]})')
                ok(f['left']>=0 and f['right']<=f['vw'],f'{L} {kind}: message box stays on screen ({f["left"]}..{f["right"]} of {f["vw"]})')
                ok(f['text']==msg,f'{L} {kind}: the whole message is kept, nothing cut from the text')
            short_h=f['h']
            # real success message: tap 「待吃藥」 for the long-named medicine on the health tab
            p.evaluate("()=>{close();meta.tab='health';render();document.getElementById('screen').scrollTop=0;document.getElementById('toast').classList.remove('show')}");p.wait_for_timeout(400)
            btn=p.locator('#screen .entry.medicate [data-action=dose]').first
            ok(btn.count()==1,f'{L}: take-medicine button found')
            if btn.count():
                btn.scroll_into_view_if_needed();btn.click();p.wait_for_timeout(500)
                f=p.evaluate(FIT)
                ok(f['shown'] and LONG[:20] in f['text'],f'{L} dose: success message names the medicine {f["text"][:40]}')
                ok(f['sw']<=f['cw']+1 and f['left']>=0 and f['right']<=f['vw'],f'{L} dose: success message fits the screen {f}')
                ok(p.evaluate("()=>meta.state.medication_logs?.filter(d=>d.medication_id==='m1').length??-1")==1 and p.evaluate("()=>meta.state.medication_logs?.filter(d=>d.medication_id==='m2').length??-1")==0,f'{L} dose: only the first fake pet medicine is marked taken')
            ok(short_h<=60,f'{L}: a short message keeps its one-line height ({short_h}px)')
            ok(not errs,f'{L}: no page errors {errs[:2]}')
            p.close()
    b.close()
print(f'toast long word ({ENG}): {passed} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)
