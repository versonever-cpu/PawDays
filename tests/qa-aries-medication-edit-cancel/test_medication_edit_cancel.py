"""QA: editing an active medication course (rename + mark ended) then
cancelling (closing the modal and discarding) must keep the course active
and unchanged on screen, in storage, and after a reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []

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
    page.clock.set_fixed_time('2026-12-22T17:08:00+08:00')
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('QA用藥')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    # create active medication course via UI
    health_screen(page)
    page.locator('[data-action=addMedication]').first.click()
    form = page.locator('form[data-form=medication]')
    form.locator('[name=name]').fill('QA療程藥')
    form.locator('button[value=save]').click()
    page.wait_for_function('(meta.state.medications||[]).length===1')
    page.wait_for_timeout(300)
    orig = page.evaluate("JSON.stringify(meta.state.medications[0])")
    rec = json.loads(orig)
    assert rec.get('active') in (True, 'yes', 1), orig
    assert 'QA療程藥' in orig, orig
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert 'QA療程藥' in screen, screen[:800]
    # open edit, rename and mark ended
    page.locator('[data-action=editMedication]').first.click()
    form = page.locator('form[data-form=medicationEdit]')
    assert form.locator('[name=name]').input_value() == 'QA療程藥'
    assert form.locator('[name=active]').input_value() == 'yes'
    form.locator('[name=name]').fill('改名不應保存')
    form.locator('[name=active]').select_option('no')
    # cancel = close modal, discard changes
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    assert page.locator('[data-action=discardDraft]').count(), 'discard confirmation expected'
    assert '未儲存' in page.locator('.modal').inner_text()
    page.locator('[data-action=discardDraft]').click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=medicationEdit]').count() == 0, 'modal should be closed'
    after = page.evaluate("JSON.stringify(meta.state.medications[0])")
    assert after == orig, f'course changed after cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after cancel'
    screen = health_screen(page)
    assert 'QA療程藥' in screen and '改名不應保存' not in screen, screen[:800]
    page.screenshot(path=str(HERE / 'evidence' / f'medication-edit-cancel-{width}.png'))
    # reload same storage
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-12-22T17:08:00+08:00')
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
    assert reloaded == orig, f'course changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert 'QA療程藥' in screen and '改名不應保存' not in screen, screen[:800]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} active course QA療程藥 unchanged after edit-cancel (rename/ended discarded) and reload; storage byte-identical')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA medication course edit-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-22T17:08+08:00\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save / real device: NOT_RUN (guest localStorage only)\n')
print('PASS medication edit cancel')
