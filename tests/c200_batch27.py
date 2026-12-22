"""C200 batch 27 (099-101): the home date strip showed raw ISO dates (2026-11-30), and English labelled a day count
"Together since: 1 day". It now reads 2026/11/30 / Nov 30, 2026 and "Together". Display only. Fake data; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
G="[...document.querySelectorAll('#screen .pet-date-grid small, #screen .pet-date-grid strong')].map(n=>n.textContent)"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    p.evaluate("(()=>{currentPet().birthday='2020-03-05';saveGuest();render()})()");p.wait_for_timeout(300)
    g=p.evaluate(G)
    ok(g[:4]==['生日','2020/3/5','收編日','2026/11/30'],f'{tag} 099 zh dates {g}')
    ok(p.evaluate("currentPet().birthday")=='2020-03-05',f'{tag} 099 stored date untouched')
    h.layout(p,f'{tag} home')
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(400)
    g=p.evaluate(G)
    ok(g[:6]==['Birthday','Mar 5, 2020','Gotcha day','Nov 30, 2026','Together','1 day'],f'{tag} 099/100 English {g}')
    p.evaluate("(()=>{currentPet().birthday=null;saveGuest();render()})()");p.wait_for_timeout(400)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(200)
      cut=p.evaluate("[...document.querySelectorAll('#screen .pet-date-grid strong')].filter(n=>n.scrollWidth>n.clientWidth+1||n.getBoundingClientRect().right>n.parentElement.getBoundingClientRect().right+1).map(n=>n.textContent)")
      ok(cut==[],f'{tag} 101 English values not cut off at {w}px {cut}')
    p.set_viewport_size({'width':390,'height':844})
    p.evaluate("(()=>{currentPet().birthday='2020-03-05';saveGuest();render()})()");p.wait_for_timeout(300)
    p.evaluate("render();render()");p.wait_for_timeout(300)
    ok(p.evaluate(G)==g,f'{tag} 099 stable after re-render')
    h.layout(p,f'{tag} home English')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 27:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
