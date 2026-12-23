"""QA: food inventory edit - outside/backdrop click cancel x2 (item 104).

Food inventory edit uses form[data-form=supply], which is NOT in the
sheetHasUnsavedChanges whitelist (known since PR #67; item 88/PR #164
found Esc closes the dirty sheet with NO discard warning). This test
records honestly what backdrop/outside clicks do instead: whether
each of two outside clicks closes the dirty edit sheet, shows the
unsaved-changes discard warning, or neither. Distinct from PR #164
food edit Esc-cancel (kind=food QA乾糧 45d), PR #67 food edit-cancel
via close button, PR #149 treat delete tap-outside x2 and
PR #171-#179 edit backdrop x2 series (whitelisted forms): here a wet
food item (kind=food) QA濕糧編輯點外取消 (30 days, 3 spare packs)
is edited to QA不應儲存的食物點外名稱修改, backdrop clicked twice,
whole round repeated twice. Changed name must never be saved;
original name/stock retained, localStorage byte-identical, unchanged
after same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T15:30:00+08:00'
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA濕糧編輯點外取消', '30', '3'
NEW_NAME = 'QA不應儲存的食物點外名稱修改'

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
    assert '預估 30 天' in text, (label, text[:1000])
    assert '備品 3 包' in text, (label, text[:1000])
    assert NEW_NAME not in text, (label, text[:1000])
    return text

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物編輯點外取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    supplies_list(page)
    page.locator('.modal [data-action=supplyAdd]').click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    form.locator('[name=name]').fill(ORIG_NAME)
    form.locator('[name=kind]').select_option('food')
    form.locator('[name=days]').fill(ORIG_DAYS)
    assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
    form.locator('[name=r21_spare]').fill(ORIG_SPARE)
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(supList()[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'food' and rec['days'] == 30, orig
    assert rec.get('r21', {}).get('spare') == 3, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before edit')

    all_outcomes = []
    for attempt in (1, 2):
        supplies_list(page)
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        assert form.locator('[name=kind]').input_value() == 'food'
        form.locator('[name=name]').fill(NEW_NAME)
        assert form.locator('[name=name]').input_value() == NEW_NAME
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-edit-outside-cancel-{width}.png'))
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=supply]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(supList()[0])") == orig, 'name change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
            if closed:
                break
        all_outcomes.append(outcomes)
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
        elif page.locator('form[data-form=supply]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
        assert page.locator('form[data-form=supply]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'
        assert_original(page, f'after outside-cancel round {attempt}')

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
    flat = [o for round_ in all_outcomes for o in round_]
    if all(not closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc needed to leave, also without warning since supply not whitelisted)'
    elif all(closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click closes dirty edit sheet directly with NO discard warning (supply not in sheetHasUnsavedChanges whitelist, consistent with item 88 Esc behaviour), nothing saved'
    elif all(not closed and warning == 1 for closed, warning in flat):
        finding = '; backdrop click shows discard warning without closing/saving'
    else:
        finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
    RESULTS.append(f'PASS width={width} food inventory {ORIG_NAME} name edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, name change not saved, original name/stock kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food inventory edit outside/backdrop cancel x2 (item 104, kind=food)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T15:30+08:00\n'
    'edit entry: supplyEdit -> form[data-form=supply] (NOT in sheetHasUnsavedChanges whitelist, known since PR #67; item 88 Esc closed dirty sheet with no discard warning); distinct from PR #164 food edit Esc-cancel, PR #67 food edit close-cancel, PR #149 treat delete tap-outside x2, PR #171-#179 whitelisted edit backdrop x2 series: wet food name changed then backdrop clicked twice per round, two rounds, outcomes recorded honestly in PASS lines; changed name never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS food inventory edit outside cancel')
