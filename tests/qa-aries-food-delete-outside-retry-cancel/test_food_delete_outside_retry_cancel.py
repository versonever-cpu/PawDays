"""QA item 119: food inventory delete outside/backdrop retry cancel.
Distinct from food-inventory delete-outside (treat, tap modal title x2
with re-arm between), food delete confirm-cancel / Esc-cancel, and
items 111-118 delete-outside-retry: here a dry-food item
(QA乾糧刪除點外二次取消, kind=food, 45 days, 3 spare) two-tap armed
delete confirm (r21SupDel, supply edit sheet) receives TWO backdrop/
outside clicks in a row per round; sheet is then closed, edit reopened,
delete re-armed, and the double backdrop click repeated (retry round).
Each click's effect (sheet open?, armed?) recorded honestly; item must
be kept and storage byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NAME, DAYS, SPARE = 'QA乾糧刪除點外二次取消', '45', '3'
CLOCK = '2026-12-23T16:50:00+08:00'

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
    assert NAME in t and '預估 45 天' in t and '備品 3 包' in t, (label, t[:1000])
    assert page.locator('.modal [data-action=supplyDelete]').count() == 0, label

def armed(btn):
    return btn.count() == 1 and btn.get_attribute('data-confirm') == '1'

def open_armed(page):
    supplies(page)
    page.locator('.modal [data-action=supplyEdit]').first.click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    assert form.locator('[name=name]').input_value() == NAME
    btn = page.locator('[data-action=r21SupDel]')
    assert btn.count() == 1 and not armed(btn), 'delete must start disarmed'
    assert '刪除這項用品' in btn.inner_text()
    btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(200)
    assert armed(btn), 'delete must arm on first tap'
    assert '再按一次確認刪除（補貨紀錄也會刪除）' in btn.inner_text(), btn.inner_text()
    assert 'pd-armed' in (btn.get_attribute('class') or '')
    return btn

def run(pw, width):
    b = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = b.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.install(time=CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA食物點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    supplies(page)
    page.locator('.modal [data-action=supplyAdd]').click()
    form = page.locator('form[data-form=supply]'); form.wait_for()
    form.locator('[name=name]').fill(NAME)
    form.locator('[name=kind]').select_option('food')
    form.locator('[name=days]').fill(DAYS)
    assert form.locator('[name=r21_spare]').count(), 'spare field missing'
    form.locator('[name=r21_spare]').fill(SPARE)
    assert page.locator('[data-action=r21SupDel]').count() == 0
    form.locator('button[type=submit]').first.click()
    page.wait_for_function("supList().length===1 && supList()[0].name==='%s'" % NAME)
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(supList()[0])")
    rec = json.loads(orig)
    assert rec['kind'] == 'food' and rec['days'] == 45 and rec.get('r21', {}).get('spare') == 3, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert_original(page, 'before')
    rounds = []
    for rnd in (1, 2):
        btn = open_armed(page)
        if rnd == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'food-delete-outside-retry-cancel-{width}.png'))
        outcomes = []
        for click in (1, 2):
            if page.locator('form[data-form=supply]').count() == 0:
                outcomes.append('already-closed'); continue
            box = page.locator('.modal').bounding_box()
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(400)
            sheet_open = page.locator('form[data-form=supply]').count() > 0
            outcomes.append((sheet_open, armed(btn) if sheet_open else False))
            assert page.evaluate("supList().length") == 1, f'deleted round{rnd}-backdrop{click}'
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed round{rnd}-backdrop{click}'
        rounds.append(outcomes)
        if page.locator('form[data-form=supply]').count():
            assert not armed(btn), f'still armed after backdrop x2 round{rnd}'
            assert page.evaluate("r21Live.confirm") == ''
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.evaluate("JSON.stringify(__store)") == store_before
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
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    b.close()
    flat = [o for r in rounds for o in r]
    if all(o == (True, False) for o in flat):
        finding = '; FINDING backdrop click 1 disarms armed delete confirm, sheet stays open; click 2 stays disarmed, sheet still open (both rounds, reopened retry)'
    elif any(o == 'already-closed' or (isinstance(o, tuple) and not o[0]) for o in flat):
        finding = '; backdrop click closes the edit sheet in at least one click (item kept, reopened for retry round)'
    else:
        finding = '; backdrop outcomes mixed (item kept, reopened for retry round)'
    RESULTS.append(f'PASS width={width} dry-food {NAME} 45d spare3 delete armed, backdrop/outside x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, item kept, storage byte-identical, present after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item119 food inventory delete outside/backdrop retry cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T16:50+08:00\n'
    'entry: supply edit sheet two-tap arm data-action=r21SupDel, backdrop click x2 per round, close sheet, reopen edit, re-arm and retry x2\n'
    'distinct from food delete-outside tap-title x2, confirm-cancel, Esc-cancel, items111-118 delete-outside-retry: dry food, double backdrop click + reopen retry\n'
    f'setup: single dry-food item name={NAME} kind=food days={DAYS} spare={SPARE} (fake data, guest)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS food delete outside retry cancel')
