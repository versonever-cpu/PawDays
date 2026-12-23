"""QA: food inventory delete-cancel keeps the item. Supplies delete lives in
the edit sheet (data-action=r21SupDel, wide button '刪除這項用品'; the old
list supplyDelete link is removed), two-tap arm: first tap arms it
('再按一次確認刪除（補貨紀錄也會刪除）', data-confirm=1, .pd-armed);
cancelling (Esc here; tap-elsewhere / 5 s auto-cancel also exist) must
disarm, keep the food item (kind=food, days 30, spare 3) and localStorage
byte-identical, and the item must still exist after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320, fake data only.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA原始飼料', '30', '3'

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
    # delete link must not be on the list row (moved into edit sheet)
    assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label
    return text

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:08:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # create food inventory item via UI: name + stock (days + spare packs)
    supplies_list(page)
    page.locator('.modal [data-action=supplyAdd]').click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    form.locator('[name=name]').fill(ORIG_NAME)
    form.locator('[name=kind]').select_option('food')
    form.locator('[name=days]').fill(ORIG_DAYS)
    assert form.locator('[name=r21_spare]').count(), 'spare stock field missing'
    form.locator('[name=r21_spare]').fill(ORIG_SPARE)
    # no delete button when creating a new item
    assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(supList()[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'food' and rec['days'] == 30, orig
    assert rec.get('r21', {}).get('spare') == 3, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before delete')
    # open edit sheet, tap delete once -> armed confirm state (force-assert)
    page.locator('.modal [data-action=supplyEdit]').first.click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    assert form.locator('[name=name]').input_value() == ORIG_NAME
    btn = page.locator('[data-action=r21SupDel]')
    assert btn.count() == 1, 'r21SupDel button expected in supply edit sheet'
    assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
    btn.scroll_into_view_if_needed()
    btn.click()
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
    assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    # cancel the armed delete with Esc -> disarmed, original label restored
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
    assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    # item + storage untouched by arm/cancel
    assert page.evaluate("supList().length") == 1
    assert page.evaluate("JSON.stringify(supList()[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    # close edit sheet without changes; item still listed with stock
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
    assert_original(page, 'after cancel')
    item = page.locator('.modal .sup-item').first
    item.scroll_into_view_if_needed()
    page.wait_for_timeout(100)
    page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:08:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
    reloaded = page.evaluate("JSON.stringify(supList()[0])")
    assert reloaded == orig, f'food item changed after reload: {reloaded} vs {orig}'
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} food inventory delete armed then Esc-cancelled; item/stock kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food inventory delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:08+08:00\n'
    'delete entry: two-tap arm inside supply edit sheet (data-action=r21SupDel, wide button 刪除這項用品), no confirm dialog, no list-row supplyDelete link; cancel via Esc (tap-elsewhere / 5s auto-cancel also exist, not exercised)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS food inventory delete cancel')
