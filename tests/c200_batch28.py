"""C200 batch 28 (102-103): 快記 choices sit in equal columns — one row in Chinese, English four-choice rows 2×2 — instead of
English leaving one long button ("Didn't eat", "Hard") alone on a second line; the "logged today" line is shorter
(「今天 11:00：正常」). Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
ROWS="""[...document.querySelectorAll('.modal .pd-ql-ch')].map(c=>{const bs=[...c.querySelectorAll('button')].map(b=>b.getBoundingClientRect());
 return {n:bs.length,lines:new Set(bs.map(r=>Math.round(r.top))).size,w:new Set(bs.map(r=>Math.round(r.width))).size,h:new Set(bs.map(r=>Math.round(r.height))).size,
 over:[...c.querySelectorAll('button')].some(b=>b.scrollWidth>b.clientWidth+1),minH:Math.min(...bs.map(r=>r.height))}})"""
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for en in (0,1):
      if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
      for w in (390,320):
        L=f"{tag} {'en' if en else 'zh'} {w}"
        p.set_viewport_size({'width':w,'height':844});p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
        rows=p.evaluate(ROWS)
        ok(len(rows)==4,f'{L} four quick-log rows {len(rows)}')
        for i,r in enumerate(rows):
          ok(r['n']==(5,3,4,3)[i],f'{L} 102 row {i} choices {r["n"]}')
          want=2 if r['n']==5 or (en and r['n']==4) else 1  # five water choices wrap 3 + 2
          ok(r['lines']==want and r['w']<=2 and r['h']==1 and not r['over'] and r['minH']>=44,f'{L} 102 row {i}: {r}')
        last=p.evaluate("document.querySelector('.modal [data-pd-ql-row=water] [data-pd-ql-last]').textContent")
        ok(last==('Today 11:00 AM: Usual' if en else '今天 11:00：正常'),f'{L} 103 water line {last!r}')
        h.layout(p,f'{L} quick log');h.close(p)
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 28:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
