"""Memorial mode (紀念模式): a rainbow date turns home into memories, stops daily prompts and new timers,
lists still-active medications/routines without changing them, shows 🌈 in the pet list, and clearing the date
restores the normal home with every record intact. Other pets are unaffected."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-05T21:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('小白');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("""()=>{const p=currentPet();p.joined_on='2016-01-01';
      meta.state.diary_entries.push({id:'d1',pet_id:p.id,occurred_on:'2026-01-01',mood:'happy',note:'最愛的散步路線',created_at:'2026-01-01T00:00:00Z'});
      meta.state.medications.push({id:'m1',pet_id:p.id,name:'假保健品',instructions:'',reminder_time:'08:00',active:true,created_at:'2026-01-01T00:00:00Z'});
      saveGuest();meta.tab='home';render()}""")
    page.evaluate('pdHomeShowAll()');page.wait_for_timeout(100)  # 11/24 20:10: 快速記錄 is off by default; switch every block on so the memorial check below still sees everything
    normal=page.locator('#screen').inner_text()
    assert '快速記錄' in normal and '紀念模式' not in normal
    before=page.evaluate("JSON.stringify({d:meta.state.diary_entries,m:meta.state.medications})")
    # set the rainbow date through the profile form
    pid=page.evaluate('currentPet().id')
    page.evaluate(f"handleAction('petProfile','{pid}')")
    f=page.locator('form[data-form=petEdit]')
    assert '紀念模式' in f.inner_text()
    f.locator('[name=stopped_on]').fill('2026-10-01')
    f.locator('button[type=submit]').first.click();page.wait_for_timeout(200)
    # R45b: setting the date asks once more, then shows a thank-you message
    page.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();page.wait_for_timeout(300)
    page.locator('[data-rainbow-condolence] [data-action=close]').click();page.wait_for_timeout(100)
    assert page.evaluate("currentPet().profile_details.stopped_on")=='2026-10-01'
    page.evaluate("meta.tab='home';render()")
    screen=page.locator('#screen').inner_text()
    assert '紀念模式' in screen and '快速記錄' not in screen and '今天的摘要' not in screen,screen[:400]
    assert '1 項用藥' in screen and '行事曆' in screen,screen
    assert '3,927 天' in screen,screen
    assert page.evaluate("JSON.stringify({d:meta.state.diary_entries,m:meta.state.medications})")==before,'nothing changed'
    print('ok   memorial home, active medication listed but untouched')
    # links go to memories and album
    page.locator('.memorial-home [data-tab=diary]').click();assert page.evaluate('meta.tab')=='diary'
    page.evaluate("meta.tab='home';render()")
    # daily prompt off, timer refused, pet list shows rainbow
    page.evaluate("()=>{const k=Object.keys(__store).find(k=>k.includes('daily'));}")
    assert page.evaluate("dailyReminderDue()") is False
    page.evaluate("meta.tab='health';render()");assert page.locator('[data-memorial-health]').count()==1
    page.evaluate("meta.tab='walk';render()")
    r=page.evaluate("handleAction('walkToggle').then(()=>'started',e=>e.message)")
    assert '紀念模式' in r and not page.evaluate('meta.activeWalk'),r
    page.evaluate("openModal('pets')")
    assert '🌈 紀念模式' in page.locator('.modal').inner_text()
    page.evaluate("close()")
    print('ok   daily prompts off, timer refused, pet list labelled')
    cal=page.evaluate("handleAction('medCalendar','m1').then(()=>'opened',e=>e.message)")
    assert '紀念模式' in cal,cal
    assert page.evaluate("handleAction('anniversaryCalendar','birthday').then(()=>'ok',e=>e.message)")!='紀念模式中不再加入新的照護提醒到行事曆；紀念日提醒仍可加入'
    page.evaluate("close()")
    print('ok   care reminders refused for the calendar, anniversaries still allowed')
    # another pet stays normal
    page.evaluate("""()=>{meta.state.pets.push({id:'p2',name:'阿黃',species:'dog',joined_on:'2025-01-01',fund_target_minor:0});saveGuest();changePet('p2');meta.tab='home';render()}""")
    assert '快速記錄' in page.locator('#screen').inner_text()
    page.evaluate(f"changePet('{pid}')")
    # clear the date -> normal mode, records intact
    page.evaluate(f"handleAction('petProfile','{pid}')")
    page.locator('[data-action=clearRainbowDate]').click()
    # R45b: cancelling asks again; confirming clears the date and saves
    page.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();page.wait_for_timeout(300)
    page.evaluate("meta.tab='home';render()")
    assert '快速記錄' in page.locator('#screen').inner_text() and not page.evaluate("currentPet().profile_details.stopped_on")
    page.evaluate("meta.tab='health';render()");assert page.locator('[data-memorial-health]').count()==0
    assert page.evaluate("JSON.stringify({d:meta.state.diary_entries,m:meta.state.medications})")==before
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    print('ok   clearing the date restores normal mode with records intact')
    assert not errors,errors
    browser.close()
print('PASS memorial mode')
