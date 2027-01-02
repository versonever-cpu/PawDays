"""C200 batch 10 (055-058): a time row in 快記 (剛剛／30 分前／1 小時前／2 小時前) for entries logged a little late.
Fake data only. 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
LAST="(()=>{const o=meta.state.health_observations.at(-1),d=new Date(o.occurred_at);return [o.kind,o.status,d.getHours()+':'+String(d.getMinutes()).padStart(2,'0'),o.occurred_on]})()"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      p.click('#pd-fab');p.wait_for_timeout(200)
      pr=p.evaluate("[...document.querySelectorAll('.modal [data-pd-act=qlAgo]')].map(b=>b.dataset.pdId+':'+b.getAttribute('aria-pressed'))")
      ok(pr==['0:true','30:false','60:false','120:false'],f'{tag} 055 time row, 剛剛 chosen by default: {pr}')
      # 056 save uses the chosen time
      p.click('.modal [data-pd-act=qlAgo][data-pd-id="60"]');p.wait_for_timeout(100)
      ok(p.evaluate("document.querySelector('.modal [data-pd-act=qlAgo][data-pd-id=\"60\"]').getAttribute('aria-pressed')")=='true',f'{tag} 055 1 小時前 pressed')
      n0=p.evaluate("meta.state.health_observations.length")
      p.click('.modal [data-pd-id="water:less"]');p.wait_for_timeout(300)
      last=p.evaluate(LAST)
      ok(last[:3]==['water','less','18:00'] and p.evaluate("meta.state.health_observations.length")==n0+1,f'{tag} 056 saved at 18:00: {last}')
      t=p.evaluate("document.getElementById('toast').textContent")
      ok('（1 小時前）' in t,f'{tag} 057 toast names the time: {t}')
      ok(p.evaluate("document.querySelector('.modal .pd-ql-t.on')?.dataset.pdId")=='60',f'{tag} 055 time choice kept for the next item in the same sheet')
      p.click('.modal [data-pd-id="stool:formed"]');p.wait_for_timeout(300)
      ok(p.evaluate(LAST)[2]=='18:00',f'{tag} 056 second item uses the same time')
      h.layout(p,f'{tag} 055 sheet with time row')
      h.close(p)
      # 055 reopening resets to 剛剛
      p.click('#pd-fab');p.wait_for_timeout(200)
      ok(p.evaluate("document.querySelector('.modal .pd-ql-t.on')?.dataset.pdId")=='0',f'{tag} 055 reopening resets to 剛剛')
      p.click('.modal [data-pd-id="urine:usual"]');p.wait_for_timeout(300)
      ok(p.evaluate(LAST)[2]=='19:00' and '前）' not in p.evaluate("document.getElementById('toast').textContent"),f'{tag} 056 剛剛 saves now with no time note')
      h.close(p)
      # 058 just after midnight: "2 小時前" lands yesterday but Undo stays available today
      p.evaluate("(()=>{const D=Date,base=new D(2026,11,1,0,30).getTime(),off=base-D.now();window.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+off)}static now(){return D.now()+off}}})()")
      p.click('#pd-fab');p.wait_for_timeout(200)
      p.click('.modal [data-pd-act=qlAgo][data-pd-id="120"]');p.click('.modal [data-pd-id="dry:finished"]');p.wait_for_timeout(300)
      last=p.evaluate(LAST)
      ok(last[3]=='2026-11-30' and last[2]=='22:30',f'{tag} 058 2 小時前 at 00:30 is yesterday 22:30: {last}')
      ok(p.locator('.modal [data-pd-ql-row=dry] [data-pd-act=qlUndo]').count()==1,f'{tag} 058 Undo still offered')
      p.click('.modal [data-pd-ql-row=dry] [data-pd-act=qlUndo]');p.wait_for_timeout(300)
      ok(p.evaluate("meta.state.health_observations.some(o=>o.kind==='appetite'&&o.occurred_on==='2026-11-30'&&new Date(o.occurred_at).getHours()===22)")==False,f'{tag} 058 undo removed it')
      h.close(p)
      # 055 switching pet inside the sheet keeps the chosen time
      p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
      p.click('#pd-fab');p.wait_for_timeout(200)
      p.click('.modal [data-pd-act=qlAgo][data-pd-id="30"]');p.click('.modal [data-pd-act=qlPet][data-pd-id=c200-dog2]');p.wait_for_timeout(300)
      ok(p.evaluate("document.querySelector('.modal .pd-ql-t.on')?.dataset.pdId")=='30',f'{tag} 055 time kept after switching pet')
      h.close(p)
      # English
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.click('#pd-fab');p.wait_for_timeout(200)
      lab=p.evaluate("[...document.querySelectorAll('.modal [role=group][aria-label=When] .pd-ql-t')].map(b=>b.textContent)")
      ok(lab==['Just now','30 min ago','1 hr ago','2 hr ago'],f'{tag} 057 English labels {lab}')
      p.click('.modal [data-pd-act=qlAgo][data-pd-id="30"]');p.click('.modal [data-pd-id="water:usual"]');p.wait_for_timeout(300)
      t=p.evaluate("document.getElementById('toast').textContent")
      ok('(30 min ago)' in t,f'{tag} 057 English toast {t}')
      h.layout(p,f'{tag} English sheet with time row');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 10:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
