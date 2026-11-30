"""C200 batch 9 (051-054): with 2+ living pets, name chips under 快記 switch the pet inside 「記一筆」.
Fake data only (two living dogs + one rainbow cat). 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      # 051 one living pet (+ rainbow cat): no chips
      p.click('#pd-fab');p.wait_for_timeout(200)
      ok(p.locator('.modal [data-pd-act=qlPet]').count()==0,f'{tag} 051 one living pet: no pet chips');h.close(p)
      p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
      dog=p.evaluate("currentPet().id");n0=p.evaluate("meta.state.health_observations.length")
      p.click('#pd-fab');p.wait_for_timeout(200)
      chips=p.evaluate("[...document.querySelectorAll('.modal [data-pd-act=qlPet]')].map(b=>[b.dataset.pdId,b.getAttribute('aria-pressed')])")
      ok(chips==[[dog,'true'],['c200-dog2','false']],f'{tag} 051 chips for the two living dogs, rainbow cat left out: {chips}')
      # 052 switching changes the pet and the sheet, saves nothing
      p.click('.modal [data-pd-act=qlPet][data-pd-id=c200-dog2]');p.wait_for_timeout(300)
      ok(p.evaluate("currentPet().id")=='c200-dog2' and p.evaluate("document.querySelector('.modal [data-pd-ql]').dataset.pdQlPet")=='c200-dog2',f'{tag} 052 switched to 小黃, sheet rebuilt for 小黃')
      ok('假犬小黃' in p.inner_text('.modal .pd-ql-h') and p.evaluate("meta.state.health_observations.length")==n0,f'{tag} 052 header says 小黃 and nothing was saved')
      ok(p.evaluate("document.activeElement?.dataset?.pdId")=='c200-dog2',f'{tag} 052 focus stays on the chosen chip')
      # 053 a save goes to the chosen pet
      p.click('.modal [data-pd-id="stool:formed"]');p.wait_for_timeout(300)
      ok(p.evaluate("meta.state.health_observations.at(-1).pet_id")=='c200-dog2' and '小黃' in p.evaluate("document.getElementById('toast').textContent"),f'{tag} 053 saved for 小黃')
      h.layout(p,f'{tag} 054 sheet with pet chips')
      # 053 an open activity timer still blocks switching
      p.evaluate("window.__wso=walkSessionOpen;walkSessionOpen=()=>true")
      p.click(f'.modal [data-pd-act=qlPet][data-pd-id="{dog}"]');p.wait_for_timeout(300)
      ok(p.evaluate("currentPet().id")=='c200-dog2' and '計時' in p.evaluate("document.getElementById('toast').textContent"),f'{tag} 053 open timer blocks the switch')
      p.evaluate("walkSessionOpen=window.__wso");h.close(p)
      # 054 English
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.click('#pd-fab');p.wait_for_timeout(200)
      ok(p.locator('.modal [role=group][aria-label="Switch pet"] [data-pd-act=qlPet]').count()==2,f'{tag} 054 English group label')
      h.layout(p,f'{tag} 054 English sheet with chips');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 9:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
