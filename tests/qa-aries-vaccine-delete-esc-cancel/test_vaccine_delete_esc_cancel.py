"""QA item 55: rabies vaccine delete Esc-cancel x2 keeps record. Distinct
from PR98 (single Esc, combined vaccine): rabies note, arm->Esc->re-arm->Esc.
health_records kind=vaccine, two-tap arm recordDelete/health_records in
healthEdit sheet. Baseline develop 14da2fd. Chromium 390/320. WebKit NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]; HERE = Path(__file__).resolve().parent
RESULTS=[]; ORIG_ITEM, ORIG_DATE='QA狂犬病疫苗Esc取消不刪除','2026-12-21'
def load(page, store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health_screen(page):
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:28:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page); page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA狂犬病疫苗刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    health_screen(page); page.locator('[data-action=addHealth]').first.click(); form=page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('vaccine'); form.locator('[name=occurred_on]').fill(ORIG_DATE); form.locator('[name=note]').fill(ORIG_ITEM)
    form.locator('button:not([type=button])').last.click(); page.wait_for_function('(meta.state.health_records||[]).length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.health_records[0])"); rec=json.loads(orig)
    assert rec.get('kind')=='vaccine' and rec.get('note')==ORIG_ITEM and rec.get('occurred_on')==ORIG_DATE, orig
    store_before=page.evaluate("JSON.stringify(__store)"); screen=health_screen(page); assert ORIG_ITEM in screen and '12/21' in screen, screen[:1000]
    page.locator('[data-action=editHealth]').first.click(); page.wait_for_timeout(200); form=page.locator('form[data-form=healthEdit]')
    assert form.locator('[name=kind]').input_value()=='vaccine' and form.locator('[name=note]').input_value()==ORIG_ITEM
    btn=page.locator('[data-action=recordDelete][data-table=health_records]'); assert btn.count()==1 and '刪除這筆紀錄' in btn.inner_text()
    for i in (1,2):
        btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm')=='1' and '再按一次確認刪除' in btn.inner_text() and 'pd-armed' in (btn.get_attribute('class') or '')
        if i==1: page.screenshot(path=str(HERE/'evidence'/f'vaccine-delete-esc-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None and '刪除這筆紀錄' in btn.inner_text() and 'pd-armed' not in (btn.get_attribute('class') or ''), f'Esc {i} must disarm'
    assert page.evaluate("(meta.state.health_records||[]).length")==1
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
    assert page.evaluate("JSON.stringify(__store)")==store_before
    page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    assert page.locator('form[data-form=healthEdit]').count()==0
    screen=health_screen(page); assert ORIG_ITEM in screen and '12/21' in screen
    assert page.evaluate("JSON.stringify(__store)")==store_before
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei'); page.clock.set_fixed_time('2026-12-23T11:28:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
    screen=health_screen(page); assert ORIG_ITEM in screen and '12/21' in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors, errors
    browser.close(); RESULTS.append(f'PASS width={width} rabies vaccine {ORIG_DATE} arm->Esc x2 disarmed; record kept, storage byte-identical, present after reload'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA item55 vaccine delete Esc-cancel x2 (rabies, distinct PR98 single Esc combined)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium sandboxed widths 390/320 Asia/Taipei fixed 2026-12-23T11:28+08:00\nentry healthEdit recordDelete/health_records two-tap arm; Esc x2\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud/real device: NOT_RUN (guest localStorage only)\n')
print('PASS vaccine delete esc cancel')
