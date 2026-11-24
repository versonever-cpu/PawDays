"""Per-kind reminder settings, save-then-calendar feedback, scoped activity period reports and phone controls."""
from pathlib import Path
import os,shutil
from playwright.sync_api import expect,sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',is_mobile=True,has_touch=True)
 p.clock.set_fixed_time('2026-10-29T10:00:00+08:00');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('提醒狗');p.locator('form[data-form=pet] button:not([type=button])').click()
 # A timer paused in its first second stays paused and associated with its pet.
 pd_nav(p,'walk')
 p.locator('[data-action=walkToggle]').click()
 p.locator('[data-action=walkToggle]').click()
 expect(p.locator('[data-action=walkToggle]')).to_have_text('繼續計時')
 assert ev('readWalkDraft().runningSince') is None and ev('readWalkDraft().seconds')==0
 p.clock.set_fixed_time('2026-10-29T10:01:00+08:00')
 expect(p.locator('#timer')).to_have_text('00:00:00')
 p.locator('.tabbar [data-tab=home]').click()
 p.locator('#screen [data-action=pets]').click()
 p.locator('.modal [data-action=addPet]').click()
 expect(p.locator('#toast')).to_contain_text('再新增毛孩')
 expect(p.locator('form[data-form=pet]')).to_have_count(0)
 assert ev('meta.state.pets.length')==1
 p.locator('.modal [data-action=close]').click()
 pd_nav(p,'walk')
 p.locator('[data-action=walkToggle]').click()
 p.clock.set_fixed_time('2026-10-29T10:01:02+08:00')
 p.locator('[data-action=walkSave]').click()
 expect(p.locator('[data-action=walkReset]')).to_have_count(0)
 assert ev('meta.state.walk_sessions.map(r=>[r.pet_id,r.duration_seconds])')==[[ev('currentPet().id'),2]]
 assert ev('readWalkDraft()') is None
 p.locator('.tabbar [data-tab=home]').click()
 p.locator('#screen [data-action=pets]').click()
 p.locator('.modal [data-action=addPet]').click()
 expect(p.locator('form[data-form=pet]')).to_be_visible()
 p.locator('.modal [data-action=close]').click()
 p.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
 ev("handleAction('dailyReminder')");f=p.locator('form[data-form=dailyReminder]')
 assert f.locator('.reminder-kinds input:checked').count()==6
 f.locator('[name=enabled]').check()
 for kind in ('appetite','stool','urine','vomit'):f.locator('[name=remind_'+kind+']').uncheck()
 f.locator('button[type=submit]').first.click();f.wait_for(state='detached')
 assert ev('dailyReminderSettings().kinds')==['water','energy']
 assert len(ev('todayTasks()'))==2 and len(ev('dailyMissing()'))==2
 # Hiding cards never silently changes reminder choices.
 ev("localStorage.setItem(trackerKey(),JSON.stringify({order:Object.keys(OBSERVATIONS),hidden:['water']}));render()")
 assert ev('dailyReminderSettings().kinds')==['water','energy']
 ev("handleAction('dailyReminder')");f.locator('[name=remind_water]').uncheck();f.locator('[name=remind_energy]').uncheck();f.locator('button[type=submit]').first.click()
 assert f.locator('[data-form-error]').is_visible() and ev('dailyReminderSettings().kinds')==['water','energy']
 # Save the NEW time before invoking Calendar. A calendar failure must not say settings failed.
 f.locator('[name=remind_water]').check();f.locator('[name=reminder_time]').fill('19:35')
 ev("()=>{calendarRouteReady=async()=>true;prepareCalendarDraft=async()=>{throw Error('calendar offline')}}")
 f.locator('[data-with-calendar]').click();f.wait_for(state='detached')
 assert ev('dailyReminderSettings().time')=='19:35' and ev('dailyReminderSettings().kinds')==['water']
 assert '設定已保存' in p.locator('#toast').inner_text() and '未能儲存' not in p.locator('#toast').inner_text()
 # Old settings retain all six; reminders remain device + account + pet scoped.
 ev("localStorage.setItem(dailyReminderKey(),JSON.stringify({enabled:true,time:'20:00'}));meta.state.pets.push({id:'other-pet',name:'另一隻',species:'dog',joined_on:localDate()})")
 assert len(ev('dailyReminderSettings().kinds'))==6
 ev("meta.currentPet='other-pet';render()")
 assert ev('dailyReminderSettings().enabled') is False
 ev("meta.currentPet=meta.state.pets[0].id;render()")
 # Exact totals first; legacy rows are walks, cross-midnight is assigned to start day.
 ev("""()=>{const id=currentPet().id;meta.state.walk_sessions=[{id:'legacy',pet_id:id,started_at:'2026-10-23T00:00:00+08:00',ended_at:'2026-10-23T00:01:30+08:00',duration_seconds:90},{id:'midnight',pet_id:id,activity_type:'play',started_at:'2026-10-28T23:50:00+08:00',ended_at:'2026-10-29T00:10:00+08:00',duration_seconds:1200},{id:'outside',pet_id:id,activity_type:'walk',started_at:'2026-10-22T23:59:00+08:00',duration_seconds:600},{id:'other',pet_id:'other-pet',activity_type:'walk',started_at:'2026-10-29T08:00:00+08:00',duration_seconds:900}];for(let i=0;i<22;i++)meta.state.walk_sessions.push({id:'row'+i,pet_id:id,activity_type:'walk',entry_mode:'manual',started_at:'2026-10-29T08:00:00+08:00',duration_seconds:30});saveGuest();meta.tab='walk';render()}""")
 p.locator('[data-action=activityPeriod]').click()
 report=ev("activityReportData('2026-10-23','2026-10-29')")
 assert len(report['rows'])==24 and report['seconds']==1950 and report['days']==3,report
 assert '24 次' in p.locator('.activity-period-total').inner_text() and '32.5 分' in p.locator('.activity-period-total').inner_text()
 assert p.locator('[data-activity-report-rows] .entry').count()==20
 p.locator('[data-action=activityPeriodMore]').click();assert p.locator('[data-activity-report-rows] .entry').count()==24
 form=p.locator('form[data-form=activityPeriod]');form.locator('[name=activity_type]').select_option('play');form.locator('button:not([type=button])').click()
 assert '1 次' in p.locator('.activity-period-total').inner_text() and '20 分' in p.locator('.activity-period-total').inner_text()
 p.locator('[data-action=activityPeriodRange][data-id="30"]').click();assert p.locator('[name=activity_type]').input_value()=='play'
 ev('close()');ev("handleAction('vetSummary')")
 assert '【活動統計】' in p.locator('#care-handoff-text').input_value() and '32.5 分' in p.locator('#care-handoff-text').input_value()
 ev('close()');ev("handleAction('activityPeriod')")
 # Invalid ranges retain the previous result and show a persistent actionable error.
 p.locator('[name=period_from]').fill('2026-10-30');form.locator('button:not([type=button])').click();assert form.locator('[data-form-error]').is_visible()
 ev('close()')
 for width in (320,390,430):
  p.set_viewport_size({'width':width,'height':844})
  for action in ('dailyReminder','addRoutine','activityPeriod'):
   ev('(a)=>handleAction(a)',action)
   assert ev("document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1"),(width,action)
   assert not p.locator('.modal button:visible,.reminder-kinds label:visible').evaluate_all('nodes=>nodes.filter(n=>n.getBoundingClientRect().height<43).map(n=>n.textContent)'),(width,action)
   ev('close()')
 p.set_viewport_size({'width':390,'height':844});ev("handleAction('addRoutine')");p.locator('[data-action=routinePreset][data-id=brush]').click();assert 'show' not in p.locator('#toast').get_attribute('class');p.screenshot(path='/tmp/pawdays-brush-form.png');ev('close()')
 ev("handleAction('dailyReminder')");p.screenshot(path='/tmp/pawdays-reminder-choices.png');ev('close()')
 ev("handleAction('activityPeriod')");p.screenshot(path='/tmp/pawdays-activity-report.png')
 assert not errors,errors;b.close()
print('PASS: reminder choices, empty-selection safety, saved calendar failure, legacy preferences, activity filters/totals/pagination/isolation and mobile layout')
