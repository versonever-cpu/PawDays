"""Five-tab Memories integration and timeline preserves records, plans and per-pet access."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.evaluate("""()=>{
      const today=localDate(),p='pet-a';meta.state.pets=[{id:p,name:'月曆狗',species:'dog',joined_on:today},{id:'pet-b',name:'另一隻',species:'cat',joined_on:today}];meta.currentPet=p;
      meta.state.diary_entries=[{id:'d1',pet_id:p,occurred_on:today,mood:'happy',note:'<b>不能變成 HTML</b>'},{id:'d2',pet_id:'pet-b',occurred_on:today,mood:'happy',note:'另一隻的私密日記'}];
      meta.state.health_records=[{id:'h1',pet_id:p,occurred_on:today,kind:'weight',weight_kg:4.2,note:'體重',next_visit_at:today+'T15:30:00+08:00',clinic_name:'回診診所'}];
      meta.state.medications=[{id:'m1',pet_id:p,name:'已停用藥物',active:false},{id:'m2',pet_id:p,name:'目前藥物',active:true,repeat_kind:'daily',dose_times:['08:00']}];
      meta.state.medication_logs=[{id:'l1',pet_id:p,medication_id:'m1',dose_on:today,dose_time:'08:00',status:'taken'},{id:'l2',pet_id:p,medication_id:'m2',dose_on:today,dose_time:null,status:'taken'}];
      meta.state.walk_sessions=[{id:'w1',pet_id:p,activity_type:'play',started_at:today+'T12:00:00+08:00',duration_seconds:300,note:'玩球'}];
      meta.state.fund_transactions=[{id:'f1',pet_id:p,occurred_on:today,kind:'expense',amount_minor:30000,note:'看診費'}];
      saveGuest();render();
    }""")
    assert page.locator('.tabbar button').count()==5
    assert page.locator('.tabbar button').evaluate_all('(ns)=>ns.map(n=>n.dataset.tab)')==['home','diary','health','walk','fund']
    snapshot=page.evaluate('JSON.stringify(meta.state)')
    page.locator('.tabbar [data-tab=diary]').click()
    assert page.get_by_text('<b>不能變成 HTML</b>',exact=True).count()==1
    page.locator('.memory-nav [data-tab=gallery]').click()
    assert page.locator('.tabbar [data-tab=diary]').get_attribute('class')=='selected'
    page.locator('.memory-nav [data-tab=calendar]').click()
    assert page.locator('.calendar-day').count()==42
    assert page.locator('.calendar-day[aria-pressed=true]').count()==1
    screen=page.locator('#screen').inner_text()
    assert '已停用藥物' in screen and '已給藥紀錄' in screen and '看診費' in screen and '玩耍' in screen and '回診診所' in screen
    assert '另一隻的私密日記' not in screen
    assert page.locator('#screen b').count()==0 # escaped text remains plain
    # A legacy single-slot log is not double-counted alongside its scheduled time.
    assert page.locator('.entry').filter(has_text='目前藥物').count()==1
    assert page.evaluate('JSON.stringify(meta.state)')==snapshot
    page.locator('[data-action=memoryMonth][data-id="-1"]').click()
    assert page.locator('.calendar-day').count()==42
    page.locator('[data-action=memoryToday]').click()
    today=page.evaluate('localDate()')
    assert page.locator('.calendar-day[aria-pressed=true]').get_attribute('data-id')==today
    page.locator('[data-memory-month]').fill('2024-02')
    page.locator('[data-memory-month]').dispatch_event('change')
    assert page.locator('[data-action=memoryDay][data-id="2024-02-29"]').count()==1
    page.locator('[data-action=memoryDay][data-id="2024-02-29"]').click()
    assert page.locator('.calendar-day[aria-pressed=true]').get_attribute('data-id')=='2024-02-29'
    # Switching the pet does not reveal old pet's records even on the same date.
    page.evaluate("meta.currentPet='pet-b';meta.memoryDate=localDate();meta.memoryMonth=localDate().slice(0,7);meta.tab='calendar';render()")
    assert '另一隻的私密日記' in page.locator('#screen').inner_text() and '看診費' not in page.locator('#screen').inner_text()
    page.locator('[data-action=editDiary]').click()
    assert page.locator('[name=note]').input_value()=='另一隻的私密日記'
    page.locator('[data-action=close]').first.click()
    for width in (320,390,430):
        page.set_viewport_size({'width':width,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('.calendar-day').first.bounding_box()['height']>=44
    assert not errors,errors
    browser.close()
print('PASS: five tabs, diary/gallery integration, calendar, legacy logs, leap day, privacy and narrow layout')
