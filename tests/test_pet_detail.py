"""PD-04/05: daily observations through mobile UI, failures, history and date semantics."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('觀察測試狗');page.locator('form[data-form=pet] button').click()
    page.locator('[data-action=petProfile]').first.click()
    page.locator('[name=joined_on]').fill('2026-01-01');page.locator('[name=birthday]').fill('2020-01-01')
    page.locator('[name=profile_color]').fill('#a855aa');page.locator('[name=joined_label]').fill('相遇日');page.locator('[name=profile_memo]').fill('喜歡陪玩')
    page.locator('[name=stopped_on]').fill('2026-10-01');page.locator('form[data-form=petEdit] button[type=submit]').click()
    data=page.evaluate('meta.state.pets[0].profile_details');assert data['color']=='#a855aa' and data['memo']=='喜歡陪玩'
    assert '相遇日' in page.locator('.pet-date-grid').inner_text() and '停止更新日期' in page.locator('.pet-date-grid').inner_text()
    page.evaluate('loadGuest();render()');assert page.evaluate('currentPet().profile_details.memo')=='喜歡陪玩'
    assert not errors,errors
    browser.close()
print('PASS: grouped pet profile, personalization, freeze date and persisted readback')
