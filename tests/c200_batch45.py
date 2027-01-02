"""C200 batch 45 (128): 「所有毛孩今天」 also shows each living pet's 快記 progress (「快記：今天已記 1／4」, all done →
「快記：今天都記了 ✅」); pets in memory get no line. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
Q="[...document.querySelectorAll('.modal [data-mc-pet]')].map(r=>(r.querySelector('.mc-ql')||{}).textContent||'')"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("handleAction('mcAllPets')");p.wait_for_timeout(500)
    q=p.evaluate(Q)
    ok(q==(['Quick log: 1 of 4 today','Quick log: 0 of 4 today',''] if en else ['快記：今天已記 1／4','快記：今天已記 0／4','']),f'{L} 128 lines {q}')
    h.layout(p,f'{L} all pets');h.close(p)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal .pd-ql-all');p.wait_for_timeout(600);h.close(p)
    p.evaluate("handleAction('mcAllPets')");p.wait_for_timeout(500)
    q=p.evaluate(Q);ok(q[0]==('Quick log: all logged today ✅' if en else '快記：今天都記了 ✅'),f'{L} 128 all done {q}')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 45:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
