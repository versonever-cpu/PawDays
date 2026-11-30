"""C200 batch 20 (086-087): the English vet pack gets the microchip line and the "Made" time the Chinese pack has; the chip share
option works and the date-range filter keeps them. Chinese is unchanged (made time stays on the 毛孩 line). Fake data; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
TXT="document.querySelector('.modal #care-handoff-text').value"
WARN="!!document.querySelector('.modal [data-share-warning]')"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(500);t=p.evaluate(TXT)
      ok('｜製作 11/30 19:00' in t and '\n製作：' not in t and '晶片號碼：900000000000001' in t,f'{tag} 086 Chinese unchanged')
      h.close(p)
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(500);t=p.evaluate(TXT)
      head=t.split('\n')[:4]
      ok(head[2]=='Microchip number: 900000000000001' and head[3].startswith('Made: Nov 30, 2026 7:00 PM'),f'{tag} 086 English chip and made lines {head}')
      ok(not re.search(r'[【】]|製作|晶片',t),f'{tag} 086 nothing left in Chinese structure')
      p.evaluate("document.querySelector('.modal details.share-options').open=true");p.click('.modal [data-share-part=chip]');p.wait_for_timeout(300)
      ok('Microchip number' not in p.evaluate(TXT) and not p.evaluate(WARN),f'{tag} 087 chip option works in the English vet pack')
      h.layout(p,f'{tag} English vet pack');h.close(p)
      p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(400)
      p.locator('.modal details.batch-more summary').first.click();p.fill('#vet-from','2026-11-15');p.fill('#vet-to','2026-11-25')
      p.locator('[data-action=vetSummaryFilter]').click();p.wait_for_timeout(500);t=p.evaluate(TXT)
      ok('Microchip number: 900000000000001' in t and t.count('Made:')==1 and '假回診二' in t and '假回診三' not in t,f'{tag} 087 date filter keeps chip and made, once\n{t[:300]}')
      h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 20:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
