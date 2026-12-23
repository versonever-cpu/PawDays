"""QA: medication course delete-cancel.

Finding on baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e:
there is NO delete entry for a medication course. The health list row only
offers editMedication; the medicationEdit modal (medForm) has no delete
button/action (RECORD_DELETE_TABLES covers only health_records,
fund_transactions, walk_sessions). The closest removal path is
active=no "療程已結束（保留紀錄）" (end course, keep record).

This test force-asserts that absence, then exercises the closest
cancel path: mark the course ended in the edit modal, close, discard the
unsaved change, and assert the course stays active and unchanged on
screen, in storage (byte-identical), and after a same-storage reload.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T09:31:00+08:00'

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
    page.locator('[name=name]').fill('QA用藥')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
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
    # No delete entry on the list row.
    assert page.locator('[data-action=recordDelete]').count() == 0, 'unexpected recordDelete on health screen'
    # Open edit: force-assert no delete UI anywhere in the modal.
    page.locator('[data-action=editMedication]').first.click()
    form = page.locator('form[data-form=medicationEdit]')
    assert form.count() == 1
    assert form.locator('[name=name]').input_value() == 'QA療程藥'
    assert form.locator('[name=active]').input_value() == 'yes'
    modal = page.locator('.modal')
    assert modal.locator('[data-action=recordDelete]').count() == 0, 'unexpected recordDelete in medicationEdit modal'
    assert modal.locator('[data-action*="elete"]').count() == 0, 'unexpected delete action in medicationEdit modal'
    modal_text = modal.inner_text()
    assert '刪除' not in modal_text, modal_text[-800:]
    assert '療程已結束（保留紀錄）' in modal_text, modal_text[-800:]
    # Closest removal path: mark ended, then cancel via close + discard.
    form.locator('[name=active]').select_option('no')
    page.evaluate("document.querySelector('.modal').scrollTop=document.querySelector('.modal').scrollHeight")
    page.wait_for_timeout(200)
    page.screenshot(path=str(HERE / 'evidence' / f'medication-delete-cancel-{width}.png'))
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
    assert 'QA療程藥' in screen and '療程已結束' not in screen, screen[:800]
    # Reload same storage (simulation, not a full restart).
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function('meta.state.pets.length===1 && (meta.state.medications||[]).length===1')
    reloaded = page.evaluate("JSON.stringify(meta.state.medications[0])")
    assert reloaded == orig, f'course changed after reload: {reloaded} vs {orig}'
    screen = health_screen(page)
    assert 'QA療程藥' in screen and '療程已結束' not in screen, screen[:800]
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} no medication delete entry (list+medicationEdit modal, no 刪除/recordDelete); mark-ended then discard-cancel: course QA療程藥 stays active, storage byte-identical, reload unchanged')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA medication course delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:31+08:00\n'
    'finding: NO medication-course delete entry on baseline; list row edit only, '
    'medicationEdit modal has no delete button/action/text (RECORD_DELETE_TABLES=health/fund/walk only); '
    'closest path active=no 療程已結束（保留紀錄）\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS medication delete cancel (no delete entry; end-cancel preserves course)')
