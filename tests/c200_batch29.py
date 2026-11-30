"""C200 batch 29 (104-105): the sitter card's "at a glance" tiles split a phone number across lines (「0900-000-0／00」), and the
tiles only existed in Chinese. Numbers now stay on one line, and the English sitter card and vet pack get the same four
tiles. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CELLS="[...document.querySelectorAll('.modal .glance-cell')].map(c=>c.innerText.replace(/\\n/g,' | '))"
SPLIT="[...document.querySelectorAll('.modal .glance-nw')].filter(s=>s.getClientRects().length>1).map(s=>s.textContent)"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844})
      p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(500)
      c=p.evaluate(CELLS)
      ok('📞 緊急聯絡人 | 假媽媽 0900-000-000' in c,f'{tag} {w} 104 contact tile {c}')
      ok(p.evaluate("document.querySelectorAll('.modal .glance-nw').length")>=2 and p.evaluate(SPLIT)==[],f'{tag} {w} 104 phone numbers on one line {p.evaluate(SPLIT)}')
      h.layout(p,f'{tag} {w} sitter card');h.close(p)
    p.set_viewport_size({'width':390,'height':844})
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(600)
    c=p.evaluate(CELLS)
    ok(c==['💊 Medications in use | 1','🏥 Clinic phone | 02-0000-0000','📞 Emergency contact | 假媽媽 0900-000-000','⚠️ Allergies | Not filled in'],f'{tag} 105 English sitter tiles {c}')
    ok(p.evaluate("document.querySelector('.modal .glance').nextElementSibling?.classList.contains('share-options')"),f'{tag} 105 tiles sit above Choose what to share')
    p.evaluate("(()=>{const d=document.querySelector('.modal .share-options');d.open=true;const x=d.querySelector('input[type=checkbox]');x.click()})()");p.wait_for_timeout(300)
    ok(p.evaluate("document.querySelectorAll('.modal [data-glance]').length")==1,f'{tag} 105 one set of tiles after changing an option')
    h.layout(p,f'{tag} English sitter card');h.close(p)
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(600)
    c=p.evaluate(CELLS)
    ok(c==['🩺 Last vet visit | Nov 29 · yesterday','💊 Medications in use | 1','⚖️ Latest weight | No record','⚠️ Allergies | Not filled in'],f'{tag} 105 English vet tiles {c}')
    h.layout(p,f'{tag} English vet pack');h.close(p)
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 29:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
