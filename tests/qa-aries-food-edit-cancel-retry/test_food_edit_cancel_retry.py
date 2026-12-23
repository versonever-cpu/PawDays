"""QA: food inventory edit - cancel-button (X) retry, two unsaved names.

Round 1 edits name to one new value then taps sheet close button
(.modal-top [data-action=close], non-Esc non-backdrop); reopening proves
original name restored (not saved); round 2 edits to a DIFFERENT new
value then taps X again.
form[data-form=supply] is NOT in sheetHasUnsavedChanges whitelist
(known since PR #67): FINDING recorded as-is - X closes the dirty edit
sheet with NO discard warning, unlike whitelisted forms.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T02:26:00+08:00'
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA原始乾糧編輯關閉取消二次', '38', '5'
NEW_NAMES = ['QA不應儲存的食物名稱關閉取消第一輪', 'QA不應儲存的食物名稱關閉取消第二輪不同值']

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def supplies_list(page):
    page.evaluate("supplyOpen()")
    page.wait_for_timeout(300)
    return page.locator('.modal').inner_text()

def assert_original(page, label):
    text = supplies_list(page)
    assert ORIG_NAME in text, (label, text[:1000])
    assert '預估 38 天' in text, (label, text[:1000])
    assert '備品 5 包' in text, (label, text[:1000])
    for n in NEW_NAMES:
        assert n not in text, (label, text[:1000])
    return text

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    supplies_list(page)
    page.locator('.modal [data-action=supplyAdd]').click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    form.locator('[name=name]').fill(ORIG_NAME)
    form.locator('[name=kind]').select_option('food')
    form.locator('[name=days]').fill(ORIG_DAYS)
    form.locator('[name=r21_spare]').fill(ORIG_SPARE)
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(supList()[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'food' and rec['days'] == 38, orig
    assert rec.get('r21', {}).get('spare') == 5, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before edit')

    outcomes = []
    for attempt, new_name in enumerate(NEW_NAMES, 1):
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        form.locator('[name=name]').fill(new_name)
        assert form.locator('[name=name]').input_value() == new_name
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'food-edit-cancel-retry-{width}.png'))
        close_btn = page.locator('.modal-top [data-action=close]')
        assert close_btn.count() >= 1, 'close button missing'
        close_btn.first.click()
        page.wait_for_timeout(300)
        outcome = (page.locator('form[data-form=supply]').count(),
                   page.locator('[data-draft-warning]').count())
        outcomes.append(outcome)
        # FINDING force-asserted: supply not whitelisted -> X closes, no warning
        assert outcome == (0, 0), f'X-cancel outcome unexpected: {outcome}'
        assert page.locator('[data-action=discardDraft]').count() == 0
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after X-cancel'
        assert_original(page, f'after X-cancel round {attempt}')

    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
    assert page.evaluate("JSON.stringify(supList()[0])") == orig
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} food {ORIG_NAME} edit X-cancel-retry two different unsaved names outcomes(form,warning)={outcomes}, changes not saved, original kept, storage byte-identical, unchanged after reload; FINDING form[data-form=supply] not whitelisted, X closes dirty sheet with NO discard warning')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food edit cancel retry (X button, kind=food, two different unsaved names)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T02:26+08:00\n'
    'edit entry: supplyEdit -> form[data-form=supply] (NOT in sheetHasUnsavedChanges whitelist, known since PR #67); FINDING X (.modal-top [data-action=close]) closes dirty edit sheet with NO discard warning both rounds, name changes not saved; distinct from food edit Esc-retry and edit-outside-retry\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS food edit cancel retry')
