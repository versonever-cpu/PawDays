"""QA: routine care (kind=dental) delete-confirm cancel paths keep record.
Distinct from qa-aries-routine-delete-cancel (PR #100, Esc path): here the
armed two-tap confirm state (data-action=routineDelete inside routine edit
sheet, '再按一次確認刪除「<title>」', data-confirm=1, .pd-armed) is cancelled
by (1) 5 s auto-cancel timer and (2) tapping elsewhere in sheet. Both must
disarm, restore original label, keep routine record and localStorage
byte-identical, survive reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_TITLE = 'QA確認取消刷牙'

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

def assert_armed(btn):
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
    assert '再按一次確認刪除' in btn.inner_text() and ORIG_TITLE in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
    assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T10:32:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA例行確認取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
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
    page.locator('section.care-routines [data-action=editRoutine]').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    assert form.locator('[name=kind]').input_value() == 'dental'
    assert form.locator('[name=title]').input_value() == ORIG_TITLE
    btn = page.locator('[data-action=routineDelete]')
    assert btn.count() == 1
    assert_disarmed(btn)
    btn.scroll_into_view_if_needed()
    btn.click(); page.wait_for_timeout(200)
    assert_armed(btn)
    page.screenshot(path=str(HERE / 'evidence' / f'routine-delete-confirm-cancel-{width}.png'))
    # (1) 5s auto-cancel
    page.clock.run_for(5100); page.wait_for_timeout(200)
    assert_disarmed(btn)
    assert page.evaluate("JSON.stringify(__store)") == store_before
    # (2) re-arm, tap elsewhere (modal title)
    btn.click(); page.wait_for_timeout(200)
    assert_armed(btn)
    page.locator('.modal .modal-top h3').first.click(); page.wait_for_timeout(200)
    assert_disarmed(btn)
    assert page.evaluate("(meta.state.care_routines||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before
    page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    assert page.locator('form[data-form=routine]').count() == 0
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_TITLE in entry and '每天' in entry, entry[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T10:32:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_TITLE in entry and '每天' in entry, entry[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} routine (kind=dental) {ORIG_TITLE} daily delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA routine delete-confirm cancel (5s auto-cancel + tap-elsewhere)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, clock 2026-12-23T10:32+08:00\n'
    'confirm entry: two-tap arm inside routine edit sheet (data-action=routineDelete, kind=dental); armed state force-asserted and screenshotted; Esc path covered by qa-aries-routine-delete-cancel (PR #100), not repeated here\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS routine delete confirm cancel')
