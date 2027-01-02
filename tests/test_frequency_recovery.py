"""Batch 1: reversible care quotas, explicit medication cycles, durable activity drafts."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',is_mobile=True,has_touch=True)
 p.clock.set_fixed_time('2026-10-29T10:00:00+08:00');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{if(window.failSave)throw Error('quota');__store[k]=v},removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('週期貓');p.locator('form[data-form=pet] button:not([type=button])').click()
 p.locator('[data-pd-act=careAdd]').click();p.locator('.modal [data-action=addRoutine]').click();p.locator('[data-action=routinePreset][data-id=brush]').click()
 f=p.locator('form[data-form=routine]');f.locator('[name=repeat_times]').fill('2');f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
 rid=ev('meta.state.care_routines[0].id')
 assert len(ev('todayTasks()'))==2
 ev('window.failSave=true')
 p.locator('.task-preview [data-action=routineDone][data-slot="0"]').click()
 expect(p.locator('.task-preview [data-action=routineDone][data-slot="0"]')).to_have_text('重試完成')
 assert p.locator('.task-preview [data-action=routineDone][data-slot="1"]').is_disabled()
 assert p.locator('.task-preview [data-action=editRoutine]').first.is_disabled()
 ev('window.failSave=false')
 p.locator('.task-preview [data-action=routineDone][data-slot="0"]').click()
 assert ev('meta.state.care_routines[0].next_due_on')=='2026-10-29'
 assert p.locator('.task-preview [data-task-id]').count()==1 and p.locator('[data-completed]').get_attribute('open') is None
 # Backfilling an earlier historical event cannot move this period's last completion backwards.
 err=ev("(()=>{const r=meta.state.care_routines[0],c={mode:meta.mode,owner:null,petId:r.pet_id,original:structuredClone(r),recordId:uuid(),slot:1};return commitRoutineCompletion(c,'2026-10-28','').then(()=>'',e=>e.message)})()")
 assert '早於上一筆' in err and ev('meta.state.health_records.length')==1 and ev('meta.state.care_routines[0].last_done_on')=='2026-10-29'

 p.locator('.task-preview [data-action=routineDone][data-slot="1"]').click()
 assert ev('meta.state.care_routines[0].next_due_on')=='2026-10-30' and ev('meta.state.health_records.length')==2
 assert p.locator('.task-preview [data-task-id]').count()==0
 p.locator('[data-completed] summary').click()
 done=p.locator('[data-completed] [data-action=routineDone][data-slot="0"]');assert done.get_attribute('aria-pressed')=='true'
 # Receipt reversal works after a persisted reload, for an earlier (not just latest) occurrence.
 ev('loadGuest();render()');p.locator('[data-completed] [data-action=routineDone][data-slot="0"]').click()
 assert ev('meta.state.health_records.length')==1 and ev('meta.state.care_routines[0].next_due_on')=='2026-10-29'
 assert p.locator('.task-preview [data-action=routineDone][data-slot="0"]').count()==1
 # Edited completion history is never deleted by a green toggle.
 ev("meta.state.health_records[0].note='稍後修改';saveGuest()")
 p.locator('[data-completed] [data-action=routineDone][data-slot="1"]').click()
 expect(p.locator('#toast')).to_contain_text('已修改');assert ev('meta.state.health_records.length')==1
 ev("meta.state.health_records[0].note='例行照護｜梳毛';saveGuest()")
 # Three days / four care completions retain one period until the fourth is done.
 ev('(id)=>handleAction("editRoutine",id)',rid);f.locator('[name=repeat_every]').fill('3');f.locator('[name=repeat_times]').fill('4');f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
 assert len(ev('todayTasks()'))==4 and ev('meta.state.care_routines[0].completion_log') is None
 for n in range(4):ev('([id,n])=>handleAction("routineDone",id,String(n))',[rid,n])
 assert ev('meta.state.care_routines[0].next_due_on')=='2026-11-01'
 # Legacy completed care can be reopened without guessing/deleting a health record.
 ev("meta.state.care_routines[0].repeat_times=1;meta.state.care_routines[0].completion_log=null;saveGuest();render()")
 old=ev('meta.state.health_records.length');ev('(id)=>handleAction("routineDone",id,"0")',rid)
 assert ev('meta.state.health_records.length')==old and ev('meta.state.care_routines[0].last_done_on') is None
 # Actual medication form explicitly assigns every dose to a day and a time.
 ev("handleAction('addMedication')");f=p.locator('form[data-form=medication]');f.locator('[name=name]').fill('獸醫指定用藥')
 f.locator('[name=repeat_kind]').select_option('cycle');f.locator('[name=cycle_days]').fill('3');f.locator('[name=cycle_days]').dispatch_event('change');f.locator('[name=cycle_times]').fill('4');f.locator('[name=cycle_times]').dispatch_event('change')
 for n,(day,time) in enumerate([(0,'08:00'),(0,'20:00'),(1,'08:00'),(2,'08:00')]):
  f.locator('[name=cycle_day_'+str(n)+']').select_option(str(day));f.locator('[name=cycle_time_'+str(n)+']').fill(time)
 f.locator('button[value=save]').click();f.wait_for(state='detached')
 assert ev('meta.state.medications[0].dose_pattern.days')==3
 assert ev("medSlots(meta.state.medications[0],'2026-10-29')")==['08:00','20:00']
 assert ev("medSlots(meta.state.medications[0],'2026-10-30')")==['08:00']
 assert ev("medSlots(meta.state.medications[0],'2026-11-01')")==['08:00','20:00']
 events=ev('calendarEventsForMed(meta.state.medications[0],currentPet())');assert len(events)==4 and all(e['repeat']['interval']==3 for e in events)
 assert events[2]['start']=='2026-10-30T08:00'
 # Day-specific pending tasks, completed disclosure, shared colors and reversible dose.
 p.locator('.tabbar [data-tab=home]').click();p.locator('.task-preview [data-action=dose][data-slot="08:00"]').click()
 assert p.locator('.task-preview [data-action=dose][data-slot="08:00"]').count()==0
 if p.locator('[data-completed]').get_attribute('open') is None:p.locator('[data-completed] summary').click()
 p.locator('[data-completed] [data-action=dose][data-slot="08:00"]').click();assert ev('meta.state.medication_logs.length')==0
 # Health uses the same pending-first flow; taken doses and completed care are closed by default.
 ev("async()=>{await handleAction('dose',meta.state.medications[0].id,'08:00');meta.tab='health';render()}")
 assert p.locator('[data-action=dose][data-slot="20:00"]').is_visible() and not p.locator('[data-action=dose][data-slot="08:00"]').is_visible()
 p.locator('[data-collapse-key^="med:"] summary').click()
 p.locator('[data-action=dose][data-slot="08:00"]').click();assert ev('meta.state.medication_logs.length')==0
 ev('(id)=>handleAction("routineDone",id,"0")',rid)
 assert p.locator('[data-collapse-key^="care:"]').get_attribute('open') is None
 p.locator('[data-collapse-key^="care:"] summary').click()
 p.locator('.care-routines [data-action=routineDone]').click()
 assert p.locator('.care-routines [data-action=routineDone]').get_attribute('aria-pressed')=='false'

 # Durable timer: reload keeps the originating pet, elapsed time and pause state.
 ev("meta.tab='walk';render()");p.locator('[data-action=walkToggle]').click()
 p.clock.set_fixed_time('2026-10-29T10:02:00+08:00');ev('checkpointWalk();meta.activeWalk=null;meta.walkSeconds=0;meta.walkScope=null;render()')
 p.locator('[data-action=resumeWalkDraft]').click();assert ev('walkElapsed()')==120
 p.locator('[data-action=walkToggle]').click();ev('meta.walkSeconds=0;meta.walkScope=null;render()')
 p.locator('[data-action=resumeWalkDraft]').click();assert ev('walkElapsed()')==120 and ev('!!meta.activeWalk')  # 12/22: 接續計時 goes on counting, also after a pause
 p.locator('[data-action=walkSave]').click();assert ev('meta.state.walk_sessions.length')==1 and ev('meta.state.walk_sessions[0].duration_seconds')==120
 assert p.locator('[data-action=resumeWalkDraft]').count()==0
 # Other pets cannot discover the previous pet's unfinished draft.
 p.locator('[data-action=walkToggle]').click();ev("meta.state.pets.push({id:'p2',name:'另一隻',species:'cat',joined_on:localDate()});meta.currentPet='p2';meta.activeWalk=null;meta.walkSeconds=0;meta.walkScope=null;render()")
 assert p.locator('[data-action=resumeWalkDraft]').count()==0
 # Phone layout for both frequency forms and task buttons.
 for width in (320,390,430):
  p.set_viewport_size({'width':width,'height':844})
  for action in ('addMedication','addRoutine'):
   ev('(a)=>handleAction(a)',action)
   assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1')
   ev('close()')
 # Failed cloud activity response: durable, immutable retry identity and no duplicate saves.
 ev("""()=>{
  meta.mode='cloud';meta.user={id:'owner-a'};meta.cloudStatus='ready';meta.schemaV25=true;meta.frequencySchema=true;meta.state.walk_sessions=[];meta.activeWalk=null;meta.walkSeconds=90;meta.walkScope=null;meta.walkSaveAttempt=null;meta.tab='walk';
  window.walkInserts=0;window.walkReads=0;window.savedWalk=null;
  getClient=async()=>({from:()=>({insert:v=>{walkInserts++;savedWalk=structuredClone(v);return {select:()=>({single:async()=>({error:{message:'response lost'}})})}},select:()=>{const q={eq:()=>q,maybeSingle:async()=>{walkReads++;await new Promise(r=>setTimeout(r,25));return {data:savedWalk,error:null}}};return q}})});
  loadCloud=async()=>{};render();
 }""")
 err=ev("saveCurrentWalk().then(()=>'',e=>e.message)");assert err=='response lost'
 candidate=ev('meta.walkSaveAttempt');assert candidate['duration_seconds']==90 and ev('walkInserts')==1
 ev('meta.walkSeconds=0;meta.walkScope=null;meta.walkSaveAttempt=null;render();restoreWalkDraft()')
 assert ev('meta.walkSaveAttempt')==candidate
 ev('Promise.all([saveCurrentWalk(),saveCurrentWalk()])')
 assert ev('walkInserts')==1 and ev('walkReads')==1 and ev('meta.state.walk_sessions.length')==1
 assert ev('readWalkDraft()') is None
 # A scope switch while waiting for the client cannot query or write as the new account.
 ev("""()=>{meta.walkSeconds=20;checkpointWalk();meta.walkScope.tried=true;window.scopeCalls=0;getClient=()=>new Promise(resolve=>window.releaseWalkClient=()=>resolve({from:()=>{scopeCalls++;throw Error('must not query')}}));window.scopeSave=saveCurrentWalk().then(()=>'',e=>e.message)}""")
 ev("enterCloudUser({id:'owner-b'});releaseWalkClient()")
 assert '切換' in ev('window.scopeSave') and ev('scopeCalls')==0 and ev('meta.state.walk_sessions.length')==0
 assert not errors,errors;b.close()
print('PASS batch 1: care quotas/reversal after reload, explicit 3-day/4-dose schedules, pending-first disclosures, timer recovery and pet isolation')
