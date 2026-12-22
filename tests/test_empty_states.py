"""PD-22-01: every empty page explains what goes there and offers the main action; the first record replaces the empty state."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    # no pet yet: every tab falls back to the create-pet start with an explicit action
    for tab in ['home','diary','gallery','calendar','health','walk']:
        page.evaluate(f"meta.tab='{tab}';render()")
        assert page.locator('#screen [data-action=addPet]').count()>=1,tab
    page.locator('[data-action=addPet]').first.click();page.locator('[name=name]').fill('空白測試');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    expected={'diary':'addDiary','gallery':'addDiary','calendar':'addDiary','health':'addHealth','walk':'addActivity'}
    for tab,act in expected.items():
        page.evaluate(f"meta.tab='{tab}';render()")
        empties=page.locator('#screen .empty')
        assert empties.count()>=1,tab
        for i in range(empties.count()):
            text=empties.nth(i).inner_text().strip()
            assert len(text)>=10,(tab,text)
        btn=page.locator(f'#screen .empty [data-action=emptyAdd][data-id={act}], #screen .empty [data-action={act}]')
        assert btn.count()>=1,(tab,act)
        box=btn.first.bounding_box();assert box['height']>=44 and box['width']<=390,(tab,box)
        btn.first.click();assert page.locator('.modal').count()==1,(tab,act);page.evaluate('close()')
    # health page empty states for medications as well
    page.evaluate("meta.tab='health';render()")
    assert page.locator('#screen .empty [data-action=emptyAdd][data-id=addMedication]').count()==1
    # first record replaces the empty state with usable content
    page.evaluate("meta.tab='health';render()");page.locator('#screen .empty [data-action=emptyAdd][data-id=addHealth]').click()
    page.locator('form[data-form=health] [name=note]').fill('年度健檢');page.locator('form[data-form=health] button:not([type=button])', has_text='保存健康紀錄').click()
    page.wait_for_function('meta.state.health_records.length===1')
    assert '年度健檢' in page.locator('#screen').inner_text() and page.locator('#screen .empty [data-action=emptyAdd][data-id=addHealth]').count()==0
    page.evaluate("meta.tab='diary';render()");page.locator('#screen .empty [data-action=emptyAdd][data-id=addDiary]').click()
    page.locator('form[data-form=diary] [name=note]').fill('第一天回家');page.locator('form[data-form=diary] button[type=submit]').click()
    page.wait_for_function('meta.state.diary_entries.length===1')
    assert '第一天回家' in page.locator('#screen').inner_text() and page.locator('#screen .empty').count()==0
    page.evaluate("meta.tab='calendar';render()");assert '第一天回家' in page.locator('#screen').inner_text()
    assert not errors,errors
    browser.close()
print('PASS: empty pages explain and offer the main action; first record replaces the empty state')
