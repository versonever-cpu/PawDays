"""Brushing + persistent fixed-date origins, previews, calendar events and backup compatibility."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',is_mobile=True,has_touch=True)
 p.clock.set_fixed_time('2027-01-31T10:00:00+08:00');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('梳毛貓');p.locator('form[data-form=pet] button').click()
 ev("handleAction('addRoutine')");f=p.locator('form[data-form=routine]')
 p.locator('[data-action=routinePreset][data-id=brush]').click()
 assert f.locator('[name=title]').input_value()=='梳毛' and f.locator('[name=repeat_unit]').input_value()=='day'
 assert '2027-01-31' in p.locator('[data-routine-preview]').text_content()
 f.locator('[name=repeat_unit]').select_option('once');assert f.locator('[name=repeat_every]').is_disabled() and not f.locator('[name=repeat_every]').is_visible()
 f.locator('[name=repeat_unit]').select_option('month');f.locator('[name=repeat_every]').fill('1');f.locator('[name=anchor]').select_option('fixed')
 assert '2027-02-28' in p.locator('[data-routine-preview]').text_content() and '2027-03-31' in p.locator('[data-routine-preview]').text_content()
 f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
 rid=ev('meta.state.care_routines[0].id');r=ev('meta.state.care_routines[0]');assert r['kind']=='brush' and r['schedule_anchor_on']=='2027-01-31'
 def done():
  ev('(id)=>handleAction("routineDone",id)',rid);p.locator('form[data-form=routineDone] button').click();p.locator('form[data-form=routineDone]').wait_for(state='detached')
 done();assert ev('meta.state.care_routines[0].next_due_on')=='2027-02-28'
 p.clock.set_fixed_time('2027-02-28T10:00:00+08:00');done()
 assert ev('meta.state.care_routines[0].next_due_on')=='2027-03-31' and ev('meta.state.care_routines[0].schedule_anchor_on')=='2027-01-31'
 assert ev("memoryEvents('2027-04-30').some(e=>e.title==='梳毛'&&e.planned)") is True
 assert ev("memoryEvents('2027-04-28').some(e=>e.title==='梳毛'&&e.planned)") is False
 ev("handleAction('routineUndo')");assert ev('meta.state.care_routines[0].next_due_on')=='2027-02-28'
 # Changing only the title preserves the origin; explicit date edits start a new cadence.
 ev('(id)=>handleAction("editRoutine",id)',rid);f.locator('[name=title]').fill('每月梳毛');f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
 assert ev('meta.state.care_routines[0].schedule_anchor_on')=='2027-01-31'
 ev('(id)=>handleAction("editRoutine",id)',rid);f.locator('[name=next_due_on]').fill('2027-04-30');f.locator('button[type=submit]:has-text("只儲存")').click();f.wait_for(state='detached')
 assert ev('meta.state.care_routines[0].schedule_anchor_on')=='2027-04-30'
 assert ev("routineDates(meta.state.care_routines[0],3)")==['2027-04-30','2027-05-30','2027-06-30']
 # Annual leap-day origin recovers the 29th in leap years, late completions retain cadence.
 assert ev("routineNextAfterDone({repeat_unit:'year',repeat_every:1,anchor:'fixed',schedule_anchor_on:'2024-02-29',next_due_on:'2027-02-28'},'2027-02-28').next_due_on")=='2028-02-29'
 assert ev("routineNextAfterDone({repeat_unit:'month',repeat_every:1,anchor:'fixed',next_due_on:'2027-01-31'},'2027-02-28').next_due_on")=='2027-03-31'
 assert ev("routineNextAfterDone({repeat_unit:'day',repeat_every:1,anchor:'fixed',next_due_on:'1900-01-01'},'2027-02-28').next_due_on")=='2027-03-01'
 # Month/year calendar export uses explicit matching dates, bounded to 12 / 5 years.
 dates=ev("calendarEventsForRoutine({...meta.state.care_routines[0],schedule_anchor_on:'2027-01-31',next_due_on:'2027-03-31'},currentPet())")
 assert len(dates)==12 and dates[1]['start'].startswith('2027-04-30') and all('repeat' not in e for e in dates)
 assert len({e['uid'] for e in dates})==12
 ev("calendarRouteReady=async()=>true;prepareCalendarDraft=async payload=>{window.calendarPayload=payload;return '11111111-1111-4111-8111-111111111111'}")
 ev('(id)=>handleAction("routineCalendar",id)',rid)
 assert len(ev('calendarPayload.events'))==12 and '12 次' in p.locator('.calendar-summary').inner_text();ev('close()')
 # Both new and old v3 manifests retain/restorably validate schedules.
 assert ev("(()=>{const tables=structuredClone(meta.state),m={schema:'pawdays-v2-full-backup',version:3,mode:'guest',tables,photos:[]};return inspectGuestArchive(new Map([['records.json',new TextEncoder().encode(JSON.stringify(m))]])).data.care_routines[0].schedule_anchor_on})()")=='2027-04-30'
 assert ev("(()=>{const tables=structuredClone(meta.state);delete tables.care_routines[0].schedule_anchor_on;tables.care_routines[0].kind='custom';const m={schema:'pawdays-v2-full-backup',version:3,mode:'guest',tables,photos:[]};return inspectGuestArchive(new Map([['records.json',new TextEncoder().encode(JSON.stringify(m))]])).data.care_routines.length})()") ==1
 ev('loadGuest();render()');assert ev('meta.state.care_routines[0].kind')=='brush'
 # Invalid interval: visible persistent error; form content survives.
 ev('(id)=>handleAction("editRoutine",id)',rid);f.locator('[name=repeat_every]').fill('99');f.locator('button[type=submit]:has-text("只儲存")').click()
 assert '超出範圍' in f.locator('[data-form-error]').inner_text() and f.locator('[name=repeat_every]').input_value()=='99'
 ev('close()');assert not errors,errors;b.close()
print('PASS: brushing, fixed monthly/leap anchors, previews, future calendar, atomic undo, ZIP compatibility and persistent errors')
