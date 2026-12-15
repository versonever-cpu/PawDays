"""PD-04/05: daily observations through mobile UI, failures, history and date semantics."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('觀察測試狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.locator('[data-action=petProfile]').first.click()
    assert page.locator('[name=breed]').get_attribute('list') is None
    assert page.locator('[name=joined_label]').input_value()=='收編日'
    page.locator('[name=joined_on]').fill('2026-01-01');page.locator('[name=birthday]').fill('2020-01-01')
    page.locator('[name=name]').fill('保留編輯測試狗')
    page.locator('[data-action=editJoinedLabel]').click();page.locator('#profile-label-draft').fill('相遇日');page.locator('[data-action=applyProfileEditor]').click()
    assert page.locator('[name=name]').input_value()=='保留編輯測試狗'
    assert page.locator('[data-joined-date-label]').inner_text()=='相遇日'
    page.locator('[data-action=editJoinedLabel]').click();page.locator('#profile-label-draft').fill('取消測試');page.keyboard.press('Escape');assert page.locator('[name=joined_label]').input_value()=='相遇日'
    page.locator('[data-action=editProfileColor]').click();page.locator('#profile-color-hex').fill('#a855aa');page.locator('[data-action=cancelProfileEditor]').last.click()
    assert page.locator('[name=profile_color]').input_value()=='#416b54'
    page.locator('[data-action=editProfileColor]').click();page.locator('#profile-color-hex').fill('bad');page.locator('[data-action=applyProfileEditor]').click()
    assert '有效色碼' in page.locator('[data-profile-editor-error]').inner_text()
    page.locator('[data-action=profileColorPreset][data-id="#ca6900"]').click();assert page.locator('#profile-color-hex').input_value()=='#ca6900'
    page.locator('#profile-color-hex').fill('#a855aa');page.locator('[data-action=applyProfileEditor]').click()
    assert page.locator('[name=profile_color]').input_value()=='#a855aa'
    page.set_viewport_size({'width':320,'height':720});page.locator('[data-action=editProfileColor]').click();assert page.locator('dialog').evaluate('(d)=>d.scrollWidth<=d.clientWidth');page.locator('[data-action=cancelProfileEditor]').last.click();page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('currentPet().profile_details?.color||null') is None
    page.locator('[name=profile_memo]').fill('喜歡陪玩')
    page.locator('[name=stopped_on]').fill('2026-10-01');page.locator('form[data-form=petEdit] button[type=submit]').click()
    # R45b: confirm the rainbow setting, then close the thank-you message
    page.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click();page.locator('[data-rainbow-condolence] [data-action=close]').click()
    data=page.evaluate('meta.state.pets[0].profile_details');assert data['color']=='#a855aa' and data['memo']=='喜歡陪玩'
    assert '相遇日' in page.locator('.pet-date-grid').inner_text() and '奔向彩虹的日子' in page.locator('.pet-date-grid').inner_text()
    page.evaluate('loadGuest();render()');assert page.evaluate('currentPet().profile_details.memo')=='喜歡陪玩'
    assert page.locator('.rainbow-memorial').inner_text()==page.evaluate("'🌈在彩虹橋🍀悠遊 '+Math.max(0,dayNumber(localDate())-dayNumber('2026-10-01')).toLocaleString('zh-TW')+' 天'")
    page.locator('[data-action=petProfile]').click();page.locator('[name=stopped_on]').fill('2099-01-01');assert page.locator('[name=stopped_on]').get_attribute('max')==page.evaluate('localDate()');page.evaluate("document.querySelector('form[data-form=petEdit]').noValidate=true");page.locator('form[data-form=petEdit] button[type=submit]').click();page.wait_for_timeout(150);assert '不能晚於' in page.locator('form[data-form=petEdit] [data-form-error]').inner_text() or '彩虹日期' in page.locator('#toast').inner_text();page.evaluate("document.querySelector('form[data-form=petEdit]').noValidate=false");assert page.evaluate('currentPet().profile_details.stopped_on')=='2026-10-01';page.locator('[data-action=clearRainbowDate]').click();assert page.locator('[data-rainbow-confirm]').count()==1;page.locator('[data-rainbow-confirm] [data-action=rainbowConfirm]').click()  # R45b: cancelling asks again, then clears and saves
    try: expect(page.locator('form[data-form=petEdit]')).to_have_count(0)
    except Exception:
        print(page.evaluate("({busy:meta.busy,toast:document.querySelector('#toast').textContent,fields:[...document.querySelector('form[data-form=petEdit]').elements].map(e=>({name:e.name,value:e.value,valid:e.checkValidity(),message:e.validationMessage}))})"))
        raise
    expect(page.locator('.rainbow-memorial')).to_have_count(0)
    page.evaluate("meta.tab='health';render()")  # owner 11/24: observation tools are on the health page only
    page.locator('[data-action=healthAssessment]').click()
    assert page.locator('.assessment-table tbody tr').count()==6
    assert '尚無資料' in page.locator('.assessment-table').inner_text()
    assert '未填報日期' in page.locator('#care-handoff-text').input_value()
    page.evaluate("""()=>{const p=currentPet(),today=localDate(),base={pet_id:p.id,occurred_on:today,occurred_at:new Date().toISOString(),utc_offset_minutes:480};meta.state.health_observations=[{...base,id:'a',kind:'vomit',status:'happened',event_count:2,note:'飯後'},{...base,id:'b',kind:'vomit',status:'none',occurred_at:new Date(Date.now()+1000).toISOString()},{...base,id:'c',kind:'water',status:'unknown'},{...base,id:'d',pet_id:'another-pet',kind:'energy',status:'tired'}]}""")
    page.locator('[data-action=assessmentFilter]').click()
    text=page.locator('.assessment-table').inner_text()
    assert '有嘔吐 1 筆' in text and '沒有嘔吐 1 筆' in text
    assert '飯後' in page.locator('#care-handoff-text').input_value()
    assert page.evaluate('healthAssessmentData(localDate(),localDate()).find(d=>d.kind==="water").known.length')==0
    assert page.evaluate('healthAssessmentData(localDate(),localDate()).find(d=>d.kind==="energy").rows.length')==0
    page.locator('[name=assessment_from]').fill('2026-01-01');page.locator('[data-action=assessmentFilter]').click()
    expect(page.locator('#toast')).to_contain_text('最多 31 天')
    page.evaluate("close();render()")
    page.locator('[data-action=dailyReminder]').click();assert not page.locator('[name=enabled]').is_checked()
    page.locator('[name=enabled]').check();page.locator('[name=reminder_time]').fill('00:00');page.locator('form[data-form=dailyReminder] button[type=submit]').first.click()
    assert page.evaluate('dailyReminderSettings().enabled') is True
    page.evaluate("window.reminderRoute=calendarRouteReady;window.reminderPrepare=prepareCalendarDraft;calendarRouteReady=async()=>true;prepareCalendarDraft=async(payload)=>{window.reminderPayload=payload;return '11111111-1111-4111-8111-111111111111'}")
    page.evaluate("handleAction('dailyReminderCalendar')")
    assert page.locator('a.calendar-go').count()==1
    payload=page.evaluate('window.reminderPayload');assert payload['events'][0]['repeat']['freq']=='DAILY'
    assert payload['events'][0]['alarmsMin']==[0] and '保留編輯測試狗' not in str(payload)
    page.evaluate('calendarRouteReady=window.reminderRoute;prepareCalendarDraft=window.reminderPrepare;close()')
    assert '今日仍有待觀察項目' in page.locator('#screen').inner_text()
    page.locator('[data-action=dailyMissing]').first.click();assert page.locator('.modal [data-action=observation]').count()==5
    page.evaluate("close();meta.state.pets.push({...currentPet(),id:'local-second-pet',name:'第二隻測試狗',profile_details:{}});openModal('pets')")
    page.locator('[data-action=editPet][data-id=local-second-pet]').click();page.locator('[data-action=editJoinedLabel]').click();page.locator('#profile-label-draft').fill('第二隻收編日');page.locator('[data-action=applyProfileEditor]').click()
    assert page.locator('[name=joined_label]').input_value()=='第二隻收編日'
    assert page.evaluate('currentPet().id')!='local-second-pet'
    page.evaluate("close();meta.currentPet='local-second-pet';render()");assert page.evaluate('dailyReminderSettings().enabled') is False
    assert not errors,errors
    browser.close()
print('PASS: grouped pet profile, personalization, freeze date and persisted readback')
