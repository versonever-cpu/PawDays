"""C200 batch 36 (113-114): the 快記 sheet header shows how many rows were logged today (「今天已記 1／4」 / "Logged today: 1 of 4"),
and 「✓ 其餘都照常」 skips rows already logged earlier today instead of adding a second 'usual' entry; when every row is
logged it says 「今天都記了 ✅」. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
PROG="(document.querySelector('.modal [data-pd-ql-prog]')||{}).textContent"
CNT="meta.state.health_observations.filter(o=>o.occurred_on===localDate()&&o.kind==='water').length"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.set_viewport_size({'width':390,'height':844});p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    t=p.evaluate(PROG)
    ok(t==('Logged today: 1 of 4' if en else '今天已記 1／4'),f'{L} 113 progress {t!r}')
    w0=p.evaluate(CNT)
    p.click('.modal .pd-ql-all');p.wait_for_timeout(600)
    ok(p.evaluate(CNT)==w0,f'{L} 114 water not logged twice')
    p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    t=p.evaluate(PROG)
    ok(t==('All logged today ✅' if en else '今天都記了 ✅'),f'{L} 114 all done {t!r}')
    h.layout(p,f'{L} quick log done');h.close(p)
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 36:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
