"""C200 batch 42 (124-125): the empty 「體重變化」 sheet (the "white screen" in the R7 report at 02:38) explains itself and offers
「記第一筆體重」; separate buttons and fields keep at least 8px between them (Boss 12/01「所有按鈕欄位不可以黏在一起」) on the five
tabs and the 記一筆 sheet, zh/en, 390/320. Segmented switches (one control in a track) and tile panels (one box split by
lines) are single controls and are not counted. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAPS="""()=>{const root=document.querySelector('.modal')||document.querySelector('#screen');const ONE='.segmented,.memory-nav,.weight-ranges,[role=tablist],.cl-tools';
const els=[...root.querySelectorAll('button,input:not([type=hidden]):not([type=checkbox]):not([type=radio]),select,textarea,a.button,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width>4&&r.height>4&&!e.closest('[hidden],.sr-only,details:not([open])>:not(summary)')});
const R=els.map(e=>e.getBoundingClientRect()),out=[];const stick=e=>{for(let n=e;n&&n!==root;n=n.parentElement){const ps=getComputedStyle(n).position;if(ps==='sticky'||ps==='fixed')return n}return null};const S=els.map(stick);const nm=e=>(e.innerText||e.value||e.getAttribute('aria-label')||e.tagName).trim().slice(0,10);
for(let i=0;i<els.length;i++)for(let j=i+1;j<els.length;j++){const a=R[i],b=R[j],x=els[i],y=els[j];if(x.contains(y)||y.contains(x))continue;
 if(S[i]!==S[j])continue; /* a sticky save bar: page content scrolls behind it by design */
 const gx=x.closest(ONE);if(gx&&gx===y.closest(ONE))continue;
 if(x.classList.contains('cl-tile')&&y.classList.contains('cl-tile'))continue; /* tile panel: one box split by 1px lines */
 if(x.parentElement===y.parentElement&&x.matches('.button.wide')&&y.matches('.button.wide')&&Math.abs(Math.max(a.top,b.top)-Math.min(a.bottom,b.bottom))<=1.5&&Math.min(a.bottom,b.bottom)===(a.bottom<b.bottom?a:b).bottom&&parseFloat(getComputedStyle(a.bottom<b.bottom?x:y).borderBottomLeftRadius)===0)continue; /* grouped list: one rounded box split by 1px lines */
 const vo=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top),ho=Math.min(a.right,b.right)-Math.max(a.left,b.left);let g=null;
 if(vo>4)g=Math.max(a.left,b.left)-Math.min(a.right,b.right);else if(ho>4)g=Math.max(a.top,b.top)-Math.min(a.bottom,b.bottom);
 if(g!==null&&g<7.5&&g>-30)out.push([Math.round(g),nm(x),nm(y)])}return out}"""
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300);p.evaluate("insightWeight()");p.wait_for_timeout(400)
    t=p.evaluate("document.querySelector('.modal').innerText")
    ok(('Log two or more' in t) if en else ('記兩筆以上就能看到變化' in t),f'{L} 124 empty weight explains')
    p.click('.modal [data-action=quickWeight]');p.wait_for_timeout(400)
    ok(p.evaluate("!!document.querySelector('.modal input[inputmode=decimal],.modal input[type=number]')"),f'{L} 124 first-weight button opens the weight form')
    h.close(p)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844})
      for tab in ('home','diary','health','walk','fund','FAB'):
        if tab=='FAB':p.evaluate("meta.tab='home';render();pdFabSheet()")
        else:p.evaluate(f"meta.tab='{tab}';render()")
        p.wait_for_timeout(400)
        g=p.evaluate(GAPS);ok(not g,f'{L} {w} 125 {tab} no stuck controls {g[:4]}')
        if tab=='FAB':h.close(p)
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 42:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
