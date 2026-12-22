"""C200 batch 47 (131): 異常快記's six choices sit two per row in equal widths instead of six full-width rows; long English
labels wrap inside the button. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
G="(()=>{const bs=[...document.querySelectorAll('.modal .pd-abn>button')].map(b=>b.getBoundingClientRect());return [bs.length,new Set(bs.map(r=>Math.round(r.left))).size,new Set(bs.map(r=>Math.round(r.width))).size,new Set(bs.map(r=>Math.round(r.top))).size,[...document.querySelectorAll('.modal .pd-abn>button')].some(b=>b.scrollWidth>b.clientWidth+1),Math.min(...bs.map(r=>r.height))]})()"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.evaluate("pdFabSheet()");p.wait_for_timeout(300)
      p.evaluate("document.querySelector('.modal [data-pd-act=abn],.modal .pd-fab-list [data-pd-act]')&&[...document.querySelectorAll('.modal .pd-fab-list button')].find(b=>/異常快記|Something/.test(b.innerText)).click()");p.wait_for_timeout(400)
      g=p.evaluate(G);ok(g[0]==6 and g[1]==2 and g[2]==1 and g[3]==3 and not g[4] and g[5]>=44,f'{L} {w} 131 two per row {g}')
      h.layout(p,f'{L} {w} abn');h.close(p)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(300)
    p.evaluate("[...document.querySelectorAll('.modal .pd-fab-list button')].find(b=>/異常快記|Something/.test(b.innerText)).click()");p.wait_for_timeout(400)
    p.click('.modal .pd-abn>button');p.wait_for_timeout(400)
    ok(p.query_selector('.modal') is not None,f'{L} choosing still opens the next step')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 47:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
