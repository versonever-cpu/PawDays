"""C200 batch 12 (063-064): 💩 rows get their own outline icon (it shared 喝水's drop); the chosen 快記 time chip shows ✓ like the pet chip.
Fake data only. 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      for en in (False,True):
        if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        t=tag+(' en' if en else ' zh')
        p.click('#pd-fab');p.wait_for_timeout(300)
        ics=p.evaluate("Object.fromEntries([...document.querySelectorAll('.modal [data-pd-ql-row]')].map(r=>[r.dataset.pdQlRow,r.querySelector('[data-ic]')?.dataset.ic||r.querySelector('svg')?.closest('[data-ic]')?.dataset.ic||'']))")
        ok(ics.get('stool')=='stool' and ics.get('water')=='drop',f'{t} 063 poop and water icons differ {ics}')
        mk=p.evaluate("['stool','water'].map(k=>getComputedStyle(document.querySelector('.modal [data-pd-ql-row='+k+'] .pd-ic')).maskImage||getComputedStyle(document.querySelector('.modal [data-pd-ql-row='+k+'] .pd-ic')).webkitMaskImage)")
        ok(mk[0].startswith('url(') and mk[0]!=mk[1],f'{t} 063 poop icon drawn with its own mask')
        before=p.evaluate("getComputedStyle(document.querySelector('.modal .pd-ql-t.on'),'::before').content")
        ok('✓' in before,f'{t} 064 chosen time chip has ✓ ({before})')
        p.click('.modal [data-pd-act=qlAgo][data-pd-id="120"]')
        ok(p.evaluate("[...document.querySelectorAll('.modal .pd-ql-t')].map(b=>getComputedStyle(b,'::before').content.includes('✓'))")==[False,False,False,True],f'{t} 064 ✓ moves with the choice')
        h.layout(p,f'{t} 064 time row with ✓');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 12:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
