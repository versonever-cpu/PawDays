"""QA: deworm routine edit - close-button cancel twice, title change not saved.

Deworming routine edited via form[data-form=routine] (whitelisted). Round 1
title changed, modal close (✕, .modal-top [data-action=close]) pressed:
dirty form must show the unsaved-changes warning instead of silently
closing; discardDraft closes. Reopen (title restored, proving unsaved),
change to a different title, close-cancel again the same way. No Escape
key and no backdrop tap are used. Distinct from deworm edit-Esc-retry
(Escape route) and deworm edit-outside-retry (backdrop route).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T02:19:00+08:00'
TITLE = 'QA驅蟲例行編輯關閉取消二次'
DUE = '2027-01-20'
NEW_TITLES = ['QA不應儲存驅蟲關閉取消第一輪', 'QA不應儲存驅蟲關閉取消第二輪不同值']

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
    page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1'); page.wait_for_timeout(300)
    health(page)
    page.locator('[data-action=addRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    page.locator('[data-action=routinePreset][data-id=deworm]').click(); page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value() == 'deworm'
    form.locator('[name=title]').fill(TITLE)
    form.locator('[name=next_due_on]').fill(DUE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == TITLE and rec['next_due_on'] == DUE, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()

    for attempt in (1, 2):
        page.locator('[data-action=editRoutine]:visible').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=routine]')
        assert form.count() == 1, 'routine edit form expected'
        assert form.locator('[name=kind]').input_value() == 'deworm'
        assert form.locator('[name=title]').input_value() == TITLE, 'reopen must show original title (previous change unsaved)'
        new_title = NEW_TITLES[attempt - 1]
        form.locator('[name=title]').fill(new_title)
        assert page.locator('[data-draft-warning]').count() == 0
        # Cancel via the modal close (✕) button only: no Escape, no backdrop.
        close_btn = page.locator('.modal-top [data-action=close]')
        assert close_btn.count() == 1 and close_btn.is_visible()
        assert close_btn.get_attribute('aria-label') == '關閉', close_btn.get_attribute('aria-label')
        close_btn.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 1, 'close button must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after close button on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'deworm-edit-cancel-retry-{width}.png'))
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=routine]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit close-cancel'
        health(page)

    screen = page.locator('section.care-routines').inner_text()
    assert TITLE in screen and all(t not in screen for t in NEW_TITLES), screen[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.care_routines?.length===1")
    assert page.evaluate("JSON.stringify(meta.state.care_routines[0])") == orig
    health(page)
    assert TITLE in page.locator('section.care-routines').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} deworm routine title edit close-button cancel-retry (round1/round2 different values, ✕ [data-action=close] -> 還有未儲存的修改 warning -> discardDraft, no Esc/backdrop), title change not saved, record kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA deworm edit cancel retry (2026-12-24 batch)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T02:19+08:00\n'
    'edit entry: form[data-form=routine] (in sheetHasUnsavedChanges whitelist); cancel route is the modal close button (.modal-top [data-action=close], aria-label 關閉) only, no Escape and no backdrop tap; dirty close shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), discardDraft closes; distinct from deworm edit-Esc-retry / edit-outside-retry routes: deworm routine title edited to round1 value, close-cancelled, reopened (original restored), edited to different round2 value, close-cancelled again, neither saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS deworm edit cancel retry')
