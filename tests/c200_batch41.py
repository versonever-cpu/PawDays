"""C200 batch 41 (123): the 🕒 in 快記's time row opens a time field for anything earlier than the four quick choices.
07:15 saves at 07:15 today (toast 「（今天 07:15）」); a time later than now saves as yesterday; picking a quick choice
closes the field again. No other add-on attaches extra time chips to it. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
LAST="(()=>{const o=meta.state.health_observations.at(-1),d=new Date(o.occurred_at);return [o.occurred_on,d.getHours()+':'+d.getMinutes(),document.getElementById('toast').innerText]})()"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.evaluate("pdFabSheet()");p.wait_for_timeout(300)
      ok(not p.query_selector('.modal [data-pd-ql-at]'),f'{L} {w} field closed by default')
      p.click('.modal .pd-ql-clk');p.wait_for_timeout(300)
      ok(p.evaluate("document.activeElement?.matches('[data-pd-ql-at]')"),f'{L} {w} field opens focused')
      ok(not p.query_selector('.modal .pd-ql-ago [data-r29-quick]') and not p.query_selector('.modal .pd-ql-at + [data-r29-quick]'),f'{L} {w} no extra time chips')
      cw=p.evaluate("document.querySelector('.modal .pd-ql-clk').getBoundingClientRect().width");ok(cw<=48,f'{L} {w} clock stays small {cw}')
      h.layout(p,f'{L} {w} quick log other time');h.close(p)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal .pd-ql-clk');p.fill('.modal [data-pd-ql-at]','07:15');p.wait_for_timeout(200)
    ok(p.evaluate("document.querySelectorAll('.modal .pd-ql-t.on').length")==0,f'{L} quick choices unpressed')
    p.click('.modal [data-pd-id="urine:usual"]');p.wait_for_timeout(500)
    r=p.evaluate(LAST);ok(r[0]=='2026-11-30' and r[1]=='7:15' and (('Today 7:15 AM' in r[2]) if en else ('（今天 07:15）' in r[2])),f'{L} 123 today {r}')
    p.fill('.modal [data-pd-ql-at]','23:30');p.wait_for_timeout(200);p.click('.modal [data-pd-id="stool:soft"]');p.wait_for_timeout(500)
    r=p.evaluate(LAST);ok(r[0]=='2026-11-29' and r[1]=='23:30' and (('Yesterday 11:30 PM' in r[2]) if en else ('（昨天 23:30）' in r[2])),f'{L} 123 yesterday {r}')
    p.click('.modal .pd-ql-t[data-pd-id="30"]');p.wait_for_timeout(300)
    ok(not p.query_selector('.modal [data-pd-ql-at]') and p.evaluate("document.querySelector('.modal .pd-ql-t.on')?.dataset.pdId")=='30',f'{L} quick choice closes field')
    h.close(p);p.evaluate("pdFabSheet()");p.wait_for_timeout(300)
    ok(not p.query_selector('.modal [data-pd-ql-at]') and p.evaluate("document.querySelector('.modal .pd-ql-t.on')?.dataset.pdId")=='0',f'{L} reopening resets to now')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 41:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
