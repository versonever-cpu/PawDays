"""QA: vaccine record delete armed-confirm cancelled by sheet close (X), retry round.
Distinct from vaccine delete-Esc-retry-cancel (Esc route) and
delete-outside-retry (backdrop route): here round1 arm->X close, reopen edit,
round2 arm->X close again.
Vaccine health record kind=vaccine, note QA原始備註疫苗刪除關閉取消二次, 2026-12-21.
Record+storage byte-identical, reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
NOTE='QA原始備註疫苗刪除關閉取消二次'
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
    page.clock.install(time='2026-12-24T07:38:00+08:00'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA疫苗刪除關閉二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1')
    health_screen(page); page.locator('[data-action=addHealth]').first.click()
    form=page.locator('form[data-form=health]'); form.locator('[name=kind]').select_option('vaccine')
    form.locator('[name=occurred_on]').fill('2026-12-21'); form.locator('[name=note]').fill(NOTE)
    form.locator('button:not([type=button])').last.click(); page.wait_for_function('(meta.state.health_records||[]).length===1'); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.health_records[0])"); rec=json.loads(orig)
    assert rec.get('kind')=='vaccine' and rec.get('note')==NOTE and rec.get('occurred_on')=='2026-12-21',orig
    store_before=page.evaluate("JSON.stringify(__store)"); assert NOTE in health_screen(page)
    outcomes=[]
    for rnd in range(2):
        page.locator('[data-action=editHealth]').first.click(); page.wait_for_timeout(200)
        assert page.locator('form[data-form=healthEdit] [name=kind]').input_value()=='vaccine'
        btn=page.locator('[data-action=recordDelete][data-table=health_records]'); assert btn.count()==1; assert_disarmed(btn)
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        if rnd==0: page.screenshot(path=str(HERE/'evidence'/f'vaccine-delete-cancel-retry-{width}.png'))
        close=page.locator('.modal-top [data-action=close]'); assert close.count()>=1
        close.first.click(); page.wait_for_timeout(300)
        sheet_open=page.locator('form[data-form=healthEdit]').count()>0
        warning=page.locator('[data-action=discardDraft]').count()
        # Finding (force-asserted): X while armed closes sheet directly,
        # no discard warning, delete not executed.
        assert sheet_open is False and warning==0,(sheet_open,warning)
        outcomes.append((sheet_open,warning))
        assert page.evaluate("(meta.state.health_records||[]).length")==1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        assert NOTE in health_screen(page)
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-24T07:38:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1 && (meta.state.health_records||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.health_records[0])")==orig; assert NOTE in health_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"); assert not errors,errors
    browser.close(); RESULTS.append(f'PASS width={width} vaccine delete armed X-close-cancelled x2 rounds (reopen between), outcomes(sheet_open,warning)={outcomes}; record kept, storage byte-identical, present after reload'); print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA vaccine delete cancel retry (X close, kind=vaccine, 2026-12-21)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium (sandboxed), widths 390/320, Asia/Taipei\nconfirm entry: two-tap arm in healthEdit (recordDelete/health_records); round1 arm+X (.modal-top [data-action=close]), reopen, round2 arm+X; armed force-asserted+screenshotted\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud/real device: NOT_RUN (guest localStorage only)\n')
print('PASS vaccine delete cancel retry')
