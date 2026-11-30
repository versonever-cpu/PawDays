"""C200 batch 8 (047-050): after 「待吃藥」 a 「剛記：… 復原」 line stays where you tapped (home and 今日待辦) for 10 minutes.
Fake data only; doses through the real buttons. 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok;T="document.getElementById('toast').textContent"
def state(p):return p.evaluate("[todayTasks().filter(t=>t.id.startsWith('med:')).map(t=>t.state).join(),meta.state.medication_logs.filter(l=>l.status==='taken').length]")
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      for en in (False,True):
        tag=('dark' if dark else 'light')+f' {W} '+('en' if en else 'zh')
        b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
        if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        ok(p.locator('[data-pd-dose-undo]').count()==0,f'{tag} 047 no undo line before anything is logged')
        p.locator('[data-task-id^="med:"] [data-action=dose]').first.click();p.wait_for_timeout(300)
        n=p.locator('[data-pd-dose-undo]');t=n.first.inner_text() if n.count() else ''
        ok(n.count()==1 and (('Just logged: 假藥一號 08:00 given' in t) if en else ('剛記：假藥一號 08:00 已吃藥' in t)),f'{tag} 047 home shows the just-logged line: {t!r}')
        ok(state(p)==['done',1],f'{tag} 047 dose is logged once')
        h.layout(p,f'{tag} 050 home with undo line')
        # 048 one tap undoes it; nothing left behind
        p.click('[data-pd-dose-undo] [data-pd-act=doseUndo]');p.wait_for_timeout(300)
        ok(state(p)[1]==0 and p.locator('[data-pd-dose-undo]').count()==0,f'{tag} 048 undo removes the log and the line')
        tt=p.evaluate(T);ok(('pending again' in tt) if en else ('回到待吃藥' in tt),f'{tag} 048 undo toast: {tt}')
        # 049 the same in the 今日待辦 sheet
        p.evaluate("handleAction('todayTasks')");p.wait_for_timeout(300)
        p.locator('.modal [data-action=dose]').first.click();p.wait_for_timeout(300)
        ok(p.locator('.modal [data-pd-dose-undo]').count()==1,f'{tag} 049 sheet shows the line too')
        h.layout(p,f'{tag} 050 sheet with undo line')
        p.click('.modal [data-pd-dose-undo] [data-pd-act=doseUndo]');p.wait_for_timeout(300)
        ok(state(p)[1]==0,f'{tag} 049 undo inside the sheet works');h.close(p)
        # 049 un-checking through 查看已完成 also clears the line
        p.locator('[data-task-id^="med:"] [data-action=dose]').first.click();p.wait_for_timeout(300)
        p.evaluate("document.querySelector('[data-action=dose][aria-pressed=true]').click()");p.wait_for_timeout(300)
        ok(state(p)[1]==0 and p.locator('[data-pd-dose-undo]').count()==0,f'{tag} 049 un-checking the done button clears the line')
        # 050 expires after 10 minutes and never shows for another pet
        p.locator('[data-task-id^="med:"] [data-action=dose]').first.click();p.wait_for_timeout(300)
        p.evaluate("meta.pdDoseUndo.at-=601000;render()");p.wait_for_timeout(150)
        ok(p.locator('[data-pd-dose-undo]').count()==0 and state(p)[1]==1,f'{tag} 050 line gone after 10 minutes; the log stays')
        p.evaluate("meta.pdDoseUndo.at=Date.now();changePet('c100-cat')");p.wait_for_timeout(150)
        ok(p.locator('[data-pd-dose-undo]').count()==0,f'{tag} 050 other pet never sees it')
        ok(not errs,f'{tag} no page errors {errs[:2]}')
        b.close()
print('C200 batch 8:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
