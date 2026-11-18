"""Owner feedback 2026-10-29: '今天不用吃' was a dead label. Not-due medications now offer real actions."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('藥狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""()=>{const p=currentPet(),b={pet_id:p.id,dose:'',instructions:'',active:true,repeat_interval:1,alarm_offsets:[0],created_at:new Date().toISOString()};
     meta.state.medications.push({...b,id:'once',name:'一次藥',repeat_kind:'once',start_on:'2026-10-28',dose_times:['20:05']});
     meta.state.medications.push({...b,id:'wk',name:'週藥',repeat_kind:'weekly',weekdays:[6],start_on:'2026-10-01',dose_times:['08:00']});
     meta.state.medications.push({...b,id:'daily',name:'每天藥',repeat_kind:'daily',dose_times:['08:00']});saveGuest();meta.tab='health';render()}""")
    screen=page.locator('#screen').inner_text()
    assert '今天不用吃' not in screen
    assert page.locator('[data-action=dose][data-id=daily]').inner_text().strip()=='08:00 待吃藥'
    # weekly: next due Saturday 10/31 with an adjust button that opens the editable form
    nxt=page.locator('[data-action=medReminderEdit][data-id=wk]');assert '10/31' in nxt.inner_text()
    # once on 10/28, not logged: backfill + finish
    page.locator('[data-action=doseBackfill][data-id=once]').click();page.locator('[data-action=doseOn]').click();page.wait_for_timeout(150)
    logs=page.evaluate('meta.state.medication_logs');assert len(logs)==1 and logs[0]['dose_on']=='2026-10-28' and logs[0]['dose_time']=='20:05',logs
    assert page.locator('[data-action=doseBackfill][data-id=once]').count()==0
    fin=page.locator('[data-action=medFinish][data-id=once]');fin.click();assert '再按一次' in fin.inner_text();fin.click();page.wait_for_timeout(150)
    assert page.evaluate("meta.state.medications.find(m=>m.id==='once').active") is False and len(page.evaluate('meta.state.medication_logs'))==1
    # cannot backfill a date outside 14 days or not scheduled
    page.evaluate("handleAction('doseOn','daily','2026-09-01|08:00').catch(e=>window.__err=e.message)");page.wait_for_timeout(100)
    assert '補記日期' in page.evaluate('window.__err||""')
    # dose toggle labels
    page.locator('[data-action=dose][data-id=daily]').click();page.wait_for_timeout(150)
    assert not page.locator('[data-action=dose][data-id=daily]').is_visible()
    page.locator('[data-collapse-key="med:daily"] summary').click()
    assert page.locator('[data-action=dose][data-id=daily]').inner_text().strip()=='08:00 已吃藥 ✅'
    # end date label in the form, and date inputs fit the sheet at 390px
    page.locator('[data-action=editMedication]').first.click()
    assert '結束日期（可留白＝長期使用）' in page.locator('.modal').inner_text()
    assert page.evaluate("[...document.querySelectorAll('.modal input')].every(i=>i.getBoundingClientRect().right<=document.querySelector('.modal').getBoundingClientRect().right+1)")
    assert not errors,errors
    browser.close()
print('PASS: not-due meds offer next-date adjust, backfill within 14 days, finish course; labels 待吃藥 / 已吃藥 ✅')
