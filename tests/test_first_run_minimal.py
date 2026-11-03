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
    assert not errors,errors
    browser.close()
print(f'PASS: first pet with name + species reached the main screen in {elapsed:.2f}s (automated); skipped details filled later on the pet page without forced prompts')
