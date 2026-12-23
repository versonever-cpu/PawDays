"""QA: wet-food inventory delete Esc-cancel twice keeps the item.
Distinct from PR102 (single Esc, dry food 30d/3 packs): this uses wet food
(QA濕糧庫存, 14 days, 6 spare packs) and cancels twice (arm->Esc->re-arm->Esc).
Delete entry: supply edit sheet data-action=r21SupDel two-tap arm
('再按一次確認刪除（補貨紀錄也會刪除）', data-confirm=1, .pd-armed).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320, fake data only. WebKit NOT_RUN (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_NAME, ORIG_DAYS, ORIG_SPARE = 'QA濕糧庫存', '14', '6'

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
    assert '預估 14 天' in text, (label, text[:1000])
    assert '備品 6 包' in text, (label, text[:1000])
    return text

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:46:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA濕糧刪除')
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
    assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % ORIG_NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(supList()[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'food' and rec['days'] == 14, orig
    assert rec.get('r21', {}).get('spare') == 6, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before delete')
    page.locator('.modal [data-action=supplyEdit]').first.click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    assert form.locator('[name=name]').input_value() == ORIG_NAME
    btn = page.locator('[data-action=r21SupDel]')
    assert btn.count() == 1
    assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
    btn.scroll_into_view_if_needed()
    for i in (1, 2):
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', f'arm {i} failed'
        assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if i == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'food-inventory-delete-esc-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, f'Esc {i} must disarm'
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
    assert page.evaluate("supList().length") == 1
    assert page.evaluate("JSON.stringify(supList()[0])") == orig
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(300)
    assert page.evaluate("JSON.stringify(__store)") == store_before
    assert_original(page, 'after cancel')
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T11:46:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
    assert page.evaluate("JSON.stringify(supList()[0])") == orig
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} wet-food delete armed then Esc-cancelled twice; item/stock kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA wet-food inventory delete Esc-cancel twice\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T11:46+08:00\n'
    'distinct from PR102 single-Esc dry food: wet food QA濕糧庫存 14 days / 6 spare packs, arm->Esc->re-arm->Esc\n'
    'delete entry: two-tap arm in supply edit sheet (data-action=r21SupDel)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS wet-food inventory delete esc cancel')
