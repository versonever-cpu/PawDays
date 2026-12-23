"""QA: vaccine health record edit - cancel-button (X) retry cancel, two rounds different values.

Vaccine records are health_records kind=vaccine, edited via
form[data-form=healthEdit], which is in the sheetHasUnsavedChanges
whitelist: changing the note then pressing the sheet close (X,
data-action=close) button routes through requestModalClose and shows
the unsaved-changes warning ('還有未儲存的修改' / keepDraft
'繼續編輯' / discardDraft '放棄修改') instead of saving or silently
closing; discardDraft then closes. Distinct from PR #66 vaccine
edit-cancel via close button once, vaccine edit Esc-retry (Escape
path) and edit-outside-retry (backdrop path): here a vaccine record
(note QA原始備註疫苗編輯關閉取消二次, 2026-12-21) is edited to a new
note and cancelled with the close button (warning -> close again,
warning kept single -> discardDraft), reopened (note restored,
proving not saved), changed to a different value and cancelled the
same way again. No Escape, no backdrop tap. The changed note must
never be saved: record and localStorage byte-identical, present
unchanged after a same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T02:19:00+08:00'
ORIG_NOTE = 'QA原始備註疫苗編輯關閉取消二次'
NEW_NOTES = ['QA不應儲存的疫苗備註關閉取消第一輪', 'QA不應儲存的疫苗備註關閉取消第二輪不同值']
ORIG_DATE = '2026-12-21'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health_screen(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA疫苗編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create vaccine record via UI
    health_screen(page)
    page.locator('[data-action=addHealth]').first.click()
    form = page.locator('form[data-form=health]')
    form.locator('[name=kind]').select_option('vaccine')
    form.locator('[name=occurred_on]').fill(ORIG_DATE)
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button:not([type=button])').last.click()
    page.wait_for_function('(meta.state.health_records||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    rec = json.loads(orig)
    assert rec.get('kind') == 'vaccine' and rec.get('note') == ORIG_NOTE, orig
    assert rec.get('occurred_on') == ORIG_DATE, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert ORIG_NOTE in screen, screen[:1000]

    for attempt in (1, 2):
        # open edit, change the note only
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.count() == 1, 'health edit form expected'
        assert form.locator('[name=kind]').input_value() == 'vaccine'
        assert form.locator('[name=note]').input_value() == ORIG_NOTE, \
            'reopened note must be restored original (change not saved)'
        form.locator('[name=note]').fill(NEW_NOTES[attempt-1])
        assert form.locator('[name=note]').input_value() == NEW_NOTES[attempt-1]
        # cancel via the sheet close (X) button only: no Escape, no backdrop
        close_btn = page.locator('.modal .modal-top button.close[data-action=close]')
        assert close_btn.count() == 1, 'sheet close button expected'
        assert close_btn.get_attribute('aria-label') == '關閉', close_btn.get_attribute('aria-label')
        close_btn.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1, \
            'close button must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after close button on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'vaccine-edit-cancel-retry-{width}.png'))
        # close button again while warning shown: warning stays single, not saved/discarded
        page.locator('.modal .modal-top button.close[data-action=close]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        # discard the draft -> sheet closes, change never saved
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit cancel-retry'

    screen = health_screen(page)
    assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES), screen[:1000]
    # reload with same storage (simulation, not a full restart)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_records||[]).length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_records[0])")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES), screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} vaccine note edit close-button-cancel (warning, close again warning kept single, discardDraft), reopen note restored, edit to different value close-button-cancel again, note changes not saved, record kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA vaccine edit cancel retry (two rounds, different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T02:19+08:00\n'
    'edit entry: form[data-form=healthEdit] kind=vaccine (in sheetHasUnsavedChanges whitelist); cancel path is the sheet close (X, data-action=close, aria-label 關閉) button only, no Escape, no backdrop: close on dirty edit shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), close again keeps a single warning, discardDraft closes; distinct from PR #66 vaccine edit-cancel via close once, vaccine edit Esc-retry and edit-outside-retry: vaccine note edited, close-cancelled, reopened restored, changed to different value, close-cancelled again, changes not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS vaccine edit cancel retry')
