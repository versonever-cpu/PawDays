"""C200 batch 33 (110): toolbox sheets still showed ISO dates — 那年今日's "earliest record is 2026-11-01", the recap's
"period before (2026-10-01 to …)". They read 11/1 / Nov 1 like the rest of the app. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
ISO=re.compile(r'\d{4}-\d\d-\d\d')
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for en in (0,1):
      L=tag+(' en' if en else ' zh')
      if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
      for a in ('r17OnDay','r17Recap'):
        p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(400)
        t=p.evaluate("document.querySelector('.modal').innerText")
        ok(not ISO.search(t),f'{L} 110 {a} has no ISO date: {ISO.findall(t)[:3]}')
        h.layout(p,f'{L} {a}');h.close(p)
      p.evaluate("handleAction('r17OnDay')");p.wait_for_timeout(300)
      e=p.evaluate("document.querySelector('[data-r17-empty]')?.textContent||''")
      ok(('The earliest record is Nov 1.' if en else '最早的一筆紀錄是 11/1。') in e,f'{L} 110 earliest record {e!r}');h.close(p)
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 33:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
