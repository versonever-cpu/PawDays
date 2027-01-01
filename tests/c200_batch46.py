"""C200 batch 46 (129-130): with two or more living pets the sitter card and the vet pack start with pet chips; tapping one
rebuilds the sheet for that pet (edited text warns first, second tap switches). In the vet pack the four short 「從什麼時候開始」
picks share one row and the long 「依紀錄」 pick has its own row. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CH="[...document.querySelectorAll('.modal [data-pd-act=shPet]')].map(b=>b.innerText+':'+b.getAttribute('aria-pressed'))"
TXT="document.querySelector('#care-handoff-text').value"
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(500)
    ok(not p.query_selector('.modal [data-pd-shpets]'),f'{L} one living pet: no chips');h.close(p)
    p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for a,head in (('careHandoff',('— Pet sitter card —','【毛孩照護交接卡】')),('vetSummary',('— Vet visit prep —','【看診準備包】'))):
      for w in (390,320):
        p.set_viewport_size({'width':w,'height':844});p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(600)
        ok(p.evaluate(CH)==['假犬阿福:true','假犬小黃:false'],f'{L} {w} {a} 129 chips {p.evaluate(CH)}');h.layout(p,f'{L} {w} {a}');h.close(p)
      p.evaluate(f"handleAction('{a}')");p.wait_for_timeout(600)
      p.click('.modal [data-pd-act=shPet][data-pd-id=c200-dog2]');p.wait_for_timeout(800)
      t=p.evaluate(TXT);ok(p.evaluate("currentPet().name")=='假犬小黃' and t.startswith(head[1 if not en else 0]) and '假犬小黃' in t.split('\n')[1],f'{L} {a} 129 switched {t[:40]!r}')
      ok(p.evaluate("document.activeElement?.dataset.pdId")=='c200-dog2',f'{L} {a} focus stays on chip')
      p.fill('#care-handoff-text','改過');p.click('.modal [data-pd-act=shPet]:not(.on)');p.wait_for_timeout(300)
      ok(p.evaluate("currentPet().name")=='假犬小黃' and p.evaluate(TXT)=='改過',f'{L} {a} 129 edited text: first tap warns')
      p.click('.modal [data-pd-act=shPet]:not(.on)');p.wait_for_timeout(800)
      ok(p.evaluate("currentPet().name")=='假犬阿福',f'{L} {a} 129 second tap switches')
      if a=='vetSummary':
        g=p.evaluate("(()=>{const bs=[...document.querySelectorAll('.modal [data-b20-vet=since]')].map(b=>b.getBoundingClientRect());const l=document.querySelector('.modal [data-b21-since]')?.getBoundingClientRect();return [new Set(bs.map(r=>Math.round(r.top))).size,new Set(bs.map(r=>Math.round(r.width))).size,l?Math.round(l.top)>Math.round(bs[0].top):true]})()")
        ok(g[0] in (1,2) and g[1]==1 and g[2],f'{L} 130 since picks equal width, one row (2×2 at 320px) {g}')
      h.close(p)
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 46:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
