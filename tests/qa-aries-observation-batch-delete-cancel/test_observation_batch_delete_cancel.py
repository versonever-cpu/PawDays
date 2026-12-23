"""QA: batch-created observations have no batch-delete entry; cancelling
one record's withdraw confirmation keeps both batch records.

Finding (baseline): there is NO batch delete for observations. The batch
form (form[data-form=observationBatch]) only creates records
(observationBatchSave / observationBatchRepeat); no batchDelete action
exists in app.js. Deletion is per-record only: edit sheet button
data-action=observationDelete ('撤回這筆紀錄') opens a confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消').
This test creates two records via the diet batch form (water usual
180 mL + dry finished 50 g), force-asserts no batch-delete UI on the
batch form or health screen, then opens one record's withdraw
confirmation and cancels: both records must be retained, localStorage
byte-identical, unchanged after a same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
from pathlib import Path
import shutil, json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = []
CLOCK = '2026-12-23T09:44:00+08:00'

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

def assert_no_batch_delete(page, where):
    n = page.evaluate("""[...document.querySelectorAll('[data-action]')]
      .filter(e=>/batch/i.test(e.dataset.action)&&/del|withdraw|remove/i.test(e.dataset.action)).length""")
    assert n == 0, f'batch-delete action unexpectedly present on {where}'
    assert page.locator('[data-action=observationBatchDelete]').count() == 0

def run(pw, width):
    browser = pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
    load(page)
    page.locator('[data-action=addPet]').click()
    page.locator('form[data-form=pet] [name=name]').fill('QA批量刪除')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.wait_for_timeout(300)
    # create two records via diet batch form: water usual 180 mL, dry finished 50 g
    health_screen(page)
    page.locator('[data-action=observationGroup][data-id=diet]').first.click()
    form = page.locator('form[data-form=observationBatch]'); form.wait_for()
    assert_no_batch_delete(page, 'batch form (create)')
    form.locator('label:has(input[name=st_water][value=usual])').click()
    form.locator('label:has(input[name=st_dry][value=finished])').click()
    for row, amt in (('water', '180'), ('dry', '50')):
        if not form.locator(f'[name=amt_{row}]').is_visible():
            form.locator(f'[data-batch-row={row}] details.batch-more summary').click()
            page.wait_for_timeout(150)
        form.locator(f'[name=amt_{row}]').fill(amt)
    assert '儲存 2 項' in form.locator('[data-batch-submit]').inner_text()
    form.locator('[data-batch-submit]').click()
    page.wait_for_function("(meta.state.health_observations||[]).length===2")
    page.wait_for_timeout(400)
    for _ in range(3):
        if page.locator('form[data-form=observationBatch]').count() == 0:
            break
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(200)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(200)
    kinds = page.evaluate("meta.state.health_observations.map(r=>r.kind).sort().join(',')")
    assert kinds == 'appetite,water', kinds
    orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
    store_before = page.evaluate("JSON.stringify(__store)")
    screen = health_screen(page)
    assert_no_batch_delete(page, 'health screen after batch create')
    # reopen batch form: still no batch-delete entry for existing records
    page.locator('[data-action=observationGroup][data-id=diet]').first.click()
    page.locator('form[data-form=observationBatch]').wait_for()
    assert_no_batch_delete(page, 'batch form (reopen, records exist)')
    assert page.locator('form[data-form=observationBatch] [data-action=observationDelete]').count() == 0, \
        'no per-record delete inside batch form either'
    page.locator('.modal [data-action=close]').first.click()
    page.wait_for_timeout(200)
    if page.locator('[data-action=discardDraft]').count():
        page.locator('[data-action=discardDraft]').click()
        page.wait_for_timeout(200)
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed by batch-form reopen/close'
    # per-record delete path: edit first record, withdraw, cancel confirmation
    health_screen(page)
    page.locator('[data-action=editObservation]').first.click()
    page.wait_for_timeout(200)
    del_btn = page.locator('[data-action=observationDelete]')
    assert del_btn.count() == 1 and '撤回這筆紀錄' in del_btn.inner_text(), del_btn.inner_text()
    del_btn.click()
    page.wait_for_timeout(300)
    confirm = page.locator('form[data-form=observationDelete]')
    assert confirm.count() == 1, 'withdraw confirmation form should appear'
    modal_text = page.locator('.modal').inner_text()
    assert '確認撤回觀察' in modal_text, modal_text[:500]
    assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
    cancel = confirm.locator('[data-action=close]')
    assert cancel.count() == 1 and '取消' in cancel.inner_text(), cancel.inner_text()
    (HERE / 'evidence').mkdir(exist_ok=True)
    page.screenshot(path=str(HERE / 'evidence' / f'observation-batch-delete-cancel-{width}.png'))
    cancel.click()
    page.wait_for_timeout(300)
    assert page.locator('form[data-form=observationDelete]').count() == 0, 'confirm form should close after cancel'
    for _ in range(3):
        if page.locator('.modal [data-action=close]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(200)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(200)
        else:
            break
    after = page.evaluate("JSON.stringify(meta.state.health_observations)")
    assert after == orig, f'batch records changed/deleted after delete-cancel: {after} vs {orig}'
    assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
    # reload with same storage (simulation, not a full restart)
    store = json.loads(store_before)
    page.close()
    page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
    page.clock.set_fixed_time(CLOCK)
    page.on('pageerror', lambda e: errors.append(str(e)))
    load(page, store)
    page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===2")
    reloaded = page.evaluate("JSON.stringify(meta.state.health_observations)")
    assert reloaded == orig, f'batch records missing/changed after reload: {reloaded} vs {orig}'
    health_screen(page)
    assert_no_batch_delete(page, 'health screen after reload')
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
    assert not errors, errors
    browser.close()
    RESULTS.append(f'PASS width={width} no batch-delete entry; withdraw-confirm cancelled; both batch records kept, storage byte-identical, present after reload')
    print(RESULTS[-1])

with sync_playwright() as pw:
    for w in (390, 320):
        run(pw, w)
(HERE / 'evidence' / 'results.txt').write_text(
    'PawDays QA observation batch delete-cancel\n'
    'baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e\n'
    'browser Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-23T09:44+08:00\n'
    'finding: NO batch-delete entry exists for observations (batch form only creates: observationBatchSave/Repeat; no batchDelete action in app.js, force-asserted on batch form create/reopen and health screen). Deletion is per-record withdraw only (edit sheet data-action=observationDelete -> form[data-form=observationDelete] 確認撤回這一筆/取消); cancel via 取消 button\n'
    'setup: diet batch form created water usual 180 mL + dry finished 50 g (2 records)\n'
    + '\n'.join(RESULTS) + '\n'
    'WebKit: NOT_RUN (binary unavailable in this environment)\n'
    'Cloud save/delete, real device: NOT_RUN (guest localStorage only)\n')
print('PASS observation batch delete cancel')
