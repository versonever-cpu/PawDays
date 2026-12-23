"""QA: custom tracker delete confirmation - Esc / backdrop paths.

Distinct from PR #101 which cancels both confirmation modals via the
close X. This item verifies the other two dismissal paths on both
delete confirmations (form[data-form=customState]):
  1. record withdraw confirm (customWithdrawAsk, 確認撤回這筆紀錄)
  2. unused-definition drop confirm (customDropDefinition,
     確認刪除未使用項目)
Paths: Esc -> confirmation closes, data retained. Click outside the
modal (backdrop) -> FINDING: backdrop action is a no-op in baseline
(handleAction 'backdrop' returns), so the confirmation stays open and
data is retained; Esc then closes it. Recorded honestly, not asserted
as a cancel. Fake data, guest. Storage byte-identical, unchanged
after same-context reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T10:37:00+08:00'

def load(page):
    def route(r):
        url = r.request.url
        if url.endswith('/style.css'):
            r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
        elif url.endswith(('/backup.js', '/config.js')):
            r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
        elif url.endswith('/app.js'):
            r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
        else:
            r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))
    page.route('https://pawdays.test/**', route)
    page.goto('https://pawdays.test/')
    page.wait_for_timeout(500)

def snapshot(page):
    return page.evaluate("""async()=>{await refreshCustomTrackers();
      const store={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);store[k]=localStorage.getItem(k)}return JSON.stringify({store,custom:readCustomTrackers()})}""")

def open_manager(page):
    page.evaluate("customManager()")
    page.wait_for_timeout(500)
    assert '自訂追蹤' in page.locator('.modal').inner_text()

def define(page, name, unit):
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    form.locator('[name=custom_name]').fill(name)
    form.locator('[name=custom_unit]').fill(unit)
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert name in page.locator('.modal').inner_text()

def open_withdraw_confirm(page):
    open_manager(page)
    page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    assert page.locator('[data-action=customWithdrawAsk]').count() == 1
    page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
    form = page.locator('form[data-form=customState]'); form.wait_for()
    assert '撤回這筆紀錄' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    assert '確認撤回這筆紀錄' in form.locator('button[type=submit]').inner_text()

def open_drop_confirm(page):
    open_manager(page)
    page.locator('[data-action=customEditDefinition]').nth(1).click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    assert form.locator('[name=custom_name]').input_value() == 'QA確認取消未使用'
    drop = page.locator('[data-action=customDropDefinition]')
    assert drop.count() == 1 and '刪除這個未使用項目' in drop.inner_text()
    drop.click(); page.wait_for_timeout(600)
    form = page.locator('form[data-form=customState]'); form.wait_for()
    assert '刪除未使用項目' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    assert '確認刪除未使用項目' in form.locator('button[type=submit]').inner_text()

def esc_cancel(page, before, label):
    page.keyboard.press('Escape')
    page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count() == 0, f'{label}: Esc should close confirmation'
    assert snapshot(page) == before, f'{label}: storage changed after Esc-cancel'

def backdrop_noop(page, before, width, label):
    box = page.locator('.modal').bounding_box()
    assert box and box['y'] > 50, f'{label}: modal bounding box {box}'
    page.mouse.click(width // 2, max(5, int(box['y']) - 40))
    page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count() == 1, \
        f'{label}: backdrop unexpectedly dismissed (baseline finding changed)'
    assert snapshot(page) == before, f'{label}: storage changed after backdrop click'
    esc_cancel(page, before, label + '+esc')

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page = ctx.new_page()
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA追蹤確認取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    open_manager(page)
    define(page, 'QA確認取消追蹤', 'ml')
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customRecord]')
    form.locator('[name=custom_value]').fill('180')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    text = page.locator('.modal').inner_text()
    assert 'QA確認取消追蹤' in text and '180' in text, text[:1000]
    open_manager(page)
    define(page, 'QA確認取消未使用', '次')
    before = snapshot(page)
    # 1) record withdraw confirm: Esc, then backdrop
    open_withdraw_confirm(page)
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-delete-confirm-cancel-{width}.png'))
    esc_cancel(page, before, 'withdraw-esc')
    open_withdraw_confirm(page)
    backdrop_noop(page, before, width, 'withdraw-backdrop')
    # record still active (not withdrawn) in history
    open_manager(page)
    page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    text = page.locator('.modal').inner_text()
    assert 'QA確認取消追蹤' in text and '180' in text and '· 已撤回' not in text, text[:1200]
    assert page.locator('[data-action=customWithdrawAsk]').count() == 1
    # 2) unused definition drop confirm: Esc, then backdrop
    open_drop_confirm(page)
    esc_cancel(page, before, 'drop-esc')
    open_drop_confirm(page)
    backdrop_noop(page, before, width, 'drop-backdrop')
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA確認取消追蹤' in text and 'QA確認取消未使用' in text and '180' in text, text[:1200]
    page.close()
    # reload same context (IndexedDB + localStorage persist)
    page = ctx.new_page()
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page) == before, 'storage changed after reload'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA確認取消追蹤' in text and 'QA確認取消未使用' in text and '180' in text, text[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} Esc cancels withdraw-confirm and drop-confirm, both trackers/record kept, storage byte-identical, present after reload; FINDING backdrop click does NOT dismiss either confirmation (data kept, Esc then closes)')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA custom-tracker delete-confirm cancel (Esc / backdrop paths)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T10:37+08:00\n'
    'delete paths: record withdraw confirm (customWithdrawAsk) and unused-definition drop confirm (customDropDefinition), both form[data-form=customState]\n'
    'distinct from PR #101 close-X path: this item uses Esc and backdrop click on both confirmations\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker delete confirm cancel')
