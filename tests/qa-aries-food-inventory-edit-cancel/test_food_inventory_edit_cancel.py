"""QA: editing a food inventory item (supplies kind=food: name + stock,
i.e. days it lasts and unopened spare packs) then cancelling (closing modal
and discarding) must keep the list showing the original name/stock,
localStorage byte-identical, and original after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA原始飼料', '30', '3'
NEW_NAME, NEW_DAYS, NEW_SPARE = '改名不應保存飼料', '90', '9'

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
    page.clock.set_fixed_time('2026-12-22T18:19:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # create food inventory item: name + stock (days + spare packs)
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
    # edit name + stock, then cancel/discard
    page.locator('.modal [data-action=supplyEdit]').first.click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    assert form.locator('[name=name]').input_value() == ORIG_NAME
    assert form.locator('[name=days]').input_value() == ORIG_DAYS
    assert form.locator('[name=r21_spare]').input_value() == ORIG_SPARE
    form.locator('[name=name]').fill(NEW_NAME)
    form.locator('[name=days]').fill(NEW_DAYS)
    form.locator('[name=r21_spare]').fill(NEW_SPARE)
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    # Finding: form[data-form=supply] is NOT in sheetHasUnsavedChanges whitelist,
    # so close discards silently with no discardDraft confirmation (force-asserted).
    assert page.locator('[data-action=discardDraft]').count() == 0, 'unexpected discard dialog'
    assert page.locator('.modal').count() == 0, 'modal should close directly'
    assert page.locator('form[data-form=supply]').count() == 0
    after = page.evaluate("JSON.stringify(supList()[0])")
    assert after == orig, f'food item changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    assert_original(page, 'after cancel')
    page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-edit-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:19:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
    reloaded = page.evaluate("JSON.stringify(supList()[0])")
    assert reloaded == orig, f'food item changed after reload: {reloaded} vs {orig}'
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} food inventory name/stock unchanged after edit-cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food inventory edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T18:19+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'Finding: form[data-form=supply] not in unsaved-changes whitelist; close discards silently, no discardDraft dialog (force-asserted)\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS food inventory edit cancel')
