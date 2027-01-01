"""C200 batch 39 (117-119): the English vet pack gets the Chinese tidy — an empty activity section is one line, this year's
dates drop ", 2026", and the clinic shared by every health row is named once in the section title. Toggling a share part
afterwards keeps the English text. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
T="document.querySelector('.modal textarea').value"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);L='dark' if dark else 'light'
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(700)
    t=p.evaluate(T)
    ok('— Activity stats —\nNot logged (no record doesn’t mean no activity)\n' in t,f'{L} 117 empty activity one line')
    ok(', 2026' not in t and 'Made: Nov 30, 7:00 PM' in t,f'{L} 118 no current year')
    ok('— Recent health records · 假動物醫院 —\n• Nov 29 | Vet visit | 假回診三\n' in t,f'{L} 119 clinic once')
    ok('【' not in t,f'{L} no untranslated headings')
    p.evaluate("(()=>{const d=document.querySelector('.modal details.share-options');if(d)d.open=true;document.querySelector('.modal [data-share-part=chip]').click()})()");p.wait_for_timeout(400)
    t2=p.evaluate(T);ok('Microchip' not in t2 and '— Recent health records · 假動物醫院 —' in t2 and '【' not in t2,f'{L} toggle keeps tidy English')
    h.layout(p,f'{L} en vet pack');h.close(p)
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()");p.wait_for_timeout(300)
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(700);z=p.evaluate(T)
    ok('醫院：假動物醫院' in z and '【活動統計】\n未記錄' in z,f'{L} zh unchanged')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 39:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
