"""C200 batch 24 (091-092): the 今日待辦 sheet subtitle used an ISO date (「假犬阿福 · 2026-11-30 · 1 項待完成」). It now reads
「假犬阿福 · 11/30（一）· 1 項待完成」, and with nothing left 「都完成了 ✅」 / "All done ✅". Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CAP="document.querySelector('.modal .all-tasks')?.previousElementSibling?.textContent"
OPEN="handleAction('todayTasks')"
EN="localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()"
ZH="localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');render()"
NOMED="(()=>{meta.state.medications=[];meta.state.care_routines=[];saveGuest();render()})()"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    p.evaluate(OPEN);p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='假犬阿福 · 11/30（一）· 1 項待完成',f'{tag} 091 zh date: {p.evaluate(CAP)}')
    h.layout(p,f'{tag} tasks sheet');h.close(p)
    p.evaluate(EN);p.wait_for_timeout(300);p.evaluate(OPEN);p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='假犬阿福 · Nov 30, 2026 · 1 to do',f'{tag} 091 English untouched: {p.evaluate(CAP)}');h.close(p)
    p.evaluate(NOMED);p.wait_for_timeout(200);p.evaluate(OPEN);p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='假犬阿福 · Nov 30, 2026 · All done ✅',f'{tag} 092 English all done: {p.evaluate(CAP)}');h.close(p)
    p.evaluate(ZH);p.wait_for_timeout(300);p.evaluate(OPEN);p.wait_for_timeout(300)
    ok(p.evaluate(CAP)=='假犬阿福 · 11/30（一）· 都完成了 ✅',f'{tag} 092 zh all done: {p.evaluate(CAP)}')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 24:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
