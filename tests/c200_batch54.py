"""C200 batch 54 (138-139).
138: when a quick-log row was not the first choice two or more days in a row (ending today or yesterday), the row says so under
     the 7 dots (「連 2 天不同」, spoken 「連 2 天和平常不同」/"2 days not formed"). It only counts records; no advice.
139: an entry added for yesterday (「其他時間」 later than now) no longer locks today's row as 「已記」: the row says
     「已補記昨天：偏軟」 with its own 復原, the choices stay, and today's progress does not count it. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
ST="(k)=>{const e=document.querySelector('.modal [data-pd-ql-row=\"'+k+'\"] .pd-ql-streak');return e?e.textContent+'|'+e.dataset.full+'|'+e.getAttribute('aria-hidden')+'|'+e.previousElementSibling.getAttribute('aria-label').includes(e.dataset.full):''}"
LAST="(k)=>document.querySelector('.modal [data-pd-ql-row=\"'+k+'\"] [data-pd-ql-last]')?.textContent||''"
def yesterday(p,choice):
  p.evaluate("close()");p.wait_for_timeout(200);p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal [data-pd-act=qlAt]');p.wait_for_timeout(200)
  p.fill('.modal [data-pd-ql-at]','21:00');p.dispatch_event('.modal [data-pd-ql-at]','change');p.wait_for_timeout(200)
  p.click(f'.modal [data-pd-id="{choice}"]');p.wait_for_timeout(600)
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    ok(p.evaluate(ST,'stool')=='',f'{L} 138 one soft day (11/28) has no streak')
    p.click('.modal [data-pd-id="urine:less"]');p.wait_for_timeout(500)
    ok(p.evaluate(ST,'urine')=='',f'{L} 138 one day is not a streak')
    prog0=p.evaluate("document.querySelector('.modal [data-pd-ql-prog]').textContent")
    yesterday(p,'stool:soft')
    t=p.evaluate(LAST,'stool');ok(t==('Added for yesterday: Soft' if en else '已補記昨天：偏軟'),f'{L} 139 past entry label {t!r}')
    ok(p.evaluate("document.querySelectorAll('.modal [data-pd-ql-row=stool] [data-pd-act=ql]').length")==4,f'{L} 139 choices stay for today')
    ok(p.evaluate("document.querySelector('.modal [data-pd-ql-prog]').textContent")==prog0,f'{L} 139 today progress unchanged {prog0}')
    t=p.evaluate(ST,'stool');ok(t==('2 days not formed|2 days in a row not formed|true|true' if en else '連 2 天不同|連 2 天和平常不同|true|true'),f'{L} 138 streak {t!r}')
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(200);h.layout(p,f'{L} {w} quick log past entry')
      g=p.evaluate("(()=>{const u=document.querySelector('.modal .pd-ql-undo-past').getBoundingClientRect(),l=document.querySelector('.modal [data-pd-ql-row=stool] [data-pd-ql-last]').getBoundingClientRect();return [u.height,u.top-l.bottom,u.left-l.right]})()")
      ok(g[0]>=44 and (g[1]>=7.5 or g[2]>=7.5),f'{L} {w} 139 undo 44px tall, 8px under its line {g}')
    p.click('.modal .pd-ql-undo-past');p.wait_for_timeout(500)
    ok(p.evaluate("observationRows('stool',currentPet()).every(o=>o.occurred_on!=='2026-11-29')"),f'{L} 139 undo removes the past entry')
    ok(p.evaluate(ST,'stool')=='' and not p.evaluate("!!document.querySelector('.modal .pd-ql-undo-past')"),f'{L} 139 streak and undo gone')
    yesterday(p,'stool:soft');p.evaluate("close()");p.wait_for_timeout(200);p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal [data-pd-id="stool:liquid"]');p.wait_for_timeout(600)
    t=p.evaluate(LAST,'stool');ok(t==('Logged: Watery' if en else '已記：水狀'),f'{L} 139 today logged after the past entry {t!r}')
    t=p.evaluate(ST,'stool');ok(t==('3 days not formed|3 days in a row not formed|true|true' if en else '連 3 天不同|連 3 天和平常不同|true|true'),f'{L} 138 streak grows {t!r}')
    ok(p.evaluate("getComputedStyle(document.querySelector('.modal .pd-ql-streak')).color")!=p.evaluate("getComputedStyle(document.querySelector('.modal [data-pd-ql-last]')).color"),f'{L} 138 streak coloured')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 54:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
