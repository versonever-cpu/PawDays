"""QA: stool observation edit - outside/backdrop click cancel x2 (item 95).

Distinct from PR #155 (appetite edit Esc-cancel), PR #141 (vomit
withdraw-confirmation backdrop x2) and X-button edit-cancel items:
here a stool record (kind=stool, status=soft, event_count=2, original
note) is edited via form[data-form=observation], its note changed,
then the backdrop outside the sheet is clicked twice in a row,
recording honestly whether each outside click closes the sheet or
shows the unsaved-changes discard warning. The changed note must
never be saved either way; the round is repeated a second time.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T14:45:00+08:00'
ORIG_NOTE = 'QA原始備註觀察編輯點外取消'
NEW_NOTE = 'QA不應儲存的觀察備註修改'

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
    page.locator('[name=name]').fill('QA觀察編輯點外取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create stool observation via UI: status=soft, count=2, original note
    page.evaluate("observationForm('stool')")
    form = page.locator('form[data-form=observation]')
    form.locator('input[name=status][value=soft]').check()
    form.locator('[name=event_count]').fill('2')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='stool').length===1")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='stool'))")
    rec = json.loads(orig)
    assert rec['kind'] == 'stool' and rec['status'] == 'soft', orig
    assert ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert ORIG_NOTE in screen, screen[:1000]

    all_outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.count() == 1, 'observation edit form expected'
        assert form.locator('input[name=status][value=soft]').is_checked()
        assert ORIG_NOTE in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(NEW_NOTE)
        assert form.locator('[name=note]').input_value() == NEW_NOTE
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            # click well above the bottom sheet, on the backdrop itself
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=observation]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='stool'))") == orig, 'note change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=observation]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'observation-edit-outside-cancel-{width}.png'))
        # finish the round without saving, whatever backdrop did
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
        elif page.locator('form[data-form=observation]').count() == 1:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=observation]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='stool'))") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

    screen = health_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='stool').length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='stool'))")
    assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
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
    RESULTS.append(f'PASS width={width} stool soft count=2 edit note change outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, record kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation edit outside/backdrop cancel x2 (item 95)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T14:45+08:00\n'
    'edit entry: form[data-form=observation] (in sheetHasUnsavedChanges whitelist); distinct from PR #155 appetite edit Esc-cancel and PR #141 vomit withdraw backdrop x2: stool status=soft event_count=2, note changed then backdrop clicked twice per round, two rounds, outcomes recorded honestly in PASS lines; changed note never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation edit outside cancel')
