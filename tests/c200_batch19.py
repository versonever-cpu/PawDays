"""C200 batch 19 (084-085): 快記 "last" line — an item already logged today says when (「今天 11:00 已記：正常」), so a second person
does not log it again; in a shared cloud pet it also says who logged it (via the app's recorderSuffix). Fake data; the shared-pet
recorder is stubbed (no real Supabase, no second account). Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
LAST="Object.fromEntries([...document.querySelectorAll('.modal [data-pd-ql-row]')].map(r=>[r.dataset.pdQlRow,r.querySelector('[data-pd-ql-last]').textContent]))"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      p.click('#pd-fab');p.wait_for_timeout(300);L=p.evaluate(LAST)
      ok(L['water']=='今天 11:00 已記：正常',f'{tag} 084 today entry shows its time {L}')
      ok(L['stool'].startswith('上次：偏軟・'),f'{tag} 084 older entry keeps 「上次」 {L}')
      ok(L['dry']=='還沒有紀錄',f'{tag} 084 no entry unchanged')
      h.layout(p,f'{tag} 084 quick log');h.close(p)
      # 085 shared pet: who logged it
      p.evaluate("window.__rs=recorderSuffix;recorderSuffix=r=>r?.kind==='water'?' · 記錄：假媽媽':''")
      p.click('#pd-fab');p.wait_for_timeout(300);L=p.evaluate(LAST)
      ok(L['water']=='今天 11:00 已記：正常 · 記錄：假媽媽',f'{tag} 085 recorder shown {L}')
      h.layout(p,f'{tag} 085 quick log with recorder');h.close(p)
      p.evaluate("recorderSuffix=window.__rs")
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.click('#pd-fab');p.wait_for_timeout(300);L=p.evaluate(LAST)
      ok(L['water']=='Today 11:00 AM: Usual' and L['stool'].startswith('Last: Soft'),f'{tag} 084 English {L}')
      h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 19:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
