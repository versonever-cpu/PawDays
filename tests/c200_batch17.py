"""C200 batch 17 (079-082, 088): English share sheets (sitter card, vet pack). The preview is translated after its sections were built,
so every tick showed the Chinese 「預覽有手動修改」 warning and regenerating put Chinese text back; and unticking
「包含晶片號碼」 kept "Microchip number: …". Now sections follow the translation, the chip filter knows the English line and the
option reads in English. Chinese is unchanged; manual edits still get the keep/regenerate choice. Fake data; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
TXT="document.querySelector('.modal #care-handoff-text').value"
WARN="!!document.querySelector('.modal [data-share-warning]')"
def opn(p,a):
  p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(500);p.evaluate("document.querySelector('.modal details.share-options').open=true")
def tick(p,sel):p.click(f'.modal {sel}');p.wait_for_timeout(300)
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      # Chinese unchanged
      opn(p,'careHandoff');tick(p,'[data-share-part=chip]')
      t=p.evaluate(TXT);ok('晶片號碼' not in t and not p.evaluate(WARN),f'{tag} 079 zh chip filter as before')
      h.close(p)
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      opn(p,'careHandoff')
      lab=p.evaluate("document.querySelector('.modal [data-share-part=chip]').closest('label').textContent.trim()")
      ok(lab=='Include microchip number (sensitive)',f'{tag} 080 English option label: {lab}')
      ok('(ongoing)' in p.evaluate(TXT) and '長期' not in p.evaluate(TXT),f'{tag} 088 (長期) shows as (ongoing)')
      ok('Every day at 8:00 AM' in p.evaluate(TXT) and not re.search(r'Every day \d',p.evaluate(TXT)),f'{tag} 112 Every day at 8:00 AM, like the vet pack')
      tick(p,'[data-share-part=chip]');t=p.evaluate(TXT)
      ok('Microchip number' not in t and not p.evaluate(WARN),f'{tag} 079 English: chip removed, no manual-edit warning')
      ok(not re.search(r'【|毛孩：|製作：',t),f'{tag} 081 regenerated text stays English')
      ok('Every day at 8:00 AM' in t,f'{tag} 112 still says Every day at after regenerating')
      ok(t.rstrip().endswith('update itself.'),f'{tag} 081 closing line stays English: {t[-60:]!r}')
      tick(p,'[data-share-part=chip]');t=p.evaluate(TXT)
      ok('Microchip number: 900000000000001' in t and not p.evaluate(WARN),f'{tag} 079 ticking it back restores the chip line')
      # untick a section
      n=p.evaluate("[...document.querySelectorAll('.modal [data-share-part]')].findIndex(c=>c.closest('label').textContent.includes('Vet clinic')||c.closest('label').textContent.includes('獸醫診所'))")
      ok(n>=0,f'{tag} 081 vet clinic section option found')
      p.evaluate(f"document.querySelectorAll('.modal [data-share-part]')[{n}].click()");p.wait_for_timeout(300);t=p.evaluate(TXT)
      ok('— Vet clinic —' not in t and '— Medications —' in t and not p.evaluate(WARN),f'{tag} 081 English section untick works')
      # 082 manual edit still asks
      p.fill('.modal #care-handoff-text',p.evaluate(TXT)+'\nmy note');p.evaluate(f"document.querySelectorAll('.modal [data-share-part]')[{n}].click()");p.wait_for_timeout(300)
      ok(p.evaluate(WARN),f'{tag} 082 manual edit still gets the keep/regenerate choice')
      h.layout(p,f'{tag} English share sheet');h.close(p)
      # vet pack English: a section untick does not warn
      opn(p,'vetSummary')
      p.evaluate("document.querySelectorAll('.modal [data-share-part]')[1].click()");p.wait_for_timeout(300)
      ok(not p.evaluate(WARN) and not re.search(r'【',p.evaluate(TXT)),f'{tag} 081 English vet pack untick: no warning, stays English')
      h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 17:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
