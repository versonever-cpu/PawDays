"""C200 batch 22 (089): the home 今日待辦 line said 「1 項待完成 · 1 項已到時間」, which read like two items. It now says
「1 項待完成（已到時間）」, 「2 項待完成（其中 1 項已到時間）」, 「2 項待完成（都已到時間）」 and the English equivalents.
Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CAP="document.querySelector('#screen .today-tasks progress + p.caption')?.textContent"
ADD="(t=>{const m=meta.state.medications.find(x=>x.id==='m1');meta.state.medications.push({...structuredClone(m),id:'c200-m'+t.replace(':',''),name:'假藥'+t,reminder_time:t});saveGuest();render()})"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    ok(p.evaluate(CAP)=='1 項待完成（已到時間）',f'{tag} 089 one late: {p.evaluate(CAP)}')
    p.evaluate(ADD+"('21:00')");p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='2 項待完成（其中 1 項已到時間）',f'{tag} 089 one of two late: {p.evaluate(CAP)}')
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='2 to do (1 due now)',f'{tag} 089 English one of two: {p.evaluate(CAP)}')
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()")
    p.evaluate("(()=>{meta.state.medications=meta.state.medications.filter(x=>x.id!=='c200-m2100');saveGuest();render()})()");p.evaluate(ADD+"('07:00')");p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='2 項待完成（都已到時間）',f'{tag} 089 both late: {p.evaluate(CAP)}')
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='2 to do (all due now)',f'{tag} 089 English both late: {p.evaluate(CAP)}')
    p.evaluate("render();render()");p.wait_for_timeout(200)
    ok(p.evaluate(CAP)=='2 to do (all due now)',f'{tag} 089 stable after re-render')
    h.layout(p,f'{tag} home')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 22:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
