"""C200 batch 40 (120-122): the English sitter card drops this year ("Made: Nov 30, 7:00 PM", "— Today, Nov 30 —");
English quick-log and "since last" lines say Poop / Pee and "2 days ago" instead of Stool / Urine and "2 d ago";
English separators use " · " instead of the full-width 「・」. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);L='dark' if dark else 'light'
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(700)
    t=p.evaluate("document.querySelector('.modal textarea').value")
    ok('Made: Nov 30, 7:00 PM' in t and '— Today, Nov 30 —' in t and ', 2026' not in t,f'{L} 120 sitter card no year')
    h.close(p)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    last=p.evaluate("document.querySelector('.modal [data-pd-ql-row=stool] [data-pd-ql-last]').textContent")
    ok(last=='Last: Soft · 2 days ago',f'{L} 121/122 poop line {last!r}')
    h.close(p)
    p.evaluate("meta.tab='health';render()");p.wait_for_timeout(500)
    body=p.evaluate("document.body.innerText")
    ok('Stool' not in body and ' d ago' not in body,f'{L} 121 health tab wording')
    for tab in ('home','diary','health','walk','fund'):
      p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(300)
      bad=[l for l in p.evaluate("document.body.innerText").split('\n') if '・' in l]
      ok(not bad,f'{L} 122 {tab} no full-width dot {bad[:2]}')
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 40:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
