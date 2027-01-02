"""C200 batch 32 (109): in 設定 › 紀念日, a birthday with no date still offered 「⏰ 提醒」, which only opened a sheet telling the owner
to edit the pet first. The button now reads 「✎ 填日期」 / "✎ Add date" and opens the pet profile; dated rows keep 「⏰ 提醒」.
Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
BTN="[...document.querySelectorAll('.modal .entry')].filter(e=>/🎂|🏡/.test(e.textContent)).map(e=>[e.querySelector('strong').textContent,e.querySelector('button').textContent,e.querySelector('button').dataset.action])"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for en in (0,1):
      L=tag+(' en' if en else ' zh')
      if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
      p.evaluate("handleAction('account')");p.wait_for_timeout(500)
      r=p.evaluate(BTN)
      ok(r[0][1:]==[('✎ Add date' if en else '✎ 填日期'),'editPet'],f'{L} 109 no-date birthday {r}')
      ok(r[1][2]=='anniversarySettings' and '⏰' in r[1][1],f'{L} 109 dated gotcha day keeps the reminder {r}')
      h.layout(p,f'{L} settings')
      p.evaluate("[...document.querySelectorAll('.modal .entry')].find(e=>e.textContent.includes('🎂')).querySelector('button').click()");p.wait_for_timeout(500)
      ok(p.evaluate("!!document.querySelector('.modal #field-joined_on, .modal [name=birthday]')"),f'{L} 109 opens the pet profile')
      h.close(p)
    p.evaluate("(()=>{currentPet().birthday='2020-03-05';saveGuest();render()})()");p.evaluate("handleAction('account')");p.wait_for_timeout(500)
    r=p.evaluate(BTN);ok(r[0][2]=='anniversarySettings',f'{tag} 109 once a birthday is set the reminder returns {r}');h.close(p)
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 32:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
