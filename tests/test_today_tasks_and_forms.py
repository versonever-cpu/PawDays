"""Daily task semantics + mobile sheet safety and atomic guest care failures."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',is_mobile=True,has_touch=True)
 page.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{if(window.failSave)throw Error('quota');__store[k]=v}}});window.PAWDAYS_CONFIG={}}""")
 page.add_script_tag(content=(ROOT/'app.js').read_text());ev=page.evaluate
 page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('待辦貓');page.locator('form[data-form=pet] button:not([type=button])').click()
 page.evaluate('pdHomeShowAll()')  # 11/24 20:10: home shows three sections by default; this test uses the other blocks
 assert '0 / 0' in page.locator('.today-overview').inner_text()
 ev("""()=>{const p=currentPet();meta.state.medications.push({id:'med1',pet_id:p.id,name:'測試藥',active:true,reminder_time:'08:00',dose_times:['08:00','12:00','18:00'],repeat_kind:'daily'});meta.state.care_routines.push({id:'r1',pet_id:p.id,kind:'bath',title:'洗澡',repeat_unit:'week',repeat_every:2,anchor:'after_done',next_due_on:'2026-10-28',last_done_on:null,reminder_time:'09:00',paused:false,note:''},{id:'r2',pet_id:p.id,kind:'nail',title:'明天剪指甲',repeat_unit:'week',repeat_every:2,anchor:'after_done',next_due_on:'2026-10-30',last_done_on:null,reminder_time:'09:00',paused:false,note:''});saveGuest();render()}""")
 tasks=ev('todayTasks()');assert len(tasks)==4 and len([t for t in tasks if t['state']=='overdue'])==2,tasks
 assert tasks[0]['id']=='routine:r1'
 # skipped remains incomplete, taken counts once per exact slot
 ev("""()=>{meta.state.medication_logs.push({id:'l1',pet_id:currentPet().id,medication_id:'med1',dose_on:localDate(),dose_time:'08:00',status:'taken'},{id:'l2',pet_id:currentPet().id,medication_id:'med1',dose_on:localDate(),dose_time:'12:00',status:'skipped'});render()}""")
 assert '1 / 4' in page.locator('.today-overview').inner_text()
 assert page.locator('[data-action=todayTasks]').count()==0  # Only three pending tasks; completed is collapsed.
 page.locator('.task-preview [data-action=editRoutine][data-id="r1"]').click();page.locator('[data-action=routineBackfill]').click()
 f=page.locator('form[data-form=routineDone]');f.locator('[name=note]').fill('泡泡浴')
 # Guest transaction must restore BOTH tables on quota failure, then allow edited retry.
 ev('window.failSave=true');f.locator('button').click();page.wait_for_timeout(100)
 assert ev("meta.state.health_records.length")==0 and ev("meta.state.care_routines[0].next_due_on")=='2026-10-28'
 ev('window.failSave=false');f.locator('[name=note]').fill('重試');f.locator('button').click();f.wait_for(state='detached')
 assert ev('meta.state.health_records.length')==1 and '2 / 4' in page.locator('.today-overview').inner_text()
 # History edit prevents destructive undo and keeps schedule unchanged.
 ev("meta.state.health_records[0].note='後來修改';saveGuest()")
 page.locator('[data-action=routineUndo]').click();page.wait_for_timeout(100)
 assert ev('meta.state.health_records.length')==1 and ev("meta.state.care_routines[0].next_due_on")=='2026-11-12'
 ev("meta.state.health_records[0].note='例行照護｜洗澡｜重試';saveGuest()")
 page.locator('[data-action=routineUndo]').click();page.wait_for_timeout(100)
 assert ev('meta.state.health_records.length')==0 and '1 / 4' in page.locator('.today-overview').inner_text()
 # Opt-in observations are six separate reporting tasks, never inferred healthy.
 ev("localStorage.setItem(dailyReminderKey(),JSON.stringify({enabled:true,time:'20:00'}));render()")
 assert len(ev('todayTasks()'))==10
 ev("meta.state.health_observations.push({id:'o1',pet_id:currentPet().id,kind:'water',status:'unknown',utc_offset_minutes:480,occurred_on:localDate(),occurred_at:new Date().toISOString()});render()")
 assert [t for t in ev('todayTasks()') if t['id']=='obs:water'][0]['state']=='pending'
 # A second pet has an independent denominator and no cross-pet tasks.
 ev("meta.state.pets.push({id:'pet2',name:'另外一隻',species:'dog',joined_on:localDate()});meta.currentPet='pet2';render()")
 assert len(ev('todayTasks()'))==0
 ev("meta.currentPet=meta.state.pets[0].id;render()")
 # Dirty close keeps original form DOM, selection, details, input and focus.
 page.locator('[data-action=observationGroup][data-id=diet]').click()
 form=page.locator('form[data-form=observationBatch]')
 page.locator('[data-batch-row=dry] label:has([value=finished])').click()
 page.locator('[data-batch-row=dry] summary').click();page.locator('[name=amt_dry]').fill('35')
 page.locator('.modal .close').click()
 assert page.locator('[data-draft-warning]').count()==1 and form.locator('[name=amt_dry]').input_value()=='35'
 page.locator('[data-action=keepDraft]').click()
 assert page.locator('[data-batch-row=dry] details').get_attribute('open') is not None
 form.locator('[data-action=observation][data-id=water]').click()
 assert page.locator('[data-draft-warning]').count()==1
 page.locator('[data-action=keepDraft]').click()
 assert form.locator('[name=amt_dry]').input_value()=='35'
 page.keyboard.press('Escape');page.locator('[data-action=discardDraft]').click()
 assert page.locator('.modal').count()==0 and ev("document.querySelector('.app-layout').inert") is False
 # All commonly used sheets at 320/390/430px: inputs labelled, controls >=44px, no overflow.
 for width in (320,390,430):
  page.set_viewport_size({'width':width,'height':844})
  for action,arg in [('quickWeight',None),('addMedication',None),('addRoutine',None),('observationGroup','diet'),('observationGroup','elimination'),('observationGroup','vomit'),('fundExpense',None),('addDiary',None),('addActivity',None)]:
   ev('([a,id])=>handleAction(a,id)',[action,arg])
   assert ev("document.querySelector('.app-layout').inert") is True
   assert ev("document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1"),(width,action)
   bad=page.locator('.modal button:visible,.modal summary:visible,.modal .batch-chips label>span:visible').evaluate_all('(nodes)=>nodes.filter(n=>n.getBoundingClientRect().height<43).map(n=>({text:n.textContent,h:n.getBoundingClientRect().height}))')
   assert not bad,(width,action,bad)
   missing=page.locator('.modal input:visible,.modal select:visible,.modal textarea:visible').evaluate_all("nodes=>nodes.filter(n=>!n.labels?.length&&!n.getAttribute('aria-label')&&n.type!=='hidden').map(n=>n.name)")
   assert not missing,(width,action,missing)
   assert ev("document.activeElement.matches('.modal .close')"),(action,'focus')
   page.keyboard.press('Shift+Tab');assert ev("document.querySelector('.modal').contains(document.activeElement)")
   ev('close()')
 # A document with no horizontal scrollbar can still silently clip a long profile.
 for width in (320,390,430):
  page.set_viewport_size({'width':width,'height':844})
  ev("currentPet().name='A'.repeat(60);currentPet().breed='B'.repeat(80);meta.tab='home';render()")
  assert ev("(()=>{const h=document.querySelector('.hero'),t=h.querySelector('div');return t.getBoundingClientRect().right<=h.getBoundingClientRect().right-15})()"),width
 ev("currentPet().name='待辦貓';currentPet().breed='';render()")
 page.set_viewport_size({'width':390,'height':844})
 ev("meta.tab='home';render();document.getElementById('screen').scrollTop=0")
 page.screenshot(path='/tmp/pawdays-today-mobile.png')
 page.locator('[data-action=todayTasks]').click()
 page.screenshot(path='/tmp/pawdays-tasks-sheet-mobile.png')
 ev('close()')
 assert not errors,errors
 b.close()
print('PASS: today progress, slot/skipped/unknown semantics, pet isolation, atomic local rollback/undo and 3-width sheet access')
