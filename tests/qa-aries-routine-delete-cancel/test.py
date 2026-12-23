"""QA: routine care (kind=dental) delete-cancel keeps the record.
Delete is a two-tap arm inside the routine edit sheet
(data-action=routineDelete, wide button '刪除這個例行照護'), not a
confirm dialog: first tap arms it ('再按一次確認刪除「<title>」',
data-confirm=1, .pd-armed); cancelling (Esc here; tap-elsewhere / 5 s
auto-cancel also exist) must disarm, keep the routine record (title +
frequency) and localStorage byte-identical, and the record must still
exist after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_TITLE = 'QA刷牙'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(300)

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T08:58:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA例行刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # create routine care via UI: dental preset, custom title, every 1 day
    health(page)
    page.locator('section.care-routines [data-action=addRoutine]').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    form.locator('[data-action=routinePreset][data-id=dental]').click()
    page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value() == 'dental'
    form.locator('[name=title]').fill(ORIG_TITLE)
    form.locator('[name=repeat_every]').fill('1')
    form.locator('[name=repeat_unit]').select_option('day')
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='dental'")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == ORIG_TITLE and rec['kind'] == 'dental', orig
    assert int(rec['repeat_every']) == 1 and rec['repeat_unit'] == 'day', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_TITLE in entry and '每天' in entry, entry[:1000]
    # open edit sheet, tap delete once -> armed confirm state (force-assert)
    page.locator('section.care-routines [data-action=editRoutine]').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    assert form.locator('[name=kind]').input_value() == 'dental'
    assert form.locator('[name=title]').input_value() == ORIG_TITLE
    assert form.locator('[name=repeat_every]').input_value() == '1'
    assert form.locator('[name=repeat_unit]').input_value() == 'day'
    btn = page.locator('[data-action=routineDelete]')
    assert btn.count() == 1, 'routineDelete button expected in routine edit sheet'
    assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
    btn.click()
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
    assert '再按一次確認刪除' in btn.inner_text() and ORIG_TITLE in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    # cancel the armed delete with Esc -> disarmed, original label restored
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
    assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    # record + storage untouched by arm/cancel
    assert page.evaluate("(meta.state.care_routines||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    # close edit sheet without changes; record still listed
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=routine]').count() == 0, 'modal should be closed'
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_TITLE in entry and '每天' in entry, entry[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.locator('section.care-routines').scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.screenshot(path=str(HERE / 'evidence' / f'routine-delete-cancel-{width}.png'))
    # reload same storage
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T08:58:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_TITLE in entry and '每天' in entry, entry[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} routine (kind=dental) {ORIG_TITLE} daily delete armed then Esc-cancelled; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA routine delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T08:58+08:00\n'
    'delete entry: two-tap arm inside routine edit sheet (data-action=routineDelete, wide button), no confirm dialog; cancel via Esc (tap-elsewhere / 5s auto-cancel also exist, not exercised)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS routine delete cancel')
