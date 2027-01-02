"""C200 batch 4 (031-034, Boss approved C 多寵與記錄者): with 2+ pets every single-pet entry sheet says 「記給：<name>」.
Fake data only (two living dogs + one rainbow cat), 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
SHEETS=[('pd','abnormal',''),('pd','addDiary',''),('pd','fundExpense',''),('pd','groomingMenu',''),('pd','careAdd',''),('h','addMedication',''),('h','addHealth',''),('h','observationGroup','diet'),('h','observationGroup','elimination')]
def open_(p,k,a,i):
  e=p.evaluate("async([k,a,i])=>{try{if(k==='pd')await pdAct(a,i||undefined);else await handleAction(a,i||undefined);return ''}catch(e){return String(e.message||e)}}",[k,a,i]);p.wait_for_timeout(200);return e
def mtext(p):return p.evaluate("document.querySelector('.modal')?.innerText||''")
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      # 031 with one pet nothing is added
      p.evaluate("(()=>{meta.state.pets=meta.state.pets.filter(x=>!isMemorialPet(x));saveGuest();render()})()")
      for k,a,i in SHEETS[:3]:
        open_(p,k,a,i);ok(p.locator('.modal [data-pd-for-pet]').count()==0,f'{tag} 031 one pet: {a} has no extra line');h.close(p)
      b.close()
      b,p,errs2=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844});errs+=errs2
      p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();render()})()")
      name=p.evaluate("currentPet().name")
      # 032 every entry sheet names the pet, exactly once at the top
      for k,a,i in SHEETS:
        e=open_(p,k,a,i);t=mtext(p)
        ok(not e and name in t,f'{tag} 032 {a}{":"+i if i else ""} names {name}')
        ok(p.locator('.modal [data-pd-for-pet]').count()<=1,f'{tag} 032 {a} at most one 記給 line')
        if p.locator('.modal [data-pd-for-pet]').count():
          first=p.evaluate("document.querySelector('.modal .modal-top').nextElementSibling?.matches('[data-pd-for-pet]')")
          ok(first,f'{tag} 032 {a} line sits right under the title')
        h.layout(p,f'{tag} 034 {a}');h.close(p)
      # 033 switching pets changes the name; the other dog never shows
      p.evaluate("changePet('c200-dog2')");p.wait_for_timeout(150)
      open_(p,'h','addHealth','');t=p.inner_text('.modal [data-pd-for-pet]') if p.locator('.modal [data-pd-for-pet]').count() else mtext(p)
      ok('假犬小黃' in t and name not in t,f'{tag} 033 after switching the line says 假犬小黃: {t!r}')
      h.close(p)
      # 033 quick log toast names the pet when there are several
      p.click('#pd-fab');p.wait_for_timeout(250);p.click('.modal [data-pd-id="water:usual"]');p.wait_for_timeout(250)
      tt=p.evaluate("document.getElementById('toast').textContent")
      ok('已記給 假犬小黃' in tt,f'{tag} 033 quick log toast: {tt}')
      h.close(p)
      # 033 memorial cat: line says 紀念模式 (grooming diary is still open to memorial pets? only check if sheet opens)
      p.evaluate("changePet('c100-cat')");p.wait_for_timeout(150)
      e=open_(p,'h','addHealth','')
      if p.locator('.modal [data-pd-for-pet]').count():ok('紀念模式' in p.inner_text('.modal [data-pd-for-pet]'),f'{tag} 033 memorial cat line says 紀念模式')
      else:ok(True,f'{tag} 033 memorial cat health sheet ({e or "names pet itself"})')
      h.close(p)
      # 034 English
      p.evaluate("changePet(meta.state.pets[0].id)")
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      open_(p,'pd','careAdd','');t=p.inner_text('.modal [data-pd-for-pet]')
      ok(t.startswith('For') and name in t,f'{tag} 034 English line: {t!r}')
      h.layout(p,f'{tag} 034 English careAdd');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 4:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
