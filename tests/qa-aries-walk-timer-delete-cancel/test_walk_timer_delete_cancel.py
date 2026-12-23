"""QA item 36: walk timer delete-cancel keeps the timer.

Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Entry: Activity tab, start walk timer, pause at 65s -> 取消本次計時
(data-action=walkReset) -> confirm modal 要取消這次計時嗎？
(confirmWalkReset danger button). Cancel path = 保留計時
([data-keep-walk], data-action=close). Timer seconds, draft key and
localStorage byte-identical; after reload the unfinished-timer banner
still shows 00:01:05 paused, no walk_session created.
Chromium 390/320, fake data only. WebKit/cloud/real device NOT_RUN.
"""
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
    page.clock.set_fixed_time('2026-12-23T09:58:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA計時不刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    screen = walk_screen(page)
    assert page.locator('[data-action=walkToggle]').count() == 1, screen[:1000]
    assert page.locator('[data-action=walkReset]').count() == 0, 'no cancel-timer before start'
    # start timer, advance 65s, pause to freeze elapsed
    page.locator('[data-action=walkToggle]').click()
    page.wait_for_timeout(200)
    assert page.evaluate("Boolean(meta.activeWalk)"), 'timer should be running'
    page.clock.set_fixed_time('2026-12-23T09:59:05+08:00')  # +65s
    page.locator('[data-action=walkToggle]').click()  # pause
    page.wait_for_timeout(200)
    assert page.evaluate("meta.activeWalk") is None, 'timer should be paused'
    assert page.evaluate("meta.walkSeconds") == 65, page.evaluate("meta.walkSeconds")
    assert page.locator('#timer').inner_text() == '00:01:05', page.locator('#timer').inner_text()
    assert len(draft_keys(page)) == 1, draft_keys(page)
    assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
    store_before = page.evaluate("JSON.stringify(__store)")
    # open delete/cancel confirmation
    btn = page.locator('[data-action=walkReset]')
    assert btn.count() == 1 and '取消本次計時' in btn.inner_text(), btn.inner_text()
    btn.click(); page.wait_for_timeout(200)
    modal = page.locator('.modal')
    assert modal.count() == 1, 'cancel confirmation modal expected'
    mtext = modal.inner_text()
    assert '要取消這次計時嗎' in mtext, mtext
    assert '不會存成活動紀錄' in mtext, mtext
    danger = page.locator('.modal [data-action=confirmWalkReset]')
    assert danger.count() == 1 and '取消這次計時' in danger.inner_text(), mtext
    keep = page.locator('.modal [data-keep-walk]')
    assert keep.count() == 1 and '保留計時' in keep.inner_text(), mtext
    modal.screenshot(path=str(HERE / 'evidence' / f'walk-timer-delete-cancel-{width}.png'))
    # cancel the deletion: keep timer
    keep.click(); page.wait_for_timeout(300)
    assert page.locator('.modal').count() == 0, 'modal should close after keep'
    assert page.evaluate("meta.walkSeconds") == 65, 'timer seconds changed after delete-cancel'
    assert page.evaluate("Boolean(meta.walkScope)"), 'timer scope lost after delete-cancel'
    assert len(draft_keys(page)) == 1, draft_keys(page)
    assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    screen = walk_screen(page)
    assert '00:01:05' in screen and '繼續計時' in screen and '取消本次計時' in screen, screen[:1000]
    assert page.evaluate("JSON.stringify(__store)") == store_before
    # reload same storage: unfinished paused timer banner preserved
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-23T09:59:05+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1')
    assert page.evaluate("(meta.state.walk_sessions||[]).length") == 0
    assert len(draft_keys(page)) == 1, draft_keys(page)
    screen = walk_screen(page)
    assert '未結束' in screen and '00:01:05' in screen and '上次已暫停' in screen, screen[:1000]
    assert page.locator('[data-action=resumeWalkDraft]').count() == 1
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} walk timer paused 65s -> walkReset confirm modal -> keep timer: seconds/draft kept, storage byte-identical, reload unfinished banner 00:01:05 paused, no walk_session')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA item36 walk timer delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:58+08:00, clock advanced 65s then pause\n'
    'delete entry: walk timer 取消本次計時 (walkReset) -> modal 要取消這次計時嗎？ (confirmWalkReset); cancel path 保留計時 ([data-keep-walk])\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk timer delete cancel')
