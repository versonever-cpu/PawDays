"""QA: medication course edit - Esc retry cancel.

Distinct from medication edit-Esc x2 same-value and edit-outside-retry:
here edit instructions, focused Esc, blur+Esc warning, Esc again,
discardDraft, REOPEN edit, change different value, Esc again (retry).
Changed note never saved.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-24T00:28:00+08:00'
NOTE = 'QA原始備註用藥編輯Esc二次取消'
NEW_NOTES = {1:'QA不應儲存用藥Esc二次第一輪',2:'QA不應儲存用藥Esc二次重試輪不同值'}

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
    page.locator('[name=name]').fill('QA用藥編輯Esc二次取消')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    health_screen(page)
    page.locator('[data-action=addMedication]').first.click()
    form = page.locator('form[data-form=medication]')
    form.locator('[name=name]').fill('QA療程藥Esc二次取消')
    form.locator('[name=instructions]').fill(NOTE)
    form.locator('button[value=save]').click()
    page.wait_for_function('(meta.state.medications||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
    rec = json.loads(orig)
    assert rec.get('active') in (True, 'yes', 1), orig
    assert 'QA療程藥Esc二次取消' in orig and NOTE in orig, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert 'QA療程藥Esc二次取消' in screen, screen[:1000]

    all_outcomes = []
    for attempt in (1, 2):
        page.locator('[data-action=editMedication]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=medicationEdit]')
        assert form.count() == 1, 'medication edit form expected'
        assert form.locator('[name=name]').input_value() == 'QA療程藥Esc二次取消'
        assert form.locator('[name=instructions]').input_value() == NOTE
        assert form.locator('[name=active]').input_value() == 'yes'
        form.locator('[name=instructions]').fill(NEW_NOTES[attempt])
        assert form.locator('[name=instructions]').input_value() == NEW_NOTES[attempt]
        # focused Esc
        form.locator('[name=instructions]').focus()
        page.keyboard.press('Escape'); page.wait_for_timeout(300)
        focused_closed = page.locator('form[data-form=medicationEdit]').count()==0
        focused_warning = page.locator('[data-draft-warning]').count()
        assert page.evaluate("JSON.stringify(meta.state.medications[0])")==orig
        assert page.evaluate("JSON.stringify(__store)")==store_before
        # blur + Esc -> warning expected if still open
        if not focused_closed:
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
        warning = page.locator('[data-draft-warning]').count()
        if attempt==1 and page.locator('form[data-form=medicationEdit]').count()==1:
            (HERE/'evidence').mkdir(exist_ok=True)
            page.screenshot(path=str(HERE/'evidence'/f'medication-edit-esc-retry-cancel-{width}.png'))
        # Esc again keeps warning
        if warning:
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
        warning2 = page.locator('[data-draft-warning]').count()
        all_outcomes.append((focused_closed,focused_warning,warning,warning2))
        assert page.evaluate("JSON.stringify(meta.state.medications[0])")==orig
        if page.locator('[data-action=discardDraft]').count():
            page.locator('[data-action=discardDraft]').click(); page.wait_for_timeout(300)
        assert page.locator('form[data-form=medicationEdit]').count() == 0, 'edit sheet should be closed at round end'
        assert page.evaluate("JSON.stringify(meta.state.medications[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit esc-retry-cancel'
        if attempt == 1:
            assert 'QA療程藥Esc二次取消' in health_screen(page), 'course visible after close, before reopen retry'

    screen = health_screen(page)
    assert 'QA療程藥Esc二次取消' in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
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
    assert 'QA療程藥Esc二次取消' in screen and NEW_NOTES[1] not in screen and NEW_NOTES[2] not in screen, screen[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    flat=all_outcomes
    if all((not c) and fw==0 and w>=1 and w2>=1 for c,fw,w,w2 in flat):
        finding='; FINDING focused-Esc shows NO discard warning (form stays, nothing saved), blur+Esc warning, Esc again keeps warning, discardDraft closes'
    else:
        finding=f'; FINDING mixed Esc outcomes (focused_closed,focused_warning,warning,warning2)={flat}'
    RESULTS.append(f'PASS width={width} active course QA療程藥Esc二次取消 instructions edit Esc, close+reopen, edit different value Esc again (retry) outcomes={all_outcomes}, note change not saved, course active/original note kept, storage byte-identical, unchanged after reload{finding}')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA medication edit Esc retry cancel (two rounds, different values)\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T00:28+08:00\n'
    'edit entry: form[data-form=medicationEdit] (whitelist), instructions; each round focused Esc, blur+Esc warning, Esc again, discardDraft; reopen proves unsaved, second round different value; changed notes never saved\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save, real device: NOT_RUN (guest localStorage only)\n')
print('PASS medication edit esc retry cancel')
