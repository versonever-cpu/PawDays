"""Diet food kind and brand: backwards compatibility and separate display without SQL.
Browser uses synthetic local pet only.
"""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=(pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else
             pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-30T10:30:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{
     getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}})}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('飲食測試貓')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("observationForm('appetite','','乾糧')")
    form=page.locator('form[data-form=observation]')
    assert form.locator('[name=food_type]').input_value()=='乾糧'
    form.locator('[name=status][value=finished]').check()
    form.locator('[name=food_brand]').fill('皇家幼貓')
    form.locator('[name=amount]').fill('32')
    form.locator('[name=note]').fill('完整吃完')
    form.locator('button[type=submit]').click()
    form.wait_for(state='detached')
    rows=page.evaluate('meta.state.health_observations')
    assert len(rows)==1,rows
    rec=rows[0]
    assert rec['food_type']=='乾糧',rec
    assert rec['note']=='品牌：皇家幼貓\n完整吃完',rec
    assert '皇家幼貓' in page.evaluate('observationDetail(meta.state.health_observations[0])')
    assert '品牌：皇家幼貓' in page.evaluate('observationDetail(meta.state.health_observations[0])')
    page.evaluate("observationForm('appetite',meta.state.health_observations[0].id)")
    form=page.locator('form[data-form=observation]')
    assert form.locator('[name=food_type]').input_value()=='乾糧'
    assert form.locator('[name=food_brand]').input_value()=='皇家幼貓'
    assert form.locator('[name=note]').input_value()=='完整吃完'
    page.locator('.modal [data-action=close]').click()
    # Existing brand-as-free-text recordings retain their literal food_type.
    page.evaluate("""() => {meta.state.health_observations.push({
      id:'legacy-food',pet_id:currentPet().id,kind:'appetite',food_type:'皇家幼貓配方',
      status:'finished',occurred_on:'2026-10-29',occurred_at:'2026-10-29T09:00:00+08:00',
      utc_offset_minutes:480,amount:45,unit:'g',event_count:null,note:'既有文字',revision:1
    });}""")
    page.evaluate("observationForm('appetite','legacy-food')")
    assert page.locator('form[data-form=observation] [name=food_type]').input_value()=='皇家幼貓配方'
    assert page.locator('form[data-form=observation] [name=food_brand]').input_value()==''
    assert page.locator('form[data-form=observation] [name=note]').input_value()=='既有文字'
    page.locator('.modal [data-action=close]').click()
    report=page.evaluate("observationSummaryLines('2026-10-30','2026-10-30')")
    assert any('乾糧 · 皇家幼貓 1 筆，已填 32 g' in line for line in report),report
    assert not errors,errors
    browser.close()
print('PASS: food category+brand separate, detail/edit and legacy food name unchanged')
