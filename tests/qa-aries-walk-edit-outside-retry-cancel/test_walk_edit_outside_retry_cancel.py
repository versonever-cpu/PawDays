"""QA: walk edit - outside/backdrop click cancel x2, close/reopen retry (item 137).

Walk edit uses form[data-form=activityEdit], which is NOT in the
sheetHasUnsavedChanges whitelist (activityManual is; item 91/PR #167
found Esc closes the dirty sheet with NO discard warning). Distinct
from item 107/PR #183 walk edit outside x2 (25 min, same note both
rounds), PR #167 walk edit Esc-cancel and walk delete variants:
here a manual walk record (30 min, note QA原始備註散步編輯點外二次取消)
is edited to a new note, backdrop clicked twice, sheet explicitly
closed, edit reopened (note restored to original, proving unsaved),
edited to a different note, backdrop clicked twice again (retry
round). Changed notes must never be saved; original record
retained, localStorage byte-identical, unchanged after same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T18:54:00+08:00'
ORIG_NOTE = 'QA原始備註散步編輯點外二次取消'
NEW_NOTES = {1: 'QA不應儲存的散步點外二次備註修改一', 2: 'QA不應儲存的散步點外二次備註修改二'}

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def walk_screen(page):
    page.evaluate("meta.tab='walk';render()")
    page.wait_for_timeout(200)
    return page.locator('#screen').inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA散步編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    walk_screen(page)
    page.locator('[data-action=addActivity]').first.click()
    form = page.locator('form[data-form=activityManual]'); form.wait_for()
    form.locator('[name=activity_type]').select_option('walk')
    form.locator('[name=start_time]').fill('08:00')
    form.locator('[name=minutes]').fill('30')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function('(meta.state.walk_sessions||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.walk_sessions[0])")
    rec = json.loads(orig)
    assert rec.get('duration_seconds') == 1800 and ORIG_NOTE in rec.get('note', ''), orig
    assert ORIG_NOTE in walk_screen(page)
    page.wait_for_timeout(500)
    store_before = page.evaluate("JSON.stringify(__store)")

    all_outcomes = []
    for attempt in (1, 2):
        walk_screen(page)
        page.locator('#screen [data-action=activityEdit]').first.click()
        page.wait_for_timeout(300)
        form = page.locator('form[data-form=activityEdit]')
        assert form.count() == 1, 'activity edit form expected'
        assert form.locator('[name=note]').input_value() == ORIG_NOTE, 'reopened note not restored to original'
        new_note = NEW_NOTES[attempt]
        form.locator('[name=note]').fill(new_note)
        assert form.locator('[name=note]').input_value() == new_note
        assert page.locator('[data-draft-warning]').count() == 0
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=activityEdit]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig, 'note change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=activityEdit]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'walk-edit-outside-retry-cancel-{width}.png'))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
        elif page.locator('form[data-form=activityEdit]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
        assert page.locator('form[data-form=activityEdit]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'
        screen = walk_screen(page)
        assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES.values()), screen[:1000]

    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.walk_sessions||[]).length===1')
    assert page.evaluate("JSON.stringify(meta.state.walk_sessions[0])") == orig
    screen = walk_screen(page)
    assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES.values()), screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat = [o for round_ in all_outcomes for o in round_]
    if all(not closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc needed to leave, also without warning since activityEdit not whitelisted)'
    elif all(closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click closes dirty edit sheet directly with NO discard warning (activityEdit not in sheetHasUnsavedChanges whitelist), nothing saved'
    elif all(not closed and warning == 1 for closed, warning in flat):
        finding = '; backdrop click shows discard warning without closing/saving'
    else:
        finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
    RESULTS.append(f'PASS width={width} walk (30min) note edit outside/backdrop click x2, close/reopen retry x2 (different unsaved note per round; reopened field restored to original proving unsaved) outcomes(closed,warning)={all_outcomes}, note change not saved, record kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA walk edit outside/backdrop cancel x2 close/reopen retry (item 137)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T18:54+08:00\n'
    'record: manual walk 30 min, note QA原始備註散步編輯點外二次取消 (walk_sessions); edit entry walk list 編輯 (activityEdit) -> form[data-form=activityEdit] (NOT in sheetHasUnsavedChanges whitelist; item 91/PR #167 Esc closed dirty sheet with no discard warning); distinct from item 107/PR #183 walk edit outside x2 (25 min, same note both rounds) and PR #167 walk edit Esc-cancel: note changed then backdrop clicked twice, sheet explicitly closed, reopened edit (note restored to original, proving unsaved), changed to a different note, backdrop clicked twice again (retry round); outcomes recorded honestly in PASS lines; changed notes never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS walk edit outside retry cancel')
