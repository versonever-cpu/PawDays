"""C200 batch 49 (133): each quick-log row shows a 7-dot strip for the last 7 days (green = first choice, amber = other,
hollow = not logged) with a spoken summary; rows with no entries in 7 days show no strip. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
DOTS="(k)=>{const s=document.querySelector('.modal [data-pd-ql-row=\"'+k+'\"] .pd-ql-7');return s?[[...s.children].map(d=>d.classList.contains('ok')?'g':d.classList.contains('alt')?'a':'-').join(''),s.getAttribute('aria-label')]:null}"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("pdFabSheet()");p.wait_for_timeout(400)
    before={k:p.evaluate(DOTS,k) for k in ('water','dry','stool','urine')}
    p.click('.modal [data-pd-id="stool:soft"]');p.wait_for_timeout(500)
    p.click('.modal [data-pd-id="urine:usual"]');p.wait_for_timeout(500)
    s=p.evaluate(DOTS,'stool');u=p.evaluate(DOTS,'urine')
    ok(s and s[0][-1]=='a',f'{L} 133 soft poop today is amber {s} (before {before["stool"]})')
    ok(u and u[0][-1]=='g',f'{L} 133 usual pee today is green {u}')
    ok(s and len(s[0])==7,f'{L} 133 seven dots')
    ok(s and (('Last 7 days: formed' in s[1] and 'other' in s[1]) if en else ('近 7 天：成形' in s[1] and '其他' in s[1])),f'{L} 133 spoken summary {s and s[1]}')
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(200)
      ok(p.evaluate("[...document.querySelectorAll('.modal .pd-ql-7')].every(s=>{const r=s.getBoundingClientRect(),k=s.closest('.pd-ql-k').getBoundingClientRect();return r.right<=k.right+1&&r.height>=6})"),f'{L} {w} strip inside label column')
      h.layout(p,f'{L} {w} quick log dots')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 49:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
