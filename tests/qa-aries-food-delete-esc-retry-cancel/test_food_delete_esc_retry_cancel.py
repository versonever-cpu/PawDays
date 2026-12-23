"""QA: food inventory delete Esc-retry-cancel.
Round 1: supply edit sheet -> two-tap delete arm (r21SupDel) -> Esc.
Then close sheet, reopen edit, arm again, Esc again (retry round).
Distinct from food delete-Esc-cancel (same sheet arm->Esc->re-arm->Esc,
wet food 14d/6 spare) and food delete-outside-retry (backdrop clicks):
here dry food QA原始乾糧刪除Esc二次取消, 38 days, 5 spare packs,
with sheet close/reopen between rounds.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320, fake guest data. WebKit/cloud/real: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME, DAYS, SPARE = 'QA原始乾糧刪除Esc二次取消', '38', '5'
CLOCK = '2026-12-24T01:23:00+08:00'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def supplies(page):
    page.evaluate("supplyOpen()"); page.wait_for_timeout(300)
    return page.locator('.modal').inner_text()

def assert_original(page, label):
    t = supplies(page)
    assert NAME in t and '預估 38 天' in t and '備品 5 包' in t, (label, t[:1000])

def run(pw, width):
    b = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物刪除Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    supplies(page)
    page.locator('.modal [data-action=supplyAdd]').click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    form.locator('[name=name]').fill(NAME)
    form.locator('[name=kind]').select_option('food')
    form.locator('[name=days]').fill(DAYS)
    form.locator('[name=r21_spare]').fill(SPARE)
    assert page.locator('[data-action=r21SupDel]').count() == 0, 'delete must not appear on create'
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(supList()[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'food' and rec['days'] == 38 and rec.get('r21', {}).get('spare') == 5, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before')
    sheet_open_after_esc = []
    for rnd in (1, 2):
        supplies(page)
        page.locator('.modal [data-action=supplyEdit]').first.click()
        form = page.locator('form[data-form=supply]'); form.wait_for()
        assert form.locator('[name=name]').input_value() == NAME
        btn = page.locator('[data-action=r21SupDel]')
        assert btn.count() == 1 and btn.get_attribute('data-confirm') is None, f'delete must start disarmed round{rnd}'
        assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', f'arm failed round{rnd}'
        assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if rnd == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'food-delete-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        sheet_open = page.locator('form[data-form=supply]').count() > 0
        sheet_open_after_esc.append(sheet_open)
        if sheet_open:
            assert btn.get_attribute('data-confirm') is None, f'Esc must disarm round{rnd}'
            assert '刪除這項用品' in btn.inner_text(), btn.inner_text()
            assert 'pd-armed' not in (btn.get_attribute('class') or '')
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.evaluate("supList().length") == 1, f'deleted round{rnd}'
        assert page.evaluate("JSON.stringify(supList()[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}'
        assert_original(page, f'after round{rnd}')
    store = json.loads(store_before)
    page.close()
    page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && supList().length===1')
    assert page.evaluate("JSON.stringify(supList()[0])") == orig
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    b.close()
    if sheet_open_after_esc == [True, True]:
        finding = '; FINDING both Esc disarm in place, sheet stays open (close/reopen between rounds)'
    else:
        finding = f'; sheet_open_after_esc={sheet_open_after_esc}'
    RESULTS.append(f'PASS width={width} dry-food {NAME} 38d spare5 delete armed then Esc, close/reopen, re-armed then Esc, sheet_open_after_esc={sheet_open_after_esc}, item kept, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA food inventory delete Esc-retry-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:23+08:00\n'
    'entry: supply edit sheet two-tap arm data-action=r21SupDel -> Esc; close sheet, reopen edit, re-arm -> Esc (retry round)\n'
    'distinct from food delete-Esc-cancel same-sheet Esc x2 and food delete-outside-retry backdrop: dry food, close/reopen between Esc rounds\n'
    f'setup: single dry-food item name={NAME} kind=food days={DAYS} spare={SPARE} (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS food delete esc retry cancel')
