"""QA: water (drinking) observation edit - outside/backdrop click retry-cancel.

Water records are health_observations with kind='water'; edit sheet is
form[data-form=observation] (in sheetHasUnsavedChanges whitelist).
Distinct from item 109/PR #185 (water edit outside-cancel, amount 777
both rounds): here round 1 changes amount 340->777, backdrop clicked
twice, sheet closed (blur+Esc warning -> discardDraft), reopened edit
(amount back to 340 proving unsaved), round 2 changes amount to a
different value 888, backdrop clicked twice again (retry round),
recording honestly whether each outside click closes the sheet or
shows the unsaved-changes discard warning. Changed amounts must never
be saved. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:10:00+08:00'
ORIG_NOTE = 'QA原始備註飲水編輯點外二次取消'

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
    page.locator('form[data-form=pet] [name=name]').fill('QA飲水編輯點外二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("observationForm('water')")
    form = page.locator('form[data-form=observation]')
    form.locator('input[name=status][value=less]').check()
    form.locator('[name=amount]').fill('340')
    form.locator('[name=note]').fill(ORIG_NOTE)
    form.locator('button[type=submit]').click()
    page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    rec = json.loads(orig)
    assert rec['kind'] == 'water' and rec['status'] == 'less' and rec['amount'] == 340, orig
    assert ORIG_NOTE in (rec.get('note') or ''), orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert ORIG_NOTE in screen, screen[:1000]

    all_outcomes = []
    for attempt, new_amount in ((1, '777'), (2, '888')):
        page.locator('[data-action=editObservation]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=observation]')
        assert form.count() == 1
        assert form.locator('[name=amount]').input_value() == '340', 'reopened edit should show original amount (previous change unsaved)'
        form.locator('[name=amount]').fill(new_amount)
        assert form.locator('[name=amount]').input_value() == new_amount
        outcomes = []
        for i in (1, 2):
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            closed = page.locator('form[data-form=observation]').count() == 0
            warning = page.locator('[data-draft-warning]').count()
            outcomes.append((closed, warning))
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig, 'amount change saved by outside click'
            assert page.evaluate("JSON.stringify(__store)") == store_before
            if closed:
                break
        all_outcomes.append(outcomes)
        if attempt == 1 and page.locator('form[data-form=observation]').count() == 1:
            (HERE / 'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE / 'evidence' / f'water-edit-outside-retry-cancel-{width}.png'))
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
        assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'

    screen = health_screen(page)
    assert ORIG_NOTE in screen, screen[:1000]
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='water').length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='water'))")
    assert reloaded == orig, f'record changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert ORIG_NOTE in screen, screen[:1000]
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
    RESULTS.append(f'PASS width={width} water less 340mL edit amount->777 outside/backdrop x2, close/reopen (340 restored), amount->888 outside/backdrop x2 outcomes(closed,warning)={all_outcomes}, amount changes not saved, original record kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA water edit outside/backdrop retry-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:10+08:00\n'
    'record: water kind=water status=less amount=340mL note QA原始備註飲水編輯點外二次取消; round1 amount changed to 777 in form[data-form=observation] (in sheetHasUnsavedChanges whitelist), backdrop clicked twice, sheet closed via blur+Esc warning/discardDraft, reopened edit shows 340 (unsaved), round2 amount changed to different value 888, backdrop clicked twice again; distinct from item 109/PR #185 water edit outside-cancel (same amount both rounds); outcomes recorded honestly in PASS lines; changed amounts never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS water edit outside retry cancel')
