"""C200 batch 15 (073-076): a memorial (rainbow) pet's 健康 tab stops inviting new reminders — the empty 例行照護 block,
the 「⏰ 提醒設定」 button and the empty-medication prompt are hidden or reworded. A living pet is unchanged.
Fake data only. 390/320px, light/dark, Chinese and English. Simulated in Chromium."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
VIS="(sel=>[...document.querySelectorAll(sel)].filter(e=>e.offsetParent!==null).length)"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      for en in (False,True):
        t=tag+(' en' if en else ' zh')
        if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
        # living dog: everything still there
        p.evaluate("changePet(meta.state.pets.find(x=>!isMemorialPet(x)).id);meta.tab='health';render()");p.wait_for_timeout(300)
        ok(p.evaluate(VIS+"('#screen button[data-action=dailyReminder]')")==1 and p.evaluate(VIS+"('#screen section.care-routines')")==1,f'{t} 076 living pet keeps reminder button and routines')
        # rainbow cat
        p.evaluate("changePet('c100-cat');meta.tab='health';render()");p.wait_for_timeout(300)
        ok(p.evaluate(VIS+"('#screen section.care-routines')")==0,f'{t} 073 empty routine block hidden')
        ok(p.evaluate(VIS+"('#screen button[data-action=dailyReminder]')")==0,f'{t} 074 reminder button hidden')
        txt=p.inner_text('#screen')
        ok(('沒有用藥紀錄。' if not en else 'No medication records.') in txt and '行事曆提醒' not in txt and 'calendar reminders' not in txt.lower(),f'{t} 075 medication empty state reworded')
        ok(p.evaluate(VIS+"('#screen [data-action=addHealth]')")>=1 and p.evaluate(VIS+"('#screen [data-action=addMedication]')")>=1,f'{t} 075 backfill buttons stay')
        p.evaluate("render()");p.wait_for_timeout(200)
        ok(p.locator('#screen [data-pd-mem-med]').count()==1,f'{t} 075 no duplicate after re-render')
        h.layout(p,f'{t} memorial health tab')
      # an existing routine on the rainbow pet stays visible
      p.evaluate("(()=>{const c=meta.state.pets.find(x=>x.id==='c100-cat');meta.state.care_routines=meta.state.care_routines||[];meta.state.care_routines.push({id:'c200-r-cat',pet_id:c.id,owner_id:c.owner_id,kind:'bath',title:'',interval_days:30,next_due_on:'2026-10-15',paused:false,repeat_times:1});saveGuest();render()})()")
      p.wait_for_timeout(300)
      ok(p.evaluate(VIS+"('#screen section.care-routines')")==1,f'{tag} 073 a routine that exists stays visible')
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 15:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
