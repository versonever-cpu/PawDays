"""C200 batch 30 (106): observation history rows put edit / save-as-template / log-again beside the text, leaving the text
87px in Chinese and 0px in English (one letter per line). The buttons now sit on their own line under the text at every
width; no list on any tab leaves its text under 130px. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
NARROW="[...document.querySelectorAll('#screen .entry-text')].filter(t=>t.offsetParent&&t.getBoundingClientRect().width<130).map(t=>Math.round(t.getBoundingClientRect().width)+' '+t.textContent.slice(0,24))"
ROW="(()=>{const e=document.querySelector('.observation-history .entry'),t=e.querySelector('.entry-text').getBoundingClientRect(),bs=[...e.querySelectorAll('.entry-end button')].map(b=>b.getBoundingClientRect());return {tw:Math.round(t.width),below:bs.every(b=>b.top>=t.bottom-1),minH:Math.min(...bs.map(b=>b.height)),inside:bs.every(b=>b.right<=e.getBoundingClientRect().right+1)}})()"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for en in (0,1):
      if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      for w in (390,320):
        L=f"{tag} {'en' if en else 'zh'} {w}";p.set_viewport_size({'width':w,'height':844})
        p.evaluate("document.querySelector('.tabbar [data-tab=health]').click()");p.wait_for_timeout(400)
        r=p.evaluate(ROW)
        ok(r['tw']>=150 and r['below'] and r['minH']>=44 and r['inside'],f'{L} 106 observation row {r}')
        hit=p.evaluate("[...document.querySelectorAll('.observation-history .entry-end button')].every(b=>{b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect();return b.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))})")
        ok(hit,f'{L} 106 every row button is tappable (not covered)')
        for tab in ('home','health','diary','fund','walk','account'):
          p.evaluate(f"document.querySelector('.tabbar [data-tab={tab}]')?.click()");p.wait_for_timeout(300)
          n=p.evaluate(NARROW);ok(n==[],f'{L} 106 {tab}: no squeezed list text {n}')
        p.evaluate("document.querySelector('.tabbar [data-tab=health]').click()");p.wait_for_timeout(300)
        h.layout(p,f'{L} health')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 30:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
