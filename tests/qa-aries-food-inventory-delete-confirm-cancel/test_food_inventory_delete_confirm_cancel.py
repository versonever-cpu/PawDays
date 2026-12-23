"""QA: food inventory delete-confirm cancel paths keep the item.
Distinct from qa-aries-food-inventory-delete-cancel (PR #102, Esc path):
here the armed two-tap confirm state (data-action=r21SupDel inside the
supply edit sheet, '再按一次確認刪除（補貨紀錄也會刪除）', data-confirm=1,
.pd-armed) is cancelled by (1) the 5 s auto-cancel timer and (2) tapping
elsewhere in the sheet. Both must disarm, restore the original label
('刪除這項用品'), clear the sheet's own r21Live.confirm state so one tap
never deletes, keep the food item (kind=food, days 30, spare 3) and
localStorage byte-identical, and the item must survive reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320,
fake data only. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA確認取消飼料', '30', '3'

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
    assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label
    return text

def assert_armed(btn):
    assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
    assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

def assert_disarmed(page, btn):
    assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
    assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
    # sheet's own confirm state cleared too: next single tap re-arms, never deletes
    assert page.evaluate("r21Live.confirm") == '', page.evaluate("r21Live.confirm")

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T10:42:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物確認取消')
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
    # open edit sheet, arm delete confirm (force-assert), screenshot armed state
    page.locator('.modal [data-action=supplyEdit]').first.click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    assert form.locator('[name=name]').input_value() == ORIG_NAME
    btn = page.locator('[data-action=r21SupDel]')
    assert btn.count() == 1, 'r21SupDel button expected in supply edit sheet'
    assert_disarmed(page, btn)
    btn.scroll_into_view_if_needed()
    btn.click()
    page.wait_for_timeout(200)
    assert_armed(btn)
    page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-confirm-cancel-{width}.png'))
    # (1) 5 s auto-cancel: advance clock past the arm timer
    page.clock.run_for(5100)
    page.wait_for_timeout(200)
    assert_disarmed(page, btn)
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after auto-cancel'
    # (2) re-arm (proves one tap does not delete), then tap elsewhere (modal title)
    btn.click()
    page.wait_for_timeout(200)
    assert_armed(btn)
    assert page.evaluate("supList().length") == 1, 'single tap after cancel must not delete'
    page.locator('.modal .modal-top h3').first.click()
    page.wait_for_timeout(200)
    assert_disarmed(page, btn)
    # item + storage untouched by both cancel paths
    assert page.evaluate("supList().length") == 1
    assert page.evaluate("JSON.stringify(supList()[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
    assert_original(page, 'after cancel')
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time='2026-12-23T10:42:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
    reloaded = page.evaluate("JSON.stringify(supList()[0])")
    assert reloaded == orig, f'food item changed after reload: {reloaded} vs {orig}'
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} food inventory delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; item/stock kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food inventory delete-confirm cancel (5s auto-cancel + tap-elsewhere)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, clock 2026-12-23T10:42+08:00\n'
    'confirm entry: two-tap arm inside supply edit sheet (data-action=r21SupDel, wide button 刪除這項用品), no confirm dialog, no list-row supplyDelete link; armed state force-asserted and screenshotted; Esc path covered by qa-aries-food-inventory-delete-cancel (PR #102), not repeated here\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete / real device: NOT_RUN (guest localStorage only)\n')
print('PASS food inventory delete confirm cancel')
