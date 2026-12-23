"""QA: diary (mood) entry edit - close-button cancel twice, note change not saved (2026-12-24 batch).

Diary edit uses form[data-form=diaryEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the note then pressing the
modal close (✕, [data-action=close]) button routes through
requestModalClose and shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing; discardDraft closes the sheet.
No Escape key and no backdrop tap are used in this test. Distinct from
PR #59 diary edit-cancel via close button (single round), the diary
edit-Esc-retry batch (Escape route) and diary edit-outside-retry
(backdrop route): here a calm-mood diary entry (note
QA原始備註日記編輯關閉取消二次) is edited to
QA不應儲存的日記備註關閉取消第一輪 and cancelled with the close
button (edit -> change note -> ✕ -> warning -> discardDraft), then
reopened (original note restored, proving unsaved), edited to a
different second value QA不應儲存的日記備註關閉取消第二輪不同值 and
cancelled the same way. Neither changed note must be saved: entry and
localStorage byte-identical, present unchanged after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T01:40:00+08:00'
ORIG_NOTE = 'QA原始備註日記編輯關閉取消二次'
NEW_NOTES = ['QA不應儲存的日記備註關閉取消第一輪', 'QA不應儲存的日記備註關閉取消第二輪不同值']

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def diary_screen(page):
    page.evaluate("meta.tab='diary';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA日記編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    diary_screen(page)
    page.locator('[data-action=addDiary]').first.click()
    form = page.locator('form[data-form=diary]')
    form.locator('[name=mood]').select_option('calm')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert rec.get('mood') == 'calm' and ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    assert ORIG_NOTE in diary_screen(page)

    for attempt in (1, 2):
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diaryEdit]')
        assert form.count() == 1, 'diary edit form expected'
        assert ORIG_NOTE in form.locator('[name=note]').input_value(), 'reopen must show original note (previous change unsaved)'
        new_note = NEW_NOTES[attempt - 1]
        form.locator('[name=note]').fill(new_note)
        assert new_note in form.locator('[name=note]').input_value()
        assert page.locator('[data-draft-warning]').count() == 0
        # Cancel via the modal close (✕) button only: no Escape, no backdrop.
        close_btn = page.locator('.modal-top [data-action=close]')
        assert close_btn.count() == 1 and close_btn.is_visible()
        assert close_btn.get_attribute('aria-label') == '關閉', close_btn.get_attribute('aria-label')
        close_btn.click()
        page.wait_for_timeout(300)
        # Dirty edit: warning shown, sheet stays open, nothing saved.
        assert page.locator('form[data-form=diaryEdit]').count() == 1, 'close button must not silently close dirty edit'
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after close button on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'diary-edit-cancel-retry-{width}.png'))
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit close-cancel'

    screen = diary_screen(page)
    assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES), screen[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    assert reloaded == orig, f'entry missing/changed after reload: {reloaded} vs {orig}'
    screen = diary_screen(page)
    assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES), screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} calm diary note edit close-button cancel-retry (round1/round2 different values, ✕ [data-action=close] -> 還有未儲存的修改 warning -> discardDraft, no Esc/backdrop), note change not saved, entry kept, storage byte-identical, unchanged after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA diary edit cancel retry (2026-12-24 batch)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T01:40+08:00\n'
    'edit entry: form[data-form=diaryEdit] (in sheetHasUnsavedChanges whitelist); cancel route is the modal close button (.modal-top [data-action=close], aria-label 關閉) only, no Escape and no backdrop tap; dirty close shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), discardDraft closes; distinct from PR #59 single-round diary edit-cancel and the diary edit-Esc-retry / edit-outside-retry routes: calm-mood diary note edited to round1 value, close-cancelled, reopened (original restored), edited to different round2 value, close-cancelled again, neither saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS diary edit cancel retry')
