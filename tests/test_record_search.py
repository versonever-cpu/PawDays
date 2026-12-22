"""PD-04/05: daily observations through mobile UI, failures, history and date semantics."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright, expect


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('觀察測試狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""()=>{const pet=currentPet(),day=localDate();meta.state.pets.push({...pet,id:'second',name:'另一隻'});meta.state.diary_entries.push(...Array.from({length:25},(_,i)=>({id:'diary-'+i,pet_id:pet.id,occurred_on:day,note:'搜尋 <img src=x onerror=alert(1)> '+i,mood:'happy'})),{id:'private-other',pet_id:'second',occurred_on:day,note:'另一隻秘密'});meta.state.health_records.push({id:'visit-search',pet_id:pet.id,occurred_on:day,kind:'visit',note:'今天檢查',clinic_name:'搜尋動物醫院',next_visit_at:day+'T15:00:00+08:00'});render()}""")
    pd_nav(page,'diary');page.locator('[data-action=recordSearch]').click()
    page.locator('[name=query]').fill('搜尋');page.locator('form[data-form=recordSearch] button[type=submit]').click()
    assert page.locator('#record-search-results .entry').count()==20
    assert page.locator('#record-search-results img').count()==0
    assert '另一隻秘密' not in page.locator('#record-search-results').inner_text()
    page.locator('[data-action=searchMore]').click();assert page.locator('#record-search-results .entry').count()==26
    page.locator('[name=search_type]').select_option('health');page.locator('form[data-form=recordSearch] button[type=submit]').click();assert page.locator('#record-search-results .entry').count()==1
    page.locator('[data-action=searchOpen]').click();assert page.locator('form[data-form=healthEdit]').count()==1
    page.evaluate("close();meta.tab='calendar';render()")
    page.locator('[data-memory-type]').select_option('health');page.locator('[data-memory-state]').select_option('planned');assert page.locator('#screen .entry').count()==1
    page.locator('[data-memory-state]').select_option('actual');assert page.locator('#screen .entry').count()==1
    assert page.evaluate("nextAnniversary('2020-02-29','2027-02-28').days")==0
    assert page.evaluate("nextAnniversary('2020-02-29','2027-03-01').date")=='2028-02-29'
    page.evaluate("currentPet().birthday='2020-02-29';meta.tab='diary';render()");page.locator('#account-btn').click();page.locator('.modal [data-action=anniversaryToggle]').click();page.wait_for_function("document.querySelector('.modal [data-pd-anniv]')?.textContent.includes('2 月 29 日')");assert '2 月 29 日' in page.locator('.modal [data-pd-anniv]').inner_text()  # 11/24 D: 紀念日 moved to 設定
    assert not errors,errors
    browser.close()
print('PASS: private search, pagination, original record, calendar type/state and leap anniversaries')
