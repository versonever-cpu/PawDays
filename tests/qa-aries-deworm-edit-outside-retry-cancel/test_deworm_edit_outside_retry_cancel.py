"""QA: deworming routine edit - outside/backdrop retry cancel x2
(item 133).

Distinct from item 103/PR #179 (deworm routine edit backdrop x2, two
rounds same changed title, due 2027-01-20), PR #163/item 87 (deworm
routine edit Esc-cancel), PR #68 (deworm edit-cancel via close
button) and PR #146 (deworm delete outside-cancel): here a deworming
routine (kind=deworm, due 2027-01-21, title
QA驅蟲例行編輯點外二次取消) is edited via form[data-form=routine] (in
sheetHasUnsavedChanges whitelist), its title changed, then the
backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Sheet then closed, edit reopened
(title must be back to original, proving unsaved), title changed to
a different new title, backdrop clicked twice again (retry round).
Changed titles must never be saved; record and localStorage
byte-identical, original present unchanged after same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T18:31:00+08:00'
TITLE = 'QA驅蟲例行編輯點外二次取消'
NEW_TITLES = ['QA不應儲存的驅蟲點外二次標題修改一', 'QA不應儲存的驅蟲點外二次標題修改二']
DUE = '2027-01-21'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(300)

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    health(page)
    page.locator('[data-action=addRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=deworm]').click()
    page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value() == 'deworm'
    form.locator('[name=title]').fill(TITLE)
    form.locator('[name=next_due_on]').fill(DUE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == TITLE and rec['next_due_on'] == DUE and rec['kind'] == 'deworm', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()

    all_outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editRoutine]:visible').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=routine]')
        assert form.count() == 1, 'deworm edit form expected'
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == TITLE
        new_title = NEW_TITLES[attempt - 1]
        form.locator('[name=title]').fill(new_title)
        assert form.locator('[name=title]').input_value() == new_title
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=routine]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig, 'title change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=routine]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'deworm-edit-outside-retry-cancel-{width}.png'))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
        elif page.locator('form[data-form=routine]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
        assert page.locator('form[data-form=routine]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'
        health(page)
        section = page.locator('section.care-routines').inner_text()
        assert TITLE in section and all(t not in section for t in NEW_TITLES), section[:1000]

    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    health(page)
    section = page.locator('section.care-routines').inner_text()
    assert TITLE in section and all(t not in section for t in NEW_TITLES), section[:1000]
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
    RESULTS.append(f'PASS width={width} deworming routine {TITLE} due {DUE} title edit outside/backdrop click x2, close/reopen, retry x2 outcomes(closed,warning)={all_outcomes}, title change not saved, original title kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA deworm edit outside/backdrop retry cancel x2 (item 133, deworming kind=deworm)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T18:31+08:00\n'
    'edit entry: form[data-form=routine] kind=deworm (in sheetHasUnsavedChanges whitelist); distinct from item 103/PR #179 deworm edit backdrop x2 (two rounds same changed title), PR #163 deworm edit Esc-cancel, PR #68 deworm edit close-cancel, PR #146 deworm delete outside-cancel: title changed, backdrop clicked twice, sheet closed, edit reopened (title back to original), different new title, backdrop clicked twice again (retry), outcomes recorded honestly in PASS lines; changed titles never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS deworm edit outside retry cancel')
