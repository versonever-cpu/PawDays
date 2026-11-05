"""PD-02-02/02-03: name + cat/dog is enough to reach the main screen (timed); skipped details can be filled later
on the pet page, listed only there, with no forced prompt after creation or on later visits."""
from pathlib import Path
import os, shutil, time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    welcome=page.locator('[data-onboarding=welcome]')
    assert welcome.count()==1 and '先略過，稍後再補' in welcome.inner_text()
    start=time.perf_counter()
    page.locator('[data-action=addPet]').click()
    form=page.locator('form[data-form=pet]')
    # only the name is required from the user; species has a default, the joined date is prefilled
    required=form.evaluate("f=>[...f.querySelectorAll('[required]')].map(i=>i.name+':'+(i.value?'filled':'empty'))")
    assert sorted(required)==['joined_on:filled','name:empty'],required
    page.locator('[name=name]').fill('小米');page.locator('[name=species]').select_option('cat')
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.pets.length===1&&!document.querySelector('.modal')")
    elapsed=time.perf_counter()-start
    assert elapsed<5,elapsed
    p=page.evaluate('meta.state.pets[0]');assert p['name']=='小米' and p['species']=='cat' and not p.get('birthday'),p
    # main screen with real actions, no forced setup sheet
    assert page.locator('.modal').count()==0
    assert page.locator('[data-tab=health]').count()>=1 and '小米' in page.locator('#screen').inner_text()
    for tab in ['health','walk','fund','home']:
        page.evaluate(f"meta.tab='{tab}';render()");assert page.locator('.modal').count()==0
    # pet page lists what was skipped, as an optional note only
    page.locator('[data-action=petProfile]').first.click()
    note=page.locator('[data-profile-missing]').inner_text()
    for word in ['大頭照','生日或約略年齡','品種','性別','結紮','都可以略過']: assert word in note,note
    page.locator('[name=birthday]').fill('2024-05-01');page.locator('[name=breed]').fill('米克斯')
    page.locator('[name=sex]').select_option('female');page.locator('[name=neutered]').select_option('yes')
    page.locator('form[data-form=petEdit] button[type=submit]').click()
    page.wait_for_function("meta.state.pets[0].breed==='米克斯'")
    p=page.evaluate('meta.state.pets[0]');assert p['birthday']=='2024-05-01' and p['sex']=='female' and p['neutered'] is True,p
    page.locator('[data-action=petProfile]').first.click()
    note=page.locator('[data-profile-missing]').inner_text()
    assert '品種' not in note and '生日' not in note and '性別' not in note and '大頭照' in note,note
    page.evaluate('close()')
    # a fully filled profile shows no note at all
    page.evaluate("Object.assign(meta.state.pets[0],{avatar_media_id:'m1',allergies:'雞肉'});meta.state.media_assets.push({id:'m1',pet_id:meta.state.pets[0].id,diary_id:null,object_path:'local:m1',mime_type:'image/png',size_bytes:10,created_at:new Date().toISOString()});saveGuest();render()")
    page.locator('[data-action=petProfile]').first.click()
    assert page.locator('[data-profile-missing]').count()==0
    page.evaluate('close()')
    # current pet is named on every main page, and a record stays on that pet
    for tab in ['home','diary','health','walk','fund']:
        page.locator(f'.tabbar [data-tab={tab}]').click()
        chip=page.locator('#screen [data-action=pets][data-current-pet]')
        assert chip.count()==1 and '小米' in chip.inner_text(),tab
    page.locator('.tabbar [data-tab=diary]').click()
    page.locator('#screen .memory-nav [data-tab=gallery]').click()
    assert '小米' in page.locator('#screen [data-action=pets]').inner_text()
    page.locator('#screen .memory-nav [data-tab=calendar]').click()
    assert '小米' in page.locator('#screen [data-action=pets]').inner_text()
    page.locator('#screen .memory-nav [data-tab=diary]').click()
    page.locator('[data-action=addDiary]').click()
    assert page.locator('.modal [data-current-pet]').inner_text().find('小米')>=0
    page.locator('[name=note]').fill('只屬於小米')
    page.locator('form[data-form=diary] button[type=submit]').click()
    page.wait_for_function("meta.state.diary_entries.length===1")
    # second pet: unknown age must not invent a birthday; numeric age uses the number keyboard
    page.locator('[data-action=pets]').click()
    page.locator('.modal [data-action=addPet]').click()
    age=page.locator('form[data-form=pet]')
    age.locator('[name=age_mode][value=date]').check()
    age.locator('[name=birthday]').fill('2020-01-02')
    age.locator('[name=age_mode][value=unknown]').check()
    assert age.locator('[name=birthday]').input_value()=='' and age.locator('[name=estimated_years]').input_value()==''
    age.locator('[name=age_mode][value=approx]').check()
    years=age.locator('[name=estimated_years]')
    assert years.get_attribute('inputmode')=='numeric'
    years.fill('4')
    age.locator('[name=age_mode][value=unknown]').check()
    assert years.input_value()=='' and age.locator('[name=birthday]').input_value()==''
    age.locator('[name=name]').fill('小黑')
    age.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.pets.length===2&&meta.tab==='home'&&currentPet().name==='小黑'")
    assert page.evaluate('currentPet().birthday') is None and not page.evaluate('currentPet().profile_details?.age_estimate')
    page.locator('.tabbar [data-tab=diary]').click()
    assert '只屬於小米' not in page.locator('#screen').inner_text()
    page.locator('[data-action=pets]').click()
    assert page.locator('.modal [aria-current=true]').inner_text()=='目前'
    page.locator('.modal [data-action=choosePet]').click()
    page.wait_for_function("currentPet().name==='小米'&&meta.tab==='home'")
    page.locator('.tabbar [data-tab=diary]').click()
    assert '只屬於小米' in page.locator('#screen').inner_text()
    # a running timer stays on the pet that started it
    page.locator('.tabbar [data-tab=walk]').click()
    page.locator('[data-action=walkToggle]').click()
    page.locator('[data-action=pets]').click()
    page.locator('.modal [data-action=choosePet]').click()
    page.wait_for_function("document.getElementById('toast').textContent.includes('計時')")
    assert page.evaluate('currentPet().name')=='小米' and page.locator('.modal').count()==0
    page.locator('[data-action=walkReset]').click()
    # skip, then still offer the next step; a new account is not treated as the skipped guest
    fresh=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    fresh.on('pageerror',lambda e:errors.append(str(e)))
    fresh.set_content((ROOT/'index.html').read_text());fresh.add_style_tag(content=(ROOT/'style.css').read_text())
    fresh.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    fresh.add_script_tag(content=(ROOT/'app.js').read_text())
    fresh.locator('[data-action=onboardingSkip]').click()
    later=fresh.locator('[data-onboarding=later]')
    assert later.count()==1 and '下一步' in later.inner_text() and fresh.locator('[data-onboarding=welcome]').count()==0
    fresh.evaluate("meta.tab='fund';render()")
    assert fresh.locator('#screen [data-action=addPet]').count()>=1
    fresh.locator('[data-action=addPet]').click()
    fresh.locator('[name=name]').fill('略過後補上');fresh.locator('[name=species]').select_option('dog')
    fresh.locator('form[data-form=pet] button[type=submit]').click()
    fresh.wait_for_function("meta.state.pets.length===1&&meta.tab==='home'&&!document.querySelector('.modal')")
    assert '略過後補上' in fresh.locator('#screen').inner_text()
    fresh.evaluate("meta.state.pets=[];meta.currentPet=null;meta.mode='cloud';meta.user={id:'new-account'};meta.cloudStatus='ready';meta.tab='home';render()")
    assert fresh.locator('[data-onboarding=welcome]').count()==1
    fresh.evaluate("meta.cloudStatus='loading';render()")
    assert fresh.locator('[data-onboarding=loading]').count()==1 and fresh.locator('[data-action=addPet]').count()==0
    assert not errors,errors
    browser.close()
print(f'PASS: first pet with name + species reached the main screen in {elapsed:.2f}s (automated); skipped details filled later on the pet page without forced prompts')
