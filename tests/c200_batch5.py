"""C200 batch 5 (035-038, Boss approved E 例行照護文案): overdue care reads 「已過 N 天」 once, skip wording is honest and in English too.
Fake data only; routines created through the real form. 390/320px, light/dark. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok;T="document.getElementById('toast').textContent"
def add(p,pre,unit,due):
  p.evaluate("handleAction('addRoutine')");p.wait_for_timeout(150);f=p.locator('form[data-form=routine]')
  p.locator(f'[data-action=routinePreset][data-id={pre}]').click();f.locator('[name=repeat_unit]').select_option(unit)
  if unit=='month':f.locator('[name=anchor]').select_option('fixed')
  f.locator('button[type=submit]').first.click();p.wait_for_timeout(250)
  if p.locator('.modal').count():h.close(p)
  p.evaluate("d=>{const r=meta.state.care_routines.at(-1);r.next_due_on=d;if(r.anchor==='fixed')r.schedule_anchor_on=d;saveGuest();render()}",due)
def task(p,title):return p.evaluate("t=>[...document.querySelectorAll('[data-task-id]')].map(e=>e.innerText.replace(/\\n/g,' / ')).find(x=>x.includes(t))||''",title)
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      for en in (False,True):
        tag=('dark' if dark else 'light')+f' {W} '+('en' if en else 'zh')
        b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
        add(p,'nail','week','2026-11-28');add(p,'bath','month','2026-11-30');add(p,'brush','day','2026-12-03')
        if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        before=p.evaluate("JSON.stringify(meta.state.care_routines)")
        nail='Nail trim' if en else '剪指甲';bath='Bath' if en else '洗澡'
        t=task(p,nail)
        # 035 overdue says it once
        ok(('2 days overdue' in t and 'due now' not in t) if en else ('已過 2 天' in t and '已到時間' not in t),f'{tag} 035 overdue care: {t}')
        tb=task(p,bath)
        ok(('today · due now' in tb) if en else ('今天 · 已到時間' in tb),f'{tag} 035 due today keeps its hint: {tb}')
        due=p.evaluate("routineRows().map(r=>routineDueText(r))")
        ok(due==(['2 days overdue','today','in 3 days'] if en else ['已過 2 天','今天','還有 3 天']),f'{tag} 036 due texts {due}')
        # 037 skip: wording, nothing in the routine changes, undo
        btn=p.locator('[data-action=pdRoutineSkip]').first;lbl=btn.inner_text().strip()
        ok(lbl==('Skip today' if en else '今天先略過'),f'{tag} 037 skip button says {lbl}')
        btn.click();p.wait_for_timeout(250);tt=p.evaluate(T)
        ok(('date stays the same' in tt) if en else ('日期不變' in tt and '提醒' not in tt),f'{tag} 037 skip toast is honest: {tt}')
        ok(p.evaluate("JSON.stringify(meta.state.care_routines)")==before,f'{tag} 037 skipping changes no routine data')
        t=task(p,nail);ok(('skipped' in t and '已略過' not in t) if en else '已略過' in t,f'{tag} 037 skipped row: {t}')
        un=p.locator('[data-action=pdRoutineSkip][aria-pressed=true]').first
        ok(un.inner_text().strip()==('Undo skip' if en else '取消略過'),f'{tag} 037 undo label')
        un.click();p.wait_for_timeout(250);tt=p.evaluate(T)
        ok(('back on the list' in tt) if en else ('回到待辦' in tt),f'{tag} 037 undo-skip toast: {tt}')
        # 038 done still works and the date math is unchanged (2 weeks after today)
        p.locator('[data-action=routineDone]').first.click();p.wait_for_timeout(300);tt=p.evaluate(T)
        nd=p.evaluate("meta.state.care_routines.find(r=>r.repeat_unit==='week').next_due_on")
        ok(nd=='2026-12-14',f'{tag} 038 done moves nail trim to 2026-12-14 ({nd}); toast {tt}')
        h.layout(p,f'{tag} 038 home with care tasks')
        ok(not errs,f'{tag} no page errors {errs[:2]}')
        b.close()
print('C200 batch 5:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
