"""Fast weight entry: real UI, precise conversion, input confirmation, undo, plot and pet isolation."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('體重測試狗');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate('pdHomeShowAll()')  # 11/24 20:10: home shows three sections by default; this test uses the other blocks
    def state():return page.evaluate('meta.state')
    def begin(value):
        page.locator('[data-action=quickWeight]').first.click();page.locator('[name=weight_value]').fill(value)
    def save():page.locator('form[data-form=quickWeight] button[type=submit]').click()
    begin('4.25');save()
    assert state()['health_records'][0]['weight_kg']==4.25
    assert page.locator('.quick-weight-saved').count()==1
    page.locator('.tabbar [data-tab=health]').click()
    assert page.locator('.weight-svg circle').count()==1
    # 只有 1 筆時不畫單點，改成引導文字（Claude AI-33）
    page.wait_for_timeout(300);assert page.locator('.weight-trend').get_by_text('再記 1 筆',exact=False).count()==1 and not page.locator('.weight-svg').is_visible()
    begin('4.5');save()
    assert page.locator('.weight-svg polyline').count()==1 and page.locator('.weight-svg circle').count()==2
    assert page.locator('.weight-values li').count()==2 # Same-day points retained.
    begin('')
    page.locator('[data-action=weightRepeat]').click()
    assert page.locator('[name=weight_value]').input_value()=='4.5'
    today=page.locator('[name=occurred_on]').input_value()
    page.locator('[data-weight-unit]').select_option('g')
    assert page.locator('[name=weight_value]').input_value()=='4500'
    page.locator('[name=weight_value]').fill('4510');save()
    assert state()['health_records'][-1]['weight_kg']==4.51
    assert state()['health_records'][-1]['occurred_on']==today
    begin('45.1');save()
    assert len(state()['health_records'])==3 and page.locator('[data-weight-confirmation]').count()==1
    page.locator('[name=weight_confirm]').check()
    page.locator('[name=weight_value]').fill('46');save()
    assert len(state()['health_records'])==3 and not page.locator('[name=weight_confirm]').is_checked() # old confirmation is not transferable
    page.locator('[name=weight_confirm]').check();save()
    assert len(state()['health_records'])==4
    page.locator('[data-action=weightUndo]').click()
    assert len(state()['health_records'])==3 and page.locator('.weight-svg circle').count()==3
    begin('1.111')
    # Invoke application validation as well as native step validation.
    result=page.evaluate("""async()=>{try{await handleSubmit(document.querySelector('form[data-form=quickWeight]'));return ''}catch(e){return e.message}}""")
    assert '10 g' in result and len(state()['health_records'])==3
    page.locator('[data-action=close]').first.click()
    page.locator('[data-action=discardDraft]').click()
    # Quota failure must retain input and roll state back.
    begin('4.6')
    page.evaluate("()=>{localStorage.setItem=()=>{throw Error('quota')}}")
    save()
    assert len(state()['health_records'])==3 and page.locator('[name=weight_value]').input_value()=='4.6'
    page.evaluate("()=>{localStorage.setItem=(k,v)=>window.__store[k]=v}")
    save();assert len(state()['health_records'])==4
    # Mutation after save must not be accidentally deleted by undo.
    page.evaluate("meta.state.health_records.at(-1).note='updated elsewhere'")
    page.locator('[data-action=weightUndo]').click()
    assert len(state()['health_records'])==4 and '已被修改' in page.locator('#toast').inner_text()
    # Calculator pad: kilograms keep a decimal key; grams are whole numbers and are not rounded.
    page.locator('[data-action=quickWeight]').first.click()
    assert page.locator('.numpad').count()==0 and page.locator('[name=weight_value]').get_attribute('inputmode')=='decimal'
    assert page.locator('[name=weight_value]').get_attribute('inputmode')=='decimal'
    page.locator('[name=weight_value]').press_sequentially(''.join(['4','.','7']))
    assert page.locator('[name=weight_value]').input_value()=='4.7'
    assert '4700' in page.locator('[data-weight-preview]').inner_text()
    save();assert state()['health_records'][-1]['weight_kg']==4.7
    page.locator('[data-action=quickWeight]').first.click()
    page.locator('[data-weight-unit]').select_option('g')
    assert page.locator('[name=weight_value]').get_attribute('inputmode')=='numeric'
    assert page.locator('[name=weight_value]').get_attribute('placeholder')=='例如 4250'
    page.locator('[name=weight_value]').press_sequentially(''.join('4250'))
    assert page.locator('[name=weight_value]').input_value()=='4250' and '4.25' in page.locator('[data-weight-preview]').inner_text()
    save();assert state()['health_records'][-1]['weight_kg']==4.25
    page.locator('[data-action=quickWeight]').first.click()
    page.locator('[data-weight-unit]').select_option('g')
    page.locator('[name=weight_value]').press_sequentially(''.join('4255'))
    rejected=page.evaluate("""async()=>{try{await handleSubmit(document.querySelector('form[data-form=quickWeight]'));return ''}catch(e){return e.message}}""")
    assert '10 g' in rejected and page.locator('[name=weight_value]').input_value()=='4255' and state()['health_records'][-1]['weight_kg']==4.25
    page.locator('[data-action=close]').first.click();page.locator('[data-action=discardDraft]').click()
    # Real persisted snapshot should contain weights; no extra table/schema needed.
    assert len(page.evaluate('JSON.parse(window.__store["pawdays-v2-guest"]).state.health_records'))==6
    page.evaluate("meta.quickWeightUndo=null;meta.state.pets.push({id:'other-pet',name:'另一隻',species:'cat',joined_on:localDate()});meta.currentPet='other-pet';render()")
    page.locator('.tabbar [data-tab=health]').click()
    assert page.locator('.weight-svg').count()==0
    assert page.get_by_text('記第一筆體重',exact=True).count()==1
    # Home daily medication tasks count each time, with direct completion/undo.
    page.evaluate("""()=>{meta.currentPet=meta.state.pets[0].id;const p=currentPet();meta.state.medications.push({id:'med-test',pet_id:p.id,name:'測試藥物',active:true,dose_times:['08:00','14:00','20:00'],repeat_kind:'daily'});meta.tab='home';render()}""")
    assert '今日待辦 0 / 3' in page.locator('.today-tasks').inner_text()
    page.locator('.today-tasks [data-action=dose]').first.click()
    assert '今日待辦 1 / 3' in page.locator('.today-tasks').inner_text()
    page.locator('.today-tasks [data-completed] summary').click()
    page.locator('.today-tasks').get_by_role('button',name='測試藥物 08:00 取消已吃藥').click()
    assert '今日待辦 0 / 3' in page.locator('.today-tasks').inner_text()
    for width in (320,390):
        page.set_viewport_size({'width':width,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    # Stale identity never exposes an undo link, even if record IDs were guessed.
    page.evaluate("meta.quickWeightUndo={mode:'cloud',owner:'old-account',petId:currentPet().id,row:meta.state.health_records[0]};render()")
    assert page.locator('[data-action=weightUndo]').count()==0
    assert not errors,errors
    browser.close()
print('PASS: fast weight entry, chart, conversion, native gram input, stale-confirmation, quota rollback, undo and daily dose tasks')
