"""QA walk delete-esc-retry-cancel keeps record.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Round 1: walk list activityEdit -> recordDelete arm -> Esc.
Then close sheet, reopen edit (retry round), arm again -> Esc again.
Distinct from walk delete-esc-cancel (same sheet Esc x2, no reopen).
Record + localStorage byte-identical, present after same-storage reload.
Chromium 390/320, fake guest data. WebKit/cloud/real device NOT_RUN.
"""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
NOTE = 'QA原始備註散步刪除Esc二次取消'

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
    page.clock.set_fixed_time('2026-12-24T12:00:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA散步刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    walk_screen(page)
    page.locator('[data-action=addActivity]').first.click()
    form = page.locator('form[data-form=activityManual]'); form.wait_for()
    form.locator('[name=activity_type]').select_option('walk')
    form.locator('[name=start_time]').fill('07:30')
    form.locator('[name=minutes]').fill('95')
    form.locator('[name=note]').fill(NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
    rec = json.loads(orig)
    assert rec.get('duration_seconds') == 5700 and NOTE in rec.get('note', ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert NOTE in walk_screen(page)
    sheet_open = []
    for cycle in (1, 2):
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=activityEdit]').count() == 1, f'cycle {cycle}: edit sheet must open'
        btn = page.locator('.modal [data-action=recordDelete]')
        assert btn.count() == 1 and '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', f'cycle {cycle}: delete must arm'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if cycle == 2:
            page.locator('.modal').screenshot(path=str(HERE / 'evidence' / f'walk-delete-esc-retry-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        sheet_open.append(page.locator('form[data-form=activityEdit]').count() == 1)
        if sheet_open[-1]:
            assert btn.get_attribute('data-confirm') is None, f'cycle {cycle}: Esc must disarm'
            assert '刪除這筆紀錄' in btn.inner_text()
            assert 'pd-armed' not in (btn.get_attribute('class') or '')
            page.locator('.modal [data-action=close]').first.click(); page.wait_for_timeout(300)
        assert page.evaluate("(meta.state.walk_sessions||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed'
        assert NOTE in walk_screen(page)
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-24T12:00:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
    assert NOTE in walk_screen(page)
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} walk 95min delete arm->Esc, close/reopen, arm->Esc again; sheet_open_after_esc={sheet_open}; record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA walk delete-esc-retry-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T12:00+08:00\n'
    'walk: manual activity walk 95 min, note QA原始備註散步刪除Esc二次取消, fake guest data\n'
    'round1 activityEdit recordDelete arm (force-assert data-confirm/pd-armed) -> Esc; close sheet; round2 reopen edit, arm again -> Esc again; armed screenshot round2\n'
    'distinct from walk delete-esc-cancel (same sheet Esc x2 without reopen)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk delete esc retry cancel')
