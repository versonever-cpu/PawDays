"""QA: medication course edit - Esc cancel twice, instructions change not saved (item 83).

Medication edit uses form[data-form=medicationEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the instructions (獸醫指示,
the note field) then pressing Escape routes through requestModalClose
and shows the unsaved-changes warning ('還有未儲存的修改' / keepDraft
'繼續編輯' / discardDraft '放棄修改') instead of saving or silently
closing. FINDING (recorded as-is, same as items 79-82): Esc while the
instructions field is focused shows no warning (focused-Esc warning
count recorded, form stays, nothing saved); blur+Esc is required.
Distinct from PR #57 medication edit-cancel via close button (rename +
mark ended) and PR #107 medication delete-cancel (no delete entry):
here an active course QA療程藥Esc取消 with original instructions
QA原始備註用藥編輯Esc取消 is edited to QA不應儲存的用藥備註修改 and
cancelled with Escape twice (edit -> change instructions -> Esc ->
warning -> Esc again, warning kept -> discardDraft; then reopen and
repeat). The changed instructions must never be saved: course stays
active, localStorage byte-identical, present unchanged after a
same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T13:41:00+08:00'
NOTE = 'QA原始備註用藥編輯Esc取消'
NEW_NOTE = 'QA不應儲存的用藥備註修改'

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
    page.locator('[name=name]').fill('QA用藥編輯Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    health_screen(page)
    page.locator('[data-action=addMedication]').first.click()
    form = page.locator('form[data-form=medication]')
    form.locator('[name=name]').fill('QA療程藥Esc取消')
    form.locator('[name=instructions]').fill(NOTE)
    form.locator('button[value=save]').click()
    page.wait_for_function('(meta.state.medications||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
    rec = json.loads(orig)
    assert rec.get('active') in (True, 'yes', 1), orig
    assert 'QA療程藥Esc取消' in orig and NOTE in orig, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert 'QA療程藥Esc取消' in screen, screen[:1000]

    for attempt in (1, 2):
        page.locator('[data-action=editMedication]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=medicationEdit]')
        assert form.count() == 1, 'medication edit form expected'
        assert form.locator('[name=name]').input_value() == 'QA療程藥Esc取消'
        assert form.locator('[name=instructions]').input_value() == NOTE, form.locator('[name=instructions]').input_value()
        assert form.locator('[name=active]').input_value() == 'yes'
        form.locator('[name=instructions]').fill(NEW_NOTE)
        assert form.locator('[name=instructions]').input_value() == NEW_NOTE
        # Esc while instructions field focused: recorded as-is (no save, no silent close)
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 1, 'Esc must not silently close dirty edit'
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        # blur, then Esc: unsaved-changes warning, not saved, not closed
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 1
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'medication-edit-esc-cancel-{width}.png'))
        # Esc #2 while warning shown: still not saved / not discarded
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

    screen = health_screen(page)
    assert 'QA療程藥Esc取消' in screen and NEW_NOTE not in screen, screen[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
    assert reloaded == orig, f'course missing/changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert 'QA療程藥Esc取消' in screen and NEW_NOTE not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} active course QA療程藥Esc取消 instructions edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), instructions change not saved, course active/original note kept, storage byte-identical, unchanged after reload; FINDING Esc while instructions field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA medication edit Esc cancel x2 (item 83)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T13:41+08:00\n'
    'edit entry: form[data-form=medicationEdit] (in sheetHasUnsavedChanges whitelist), note field = instructions (獸醫指示); FINDING Esc while instructions field focused shows no warning (form stays, nothing saved); blur+Esc shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), second Esc keeps warning, discardDraft closes; distinct from PR #57 medication edit-cancel via close button (rename + mark ended) and PR #107 medication delete-cancel: active course instructions edited then Esc-cancelled twice, change not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS medication edit esc cancel')
