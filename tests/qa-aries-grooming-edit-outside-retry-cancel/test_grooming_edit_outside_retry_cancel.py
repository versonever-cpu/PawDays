"""QA: grooming diary edit - outside/backdrop click retry cancel (item 135).

Grooming is diary-backed: groomingMenu->groomingDiary 梳毛 creates a
diary_entries record (note prefix '美容／護理｜梳毛'); editing uses
form[data-form=diaryEdit], in the sheetHasUnsavedChanges whitelist.
Distinct from item 105/PR #181 (bath grooming edit outside x2, same
new note both rounds), grooming edit Esc-cancel (toothbrushing) and
PR #70 (grooming edit-cancel via close): here a brushing grooming
entry is edited to a first unsaved note, backdrop clicked twice, the
sheet is explicitly closed and reopened (note must have reverted,
proving nothing saved), edited to a different second unsaved note,
and backdrop clicked twice again (retry round). Records honestly
whether each backdrop click closes the dirty edit sheet, shows the
unsaved-changes discard warning, or neither. Changed notes must
never be saved; original entry retained, localStorage
byte-identical, unchanged after same-storage reload. Baseline
develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T18:43:00+08:00'
ORIG_NOTE = '美容／護理｜梳毛\nQA原始備註美容編輯點外二次取消'
ORIG_TAG = 'QA原始備註美容編輯點外二次取消'
NEW_TAGS = ['QA不應儲存的美容點外二次第一輪', 'QA不應儲存的美容點外二次第二輪']
NEW_NOTES = [f'美容／護理｜梳毛\n{tag}' for tag in NEW_TAGS]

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
    screen = diary_screen(page)
    assert ORIG_TAG in screen, (label, screen[:1000])
    for tag in NEW_TAGS:
        assert tag not in screen, (label, screen[:1000])
    return screen

def close_sheet(page):
    if page.locator('[data-action=discardDraft]').count():
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(400)
    elif page.locator('form[data-form=diaryEdit]').count() == 1:
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
    assert page.locator('form[data-form=diaryEdit]').count() == 0, 'edit sheet should be closed'

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA美容編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    page.evaluate("handleAction('groomingMenu')")
    page.wait_for_timeout(200)
    page.locator('[data-action=groomingDiary][data-id="梳毛"]').first.click()
    page.wait_for_timeout(200)
    form = page.locator('form[data-form=diary]')
    assert '美容／護理｜梳毛' in form.locator('[name=note]').input_value()
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.diary_entries||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
    rec = json.loads(orig)
    assert ORIG_TAG in (rec.get('note') or ''), orig
    assert_original(page, 'before edit')
    page.wait_for_timeout(500)
    store_before = page.evaluate("JSON.stringify(__store)")

    all_outcomes = []
    for attempt, (new_note, new_tag) in enumerate(zip(NEW_NOTES, NEW_TAGS), start=1):
        diary_screen(page)
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diaryEdit]')
        assert form.count() == 1, 'diary edit form expected'
        # On the retry round this also proves round 1 was not saved.
        assert ORIG_TAG in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(new_note)
        assert new_tag in form.locator('[name=note]').input_value()
        if attempt == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-outside-retry-cancel-{width}.png'))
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
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
            if closed:
                break
        all_outcomes.append(outcomes)
        close_sheet(page)
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'
        assert_original(page, f'after outside-retry-cancel round {attempt}')

    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1")
    assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
    assert_original(page, 'after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [o for round_ in all_outcomes for o in round_]
    if all(not closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning in either round (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
    elif all(not closed and warning == 1 for closed, warning in flat):
        finding = '; backdrop click shows discard warning without closing/saving'
    elif all(closed for closed, warning in flat):
        finding = '; backdrop click closes dirty edit sheet without saving'
    else:
        finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
    RESULTS.append(f'PASS width={width} brushing grooming diary edit note change outside/backdrop click x2, close/reopen, retry edit outside click x2 outcomes(closed,warning)={all_outcomes}, note changes not saved, original entry kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA grooming edit outside/backdrop retry cancel (item 135, brushing)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T18:43+08:00\n'
    'record: grooming 梳毛 diary note 美容／護理｜梳毛 QA原始備註美容編輯點外二次取消 (diary_entries); edit entry form[data-form=diaryEdit] (in sheetHasUnsavedChanges whitelist); distinct from item 105/PR #181 bath grooming edit outside x2 (same new note both rounds), grooming edit Esc-cancel and PR #70 grooming edit close-cancel: note changed, backdrop clicked twice, sheet explicitly closed and reopened (note reverted), changed to a different note, backdrop clicked twice again; outcomes recorded honestly in PASS lines; changed notes never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS grooming edit outside retry cancel')
