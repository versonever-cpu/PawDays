"""C200 batch 51 (135): Boss 12/01「所有按鈕欄位不可以黏在一起」 — the 8px scan from batch 42 now also covers the 設定 tab and
every tab with all folded sections opened and two pets, zh/en at 390/320. Fixed: the lifted 「隱藏倒數」 link sat 7px under the
「完成紀錄保留設定」 button (English). Grouped settings lists (one rounded box split by 1px lines) count as one control, like tile
panels. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAPS=re.search(r'GAPS="""(.*?)"""',(ROOT/'tests/c200_batch42.py').read_text(),re.S).group(1)
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844})
      for tab in ('home','diary','health','walk','fund','settings'):
        if tab=='settings':p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300);p.click('.pd-set-tab')
        else:p.evaluate(f"meta.tab='{tab}';render()")
        p.wait_for_timeout(500)
        g=p.evaluate(GAPS);ok(not g,f'{L} {w} 135 {tab} no stuck controls {g[:4]}')
        p.evaluate("(document.querySelector('.modal')||document.querySelector('#screen')).querySelectorAll('details:not([open])').forEach(d=>d.open=true)");p.wait_for_timeout(300)
        g=p.evaluate(GAPS);ok(not g,f'{L} {w} 135 {tab} (all open) no stuck controls {g[:4]}')
        h.layout(p,f'{L} {w} {tab} all open')
        if tab=='settings':h.close(p)
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 51:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
