"""C200 batch 57 (141): with two or more pets, once this pet's quick log is all done the header offers 「換假犬小黃（還差 4）」
("Next: 假犬小黃 (4 left)"); one tap switches the pet and its rows open. With one pet, or when every pet is done, nothing is
offered. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
NX="document.querySelector('.modal .pd-ql-next')?.textContent||''"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal .pd-ql-all');p.wait_for_timeout(700)
    ok(p.evaluate(NX)=='',f'{L} 141 one pet: nothing offered');p.evaluate("close()")
    p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
    p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    t=p.evaluate(NX);ok(t==('Next: 假犬小黃 (4 left)' if en else '換假犬小黃（還差 4）'),f'{L} 141 next offered {t!r}')
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(200)
      ok(p.evaluate("(()=>{const r=document.querySelector('.modal .pd-ql-next').getBoundingClientRect();return r.height>=44})()"),f'{L} {w} 141 44px')
      h.layout(p,f'{L} {w} quick log next pet')
    p.click('.modal .pd-ql-next');p.wait_for_timeout(500)
    ok(p.evaluate("currentPet().name")=='假犬小黃' and p.evaluate("document.querySelector('.modal [data-pd-ql]').dataset.pdQlPet")=='c200-dog2',f'{L} 141 switched to the next pet')
    ok(p.evaluate("document.querySelectorAll('.modal [data-pd-act=ql]').length")>=10,f'{L} 141 its rows are open')
    p.click('.modal .pd-ql-all');p.wait_for_timeout(700)
    ok(p.evaluate(NX)=='',f'{L} 141 every pet done: nothing offered')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 57:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
