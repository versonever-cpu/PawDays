"""QA: deworming routine delete armed-confirm cancelled by Esc, retry round.
Distinct from deworm delete-Esc-cancel (single sheet Esc x2) and deworm
edit-Esc-retry: deworming routine kind=deworm due 2027-01-22 title
QA驅蟲例行刪除Esc二次取消; round1 edit->routineDelete arm->Esc, close
sheet, reopen edit, round2 arm->Esc again. Record+storage byte-identical,
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; RESULTS=[]
TITLE='QA驅蟲例行刪除Esc二次取消'; DUE='2027-01-22'
def load(page,store=None):
    page.set_content((ROOT/'index.html').read_text()); page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""",store)
    page.add_script_tag(content=(ROOT/'app.js').read_text()); page.wait_for_timeout(300)
def health(page): page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(300)
def assert_armed(btn):
    assert btn.get_attribute('data-confirm')=='1',btn.inner_text()
    assert '再按一次確認刪除' in btn.inner_text() and TITLE in btn.inner_text(),btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or '')
def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None
    assert '刪除這個例行照護' in btn.inner_text(),btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or '')
def run(pw,width):
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-24T01:15:00+08:00')
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); load(page)
    page.locator('[data-action=addPet]').click(); page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲刪除Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click(); page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    health(page); page.locator('[data-action=addRoutine]:visible').first.click()
    form=page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=deworm]').click(); page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value()=='deworm'
    form.locator('[name=title]').fill(TITLE); form.locator('[name=next_due_on]').fill(DUE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'"); page.wait_for_timeout(300)
    orig=page.evaluate("JSON.stringify(meta.state.care_routines[0])"); rec=json.loads(orig)
    assert rec['title']==TITLE and rec['next_due_on']==DUE,orig
    store_before=page.evaluate("JSON.stringify(__store)"); health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()
    outcomes=[]
    for rnd in range(2):
        page.locator('[data-action=editRoutine]:visible').first.click(); page.wait_for_timeout(200)
        form=page.locator('form[data-form=routine]'); assert form.count()==1
        assert form.locator('[name=kind]').input_value()=='deworm'
        assert form.locator('[name=title]').input_value()==TITLE
        btn=page.locator('[data-action=routineDelete]'); assert btn.count()==1; assert_disarmed(btn)
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        if rnd==0:
            (HERE/'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE/'evidence'/f'deworm-delete-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        sheet_open=page.locator('form[data-form=routine]').count()>0
        if sheet_open: assert_disarmed(btn)
        outcomes.append(sheet_open)
        assert page.evaluate("(meta.state.care_routines||[]).length")==1
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        health(page); assert TITLE in page.locator('section.care-routines').inner_text()
    store=json.loads(store_before); page.close()
    page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-24T01:15:00+08:00'); page.on('pageerror',lambda e:errors.append(str(e)))
    load(page,store); page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])")==orig
    health(page); assert TITLE in page.locator('section.care-routines').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors,errors; browser.close()
    RESULTS.append(f'PASS width={width} deworming routine delete armed Esc-cancelled x2 rounds (close/reopen between), sheet_open_after_esc={outcomes}; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])
with sync_playwright() as pw:
    for w in (390,320): run(pw,w)
(HERE/'evidence'/'results.txt').write_text('PawDays QA deworm delete Esc retry cancel (kind=deworm, due 2027-01-22)\nbaseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\nbrowser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:15+08:00\nconfirm entry: two-tap routineDelete in routine edit form; round1 arm+Esc, close/reopen, round2 arm+Esc; armed force-asserted+screenshotted; distinct from single-sheet Esc x2\n'+'\n'.join(RESULTS)+'\nWebKit: NOT_RUN (binary unavailable)\nCloud/real device: NOT_RUN (guest localStorage only)\n')
print('PASS deworm delete esc retry cancel')
