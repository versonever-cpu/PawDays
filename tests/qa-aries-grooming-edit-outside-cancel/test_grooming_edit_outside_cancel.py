"""QA: grooming diary edit - outside/backdrop click cancel x2 (item 105).

Grooming is diary-backed: groomingMenu->groomingDiary 洗澡 creates a
diary_entries record (note prefix '美容／護理｜洗澡'); editing uses
form[data-form=diaryEdit], in the sheetHasUnsavedChanges whitelist.
Distinct from PR #165/item 89 (toothbrushing grooming edit Esc-cancel),
PR #171-#180 (observation/health/diary/fund/medication/routine/custom
tracker/vaccine/deworm/food edit backdrop x2), PR #70 (grooming
edit-cancel via close) and PR #150 (nail-trim grooming delete outside
cancel): here a bath grooming entry is edited, its note changed, then
the backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed note must never be saved;
round repeated a second time. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T15:35:00+08:00'
ORIG_NOTE = '美容／護理｜洗澡\nQA原始備註美容編輯點外取消'
NEW_NOTE = '美容／護理｜洗澡\nQA不應儲存的美容點外備註修改'
ORIG_TAG = 'QA原始備註美容編輯點外取消'
NEW_TAG = 'QA不應儲存的美容點外備註修改'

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
    page.locator('[name=name]').fill('QA美容編輯點外取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')")
    page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="洗澡"]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=diary]')
    assert '美容／護理｜洗澡' in form.locator('[name=note]').input_value()
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert ORIG_TAG in (rec.get('note') or ''), orig
    assert ORIG_TAG in diary_screen(page)
    page.wait_for_timeout(500)
    store_before = page.evaluate("JSON.stringify(__store)")

    all_outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diaryEdit]')
        assert form.count() == 1, 'diary edit form expected'
        assert ORIG_TAG in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(NEW_NOTE)
        assert NEW_TAG in form.locator('[name=note]').input_value()
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=diaryEdit]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig, 'note change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=diaryEdit]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-outside-cancel-{width}.png'))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
        elif page.locator('form[data-form=diaryEdit]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

    screen = diary_screen(page)
    assert ORIG_TAG in screen and NEW_TAG not in screen, screen[:1000]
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
    assert ORIG_TAG in screen and NEW_TAG not in screen, screen[:1000]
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
    RESULTS.append(f'PASS width={width} bath grooming diary edit note change outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, entry kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA grooming edit outside/backdrop cancel x2 (item 105)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T15:35+08:00\n'
    'record: grooming 洗澡 diary note 美容／護理｜洗澡 QA原始備註美容編輯點外取消 (diary_entries); edit entry form[data-form=diaryEdit] (in sheetHasUnsavedChanges whitelist); distinct from PR #165 grooming edit Esc-cancel, PR #171-#180 edit backdrop x2 series, PR #70 grooming edit close-cancel and PR #150 grooming delete outside-cancel: note changed then backdrop clicked twice per round, two rounds, outcomes recorded honestly in PASS lines; changed note never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS grooming edit outside cancel')
