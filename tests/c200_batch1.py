"""C200 batch 1 (001-010): fixes from the C100 run. Fake data only (one living dog, one rainbow cat), 390/320px, light/dark.
Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
def modal_text(p):return p.evaluate("document.querySelector('.modal')?.innerText||''")
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      # 001 adherence wording (nothing logged for 假藥一號)
      a=p.evaluate("adherenceText(meta.state.medications[0])")
      ok(a.startswith('近 7 天已記吃藥 0/') and '有吃' not in a,f'{tag} 001 adherence says 已記吃藥, not 有吃: {a}')
      # 002 the vet pack uses the same sentence
      p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(300)
      v=p.evaluate("(document.querySelector('.modal textarea')?.value||'')+(document.querySelector('.modal')?.innerText||'')")
      ok('已記吃藥' in v and '有吃' not in v,f'{tag} 002 vet pack shows 已記吃藥 and no 有吃')
      h.layout(p,f'{tag} 007 vet pack');h.close(p)
      # 003/004 raw network errors become Chinese
      for raw,want in [('TypeError: Failed to fetch dynamically imported module: https://esm.sh/x','雲端元件沒有載入'),('TypeError: Importing a module script failed.','雲端元件沒有載入'),('error loading dynamically imported module','雲端元件沒有載入'),('TypeError: Failed to fetch','網路連不上'),('Load failed','網路連不上'),('NetworkError when attempting to fetch resource.','網路連不上')]:
        p.evaluate("m=>toast('雲端尚未連線，本機試用可繼續：'+m)",raw);p.wait_for_timeout(60)
        t=p.evaluate("[...document.querySelectorAll('.toast,[role=status],[aria-live]')].map(e=>e.innerText).join(' | ')")
        ok(want in t and 'fetch' not in t.lower() and 'module' not in t.lower(),f'{tag} 003/004 "{raw[:32]}" shows {want}')
      for raw,want in [('TypeError: Failed to fetch','網路連不上'),('Load failed','網路連不上'),('TypeError: Failed to fetch dynamically imported module: x','雲端元件沒有載入')]:
        p.evaluate("m=>toast(m,'error')",raw);p.wait_for_timeout(60)
        t=p.evaluate("[...document.querySelectorAll('.toast,[role=status],[aria-live]')].map(e=>e.innerText).join(' | ')")
        ok(want in t and 'fetch' not in t.lower(),f'{tag} 004 bare "{raw[:28]}" shows {want}')
      p.evaluate("toast('未能儲存：請填寫名字')");p.wait_for_timeout(60)
      t=p.evaluate("[...document.querySelectorAll('.toast,[role=status],[aria-live]')].map(e=>e.innerText).join(' | ')")
      ok('請填寫名字' in t,f'{tag} 004 ordinary Chinese errors are untouched')
      # 005 rainbow cat: no lost poster in 緊急與走失; living dog keeps it
      p.evaluate("handleAction('emergencySheet')");p.wait_for_timeout(200)
      ok(p.locator('.modal [data-action=lostPoster]').count()==1,f'{tag} 005 living dog still has the lost poster button')
      h.layout(p,f'{tag} 007 dog emergency sheet');h.close(p)
      p.evaluate("changePet('c100-cat')");p.wait_for_timeout(150)
      cur=p.evaluate("currentPet()?.id")
      ok(cur=='c100-cat',f'{tag} switched to the rainbow cat ({cur})')
      p.evaluate("handleAction('emergencySheet')");p.wait_for_timeout(200)
      ok(p.locator('.modal').count()==1 and p.locator('.modal [data-action=lostPoster]').count()==0 and p.locator('.modal [data-action=emergencyCard]').count()==1,f'{tag} 005 rainbow cat sheet has the emergency card but no lost poster')
      h.layout(p,f'{tag} 007 cat emergency sheet');h.close(p)
      # 006 English
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.evaluate("changePet(meta.state.pets[0].id)");a=p.evaluate("adherenceText(meta.state.medications[0])")
      ok(a.startswith('logged on 0 of') and '近' not in a,f'{tag} 006 English adherence: {a}')
      p.evaluate("toast('雲端尚未連線，本機試用可繼續：TypeError: Failed to fetch dynamically imported module: x')");p.wait_for_timeout(80)
      t=p.evaluate("[...document.querySelectorAll('.toast,[role=status],[aria-live]')].map(e=>e.innerText).join(' | ')")
      ok('did not load' in t and 'dynamically' not in t,f'{tag} 006 English toast: {t[-110:]}')
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 1:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
