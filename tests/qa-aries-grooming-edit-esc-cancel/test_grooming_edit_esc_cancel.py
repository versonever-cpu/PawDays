"""QA: grooming diary edit - Esc cancel twice, note change not saved (item 89).

Grooming is diary-backed: groomingMenu->groomingDiary 刷牙 creates a
diary_entries record (note prefix '美容／護理｜刷牙'); editing uses
form[data-form=diaryEdit], in the sheetHasUnsavedChanges whitelist.
Changing the note then Escape routes through requestModalClose and
shows the unsaved-changes warning ('還有未儲存的修改' / keepDraft
'繼續編輯' / discardDraft '放棄修改'). FINDING recorded as-is: Esc
while the note field is focused shows no warning (form stays, nothing
saved); blur+Esc is required, same as items 79-87. Distinct from
PR #70 grooming edit-cancel via close, PR #136 grooming delete Esc x2
(combing) and PR #150 grooming delete outside-cancel (nail trim):
here a toothbrushing grooming entry (note
美容／護理｜刷牙 QA原始備註美容編輯Esc取消) is edited to
QA不應儲存的美容備註修改 and cancelled with Escape twice (edit ->
change note -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). Changed note never saved:
entry and localStorage byte-identical, unchanged after same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T14:13:00+08:00'
ORIG_NOTE = '美容／護理｜刷牙\nQA原始備註美容編輯Esc取消'
NEW_NOTE = '美容／護理｜刷牙\nQA不應儲存的美容備註修改'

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
    page.locator('[name=name]').fill('QA美容編輯Esc取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')")
    page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="刷牙"]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=diary]')
    assert '美容／護理｜刷牙' in form.locator('[name=note]').input_value()
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert 'QA原始備註美容編輯Esc取消' in (rec.get('note') or ''), orig
    assert 'QA原始備註美容編輯Esc取消' in diary_screen(page)
    page.wait_for_timeout(500)
    store_before = page.evaluate("JSON.stringify(__store)")

    for attempt in (1, 2):
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diaryEdit]')
        assert form.count() == 1, 'diary edit form expected'
        assert 'QA原始備註美容編輯Esc取消' in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(NEW_NOTE)
        assert 'QA不應儲存的美容備註修改' in form.locator('[name=note]').input_value()
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 1, 'Esc must not silently close dirty edit'
        focused_esc_warning = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 1
        warning = page.locator('[data-draft-warning]')
        assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
        assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
        assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
        assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-esc-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 1
        assert page.locator('[data-draft-warning]').count() == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 0, 'discardDraft should close edit sheet'
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

    screen = diary_screen(page)
    assert 'QA原始備註美容編輯Esc取消' in screen and 'QA不應儲存的美容備註修改' not in screen, screen[:1000]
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
    assert 'QA原始備註美容編輯Esc取消' in screen and 'QA不應儲存的美容備註修改' not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} toothbrushing grooming diary note edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), note change not saved, entry kept, storage byte-identical, unchanged after reload; FINDING Esc while note field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA grooming edit Esc cancel x2 (item 89)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T14:13+08:00\n'
    'record: grooming 刷牙 diary note 美容／護理｜刷牙 QA原始備註美容編輯Esc取消 (diary_entries); edit entry form[data-form=diaryEdit] (in sheetHasUnsavedChanges whitelist); FINDING Esc while note field focused shows no warning (form stays, nothing saved); blur+Esc shows 還有未儲存的修改 warning (keepDraft 繼續編輯 / discardDraft 放棄修改), second Esc keeps warning, discardDraft closes; distinct from PR #70 grooming edit-cancel via close and PR #136 grooming delete Esc x2: note edited then Esc-cancelled twice, change not saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS grooming edit esc cancel')
