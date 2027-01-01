"""C200 batch 23 (090): 快記 time chips and pet chips fill their row in equal widths (owner checklist: button groups fill the row,
no empty space on the right). Fake data; 390/320, light/dark, Chinese and English; Chromium only.
C200-123 update: the 🕒 (.pd-ql-clk) is a fixed 44px "other time" button and is not one of the equal time chips."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
ROW="""(sel=>{const box=document.querySelector(sel),bs=[...box.querySelectorAll('button:not(.pd-ql-clk)')].map(b=>b.getBoundingClientRect()),r=box.getBoundingClientRect();
 const ws=bs.map(x=>Math.round(x.width)),rows=[...new Set(bs.map(x=>Math.round(x.top)))].length;return {ws,gapRight:Math.round(r.right-Math.max(...bs.map(x=>x.right))),rows}})"""
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
      for en in (False,True):
        tag=('dark' if dark else 'light')+f' {W} '+('en' if en else 'zh')
        if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        p.click('#pd-fab');p.wait_for_timeout(300)
        t=p.evaluate(ROW+"('.modal .pd-ql-ago')");pe=p.evaluate(ROW+"('.modal .pd-ql-pets')")
        ok(max(t['ws'])-min(t['ws'])<=1 and t['gapRight']<=1 and t['rows']==1,f'{tag} 090 time chips equal and fill the row {t}')
        ok(max(pe['ws'])-min(pe['ws'])<=1 and pe['gapRight']<=1,f'{tag} 090 pet chips equal and fill the row {pe}')
        h.layout(p,f'{tag} 090 quick log');h.close(p)
      # many pets wrap but still fill
      p.evaluate("(()=>{const d=meta.state.pets[0];for(const n of ['三','四','五'])meta.state.pets.push({...structuredClone(d),id:'c200-dog'+n,name:'假犬'+n});saveGuest();render()})()")
      p.click('#pd-fab');p.wait_for_timeout(300);pe=p.evaluate(ROW+"('.modal .pd-ql-pets')")
      ok(pe['rows']>=2 and pe['gapRight']<=1,f'{"dark" if dark else "light"} {W} 090 five pets wrap and fill {pe}')
      h.layout(p,f'{W} five pets');h.close(p)
      ok(not errs,f'no page errors {errs[:2]}')
      b.close()
print('C200 batch 23:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
