"""C200 batch 50 (134): home's 今日待辦 card ends with a quick-log line for the current pet (「快記：今天已記 N／4」 + 去記),
which opens 記一筆 at 快記, follows each tap, and reads 「都記了 ✅」/「看看」 when done. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
T="(()=>{const w=document.querySelector('#screen>*>[data-pd-home-ql]');return w?w.querySelector('.pd-home-ql-t').textContent+'|'+w.querySelector('button').textContent:null})()"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    t=p.evaluate(T);ok(t==('📝 Quick log: 1 of 4 today|Log' if en else '📝 快記：今天已記 1／4|去記'),f'{L} 134 home line {t}')
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(200)
      ok(p.evaluate("(()=>{const b=document.querySelector('[data-pd-act=homeQl]').getBoundingClientRect(),s=document.querySelector('.pd-home-ql-t').getBoundingClientRect();return b.height>=44&&b.left-s.right>=8})()"),f'{L} {w} 134 button 44px and 8px from text')
      h.layout(p,f'{L} {w} home quick-log line')
    p.click('[data-pd-act=homeQl]');p.wait_for_timeout(500)
    ok(p.evaluate("!!document.querySelector('.modal [data-pd-ql]')"),f'{L} 134 opens quick log')
    p.click('.modal .pd-ql-all');p.wait_for_timeout(700);h.close(p);p.wait_for_timeout(300)
    t=p.evaluate(T);ok(t==('📝 Quick log: all done today ✅|View' if en else '📝 快記：今天都記了 ✅|看看'),f'{L} 134 done line {t}')
    p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();changePet('c200-dog2')})()");p.wait_for_timeout(400)
    t=p.evaluate(T);ok(t==('📝 Quick log: 0 of 4 today|Log' if en else '📝 快記：今天已記 0／4|去記'),f'{L} 134 follows pet switch {t}')
    ok(p.evaluate("document.querySelectorAll('[data-pd-home-ql]').length")==1,f'{L} 134 one line only')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 50:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
