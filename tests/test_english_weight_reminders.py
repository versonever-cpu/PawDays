"""Weight/reminder English flows, real form submissions and scoped local settings.

Synthetic guest data only; Chromium/WebKit are not real-device or push acceptance.
"""
from pathlib import Path
import os
import re
import shutil
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
PET_NAME = '小橘<&'

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', is_mobile=True, has_touch=True)
    page.clock.set_fixed_time('2026-11-05T12:00:00+08:00')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""() => {
      window.__store={}; window.PAWDAYS_CONFIG={};
      Object.defineProperty(window,'localStorage',{value:{
        getItem:k=>__store[k]??null, setItem:(k,v)=>__store[k]=v, removeItem:k=>delete __store[k]
      }});
    }""")
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill(PET_NAME)
    page.locator('form[data-form=pet] button:not([type=button])').click()
    ev = page.evaluate
    pet_id = ev('currentPet().id')
    ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")

    def open_sheet(action):
        ev('(a)=>{close();handleAction(a)}', action)
        return page.locator('.modal')

    def english(locator, allowed=PET_NAME):
        text = locator.inner_text().replace(allowed, '')
        assert not re.search(r'[\u3400-\u9fff]', text), text
        labels = locator.locator('[aria-label]').evaluate_all('ns=>ns.map(n=>n.getAttribute("aria-label")).join(" ")')
        assert not re.search(r'[\u3400-\u9fff]', labels), labels

    def submit_error(form_name):
        return ev("""async name=>{try{await handleSubmit(document.querySelector('form[data-form='+name+']'));return ''}catch(e){return e.message}}""", form_name)

    # Existing quick-weight input now shows its translated first-record empty state.
    sheet = open_sheet('quickWeight')
    english(sheet)
    expect(sheet).to_contain_text('No weight yet')
    expect(sheet.locator('.smallprint').first).to_contain_text(PET_NAME)
    page.locator('[name=weight_value]').fill('4.25')
    page.locator('form[data-form=quickWeight] button[type=submit]').click()
    expect(page.locator('.quick-weight-saved')).to_contain_text('Weight recorded: 4.25 kg.')
    assert ev('meta.state.health_records[0].weight_kg') == 4.25
    # Owner request 11/07: notes the app fills in itself are saved in the current language (English here).
    assert ev('meta.state.health_records[0].note') == 'Weight'
    ev("meta.tab='health';render()")
    english(page.locator('.weight-trend'))
    expect(page.locator('.weight-svg title').first).to_have_text('Weight trend in kilograms')
    original_records = ev('JSON.stringify(meta.state.health_records)')

    # Native form errors and app-level validation retain input and leave settings untouched.
    sheet = open_sheet('weightAxis')
    english(sheet)
    page.get_by_label('Display range', exact=True).select_option('custom')
    form = page.locator('form[data-form=weightAxis]')
    page.get_by_label('Lower limit (kg)', exact=True).fill('6')
    page.get_by_label('Upper limit (kg)', exact=True).fill('4')
    form.locator('button[type=submit]').click()
    expect(form.locator('[data-form-error]')).to_contain_text('upper limit greater than lower')
    assert page.get_by_label('Lower limit (kg)', exact=True).input_value() == '6'
    assert ev('weightAxisPrefs().mode') == 'auto'
    # Corrupted/native-bypassed form values must not be coerced into a valid zero/exponent.
    for low, high in [('', '5'), ('   ', '5'), ('1e2', '500'), ('0x10', '500'), ('0', 'NaN'), ('0', 'Infinity'), ('-1', '5'), ('0', '500.01'), ('0', '0'), ('0.001', '5'), ('0.0000000001', '5')]:
        ev("""([low,high])=>{const f=document.querySelector('form[data-form=weightAxis]');for(const [name,value] of [['axis_low',low],['axis_high',high]]){f.elements[name].type='text';f.elements[name].value=value}}""", [low, high])
        assert 'Enter decimal limits' in submit_error('weightAxis'), (low, high)
        assert ev('weightAxisPrefs().mode') == 'auto'
    # Zero lower limit and the exact upper endpoint are valid and survive reload of preferences.
    ev("""()=>{const f=document.querySelector('form[data-form=weightAxis]');f.elements.axis_low.type='number';f.elements.axis_high.type='number';f.elements.axis_low.value='0';f.elements.axis_high.value='500'}""")
    ev("()=>{window.__set=localStorage.setItem;localStorage.setItem=(k,v)=>{if(k.startsWith('pawdays-weight-axis:'))throw Error('quota');return __set(k,v)}}")
    form.locator('button[type=submit]').click()
    expect(form.locator('[data-form-error]')).to_contain_text('could not be saved')
    assert form.locator('[name=axis_high]').input_value() == '500'
    ev('()=>{localStorage.setItem=__set}')
    form.locator('button[type=submit]').click()
    expect(form).to_have_count(0)
    assert ev('weightAxisPrefs()') == {'mode': 'custom', 'low': 0, 'high': 500}
    assert ev('JSON.stringify(meta.state.health_records)') == original_records

    # Reminder fields display English labels but keep canonical keys and no medical claims.
    sheet = open_sheet('dailyReminder')
    english(sheet)
    expect(sheet).to_contain_text('Background notifications require a cloud account.')
    for label in ('Appetite', 'Water', 'Stool', 'Urine', 'Vomiting', 'Energy'):
        assert sheet.get_by_label(label, exact=False).count() == 1
    form = page.locator('form[data-form=dailyReminder]')
    form.locator('[name=enabled]').check()
    for box in form.locator('.reminder-kinds input').all():
        box.uncheck()
    form.locator('button[type=submit]').first.click()
    expect(form.locator('[data-form-error]')).to_contain_text('Select at least one item')
    form.locator('[name=enabled]').uncheck()
    form.locator('button[type=submit]').first.click()
    english(open_sheet('dailyMissing'))
    expect(page.locator('.modal')).to_contain_text('No reminder items selected yet.')
    open_sheet('dailyReminder')
    form = page.locator('form[data-form=dailyReminder]')
    form.locator('[name=enabled]').check()
    form.locator('[name=remind_water]').check()
    form.locator('[name=reminder_time]').fill('00:00')
    ev("()=>{localStorage.setItem=(k,v)=>{if(k.startsWith('pawdays-daily-reminder:'))throw Error('quota');return __set(k,v)}}")
    form.locator('button[type=submit]').first.click()
    expect(form.locator('[data-form-error]')).to_contain_text('No changes were applied.')
    assert form.locator('[name=reminder_time]').input_value() == '00:00'
    ev('()=>{localStorage.setItem=__set}')
    form.locator('button[type=submit]').first.click()
    assert ev('dailyReminderSettings()') == {'enabled': True, 'time': '00:00', 'kinds': ['water']}
    expect(page.locator('#toast')).to_contain_text('Background notifications require a cloud account.')
    english(open_sheet('dailyMissing'))
    expect(page.locator('.modal')).to_contain_text('Water · Record')

    # Unknown observations stay missing; an explicit "none" is a real observation, not missing data.
    ev("""()=>{meta.state.health_observations=[{id:'synthetic-water',pet_id:currentPet().id,kind:'water',status:'unknown',occurred_on:localDate(),occurred_at:new Date().toISOString(),utc_offset_minutes:480,note:'中文備註'}]}""")
    open_sheet('dailyMissing')
    assert page.locator('[data-action=observation][data-id=water]').count() == 1
    ev("meta.state.health_observations[0].status='none'")
    english(open_sheet('dailyMissing'))
    expect(page.locator('.modal')).to_contain_text('All selected items have an observation recorded today.')
    assert ev('meta.state.health_observations[0].note') == '中文備註'

    # Stale forms cannot write either settings key after a pet switch.
    for action, form_name, key in [('weightAxis', 'weightAxis', 'weightAxisPrefs'), ('dailyReminder', 'dailyReminder', 'dailyReminderSettings')]:
        open_sheet(action)
        ev("meta.state.pets.push({id:'other-'+String(meta.state.pets.length),name:'另一隻',species:'cat',joined_on:localDate()});meta.currentPet=meta.state.pets.at(-1).id")
        assert 'account or pet has changed' in submit_error(form_name)
        assert ev(key+'().mode' if key == 'weightAxisPrefs' else key+'().enabled') in ('auto', False)
        ev('(id)=>{close();meta.currentPet=id;render()}', pet_id)

    # Cloud-off wording is translated without changing subscription or permission state.
    assert ev("(()=>{const before=meta.mode;meta.mode='cloud';const key='pawdays-locale:'+appearanceScope(),previous=localStorage.getItem(key);localStorage.setItem(key,'en');const text=pushStatusText();if(previous===null)localStorage.removeItem(key);else localStorage.setItem(key,previous);meta.mode=before;return text})()").startswith('Background notifications: off.')
    # Calendar preparation failure reports saved settings truthfully and does not modify records.
    open_sheet('dailyReminder')
    ev("()=>{window.__schedule=pushSchedule;window.__scheduled=[];pushSchedule=delay=>{__scheduled.push(delay)}}")
    ev("()=>{window.__calendar=openCalendarConfirm;openCalendarConfirm=async()=>{throw Error('synthetic calendar failure')}}")
    page.locator('form[data-form=dailyReminder] [data-with-calendar]').click()
    expect(page.locator('#toast')).to_contain_text('settings saved, but calendar events could not be prepared')
    assert ev('__scheduled') == [300]  # preserve Claude’s new background notification hook
    ev('()=>{openCalendarConfirm=__calendar;pushSchedule=__schedule}')
    assert ev('JSON.stringify(meta.state.health_records)') == original_records

    # Phone widths and enlarged text keep each scoped English sheet within its bounds.
    for width in (320, 390, 430):
        page.set_viewport_size({'width': width, 'height': 844})
        for action in ('quickWeight', 'weightAxis', 'dailyReminder', 'dailyMissing'):
            sheet = open_sheet(action)
            english(sheet)
            assert sheet.evaluate('n=>n.scrollWidth<=n.clientWidth+1'), (width, action)
            sheet.evaluate("n=>n.style.fontSize='200%'")
            assert sheet.evaluate('n=>n.scrollWidth<=n.clientWidth+1'), (width, action, '200%')
    # Existing Traditional Chinese fallback remains readable; saved values do not change.
    ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW')")
    expect(open_sheet('dailyReminder').locator('h3')).to_have_text('今日記錄提醒')
    expect(open_sheet('weightAxis').locator('h3')).to_have_text('體重圖表界線')
    assert ev('dailyReminderSettings().kinds') == ['water']
    assert ev('weightAxisPrefs().low') == 0
    assert not errors, errors
    browser.close()

print('PASS English weight/reminder forms, strict bounds, quota recovery, scoped settings, canonical records and mobile layout')
