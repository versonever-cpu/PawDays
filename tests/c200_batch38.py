"""C200 batch 38 (116): in the vet pack's 7-day observations, states on the same day read in the order they happened
(11:00 「和平常差不多」 before 19:00 「比平常少」), in both languages. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal [data-pd-id="water:less"]');p.wait_for_timeout(400);h.close(p)
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(500)
    t=p.evaluate("document.querySelector('.modal textarea').value")
    if en:ok('Mon, Nov 30 (About the same as usual, Less than usual)' in t,'en 116 order: '+str([l for l in t.split('\n') if 'Mon, Nov 30 (' in l]))
    else:ok('（和平常差不多、比平常少）' in t,'zh 116 order: '+str([l for l in t.split('\n') if '11/30（' in l][:2]))
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 38:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
