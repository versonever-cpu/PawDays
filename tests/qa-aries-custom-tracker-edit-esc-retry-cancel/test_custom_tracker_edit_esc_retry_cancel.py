"""QA: sleep custom-tracker definition edit - Esc retry cancel, two rounds
with different new names, neither saved.

Custom tracker definition edit uses form[data-form=customDefinition], which
is in the sheetHasUnsavedChanges whitelist: changing the name then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING (recorded
as-is, same as items 79-84): Esc while the name field is focused shows no
warning (focused-Esc warning count recorded, form stays, nothing saved);
blur+Esc is required.
Distinct from PR #65 custom-tracker edit-cancel via close button, PR #134
sleep tracker delete Esc x2 and PR #148 weight tracker delete tap-outside
x2: here a sleep tracker QA原始睡眠追蹤編輯Esc二次取消 (unit 小時, record 7.5) is edited to
QA不應儲存的追蹤名稱修改 and cancelled with Escape twice (edit -> change
name -> Esc -> warning -> Esc again, warning kept -> discardDraft; then
reopen and repeat). The changed name must never be saved: localStorage +
custom-tracker snapshot byte-identical, original present after reload
(new page, same browser context; IndexedDB persists).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:36:00+08:00'
NAME = 'QA原始睡眠追蹤編輯Esc二次取消'
NEW_NAMES = ['QA不應儲存的追蹤名稱修改第一輪','QA不應儲存的追蹤名稱修改第二輪不同值']

def load(page):
    # route interception gives a real https origin (secure context: real
    # navigator.locks + IndexedDB + localStorage); sandboxed Chromium cannot
    # reach localhost/file://. No product code changed.
    def route(r):
        url = r.request.url
        if url.endswith('/style.css'):
            r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
        elif url.endswith(('/backup.js', '/config.js')):
            r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
        elif url.endswith('/app.js'):
            r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
        else:
            r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))  # harness: classic script exposes globals like prior QA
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

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page = ctx.new_page()
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA追蹤編輯Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    open_manager(page)
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    form.locator('[name=custom_name]').fill(NAME)
    form.locator('[name=custom_unit]').fill('小時')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert NAME in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customRecord]')
    form.locator('[name=custom_value]').fill('7.5')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    text = page.locator('.modal').inner_text()
    assert NAME in text and '7.5' in text, text[:1000]
    before = snapshot(page)

    for attempt in (1, 2):
        open_manager(page)
        page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        assert form.count() == 1, 'custom definition edit form expected'
        assert form.locator('[name=custom_name]').input_value() == NAME
        assert form.locator('[name=custom_unit]').input_value() == '小時'
        new_name=NEW_NAMES[attempt-1]
        form.locator('[name=custom_name]').fill(new_name)
        assert form.locator('[name=custom_name]').input_value() == new_name
        # Esc while name field focused: recorded as-is (no save, no silent close)
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=customDefinition]').count() == 1, 'Esc must not silently close dirty edit'
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert snapshot(page) == before, 'storage changed after focused Esc'
        # blur, then Esc: unsaved-changes warning, not saved, not closed
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=customDefinition]').count() == 1
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert snapshot(page) == before
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-edit-esc-retry-cancel-{width}.png'))
        # Esc #2 while warning shown: still not saved / not discarded
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=customDefinition]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert snapshot(page) == before
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(400)
        assert page.locator('form[data-form=customDefinition]').count() == 0, 'discardDraft should close edit sheet'
        assert snapshot(page) == before, 'storage changed after edit Esc-cancel'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert NAME in text and all(n not in text for n in NEW_NAMES) and '7.5' in text, text[:1000]

    page.close()
    # reload: new page same context (IndexedDB persists), same localStorage
    page = ctx.new_page()
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.wait_for_function('meta.state.pets.length===1')
    assert snapshot(page) == before, 'storage changed after reload'
    open_manager(page)
    text = page.locator('.modal').inner_text()
    assert NAME in text and all(n not in text for n in NEW_NAMES) and '7.5' in text, text[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} sleep tracker {NAME} name edit edit-Esc-retry-cancel (two rounds, different new name each round) (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), name change not saved, original name/record kept, storage byte-identical, unchanged after reload; FINDING Esc while name field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA custom-tracker edit Esc retry cancel (sleep tracker, two rounds different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:36+08:00\n'
    'edit entry: form[data-form=customDefinition] (in sheetHasUnsavedChanges whitelist); FINDING Esc while name field focused shows no warning (form stays, nothing saved); blur+Esc shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), second Esc keeps warning, discardDraft closes; distinct from PR #65 custom-tracker edit-cancel via close button, PR #134 sleep tracker delete Esc x2, PR #148 weight tracker delete tap-outside x2: two rounds edit to different new names then Esc-cancelled, neither saved; distinct from item85 same-name x2\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker edit esc retry cancel')
