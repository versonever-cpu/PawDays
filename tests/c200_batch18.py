"""C200 batch 18 (083): the English tab label 「Memories & Activity」 overflowed into its neighbours at 320px; English tab labels wrap between words
(at 10px on ≤380px screens). Chinese is unchanged. Fake data; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
M="""[...document.querySelectorAll('.tabbar button:not([hidden]) small')].map(s=>{const r=s.getBoundingClientRect(),b=s.closest('button').getBoundingClientRect();return {t:s.textContent,fit:s.scrollWidth<=s.clientWidth+1&&r.left>=b.left-1&&r.right<=b.right+1,fs:getComputedStyle(s).fontSize,lines:Math.round(r.height/parseFloat(getComputedStyle(s).lineHeight))}})"""
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark)
    for W in (320,390):
      p.set_viewport_size({'width':W,'height':700});p.wait_for_timeout(200)
      zh=p.evaluate(M)
      ok(all(x['fit'] for x in zh),f'{W} zh labels fit {zh}')
      if W==320:zh320=[x['fs'] for x in zh]
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
    for W in (320,360,390):
      p.set_viewport_size({'width':W,'height':700});p.wait_for_timeout(200)
      en=p.evaluate(M)
      ok(all(x['fit'] for x in en),f'{"dark" if dark else "light"} {W} 083 English labels stay inside their tab {en}')
      mem=[x for x in en if x['t'].startswith('Memories')][0]
      if W<=380:ok(mem['fs']=='10px' and mem['lines']==2,f'{W} 083 Memories & Activity wraps on two lines {mem}')
      else:ok(mem['fs']!='10px' and mem['lines']==2,f'{W} 083 wider screens keep their size and wrap {mem}')
    ok(not errs,f'no page errors {errs[:2]}')
    b.close()
print('C200 batch 18:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
