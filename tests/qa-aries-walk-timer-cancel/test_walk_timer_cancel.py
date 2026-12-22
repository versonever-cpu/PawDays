"""QA: starting a walk timer then cancelling this session (with confirmation)
must not create an activity record, must add nothing to localStorage, must
clear the timer draft, and after reload there is still no such record.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []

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

def draft_keys(page):
    return page.evaluate("Object.keys(__store).filter(k=>k.startsWith('pawdays-activity-draft:'))")

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:26:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA散步')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    screen = walk_screen(page)
    assert page.locator('[data-action=walkToggle]').count(), screen[:1000]
    assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
    store_before = page.evaluate("JSON.stringify(__store)")
    assert draft_keys(page) == [], draft_keys(page)
    # start walk timer
    page.locator('[data-action=walkToggle]').click()
    page.wait_for_timeout(300)
    assert page.evaluate("Boolean(meta.activeWalk)"), 'timer should be running'
    keys_running = draft_keys(page)
    assert len(keys_running) == 1, f'timer draft expected while running: {keys_running}'
    assert page.locator('[data-action=walkReset]').count(), 'cancel-this-session button expected'
    # cancel this session -> confirmation modal
    page.locator('[data-action=walkReset]').click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=confirmWalkReset]').count(), 'cancel confirmation expected'
    assert '要取消這次計時嗎' in page.locator('.modal').inner_text()
    page.locator('[data-action=confirmWalkReset]').click()
    page.wait_for_timeout(300)
    # no activity record, storage no addition, draft cleared (actual state)
    assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0, 'activity record created after cancel'
    assert not page.evaluate("Boolean(meta.activeWalk)"), 'timer still running after cancel'
    keys_after = draft_keys(page)
    assert keys_after == [], f'timer draft not cleared: {keys_after}'
    store_after = page.evaluate("JSON.stringify(__store)")
    assert store_after == store_before, 'localStorage gained/changed entries after cancel'
    screen = walk_screen(page)
    assert '還沒有活動紀錄' in screen, screen[:1000]
    assert '未結束' not in screen, screen[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'walk-timer-cancel-{width}.png'))
    # reload same storage: still no record, no draft banner
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:26:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
    assert draft_keys(page) == []
    screen = walk_screen(page)
    assert '還沒有活動紀錄' in screen and '未結束' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} walk timer start->cancel->confirm: no activity record, localStorage no addition (byte-identical), timer draft cleared (key present while running, absent after cancel and reload), reload still no record')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA walk timer cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T17:26+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk timer cancel')
