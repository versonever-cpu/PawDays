"""QA: custom-tracker definition edit - outside/backdrop retry cancel x2
(item 131).

Distinct from item 101/PR #177 (water-intake tracker QA飲水量追蹤
mL/250 edit backdrop x2, two rounds same changed name), PR #161/item 85
(sleep tracker edit Esc-cancel), PR #65 (custom-tracker edit-cancel via
close button) and PR #134/#148 (tracker delete Esc/outside): here a
food-intake tracker QA進食量追蹤 (unit g, record 85) is edited via
form[data-form=customDefinition] (in sheetHasUnsavedChanges whitelist),
its name changed, then the backdrop outside the sheet is clicked twice
in a row, recording honestly whether each outside click closes the
sheet or shows the unsaved-changes discard warning. Sheet then closed,
edit reopened (name must be back to original, proving unsaved), name
changed to a different new name, backdrop clicked twice again (retry
round). Changed names must never be saved; localStorage +
custom-tracker snapshot byte-identical, original present after reload
(new page, same browser context; IndexedDB persists). Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T18:19:00+08:00'
NAME = 'QA進食量追蹤'
NEW_NAMES = ['QA不應儲存的追蹤點外二次名稱修改一', 'QA不應儲存的追蹤點外二次名稱修改二']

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
    page.locator('form[data-form=pet] [name=name]').fill('QA追蹤編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    open_manager(page)
    page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customDefinition]')
    form.locator('[name=custom_name]').fill(NAME)
    form.locator('[name=custom_unit]').fill('g')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    assert NAME in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
    page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
    form = page.locator('form[data-form=customRecord]')
    form.locator('[name=custom_value]').fill('85')
    form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
    text = page.locator('.modal').inner_text()
    assert NAME in text and '85' in text, text[:1000]
    before = snapshot(page)

    all_outcomes = []
    for attempt in (1, 2):
        new_name = NEW_NAMES[attempt - 1]
        open_manager(page)
        page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        assert form.count() == 1, 'custom definition edit form expected'
        # reopen must show original name: previous round change was not saved
        assert form.locator('[name=custom_name]').input_value() == NAME
        assert form.locator('[name=custom_unit]').input_value() == 'g'
        form.locator('[name=custom_name]').fill(new_name)
        assert form.locator('[name=custom_name]').input_value() == new_name
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=customDefinition]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert snapshot(page) == before, 'name change saved by outside click'
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=customDefinition]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-edit-outside-retry-cancel-{width}.png'))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
        elif page.locator('form[data-form=customDefinition]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
        assert page.locator('form[data-form=customDefinition]').count() == 0, 'edit sheet should be closed at round end'
        assert snapshot(page) == before, 'storage changed after edit outside-retry-cancel'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert NAME in text and all(n not in text for n in NEW_NAMES) and '85' in text, text[:1000]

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
    assert NAME in text and all(n not in text for n in NEW_NAMES) and '85' in text, text[:1200]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [o for round_ in all_outcomes for o in round_]
    if all(not closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
    elif all(not closed and warning == 1 for closed, warning in flat):
        finding = '; backdrop click shows discard warning without closing/saving'
    elif all(closed for closed, warning in flat):
        finding = '; backdrop click closes dirty edit sheet without saving'
    else:
        finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
    RESULTS.append(f'PASS width={width} food tracker {NAME} name edit outside/backdrop click x2 + close/reopen retry x2 (different new name) outcomes(closed,warning)={all_outcomes}, name changes not saved, original name/record kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA custom-tracker edit outside/backdrop retry cancel x2 (item 131, food-intake tracker)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T18:19+08:00\n'
    'edit entry: form[data-form=customDefinition] (in sheetHasUnsavedChanges whitelist); distinct from item 101/PR #177 water tracker edit backdrop x2 same-name rounds, PR #161 sleep tracker edit Esc-cancel, PR #65 custom-tracker edit close-cancel, PR #134/#148 tracker delete Esc/outside: food tracker name changed, backdrop clicked twice, sheet closed, edit reopened (original name back), different new name, backdrop clicked twice again (retry), outcomes recorded honestly in PASS lines; changed names never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud / real device: NOT_RUN (guest local only; custom trackers local IndexedDB)\n')
print('PASS custom tracker edit outside retry cancel')
