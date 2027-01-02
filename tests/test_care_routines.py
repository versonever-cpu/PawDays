"""PD-07: routine care schedules (local mode): presets, intervals, done → history + next date, fixed vs after-done, pause/end, calendar, backup."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-28T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('照護狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    ev=page.evaluate
    # pure date math
    assert ev("addMonthsClamped('2026-01-31',1)")=='2026-02-28' and ev("addMonthsClamped('2024-01-31',1)")=='2024-02-29' and ev("addMonthsClamped('2026-11-30',3)")=='2027-02-28'
    assert ev("routineEveryText({repeat_unit:'month',repeat_every:1})")=='每個月' and ev("routineEveryText({repeat_unit:'month',repeat_every:3})")=='每 3 個月' and ev("routineEveryText({repeat_unit:'week',repeat_every:2})")=='每 2 週'
    page.locator('.tabbar [data-tab=health]').click()
    assert page.locator('.care-routines').count()==1
    page.locator('.care-routines [data-action=addRoutine]').first.click()
    f=page.locator('form[data-form=routine]')
    assert f.locator('[name=kind]').input_value()=='' and f.locator('[name=title]').input_value()==''  # E2: nothing is preselected
    page.locator('[data-action=routinePreset][data-id=deworm]').click()
    assert f.locator('[name=title]').input_value()=='體內驅蟲' and f.locator('[name=repeat_every]').input_value()=='3' and f.locator('[name=repeat_unit]').input_value()=='month'
    page.locator('[data-action=routinePreset][data-id=heartworm]').click()
    assert f.locator('[name=title]').input_value()=='心絲蟲預防' and f.locator('[name=repeat_every]').input_value()=='1'
    f.locator('[name=next_due_on]').fill('2026-10-25');f.locator('[name=anchor]').select_option('fixed')
    assert f.locator('button[type=submit]').count()==2
    f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
    r=ev('meta.state.care_routines');assert len(r)==1 and r[0]['kind']=='heartworm' and r[0]['anchor']=='fixed' and r[0]['next_due_on']=='2026-10-25'
    assert '已過 3 天' in page.locator('.care-routines').inner_text()
    # invalid interval rejected
    page.locator('.care-routines [data-action=addRoutine]').first.click();page.locator('[data-action=routinePreset][data-id=deworm]').click();f.locator('[name=repeat_unit]').select_option('year');f.locator('[name=repeat_every]').fill('9');f.locator('button[type=submit]:has-text("只儲存")').click();page.wait_for_timeout(150)
    assert '超出範圍' in page.locator('#toast').inner_text() and len(ev('meta.state.care_routines'))==1
    page.locator('[data-action=routinePreset][data-id=bath]').click();f.locator('[name=next_due_on]').fill('2026-10-29');f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
    # home shows both (overdue + tomorrow)
    page.locator('.tabbar [data-tab=home]').click();t=page.locator('.today-overview').inner_text()+page.locator('.routine-today').inner_text()
    assert '心絲蟲預防' in t and '洗澡' in t and '明天' in t
    # mark fixed routine done late: next stays on fixed cadence → 11/25
    hw=[x for x in ev('meta.state.care_routines') if x['kind']=='heartworm'][0]['id']
    page.locator('.today-overview [data-action=editRoutine][data-id="'+hw+'"]').click();page.locator('[data-action=routineBackfill]').click()
    page.locator('form[data-form=routineDone] [name=note]').fill('口服錠');page.locator('form[data-form=routineDone] button:not([type=button])').click();page.locator('form[data-form=routineDone]').wait_for(state='detached')
    h=[x for x in ev('meta.state.care_routines') if x['id']==hw][0];assert h['next_due_on']=='2026-11-25' and h['last_done_on']=='2026-10-28',h
    rec=ev('meta.state.health_records');assert rec[-1]['note']=='例行照護｜心絲蟲預防｜口服錠' and rec[-1]['kind']=='other'
    # undo completion restores the schedule and removes the history row
    page.locator('[data-action=routineUndo]').first.click();page.wait_for_timeout(150)
    h=[x for x in ev('meta.state.care_routines') if x['id']==hw][0];assert h['next_due_on']=='2026-10-25' and h['last_done_on'] is None,h
    assert len(ev('meta.state.health_records'))==0
    ev("handleAction('routineBackfill','"+hw+"')");page.locator('form[data-form=routineDone] [name=note]').fill('口服錠');page.locator('form[data-form=routineDone] button:not([type=button])').click();page.locator('form[data-form=routineDone]').wait_for(state='detached')
    # save-with-calendar path opens the calendar confirmation for routines
    ev("window.calendarRouteReady=async()=>true;window.prepareCalendarDraft=async p=>{window.__cal=p;return '11111111-1111-4111-8111-111111111111'};window.launchCalendarDraft=()=>{window.__launched=true}")
    page.locator('.tabbar [data-tab=health]').click();page.locator('.care-routines [data-action=addRoutine]').first.click();page.locator('[data-action=routinePreset][data-id=rabies]').click()
    page.locator('form[data-form=routine] [data-with-calendar]').click();page.wait_for_function('window.__launched===true')
    cal=ev('window.__cal');assert cal['events'][0]['title'].endswith('狂犬病疫苗') and '例行照護已保存' in page.locator('.modal').inner_text()
    rab=[x for x in ev('meta.state.care_routines') if x['kind']=='rabies'][0]['id'];ev('close()')
    ev("handleAction('editRoutine','"+rab+"')");page.locator('[data-action=routineDelete]').click();page.locator('[data-action=routineDelete]').click();page.wait_for_timeout(150);ev("meta.tab='home';render()")
    # after_done routine: bath done today → +2 weeks from done date
    bath=[x for x in ev('meta.state.care_routines') if x['kind']=='bath'][0]['id']
    ev("handleAction('routineBackfill','"+bath+"')");page.locator('form[data-form=routineDone] button:not([type=button])').click();page.locator('form[data-form=routineDone]').wait_for(state='detached')
    assert [x for x in ev('meta.state.care_routines') if x['id']==bath][0]['next_due_on']=='2026-11-11'
    # end date stops the series; once ends after one completion
    ev("""(()=>{const r=meta.state.care_routines.find(x=>x.kind==='bath');return routineNextAfterDone({...r,end_on:'2026-11-20'},'2026-11-11')})()""")
    assert ev("""routineNextAfterDone({repeat_unit:'week',repeat_every:2,anchor:'after_done',next_due_on:'2026-11-11',end_on:'2026-11-20'},'2026-11-11').paused""") is True
    assert ev("""routineNextAfterDone({repeat_unit:'once',repeat_every:1,anchor:'after_done',next_due_on:'2026-11-11'},'2026-11-11').paused""") is True
    # fixed monthly calendar event uses MONTHLY RRULE; after_done is single event
    e=ev("calendarEventForRoutine(meta.state.care_routines.find(x=>x.kind==='heartworm'),currentPet())");assert e['repeat']=={'freq':'MONTHLY','interval':1} and e['start']=='2026-11-25T09:00',e
    e=ev("calendarEventForRoutine(meta.state.care_routines.find(x=>x.kind==='bath'),currentPet())");assert 'repeat' not in e
    # edit: pause hides from home
    page.locator('.tabbar [data-tab=health]').click();page.locator('[data-collapse-key^="care:"] summary').click();page.locator('[data-action=editRoutine][data-id="'+bath+'"]').click()
    page.get_by_text('結束日期、暫停、備註（可略過）',exact=True).click();page.locator('form[data-form=routine] [name=paused]').check();page.locator('form[data-form=routine] button[type=submit]:has-text("只儲存")').click();page.locator('form[data-form=routine]').wait_for(state='detached')
    assert '已暫停' in page.locator('.care-routines').inner_text()
    # memories calendar shows planned due date
    assert any(x['title']=='心絲蟲預防' and x['planned'] for x in ev("memoryEvents('2026-11-25')"))
    # delete needs two taps and keeps history
    page.locator('[data-action=editRoutine][data-id="'+bath+'"]').click();d=page.locator('[data-action=routineDelete]');d.click();assert '再按一次' in d.inner_text();d.click();page.wait_for_timeout(150)
    assert len(ev('meta.state.care_routines'))==1 and len(ev('meta.state.health_records'))==2
    # persisted & backup validator accepts
    ev('loadGuest();render()');assert len(ev('meta.state.care_routines'))==1
    ev("validateRoutine(meta.state.care_routines[0])")
    assert not errors,errors
    browser.close()
print('PASS: routine presets, validation, fixed vs after-done, end/once, history, calendar RRULE, pause, memories, delete')
