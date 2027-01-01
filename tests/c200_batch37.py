"""C200 batch 37 (115): with two or more pets, each pet chip in 快記 shows what is still unlogged today
(「還差 3」/「記完了」, "3 left"/"Done") and updates after each tap. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CH="[...document.querySelectorAll('.modal .pd-ql-pets [data-pd-act=qlPet]')].map(b=>b.innerText.replace(/\\n/g,'|'))"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
      c=p.evaluate(CH)
      ok(c==(['假犬阿福|3 left','假犬小黃|4 left'] if en else ['假犬阿福|還差 3','假犬小黃|還差 4']),f'{L} {w} 115 chips {c}')
      ok(p.evaluate("[...document.querySelectorAll('.modal .pd-ql-pets [data-pd-act=qlPet]')].every(b=>b.getBoundingClientRect().height>=44&&b.scrollWidth<=b.clientWidth+1)"),f'{L} {w} chips fit')
      h.layout(p,f'{L} {w} quick log 2 pets');h.close(p)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    p.click('.modal [data-pd-id="stool:formed"]');p.wait_for_timeout(500)
    c=p.evaluate(CH);ok(c[0]==('假犬阿福|2 left' if en else '假犬阿福|還差 2'),f'{L} 115 updates after a tap {c}')
    p.click('.modal .pd-ql-all');p.wait_for_timeout(600)
    c=p.evaluate(CH);ok(c==(['假犬阿福|Done','假犬小黃|4 left'] if en else ['假犬阿福|記完了','假犬小黃|還差 4']),f'{L} 115 done chip {c}')
    ok(p.evaluate("getComputedStyle(document.querySelector('.modal .pd-ql-left.done')).color")!=p.evaluate("getComputedStyle(document.querySelector('.modal .pd-ql-left:not(.done)')).color"),f'{L} done chip coloured')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 37:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
