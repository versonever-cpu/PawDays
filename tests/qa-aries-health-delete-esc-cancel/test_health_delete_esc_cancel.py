"""QA: health (temperature) record delete armed-confirm cancelled by Esc.
Distinct from qa-aries-health-delete-cancel (weight record Esc) and
qa-aries-health-delete-confirm-cancel (5s/tap-elsewhere): here a test-kind
temperature record (note 體溫 38.5°C; baseline has no temperature kind)
armed two-tap confirm (data-action=recordDelete data-table=health_records)
is cancelled by Esc twice; record + storage byte-identical, survives reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health_screen(page):
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(200); return page.locator('#screen').inner_text()
def assert_armed(btn):
    assert btn.get_attribute('data-confirm')=='1'; assert '再按一次確認刪除' in btn.inner_text(); assert 'pd-armed' in (btn.get_attribute('class') or '')
def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None; assert '刪除這筆紀錄' in btn.inner_text(); assert 'pd-armed' not in (btn.get_attribute('class') or '')
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T11:14:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA健康Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1')
    health_screen(page); page.locator('[data-action=addHealth]').first.click()
    form=page.locator('form[data-form=health]'); form.locator('[name=kind]').select_option('test')
    form.locator('[name=note]').fill('體溫 38.5°C QA Esc取消不刪除')
    form.locator('button:not([type=button])').last.click(); page.wait_for_function('(meta.state.health_records||[]).length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.health_records[0])"); rec=json.loads(orig)
    assert rec.get('kind')=='test' and '38.5' in rec.get('note',''),orig
    store_before=page.evaluate("JSON.stringify(__store)"); assert '38.5' in health_screen(page)
    page.locator('[data-action=editHealth]').first.click(); page.wait_for_timeout(200)
    btn=page.locator('[data-action=recordDelete][data-table=health_records]'); assert btn.count()==1; assert_disarmed(btn)
    btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200); assert_armed(btn)
    page.screenshot(path=str(HERE/'evidence'/f'health-delete-esc-cancel-{width}.png'))
    for i in range(2):
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        # Esc may disarm in place or close sheet; either way record kept.
        if page.locator('form[data-form=healthEdit]').count():
            assert_disarmed(btn)
            if i==0:
                btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        else:
            break
    assert page.evaluate("(meta.state.health_records||[]).length")==1
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
    assert page.evaluate("JSON.stringify(__store)")==store_before
    if page.locator('.modal [data-action=close]').count():
        page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    assert '38.5' in health_screen(page); assert page.evaluate("JSON.stringify(__store)")==store_before
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T11:14:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig; assert '38.5' in health_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors
    browser.close(); RESULTS.append(f'PASS width={width} temperature test-record 38.5C delete armed, Esc-cancelled; record kept, storage byte-identical, present after reload'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA health delete Esc cancel (temperature test record)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium (sandboxed), widths 390/320, Asia/Taipei\nconfirm entry: two-tap arm in healthEdit (recordDelete/health_records), armed force-asserted+screenshotted, Esc cancel; weight Esc covered by qa-aries-health-delete-cancel\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud/real device: NOT_RUN (guest localStorage only)\n')
print('PASS health delete esc cancel')
