"""C200 batch 56 (140): the vet pack adds 「連續和平常不同：便便 11/28–11/30（3 天）」 ("Different from usual, days in a row: Poop
Nov 28–30 (3 days)") under 「和平常不同的天數」 when an item was different two or more days in a row; one day alone adds nothing.
It only restates records. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
TXT="document.querySelector('#care-handoff-text').value"
def log(p,choice,yday=False):
  p.evaluate("pdFabSheet()");p.wait_for_timeout(300)
  if yday:
    p.click('.modal [data-pd-act=qlAt]');p.wait_for_timeout(200);p.fill('.modal [data-pd-ql-at]','21:00');p.dispatch_event('.modal [data-pd-ql-at]','change');p.wait_for_timeout(200)
  p.click(f'.modal [data-pd-id="{choice}"]');p.wait_for_timeout(500);p.evaluate("close()");p.wait_for_timeout(200)
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    KEY='days in a row' if en else '連續和平常不同'
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(700);t=p.evaluate(TXT)
    ok(KEY not in t,f'{L} 140 one different day (11/28) adds no line');p.evaluate("close()")
    log(p,'stool:soft',True);log(p,'stool:liquid')
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(700);t=p.evaluate(TXT)
    want='Different from usual, days in a row: Poop Nov 28–30 (3 days)' if en else '連續和平常不同：便便 11/28–11/30（3 天）'
    ok(want in t,f'{L} 140 streak line {[l for l in t.splitlines() if KEY in l or "different" in l.lower()]}')
    lines=t.splitlines();i=[j for j,l in enumerate(lines) if l==want]
    ok(i and lines[i[0]-1].startswith('Days different from usual' if en else '和平常不同的天數'),f'{L} 140 sits under the different-days line')
    ok(not any(w in t for w in ('診斷','diagnos','建議就醫')),f'{L} 140 no medical reading')
    if en:ok(not any('一'<=c<='鿿' for c in want),f'{L} 140 English line has no Chinese')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 56:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
