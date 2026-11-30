"""C200 batch 31 (107-108): 所有毛孩今天 said 「已完成 0 · 待完成 0 · 已到時間 1」, as if nothing was left. Due-now items count as
to-dos: 「1 項待完成（已到時間）」, 「都完成了 ✅ · 已完成 1」, 「今天沒有待辦」, matching the home card. Fake data; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
def line(p):
  p.evaluate("handleAction('mcAllPets')");p.wait_for_timeout(300)
  t=p.evaluate("document.querySelector('[data-mc-all] [data-mc-pet] small').textContent");return t
ADD="(t=>{const m=meta.state.medications.find(x=>x.id==='m1');meta.state.medications.push({...structuredClone(m),id:'c200-m'+t.replace(':',''),name:'假藥'+t,reminder_time:t,dose_times:[t]});saveGuest();render()})"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    for en in (0,1):
      L=tag+(' en' if en else ' zh')
      if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
      t=line(p);ok(t==('1 to do (due now)' if en else '1 項待完成（已到時間）'),f'{L} 107 one due {t!r}')
      h.layout(p,f'{L} all pets');h.close(p)
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()")
    p.evaluate(ADD+"('21:00')");p.wait_for_timeout(200)
    t=line(p);ok(t=='2 項待完成（其中 1 項已到時間）',f'{tag} 107 two, one due {t!r}');h.close(p)
    p.evaluate("(()=>{meta.state.medications=[];meta.state.care_routines=[];saveGuest();render()})()");p.wait_for_timeout(200)
    t=line(p);ok(t=='今天沒有待辦',f'{tag} 108 nothing scheduled {t!r}');h.close(p)
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    t=line(p);ok(t=='Nothing due today',f'{tag} 108 English nothing scheduled {t!r}');h.close(p)
    ok(p.evaluate("mcDayLine(0,0,2,1)")=='All done ✅ · 2 done · 1 skipped',f'{tag} 108 all done English')
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()")
    ok(p.evaluate("mcDayLine(0,0,2,0)")=='都完成了 ✅ · 已完成 2' and p.evaluate("mcDayLine(0,2,0,0)")=='2 項待完成（都已到時間）',f'{tag} 108 all done / all due')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 31:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
