"""QA: vaccine health record edit - outside/backdrop retry cancel x2
(item 132).

Distinct from item 102/PR #178 (vaccine edit backdrop x2, two rounds
same changed note, 2026-12-18), PR #162/item 86 (vaccine edit
Esc-cancel), PR #66 (vaccine edit-cancel via close button) and
PR #145 (vaccine delete tap-outside x2): here a vaccine record
(health_records kind=vaccine, 2026-12-19, original note
QA原始備註疫苗編輯點外二次取消) is edited via
form[data-form=healthEdit] (in sheetHasUnsavedChanges whitelist),
its note changed, then the backdrop outside the sheet is clicked
twice in a row, recording honestly whether each outside click closes
the sheet or shows the unsaved-changes discard warning. Sheet then
closed, edit reopened (note must be back to original, proving
unsaved), note changed to a different new note, backdrop clicked
twice again (retry round). Changed notes must never be saved;
record and localStorage byte-identical, original present unchanged
after same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T18:25:00+08:00'
ORIG_NOTE = 'QA原始備註疫苗編輯點外二次取消'
NEW_NOTES = ['QA不應儲存的疫苗點外二次備註修改一', 'QA不應儲存的疫苗點外二次備註修改二']
ORIG_DATE = '2026-12-19'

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
    page.locator('[name=name]').fill('QA疫苗編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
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

    all_outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editHealth]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=healthEdit]')
        assert form.count() == 1, 'health edit form expected'
        assert form.locator('[name=kind]').input_value() == 'vaccine'
        assert form.locator('[name=note]').input_value() == ORIG_NOTE
        new_note = NEW_NOTES[attempt - 1]
        form.locator('[name=note]').fill(new_note)
        assert form.locator('[name=note]').input_value() == new_note
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=healthEdit]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig, 'note change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by outside click'
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=healthEdit]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'vaccine-edit-outside-retry-cancel-{width}.png'))
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
        elif page.locator('form[data-form=healthEdit]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
        assert page.locator('form[data-form=healthEdit]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.health_records[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'
        screen = health_screen(page)
        assert ORIG_NOTE in screen and all(n not in screen for n in NEW_NOTES), screen[:1000]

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
    flat = [o for round_ in all_outcomes for o in round_]
    if all(not closed and warning == 0 for closed, warning in flat):
        finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
    elif all(not closed and warning == 1 for closed, warning in flat):
        finding = '; backdrop click shows discard warning without closing/saving'
    elif all(closed for closed, warning in flat):
        finding = '; backdrop click closes dirty edit sheet without saving'
    else:
        finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
    RESULTS.append(f'PASS width={width} vaccine {ORIG_DATE} note edit outside/backdrop click x2, close/reopen, retry x2 outcomes(closed,warning)={all_outcomes}, note change not saved, original record kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA vaccine edit outside/backdrop retry cancel x2 (item 132)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T18:25+08:00\n'
    'edit entry: form[data-form=healthEdit] kind=vaccine (in sheetHasUnsavedChanges whitelist); distinct from item 102/PR #178 vaccine edit backdrop x2 (two rounds same changed note), PR #162 vaccine edit Esc-cancel, PR #66 vaccine edit close-cancel, PR #145 vaccine delete tap-outside x2: vaccine note changed, backdrop clicked twice, sheet closed, edit reopened (note back to original), different new note, backdrop clicked twice again (retry), outcomes recorded honestly in PASS lines; changed notes never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS vaccine edit outside retry cancel')
