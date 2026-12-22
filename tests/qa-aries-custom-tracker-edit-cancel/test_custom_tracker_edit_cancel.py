"""QA: custom tracker definition (name/unit) edit-cancel and record value
edit-cancel must keep data/display unchanged, storage byte-identical, and
original after reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []

def load(page, store=None):
    # route interception gives a real https origin (secure context: real
    # navigator.locks + IndexedDB + localStorage); sandboxed Chromium cannot
    # reach localhost/file://. No product code changed.
    def route(r):
        url = r.request.url
        if url.endswith('/style.css'):
            r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
        elif url.endswith(('/backup.js','/config.js')):
            r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
        elif url.endswith('/app.js'):
            r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
        else:
            r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">','<script src="app.js">'))  # harness: classic script exposes globals like prior QA
    page.route('https://pawdays.test/**', route)
    page.goto('https://pawdays.test/')
    page.wait_for_timeout(500)

def snapshot(page):
    return page.evaluate("""async()=>{await refreshCustomTrackers();
      const store={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);store[k]=localStorage.getItem(k)}return JSON.stringify({store,custom:readCustomTrackers()})}""")

def discard(page):
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(250)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(400)

def open_manager(page):
    page.evaluate("customManager()")
    page.wait_for_timeout(500)
    assert '自訂追蹤' in page.locator('.modal').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page = ctx.new_page()
    page.clock.set_fixed_time('2026-12-22T18:00:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA追蹤')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    open_manager(page)
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    form.locator('[name=custom_name]').fill('QA原始追蹤')
    form.locator('[name=custom_unit]').fill('ml')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert 'QA原始追蹤' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customRecord]')
    form.locator('[name=custom_value]').fill('180')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    # after record save -> history modal
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and '180' in text, text[:1000]
    before = snapshot(page)
    # 1) definition edit name/unit cancel
    open_manager(page)
    page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    assert form.locator('[name=custom_name]').input_value() == 'QA原始追蹤'
    assert form.locator('[name=custom_unit]').input_value() == 'ml'
    form.locator('[name=custom_name]').fill('改名不應保存')
    form.locator('[name=custom_unit]').fill('公升')
    discard(page)
    assert snapshot(page) == before, 'storage changed after definition edit-cancel'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and '改名不應保存' not in text and '公升' not in text, text[:1000]
    # 2) record value edit cancel via history
    page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
    page.locator('[data-action=customEditRecord]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customRecord]')
    assert form.locator('[name=custom_value]').input_value() == '180'
    form.locator('[name=custom_value]').fill('999')
    discard(page)
    assert snapshot(page) == before, 'storage changed after record edit-cancel'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and '180' in text and '999' not in text, text[:1200]
    page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-edit-cancel-{width}.png'))
    page.close()
    # reload: new page same context (IndexedDB persists), same localStorage store
    page = ctx.new_page()
    page.clock.set_fixed_time('2026-12-22T18:00:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page) == before, 'storage changed after reload'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert 'QA原始追蹤' in text and '180' in text and '999' not in text and '改名不應保存' not in text, text[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} tracker name/unit/value unchanged after edit-cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA custom-tracker edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T18:00+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker edit cancel')
