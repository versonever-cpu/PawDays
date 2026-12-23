"""QA item 76: short walk delete outside-cancel twice keeps record.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Distinct from PR #105 (25-min walk, single Esc), PR #124 (5s auto-cancel
+ tap-elsewhere once) and PR #138 (180-min long walk, Esc twice):
short walk 15 min, tap elsewhere (modal title) twice
(arm -> tap elsewhere -> re-arm -> tap elsewhere).
Entry: walk list 編輯 (activityEdit) -> edit sheet 刪除這筆紀錄
(recordDelete, walk_sessions), two-tap arm, no confirm dialog.
Record + localStorage byte-identical, present after reload.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NOTE = 'QA短散步15分點外取消不刪除'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def walk_screen(page):
    page.evaluate("meta.tab='walk';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T13:00:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA短散步')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    walk_screen(page)
    page.locator('[data-action=addActivity]').first.click()
    form = page.locator('form[data-form=activityManual]'); form.wait_for()
    form.locator('[name=activity_type]').select_option('walk')
    form.locator('[name=start_time]').fill('07:00')
    form.locator('[name=minutes]').fill('15')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
    rec = json.loads(orig)
    assert rec.get('duration_seconds') == 900 and NOTE in rec.get('note', ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = walk_screen(page)
    assert NOTE in screen, screen[:1000]
    assert page.locator('#screen [data-action=recordDelete]').count() == 0, 'list row should not expose direct delete'
    page.locator('#screen [data-action=activityEdit]').first.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=activityEdit]').count() == 1
    btn = page.locator('.modal [data-action=recordDelete]')
    assert btn.count() == 1, 'recordDelete expected in activity edit sheet'
    assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
    for cycle in (1, 2):
        btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', f'cycle {cycle}: delete must arm after first tap'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
        if cycle == 2:
            page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'walk-delete-outside-cancel-{width}.png'))
        page.locator('.modal .modal-top h3').first.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, f'cycle {cycle}: tap elsewhere must disarm'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after outside-cancel'
    page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
    screen = walk_screen(page)
    assert NOTE in screen, screen[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T13:00:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
    screen = walk_screen(page)
    assert NOTE in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} short walk (15min) delete armed in activityEdit sheet then tap-elsewhere cancelled twice; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item76 short walk delete outside-cancel twice\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T13:00+08:00\n'
    'short walk: manual activity walk 15 min, note QA短散步15分點外取消不刪除\n'
    'delete entry: walk list 編輯 (activityEdit) -> edit sheet wide recordDelete (walk_sessions); two-tap arm, no confirm dialog; tap elsewhere (modal title) twice (arm->tap elsewhere->re-arm->tap elsewhere), armed state force-asserted + screenshot\n'
    'distinct from PR #105 (25-min single Esc), PR #124 (5s auto-cancel + tap-elsewhere once) and PR #138 (180-min Esc twice)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk delete outside cancel')
