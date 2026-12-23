"""QA: custom tracker delete-cancel keeps data.
Two delete paths, both confirm modals (form[data-form=customState]):
1) record withdraw: history 撤回 (customWithdrawAsk) -> 確認撤回這筆紀錄;
   cancelling (close X, no submit) must keep record not-withdrawn.
2) unused definition drop: edit sheet 刪除這個未使用項目… (customDropDefinition,
   only when no history) -> 確認刪除未使用項目; cancelling must keep definition.
Storage byte-identical, present after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []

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

def cancel_confirm(page, confirm_label):
    form = page.locator('form[data-form=customState]'); form.wait_for()
    btn = form.locator('button[type=submit]')
    assert confirm_label in btn.inner_text(), btn.inner_text()
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(400)
    assert page.locator('form[data-form=customState]').count() == 0, 'confirm modal should be closed'

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page = ctx.new_page()
    page.clock.set_fixed_time('2026-12-23T09:02:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA追蹤刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    open_manager(page)
    define(page, 'QA原始追蹤', 'ml')
    # record 180 on first tracker
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customRecord]')
    form.locator('[name=custom_value]').fill('180')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and '180' in text, text[:1000]
    # second, unused tracker (no history -> droppable)
    open_manager(page)
    define(page, 'QA未使用追蹤', '次')
    before = snapshot(page)
    # 1) record withdraw-cancel via history
    page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    assert page.locator('[data-action=customWithdrawAsk]').count() == 1
    page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
    assert '撤回這筆紀錄' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    cancel_confirm(page, '確認撤回這筆紀錄')
    assert snapshot(page) == before, 'storage changed after withdraw-cancel'
    # record still active (not withdrawn) in history
    open_manager(page)
    page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and '180' in text and '· 已撤回' not in text, text[:1200]  # filter label 顯示已撤回紀錄 excluded
    assert page.locator('[data-action=customWithdrawAsk]').count() == 1
    # 2) unused definition drop-cancel via edit sheet
    open_manager(page)
    # tracker with history must NOT offer drop; unused one must
    page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
    assert page.locator('[data-action=customDropDefinition]').count() == 0, 'tracker with history must not be droppable'
    assert '已有歷史的項目只能停用' in page.locator('.modal').inner_text()
    open_manager(page)
    page.locator('[data-action=customEditDefinition]').nth(1).click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    assert form.locator('[name=custom_name]').input_value() == 'QA未使用追蹤'
    drop = page.locator('[data-action=customDropDefinition]')
    assert drop.count() == 1 and '刪除這個未使用項目' in drop.inner_text()
    drop.click(); page.wait_for_timeout(600)
    assert '刪除未使用項目' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    cancel_confirm(page, '確認刪除未使用項目')
    assert snapshot(page) == before, 'storage changed after drop-cancel'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and 'QA未使用追蹤' in text and '180' in text, text[:1200]
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-delete-cancel-{width}.png'))
    page.close()
    # reload same context (IndexedDB + localStorage persist)
    page = ctx.new_page()
    page.clock.set_fixed_time('2026-12-23T09:02:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page) == before, 'storage changed after reload'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and 'QA未使用追蹤' in text and '180' in text, text[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} record withdraw-cancel + unused-definition drop-cancel; both trackers/record kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA custom-tracker delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:02+08:00\n'
    'delete paths: record withdraw confirm (customWithdrawAsk) and unused-definition drop confirm (customDropDefinition), both form[data-form=customState]; cancel via close X (no submit)\n'
    'note: tracker with history offers no drop button (停用 only), asserted\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker delete cancel')
