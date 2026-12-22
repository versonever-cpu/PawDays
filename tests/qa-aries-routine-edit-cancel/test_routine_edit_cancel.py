"""QA: editing a routine care item (title + frequency) then cancelling
(closing modal and discarding) must keep the original routine,
localStorage byte-identical, and original after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_TITLE, NEW_TITLE = 'QA刷牙', '改名不應保存'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def routine_text(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(300)
    sec = page.locator('section.care-routines')
    sec.scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    return sec.inner_text()

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:03:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA例行')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # create routine care: dental preset, custom title, every 1 day
    page.evaluate("meta.tab='health';render()"); page.wait_for_timeout(300)
    page.locator('section.care-routines [data-action=addRoutine]').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    form.locator('[data-action=routinePreset][data-id=dental]').click()
    page.wait_for_timeout(200)
    form.locator('[name=title]').fill(ORIG_TITLE)
    form.locator('[name=repeat_every]').fill('1')
    form.locator('[name=repeat_unit]').select_option('day')
    form.locator('button[type=submit]:not([data-with-calendar])').click()
    page.wait_for_function("(meta.state.care_routines||[]).length===1")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == ORIG_TITLE and rec['kind'] == 'dental', orig
    assert int(rec['repeat_every']) == 1 and rec['repeat_unit'] == 'day', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    text = routine_text(page)
    assert ORIG_TITLE in text and '每天' in text, text[:1000]
    # edit title + frequency, then cancel/discard
    page.locator('section.care-routines [data-action=editRoutine]').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    assert form.locator('[name=title]').input_value() == ORIG_TITLE
    assert form.locator('[name=repeat_every]').input_value() == '1'
    assert form.locator('[name=repeat_unit]').input_value() == 'day'
    form.locator('[name=title]').fill(NEW_TITLE)
    form.locator('[name=repeat_every]').fill('7')
    form.locator('[name=repeat_unit]').select_option('week')
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=routine]').count() == 0
    after = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    assert after == orig, f'routine changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    text = routine_text(page)
    assert ORIG_TITLE in text and '每天' in text, text[:1000]
    assert NEW_TITLE not in text and '每 7 週' not in text, text[:1000]
    page.screenshot(path=str(HERE / 'evidence' / f'routine-edit-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:03:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("(meta.state.care_routines||[]).length===1")
    reloaded = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    assert reloaded == orig, f'routine changed after reload: {reloaded} vs {orig}'
    text = routine_text(page)
    assert ORIG_TITLE in text and '每天' in text and NEW_TITLE not in text, text[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} routine title/frequency unchanged after edit-cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA routine care edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T18:03+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS routine edit cancel')
