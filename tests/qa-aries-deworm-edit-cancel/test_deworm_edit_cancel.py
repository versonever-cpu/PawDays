"""QA: deworming routine (kind=deworm) edit-cancel must not save.
Create deworm record (drug name in title, next date), edit drug/next date,
close modal and discard -> record unchanged, localStorage byte-identical,
original after reload. Deworm shares the routine-care form (routineForm)
with vaccine etc., but is a distinct kind value ('deworm' vs 'vaccine'),
asserted in the test. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
ORIG_DRUG, ORIG_DATE = 'QA原始驅蟲藥', '2027-03-22'
NEW_DRUG, NEW_DATE = '改藥不應保存', '2027-06-22'

def load(page, store=None):
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""(store)=>{window.__store=store||{};
      Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});
      window.PAWDAYS_CONFIG={}}""", store)
    page.add_script_tag(content=(ROOT / 'app.js').read_text())
    page.wait_for_timeout(300)

def health(page):
    page.evaluate("meta.tab='health';render()")
    page.wait_for_timeout(300)

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:24:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA驅蟲')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    health(page)
    page.locator('[data-action=addRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    # deworm is the default preset; distinct kind, shared routine form
    page.locator('[data-action=routinePreset][data-id=deworm]').click()
    page.wait_for_timeout(200)
    assert form.locator('[name=kind]').input_value() == 'deworm', form.locator('[name=kind]').input_value()
    form.locator('[name=title]').fill(ORIG_DRUG)
    form.locator('[name=next_due_on]').fill(ORIG_DATE)
    form.locator('button[type=submit]:not([data-with-calendar])').first.click()
    page.wait_for_function("meta.state.care_routines?.length===1 && meta.state.care_routines[0].kind==='deworm'")
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    rec = json.loads(orig)
    assert rec['title'] == ORIG_DRUG and rec['next_due_on'] == ORIG_DATE and rec['kind'] == 'deworm', orig
    store_before = page.evaluate("JSON.stringify(__store)")
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_DRUG in entry, entry[:1000]
    # edit drug + next date, then cancel/discard
    page.locator('[data-action=editRoutine]:visible').first.click()
    form = page.locator('form[data-form=routine]'); form.wait_for()
    assert form.locator('[name=kind]').input_value() == 'deworm'
    assert form.locator('[name=title]').input_value() == ORIG_DRUG
    assert form.locator('[name=next_due_on]').input_value() == ORIG_DATE
    form.locator('[name=title]').fill(NEW_DRUG)
    form.locator('[name=next_due_on]').fill(NEW_DATE)
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=routine]').count() == 0
    after = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    assert after == orig, f'deworm changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_DRUG in entry and NEW_DRUG not in entry, entry[:1000]
    page.locator('section.care-routines').scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.screenshot(path=str(HERE / 'evidence' / f'deworm-edit-cancel-{width}.png'))
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T18:24:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && meta.state.care_routines?.length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.care_routines[0])")
    assert reloaded == orig, f'deworm changed after reload: {reloaded} vs {orig}'
    health(page)
    entry = page.locator('section.care-routines').inner_text()
    assert ORIG_DRUG in entry and NEW_DRUG not in entry, entry[:1000]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} deworm (kind=deworm) drug/next-date unchanged after edit-cancel and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA deworm edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T18:24+08:00\n'
    'note: deworm shares routine-care form (routineForm) with vaccine etc.; distinct kind=deworm asserted\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS deworm edit cancel')
