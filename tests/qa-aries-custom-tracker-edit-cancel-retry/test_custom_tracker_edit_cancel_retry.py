"""QA: sleep custom-tracker definition edit - cancel-button (✕) retry,
two rounds with different new names, neither saved.

Custom tracker definition edit uses form[data-form=customDefinition], which
is in the sheetHasUnsavedChanges whitelist: changing the name then pressing
the sheet close button (.modal-top [data-action=close] ✕ — not Esc, not
backdrop) routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. Pressing ✕ again while
the warning is shown keeps a single warning; discardDraft closes.
Distinct from PR #65 custom-tracker edit-cancel (single round), the
edit-Esc-retry batch (Esc route, focused-Esc shows no warning) and
edit-outside-retry (backdrop route): here a sleep tracker
QA原始睡眠追蹤編輯取消按鈕二次取消 (unit 小時, record 6.5) is edited to a
different new name each round and cancelled with ✕ twice (edit -> change
name -> ✕ -> warning -> ✕ again, warning kept single -> discardDraft;
then reopen, different value, repeat). The changed name must never be
saved: localStorage + custom-tracker snapshot byte-identical, original
present after reload (new page, same browser context; IndexedDB persists).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T02:19:00+08:00'
NAME = 'QA原始睡眠追蹤編輯取消按鈕二次取消'
NEW_NAMES = ['QA不應儲存的追蹤名稱取消按鈕第一輪', 'QA不應儲存的追蹤名稱取消按鈕第二輪不同值']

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
    page.locator('form[data-form=pet] [name=name]').fill('QA追蹤編輯取消按鈕')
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
    form.locator('[name=custom_value]').fill('6.5')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    text = page.locator('.modal').inner_text()
    assert NAME in text and '6.5' in text, text[:1000]
    before = snapshot(page)
    outcomes = []

    for attempt in (1, 2):
        open_manager(page)
        page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        assert form.count() == 1, 'custom definition edit form expected'
        assert form.locator('[name=custom_name]').input_value() == NAME
        assert form.locator('[name=custom_unit]').input_value() == '小時'
        new_name = NEW_NAMES[attempt - 1]
        form.locator('[name=custom_name]').fill(new_name)
        assert form.locator('[name=custom_name]').input_value() == new_name
        # cancel via sheet close button ✕ (not Esc, not backdrop)
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=customDefinition]').count() == 1, '✕ must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after ✕ on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert snapshot(page) == before, 'storage changed after ✕ cancel'
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-edit-cancel-retry-{width}.png'))
        # ✕ again while warning shown: single warning kept, still not saved
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=customDefinition]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1, 'warning must stay single'
        assert snapshot(page) == before
        outcomes.append((1, 1))
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(400)
        assert page.locator('form[data-form=customDefinition]').count() == 0, 'discardDraft should close edit sheet'
        assert snapshot(page) == before, 'storage changed after edit cancel-retry'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert NAME in text and all(n not in text for n in NEW_NAMES) and '6.5' in text, text[:1000]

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
    assert NAME in text and all(n not in text for n in NEW_NAMES) and '6.5' in text, text[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} sleep tracker {NAME} 6.5h name edit cancel-button(✕) x2 outcomes={outcomes} warning+discardDraft, name change not saved, original name/record kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA custom-tracker edit cancel-button retry (sleep tracker, two rounds different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T02:19+08:00\n'
    'cancel via .modal-top [data-action=close] ✕ (not Esc/backdrop): dirty edit (form[data-form=customDefinition], whitelist) shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), ✕ again keeps single warning, discardDraft closes, change not saved; reopen original proves unsaved, second round different value same result; distinct from PR #65 single-round edit-cancel, edit-Esc-retry and edit-outside-retry routes\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker edit cancel retry')
