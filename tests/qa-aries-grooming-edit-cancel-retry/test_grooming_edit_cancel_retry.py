"""QA: grooming diary edit - close-button (✕) cancel twice, note change not saved.

Grooming is diary-backed (groomingMenu -> groomingDiary 刷牙, stored in
diary_entries, edit form[data-form=diaryEdit] in the
sheetHasUnsavedChanges whitelist): changing the note then pressing the
modal close (✕, .modal-top [data-action=close]) button routes through
requestModalClose and shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing; discardDraft closes the sheet.
No Escape key and no backdrop tap are used. Distinct from grooming
edit-Esc-retry-cancel (Escape route, 梳毛) and grooming
edit-outside-retry-cancel (backdrop route): here a 刷牙 grooming entry
(note QA原始備註美容編輯關閉取消二次) is edited to a first value and
close-cancelled, reopened (original restored, proving unsaved), edited
to a different second value and close-cancelled again. Neither change
must be saved: entry and localStorage byte-identical, unchanged after
same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T02:26:00+08:00'
ORIG_TAG = 'QA原始備註美容編輯關閉取消二次'
ORIG_NOTE = f'美容／護理｜刷牙\n{ORIG_TAG}'
NEW_TAGS = ['QA不應儲存的美容關閉取消第一輪', 'QA不應儲存的美容關閉取消第二輪不同值']
NEW_NOTES = [f'美容／護理｜刷牙\n{t}' for t in NEW_TAGS]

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

def assert_original(page, label):
    s = diary_screen(page)
    assert ORIG_TAG in s, (label, s[:1000])
    for t in NEW_TAGS:
        assert t not in s, (label, s[:1000])

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA美容編輯關閉取消二次')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')"); page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="刷牙"]').first.click(); page.wait_for_timeout(200)
    form = page.locator('form[data-form=diary]')
    assert '刷牙' in form.locator('[name=note]').input_value()
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    assert ORIG_TAG in orig, orig
    assert_original(page, 'before'); page.wait_for_timeout(500)
    store_before = page.evaluate("JSON.stringify(__store)")
    outcomes = []
    for attempt, (new_note, new_tag) in enumerate(zip(NEW_NOTES, NEW_TAGS), 1):
        diary_screen(page)
        page.locator('[data-action=editDiary]').first.click(); page.wait_for_timeout(200)
        form = page.locator('form[data-form=diaryEdit]')
        assert form.count() == 1, 'grooming diary edit form expected'
        assert ORIG_TAG in form.locator('[name=note]').input_value(), 'reopen must show original note (previous change unsaved)'
        form.locator('[name=note]').fill(new_note)
        assert new_tag in form.locator('[name=note]').input_value()
        assert page.locator('[data-draft-warning]').count() == 0
        # Cancel via modal close (✕) only: no Escape, no backdrop.
        close_btn = page.locator('.modal-top [data-action=close]')
        assert close_btn.count() == 1 and close_btn.is_visible()
        assert close_btn.get_attribute('aria-label') == '關閉', close_btn.get_attribute('aria-label')
        close_btn.click(); page.wait_for_timeout(300)
        form_open = page.locator('form[data-form=diaryEdit]').count()
        warning = page.locator('[data-draft-warning]')
        outcomes.append((form_open, warning.count()))
        assert form_open == 1, 'close button must not silently close dirty grooming edit'
        assert warning.count() == 1, 'discard warning expected after ✕ on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-cancel-retry-{width}.png'))
        page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit close-cancel'
        assert_original(page, f'round {attempt}')
    store = json.loads(store_before); page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1")
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    assert_original(page, 'reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} grooming(刷牙) edit close-button cancel-retry outcomes(form_open,warning)={outcomes}, changes not saved, original kept, storage byte-identical, reload unchanged; FINDING ✕ does not silently close dirty edit both rounds, 還有未儲存的修改 warning, discardDraft closes')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA grooming edit cancel retry\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'Chromium 390/320 Asia/Taipei fixed 2026-12-24T02:26+08:00 fake guest\n'
    'groomingMenu->groomingDiary 刷牙, diary_entries, form[data-form=diaryEdit] whitelist; cancel route modal close ✕ (.modal-top [data-action=close], aria-label 關閉) only, no Escape/backdrop; two rounds different unsaved notes, reopen proves unsaved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN\nCloud/real device: NOT_RUN\n')
print('PASS grooming edit cancel retry')
