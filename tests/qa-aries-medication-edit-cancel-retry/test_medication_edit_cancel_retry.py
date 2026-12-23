"""QA: medication course edit - cancel-button retry two rounds, change not saved.

Medication edit uses form[data-form=medicationEdit] (sheetHasUnsavedChanges
whitelist). Distinct from medication edit-Esc-retry and edit-outside-retry:
here the dirty edit is cancelled with the sheet close button
(.modal-top [data-action=close] ✕, not Esc, not backdrop), which routes
through requestModalClose and shows the unsaved warning; discardDraft
closes. Reopen, change instructions to a different value, cancel again
the same way. Changed instructions never saved: record and localStorage
byte-identical, unchanged after same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:47:00+08:00'
NOTE = 'QA原始備註用藥編輯取消按鈕二次取消'
NEW_NOTES = {1:'QA不應儲存用藥取消按鈕第一輪',2:'QA不應儲存用藥取消按鈕第二輪不同值'}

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
    page.locator('[name=name]').fill('QA用藥編輯取消按鈕')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    health_screen(page)
    page.locator('[data-action=addMedication]').first.click()
    form = page.locator('form[data-form=medication]')
    form.locator('[name=name]').fill('QA療程藥取消按鈕')
    form.locator('[name=instructions]').fill(NOTE)
    form.locator('button[value=save]').click()
    page.wait_for_function('(meta.state.medications||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
    rec = json.loads(orig)
    assert rec.get('active') in (True, 'yes', 1), orig
    assert 'QA療程藥取消按鈕' in orig and NOTE in orig, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert 'QA療程藥取消按鈕' in health_screen(page)

    outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editMedication]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=medicationEdit]')
        assert form.count() == 1, 'medication edit form expected'
        assert form.locator('[name=name]').input_value() == 'QA療程藥取消按鈕'
        assert form.locator('[name=instructions]').input_value() == NOTE, 'reopen must show original (unsaved proof)'
        assert form.locator('[name=active]').input_value() == 'yes'
        form.locator('[name=instructions]').fill(NEW_NOTES[attempt])
        assert form.locator('[name=instructions]').input_value() == NEW_NOTES[attempt]
        # cancel via close (✕) button, not Esc/backdrop
        page.locator('.modal-top [data-action=close]').click()
        page.wait_for_timeout(300)
        warning = page.locator('[data-draft-warning]')
        outcomes.append((page.locator('form[data-form=medicationEdit]').count(), warning.count()))
        assert page.locator('form[data-form=medicationEdit]').count() == 1, 'close must not silently discard dirty edit'
        assert warning.count() == 1 and '還有未儲存的修改' in warning.inner_text(), warning.inner_text() if warning.count() else 'no warning'
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before
        if attempt == 1:
            page.screenshot(path=str(HERE / 'evidence' / f'medication-edit-cancel-retry-{width}.png'))
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 0
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before
        if attempt == 1:
            assert 'QA療程藥取消按鈕' in health_screen(page)

    screen = health_screen(page)
    assert 'QA療程藥取消按鈕' in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
    screen = health_screen(page)
    assert 'QA療程藥取消按鈕' in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} active course QA療程藥取消按鈕 instructions edit cancel-button(✕) x2 outcomes={outcomes} warning+discardDraft, change not saved, course kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA medication edit cancel-button retry (two rounds, different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:47+08:00\n'
    'cancel via .modal-top [data-action=close] ✕ (not Esc/backdrop): dirty edit shows 還有未儲存的修改 warning, discardDraft closes, change not saved; reopen original proves unsaved, second round different value same result\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable)\nCloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS medication edit cancel retry')
