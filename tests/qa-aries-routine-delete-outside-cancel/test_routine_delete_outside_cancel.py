"""QA item71: tooth-brushing routine (kind=dental) delete tap-outside cancel x2.
Distinct from PR #100 (dental, single Esc), PR #119 (dental, 5s auto-cancel +
one tap-elsewhere) and PR #133 (nail routine, Esc x2): here a brushing routine's armed
two-tap confirm state (data-action=routineDelete inside routine edit sheet,
'再按一次確認刪除「<title>」', data-confirm=1, .pd-armed) is cancelled by
tapping elsewhere (modal title) twice: arm->outside->re-arm->outside. Both
must disarm, restore original label, keep record and localStorage
byte-identical, survive reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_DRUG, ORIG_DATE = 'QA刷牙例行點外取消不刪除', '2026-12-24'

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
    assert '再按一次確認刪除' in btn.inner_text() and ORIG_DRUG in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_disarmed(btn):
    assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
    assert '刪除這個例行照護' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T12:40:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA刷牙例行點外取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    health(page)
    page.locator('[data-action=addRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=dental]').click()
    page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value() == 'dental'
    form.locator('[name=title]').fill(ORIG_DRUG)
    form.locator('[name=next_due_on]').fill(ORIG_DATE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='dental'")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'dental', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    health(page)
    assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
    page.locator('[data-action=editRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    assert form.locator('[name=kind]').input_value() == 'dental'
    assert form.locator('[name=title]').input_value() == ORIG_DRUG
    btn = page.locator('[data-action=routineDelete]')
    assert btn.count() == 1
    assert_disarmed(btn)
    btn.scroll_into_view_if_needed()
    for i in (1, 2):
        btn.click(); page.wait_for_timeout(200)
        assert_armed(btn)
        if i == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'routine-delete-outside-cancel-{width}.png'))
        page.locator('.modal .modal-top h3').first.click(); page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before
    assert page.evaluate("(meta.state.care_routines||[]).length") == 1
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    assert page.locator('form[data-form=routine]').count() == 0
    health(page)
    assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T12:40:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    health(page)
    assert ORIG_DRUG in page.locator('section.care-routines').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} tooth-brushing routine {ORIG_DRUG} {ORIG_DATE} delete armed, cancelled by tap-outside x2; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item71 routine delete tap-outside cancel x2 (tooth-brushing, kind=dental)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed 2026-12-23T12:40+08:00\n'
    f'record: care_routines kind=dental title={ORIG_DRUG} next_due_on={ORIG_DATE}\n'
    'confirm entry: two-tap arm inside routine edit sheet (data-action=routineDelete); armed state force-asserted and screenshotted; tap-outside = modal title, twice (arm->outside->re-arm->outside)\n'
    'distinct: PR100 dental single Esc; PR119 dental 5s auto-cancel + one tap-elsewhere; PR133 nail Esc x2\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS routine delete outside cancel')
