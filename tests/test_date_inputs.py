"""PD-02-06: every date field is a native <input type=date> with a visible label, opens on a sensible year range,
past-only facts (birthday, adoption, rainbow day, document date, completion date) cannot be in the future,
and an impossible or out-of-range date typed by keyboard is refused with an inline, linked message — nothing saved."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-04T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    pet=page.locator('form[data-form=pet]')
    # birthday is past-only with a sensible lower bound
    b=pet.locator('[name=birthday]');assert b.get_attribute('type')=='date' and b.get_attribute('max')=='2026-11-04' and b.get_attribute('min')=='1990-01-01'
    page.locator('[name=name]').fill('日期');page.evaluate("document.querySelector('form[data-form=pet]').noValidate=true")
    # F1 S6 (PR #77): birthday sits behind 「生日或約略年齡」; choose it first when the choice is offered
    if page.locator('#pet-age-choice').count():page.locator('#pet-age-choice').select_option('birthday')
    # a future birthday typed in is refused with a linked inline error; nothing is created
    page.evaluate("document.querySelector('form[data-form=pet] [name=birthday]').value='2027-01-01'")
    pet.locator('button[type=submit]').click();page.wait_for_timeout(150)
    err=pet.locator('[data-form-error]');assert '不能晚於今天（2026-11-04）' in err.inner_text(),err.inner_text()
    assert page.evaluate('meta.state.pets.length')==0
    assert b.get_attribute('aria-invalid')=='true' and err.get_attribute('id') in (b.get_attribute('aria-describedby') or '')
    # far-past year (wheel at year 0001 / typo) refused too
    page.evaluate("document.querySelector('form[data-form=pet] [name=birthday]').value='1890-05-01'")
    pet.locator('button[type=submit]').click();page.wait_for_timeout(150)
    assert '不能早於 1990-01-01' in pet.locator('[data-form-error]').inner_text()
    # a valid date goes through
    page.evaluate("document.querySelector('form[data-form=pet] [name=birthday]').value='2020-02-29'")
    pet.locator('button[type=submit]').click();page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate('meta.state.pets[0].birthday')=='2020-02-29'
    # every date field across the common sheets: native type, labelled, has a lower bound; past-only fields have max=today
    PAST_ONLY={'birthday','stopped_on','doc_date','joined_on','estimated_on','done_on'}
    seen={}
    for action,arg in [('addDiary',None),('addHealth',None),('addMedication',None),('editPet','currentPet().id'),('addRoutine',None),('recordSearch',None)]:
        try: page.evaluate(f"handleAction('{action}'{','+arg if arg else ''})")
        except Exception as e: raise AssertionError((action,str(e)))
        rows=page.evaluate("""[...document.querySelectorAll('.modal input[type=date]')].map(i=>({name:i.name||i.id,label:!!(i.id&&document.querySelector('.modal label[for="'+i.id+'"]'))||!!i.getAttribute('aria-label'),min:i.min,max:i.max}))""")
        for r in rows:
            seen[r['name']]=r
            assert r['label'],(action,r)
            assert r['min'],(action,r)
            if r['name'] in PAST_ONLY: assert r['max']=='2026-11-04',(action,r)
        page.evaluate('close()')
    assert {'birthday','occurred_on'}<=set(seen),seen.keys()
    # a date typed on a keyboard that is not a real day is refused in any form (diary here); nothing saved
    page.evaluate("handleAction('addDiary')")
    page.locator('form[data-form=diary] [name=note]').fill('不存在的日子')
    page.evaluate("const f=document.querySelector('form[data-form=diary]');f.noValidate=true;const d=f.querySelector('[name=occurred_on]');d.min='';d.max=''")
    page.evaluate("const d=document.querySelector('form[data-form=diary] [name=occurred_on]');Object.defineProperty(d,'value',{get:()=>'2026-02-30',configurable:true})")
    page.locator('form[data-form=diary] button[type=submit]').click();page.wait_for_timeout(150)
    assert '不是有效的日期' in page.locator('form[data-form=diary] [data-form-error]').inner_text()
    assert page.evaluate('meta.state.diary_entries.length')==0
    assert not errors,errors
    browser.close()
print('PASS: native date fields are labelled and bounded; future birthdays, too-old years and impossible days are refused inline without saving')
