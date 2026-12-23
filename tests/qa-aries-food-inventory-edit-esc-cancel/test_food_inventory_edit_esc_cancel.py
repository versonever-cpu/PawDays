"""QA: food inventory edit - Esc cancel twice, name change not saved (item 88).

Food inventory edit uses form[data-form=supply], which is NOT in the
sheetHasUnsavedChanges whitelist (known since PR #67): changing the name
then pressing Escape is expected to close the sheet with NO discard
warning (no '還有未儲存的修改' / keepDraft / discardDraft), unlike
whitelisted forms in items 79-87 where blur+Esc shows the warning.
This test records the actual focused-Esc and blur+Esc behaviour as-is
and force-asserts the name change is never saved either way.
Distinct from PR #67 food edit-cancel via close button and PR #135
food delete Esc-cancel x2: here a food item (kind=food)
QA乾糧編輯Esc取消 (45 days, 2 spare packs) is edited to
QA不應儲存的食物名稱修改 and cancelled with Escape, whole round
repeated twice. Original name/stock must be retained:
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T14:09:00+08:00'
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA乾糧編輯Esc取消', '45', '2'
NEW_NAME = 'QA不應儲存的食物名稱修改'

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
    assert '預估 45 天' in text, (label, text[:1000])
    assert '備品 2 包' in text, (label, text[:1000])
    assert NEW_NAME not in text, (label, text[:1000])
    return text

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物編輯Esc取消')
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
    assert rec['kind'] == 'food' and rec['days'] == 45, orig
    assert rec.get('r21', {}).get('spare') == 2, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before edit')

    focused_esc = blur_esc = None
    for attempt in (1, 2):
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == ORIG_NAME
        assert form.locator('[name=kind]').input_value() == 'food'
        form.locator('[name=name]').fill(NEW_NAME)
        assert form.locator('[name=name]').input_value() == NEW_NAME
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-edit-esc-cancel-{width}.png'))
        # Esc while name field focused: record as-is
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        focused_esc = (page.locator('form[data-form=supply]').count(),
                       page.locator('[data-draft-warning]').count())
        assert page.evaluate("JSON.stringify(supList()[0])") == orig, 'name saved on focused Esc'
        if focused_esc[0] == 1:
            # still open: blur, then Esc again
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            blur_esc = (page.locator('form[data-form=supply]').count(),
                        page.locator('[data-draft-warning]').count())
            assert page.evaluate("JSON.stringify(supList()[0])") == orig, 'name saved on blur Esc'
            if blur_esc[0] == 1 and blur_esc[1] == 1:
                # warning shown (unexpected for supply): Esc again keeps it, discard closes
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('[data-draft-warning]').count() == 1
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        # FINDING force-asserted: supply not whitelisted -> no discard warning at all
        assert focused_esc[1] == 0, f'focused-Esc warning unexpectedly shown: {focused_esc}'
        if blur_esc is not None:
            assert blur_esc[1] == 0, f'blur+Esc warning unexpectedly shown: {blur_esc}'
        assert page.locator('form[data-form=supply]').count() == 0, 'edit sheet should be closed after Esc cancel'
        assert page.locator('[data-action=discardDraft]').count() == 0
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'
        assert_original(page, f'after Esc-cancel round {attempt}')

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
    RESULTS.append(f'PASS width={width} food inventory {ORIG_NAME} name edit Esc-cancel x2 (focused-Esc form/warning={focused_esc}, blur+Esc form/warning={blur_esc}), name change not saved, original name/stock kept, storage byte-identical, unchanged after reload; FINDING form[data-form=supply] not in sheetHasUnsavedChanges whitelist, Esc closes with NO discard warning (unlike whitelisted forms items 79-87)')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food inventory edit Esc cancel x2 (item 88, kind=food)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T14:09+08:00\n'
    'edit entry: supplyEdit -> form[data-form=supply] (NOT in sheetHasUnsavedChanges whitelist, known since PR #67); FINDING Esc closes the dirty edit sheet with NO discard warning (no 還有未儲存的修改 / keepDraft / discardDraft), name change not saved; distinct from PR #67 food edit-cancel via close button and PR #135 food delete Esc-cancel x2: name edited then Esc-cancelled twice\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS food inventory edit esc cancel')
