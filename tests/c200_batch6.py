"""C200 batch 6 (039-042, Boss approved D 看診包／交接卡): the handoff card and vet pack say when they were made;
the handoff card lists today's medicine and care as recorded (已記吃藥／已記略過／還沒記錄), never inferred.
Fake data only; doses and care logged through the real buttons. 390/320px, light/dark, Chinese and English. Simulated in Chromium."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
def card(p,a='careHandoff'):
  p.evaluate("a=>handleAction(a)",a);p.wait_for_timeout(300);return p.evaluate("document.querySelector('.modal textarea')?.value||''")
def section(t,head):
  out=[];on=False
  for l in t.split('\n'):
    if l.startswith('【') or l.startswith('— '):on=l.startswith(head)
    if on:out.append(l)
  return '\n'.join(out)
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      # 039 made line on both texts
      t=card(p);ok('製作：11/30 19:00' in t,f'{tag} 039 handoff card says when it was made');h.layout(p,f'{tag} 042 handoff sheet');h.close(p)
      v=card(p,'vetSummary');ok('毛孩：假犬阿福（狗）｜製作 11/30 19:00' in v and v.count('製作')==1,f'{tag} 039 vet pack says when it was made, on the pet line');h.close(p)
      # 040 today section: not logged yet
      s=section(t,'【今天 11/30】')
      ok('08:00 假藥一號：還沒記錄' in s and '已吃' not in s,f'{tag} 040 untouched dose reads 還沒記錄: {s!r}')
      ok(t.index('【今天 11/30】')<t.index('【獸醫診所】') and t.index('【用藥】')<t.index('【今天 11/30】'),f'{tag} 040 today sits between 用藥 and 獸醫診所')
      # 040 log the dose with the real button, add a care routine due today
      p.locator('[data-task-id^="med:"] [data-action=dose]').first.click();p.wait_for_timeout(300)
      p.evaluate("handleAction('addRoutine')");p.wait_for_timeout(150);p.locator('[data-action=routinePreset][data-id=nail]').click()
      p.locator('form[data-form=routine] button[type=submit]').first.click();p.wait_for_timeout(250)
      if p.locator('.modal').count():h.close(p)
      t=card(p);s=section(t,'【今天 11/30】')
      ok('08:00 假藥一號：已記吃藥' in s,f'{tag} 040 logged dose reads 已記吃藥')
      ok('剪指甲：還沒記錄' in s,f'{tag} 040 care due today reads 還沒記錄: {s!r}')
      ok('依 App 紀錄' in s,f'{tag} 040 says it comes from the app records')
      # 041 the section can be unticked like any other
      boxes=p.locator('.modal .share-options input[type=checkbox]')
      lab=p.evaluate("[...document.querySelectorAll('.modal .share-options label')].map(l=>l.textContent.trim())")
      ok(any('今天' in x for x in lab),f'{tag} 041 選擇分享內容 lists 今天: {lab}')
      p.evaluate("document.querySelector('.modal .share-options').open=true")
      cb=p.locator('.modal .share-options label:has-text("今天") input').first;cb.uncheck();p.wait_for_timeout(200)
      t2=p.evaluate("document.querySelector('.modal textarea').value")
      ok('【今天' not in t2 and '【用藥】' in t2,f'{tag} 041 unticking 今天 removes only that section')
      h.close(p)
      # 041 a pet with nothing scheduled says so
      p.evaluate("(()=>{const d=meta.state.pets[0];meta.state.pets.push({...structuredClone(d),id:'c200-dog2',name:'假犬小黃'});saveGuest();changePet('c200-dog2')})()");p.wait_for_timeout(150)
      t=card(p);ok('今天沒有排定的用藥或照護' in t,f'{tag} 041 nothing scheduled is said plainly');h.close(p)
      # 042 English
      p.evaluate("changePet(meta.state.pets[0].id)")
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      t=card(p);s=section(t,'— Today')
      ok('Made: ' in t and '假藥一號: logged as given' in s and 'not logged yet' in s and '製作' not in t and '今天' not in t,f'{tag} 042 English card: {s!r}')
      h.layout(p,f'{tag} 042 English handoff');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 6:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
