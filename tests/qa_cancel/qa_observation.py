"""QA cancel scenarios: observation (#110, #111, #116, #127, #141, #155, #171, #187, #201). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr110():
    """PR #110 observation-batch-delete-cancel (head 055e5870). QA: batch-created observations have no batch-delete entry; cancelling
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
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr110')
    RESULTS = []
    CLOCK = '2026-12-23T09:44:00+08:00'



    def assert_no_batch_delete(page, where):
        n = page.evaluate("""[...document.querySelectorAll('[data-action]')]
          .filter(e=>/batch/i.test(e.dataset.action)&&/del|withdraw|remove/i.test(e.dataset.action)).length""")
        assert n == 0, f'batch-delete action unexpectedly present on {where}'
        assert page.locator('[data-action=observationBatchDelete]').count() == 0

    def run(pw, width):
        browser = launch(pw)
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
    return run

def pr111():
    """PR #111 observation-withdraw-delete-cancel (head 50bc0f8e). QA: cancelling a single observation's withdraw (delete) confirmation
keeps the record.

Single stool observation (kind=stool, status=formed) created via the
elimination group menu. Edit sheet button data-action=observationDelete
('撤回這筆紀錄') opens confirmation modal
(form[data-form=observationDelete], '確認撤回這一筆' / '取消').
Cancelling must retain the record (deleted_at stays null),
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr111')
    RESULTS = []
    CLOCK = '2026-12-23T09:54:00+08:00'


    def health_screen(page):
        page.evaluate("meta.tab='health';render()")
        page.wait_for_timeout(200)


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA觀察撤回')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health_screen(page)
        page.locator('[data-action=observationGroup][data-id=elimination]').first.click()
        page.wait_for_timeout(200)
        page.locator('[data-action=observation][data-id=stool]').first.click()
        form = page.locator('form[data-form=observation]'); form.wait_for()
        form.locator('label:has(input[name=status][value=formed])').click()
        if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
            form.locator('[name=amount]').fill('1')
        form.locator('button[type=submit]').click()
        page.wait_for_function("(meta.state.health_observations||[]).length===1")
        page.wait_for_timeout(400)
        close_modals(page)
        rec = page.evaluate("meta.state.health_observations[0]")
        assert rec['kind'] == 'stool' and rec['status'] == 'formed', rec
        assert not rec.get('deleted_at'), rec
        orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
        store_before = page.evaluate("JSON.stringify(__store)")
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
        page.screenshot(path=str(HERE / 'evidence' / f'observation-withdraw-delete-cancel-{width}.png'))
        cancel.click()
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 0
        close_modals(page)
        after = page.evaluate("JSON.stringify(meta.state.health_observations)")
        assert after == orig, f'record changed/deleted after withdraw-cancel: {after} vs {orig}'
        assert not page.evaluate("meta.state.health_observations[0].deleted_at")
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after withdraw-cancel'
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
        assert page.evaluate("JSON.stringify(meta.state.health_observations)") == orig
        health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} stool observation withdraw-confirm cancelled; record kept (deleted_at null), storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr116():
    """PR #116 observation-delete-confirm-cancel (head f5841612). QA: observation withdraw (delete) confirmation - Esc / backdrop paths.

Distinct from PR #74 / PR #111 which cancel via the '取消' button.
This item verifies the other two dismissal paths on the same
confirmation modal (form[data-form=observationDelete],
'確認撤回這一筆' / '取消'):
  1. Esc key -> confirmation closes, record retained.
  2. Click outside the modal (backdrop) -> FINDING: backdrop action
     is a no-op in baseline (handleAction 'backdrop' returns), so the
     confirmation stays open and the record is retained; Esc then
     closes it. Recorded honestly, not asserted as a cancel.
Single stool observation (kind=stool, status=formed, fake data, guest).
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr116')
    RESULTS = []
    CLOCK = '2026-12-23T10:16:00+08:00'


    def health_screen(page):
        page.evaluate("meta.tab='health';render()")
        page.wait_for_timeout(200)


    def open_confirm(page):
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
        return confirm


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA觀察確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        health_screen(page)
        page.locator('[data-action=observationGroup][data-id=elimination]').first.click()
        page.wait_for_timeout(200)
        page.locator('[data-action=observation][data-id=stool]').first.click()
        form = page.locator('form[data-form=observation]'); form.wait_for()
        form.locator('label:has(input[name=status][value=formed])').click()
        if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
            form.locator('[name=amount]').fill('1')
        form.locator('button[type=submit]').click()
        page.wait_for_function("(meta.state.health_observations||[]).length===1")
        page.wait_for_timeout(400)
        close_modals(page)
        rec = page.evaluate("meta.state.health_observations[0]")
        assert rec['kind'] == 'stool' and rec['status'] == 'formed', rec
        assert not rec.get('deleted_at'), rec
        orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
        store_before = page.evaluate("JSON.stringify(__store)")

        # Path 1: Esc cancels the confirmation.
        open_confirm(page)
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'observation-delete-confirm-cancel-{width}.png'))
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 0, 'Esc should close confirmation'
        close_modals(page)
        assert_retained(page, orig, store_before, 'esc')

        # Path 2: click outside modal (backdrop). Baseline finding:
        # backdrop does not dismiss; confirmation stays, record retained.
        open_confirm(page)
        box = page.locator('.modal').bounding_box()
        assert box, 'modal bounding box'
        # Click well above the bottom sheet, on the backdrop itself.
        page.mouse.click(width // 2, max(5, int(box['y']) - 40))
        page.wait_for_timeout(300)
        backdrop_dismissed = page.locator('form[data-form=observationDelete]').count() == 0
        assert not backdrop_dismissed, 'backdrop unexpectedly dismissed (baseline finding changed)'
        assert_retained(page, orig, store_before, 'backdrop')
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert page.locator('form[data-form=observationDelete]').count() == 0
        close_modals(page)
        assert_retained(page, orig, store_before, 'backdrop+esc')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
        assert page.evaluate("JSON.stringify(meta.state.health_observations)") == orig
        health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} Esc cancels withdraw-confirm, record kept (deleted_at null), storage byte-identical, present after reload; FINDING backdrop click does NOT dismiss confirmation (record kept, Esc then closes)')
        print(RESULTS[-1])
    return run

def pr127():
    """PR #127 observation-delete-esc-cancel (head d141014f). QA: appetite observation withdraw (delete) confirmation - Esc cancel.

Distinct from PR #116 (stool observation, Esc/backdrop) and
PR #74/PR #111 (cancel button): this item uses an appetite
observation (kind=appetite, status=finished, food_type=乾糧,
amount=80g, fake data, guest) and verifies Esc dismissal of the
withdraw confirmation modal (form[data-form=observationDelete]),
twice in a row, record retained each time.
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr127')
    RESULTS = []
    CLOCK = '2026-12-23T11:10:00+08:00'


    def health_screen(page):
        page.evaluate("meta.tab='health';render()")
        page.wait_for_timeout(200)


    def open_confirm(page):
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
        assert '食慾' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        return confirm


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA食慾Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("observationForm('appetite','','乾糧')")
        form = page.locator('form[data-form=observation]'); form.wait_for()
        form.locator('label:has(input[name=status][value=finished])').click()
        if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
            form.locator('[name=amount]').fill('80')
        form.locator('button[type=submit]').click()
        page.wait_for_function("(meta.state.health_observations||[]).length===1")
        page.wait_for_timeout(400)
        close_modals(page)
        rec = page.evaluate("meta.state.health_observations[0]")
        assert rec['kind'] == 'appetite' and rec['status'] == 'finished', rec
        assert not rec.get('deleted_at'), rec
        orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
        store_before = page.evaluate("JSON.stringify(__store)")

        for i in (1, 2):
            open_confirm(page)
            if i == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'observation-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observationDelete]').count() == 0, f'Esc #{i} should close confirmation'
            close_modals(page)
            assert_retained(page, orig, store_before, f'esc{i}')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
        assert page.evaluate("JSON.stringify(meta.state.health_observations)") == orig
        health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} Esc cancels appetite withdraw-confirm twice, record kept (deleted_at null), storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr141():
    """PR #141 observation-delete-outside-cancel (head c7b7a828). QA: vomit observation withdraw (delete) confirmation - outside/backdrop click.

Distinct from PR #116 (stool, Esc + single backdrop), PR #127
(appetite, Esc x2) and PR #74/PR #111 (cancel button): this item
uses a vomit observation (kind=vomit, status=happened, fake data,
guest) and clicks outside the withdraw confirmation modal
(form[data-form=observationDelete]) on the backdrop, twice in a
row, recording honestly whether each outside click dismisses the
confirmation. Record must be retained either way; if the backdrop
does not dismiss (baseline finding), Esc closes it.
localStorage byte-identical, unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr141')
    RESULTS = []
    CLOCK = '2026-12-23T12:13:00+08:00'


    def health_screen(page):
        page.evaluate("meta.tab='health';render()")
        page.wait_for_timeout(200)


    def open_confirm(page):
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
        assert '嘔吐' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        return confirm


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA嘔吐點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("observationForm('vomit','','')")
        form = page.locator('form[data-form=observation]'); form.wait_for()
        form.locator('label:has(input[name=status][value=happened])').click()
        if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
            form.locator('[name=amount]').fill('1')
        if form.locator('[name=note]').count() and form.locator('[name=note]').is_visible():
            form.locator('[name=note]').fill('QA嘔吐點外取消不刪除')
        form.locator('button[type=submit]').click()
        page.wait_for_function("(meta.state.health_observations||[]).length===1")
        page.wait_for_timeout(400)
        close_modals(page)
        rec = page.evaluate("meta.state.health_observations[0]")
        assert rec['kind'] == 'vomit' and rec['status'] == 'happened', rec
        assert not rec.get('deleted_at'), rec
        orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
        store_before = page.evaluate("JSON.stringify(__store)")

        dismissed = []
        for i in (1, 2):
            open_confirm(page)
            if i == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'observation-delete-outside-cancel-{width}.png'))
            box = page.locator('.modal').bounding_box()
            assert box, 'modal bounding box'
            # Click well above the bottom sheet, on the backdrop itself.
            page.mouse.click(width // 2, max(5, int(box['y']) - 40))
            page.wait_for_timeout(300)
            gone = page.locator('form[data-form=observationDelete]').count() == 0
            dismissed.append(gone)
            assert_retained(page, orig, store_before, f'outside{i}')
            if not gone:
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=observationDelete]').count() == 0, f'Esc after outside #{i} should close'
            close_modals(page)
            assert_retained(page, orig, store_before, f'outside{i}-closed')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
        assert page.evaluate("JSON.stringify(meta.state.health_observations)") == orig
        health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        finding = '' if all(dismissed) else '; FINDING backdrop/outside click does NOT dismiss confirmation (record kept, Esc then closes)'
        RESULTS.append(f'PASS width={width} outside/backdrop click x2 on vomit withdraw-confirm dismissed={dismissed}, record kept (deleted_at null), storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

def pr155():
    """PR #155 observation-edit-esc-cancel (head d6a60a41). QA: appetite observation edit - Esc cancel twice, note change not saved (item 79).

Observation edit uses form[data-form=observation], which is in the
sheetHasUnsavedChanges whitelist: editing the note then pressing Escape
routes through requestModalClose and shows the unsaved-changes warning
('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft '放棄修改')
instead of saving or silently closing. Distinct from the observation
delete/withdraw Esc items (PR #127 appetite Esc x2 on the withdraw
confirmation) and edit-cancel items that close via the X button: here an
appetite record (kind=appetite, status=left, food_type=罐頭, 60 g,
original note) is edited, its note changed, and cancelled with Escape
twice (edit -> change note -> Esc -> warning -> Esc again, warning kept
-> discardDraft; then reopen and repeat). The changed note must never
be saved: record and localStorage byte-identical, present unchanged
after a same-storage reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr155')
    RESULTS = []
    CLOCK = '2026-12-23T13:18:00+08:00'
    ORIG_NOTE = 'QA原始備註食慾編輯Esc取消'
    NEW_NOTE = 'QA不應儲存的備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA食慾編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create appetite observation via UI: status=left, 罐頭, 60 g, original note
        page.evaluate("observationForm('appetite','','罐頭')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=left]').check()
        form.locator('[name=amount]').fill('60')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='appetite').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))")
        rec = json.loads(orig)
        assert rec['kind'] == 'appetite' and rec['status'] == 'left' and rec['amount'] == 60, orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        for attempt in (1, 2):
            # open edit, change the note only
            page.locator('[data-action=editObservation]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=observation]')
            assert form.count() == 1, 'observation edit form expected'
            assert form.locator('input[name=status][value=left]').is_checked()
            assert form.locator('[name=amount]').input_value() == '60'
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
            # Esc while note textarea focused: recorded as-is (no warning, no save)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'observation-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
            # discard the draft -> sheet closes, change never saved
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=observation]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        # reload with same storage (simulation, not a full restart)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='appetite').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='appetite'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} appetite left 罐頭 60g edit note change Esc-cancel x2 (blur+Esc warning + Esc again kept, discardDraft), note change not saved, record kept, storage byte-identical, unchanged after reload; FINDING Esc while note textarea focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr171():
    """PR #171 observation-edit-outside-cancel (head 569cdb82). QA: stool observation edit - outside/backdrop click cancel x2 (item 95).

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
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr171')
    RESULTS = []
    CLOCK = '2026-12-23T14:45:00+08:00'
    ORIG_NOTE = 'QA原始備註觀察編輯點外取消'
    NEW_NOTE = 'QA不應儲存的觀察備註修改'



    def run(pw, width):
        browser = launch(pw)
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
    return run

def pr187():
    """PR #187 observation-delete-outside-retry-cancel (head d2a0a889). QA item 111: urine observation withdraw (delete) confirmation -
outside/backdrop click retry (reopen then outside again).

Distinct from item 65/PR #141 (vomit, one outside click per open,
x2 opens), PR #116 (stool, Esc + single backdrop), PR #127
(appetite, Esc x2) and PR #74/PR #111 (cancel button): this item
uses a urine observation (kind=urine, status=less, fake data,
guest). Per round it clicks outside the withdraw confirmation
modal (form[data-form=observationDelete]) on the backdrop TWICE
in a row, recording honestly whether each outside click dismisses
the confirmation, then Esc-closes if still open, REOPENS the
confirmation and repeats the double outside click (retry round).
Record must be retained either way. localStorage byte-identical,
unchanged after same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr187')
    RESULTS = []
    CLOCK = '2026-12-23T16:10:00+08:00'


    def health_screen(page):
        page.evaluate("meta.tab='health';render()")
        page.wait_for_timeout(200)


    def open_confirm(page):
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
        assert '尿尿' in modal_text, modal_text[:500]
        assert '確認撤回這一筆' in confirm.locator('button[type=submit]').inner_text()
        return confirm


    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA尿尿點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("observationForm('urine','','')")
        form = page.locator('form[data-form=observation]'); form.wait_for()
        form.locator('label:has(input[name=status][value=less])').click()
        if form.locator('[name=amount]').count() and form.locator('[name=amount]').is_visible():
            form.locator('[name=amount]').fill('2')
        if form.locator('[name=note]').count() and form.locator('[name=note]').is_visible():
            form.locator('[name=note]').fill('QA原始備註尿尿刪除點外二次取消')
        form.locator('button[type=submit]').click()
        page.wait_for_function("(meta.state.health_observations||[]).length===1")
        page.wait_for_timeout(400)
        close_modals(page)
        rec = page.evaluate("meta.state.health_observations[0]")
        assert rec['kind'] == 'urine' and rec['status'] == 'less', rec
        assert not rec.get('deleted_at'), rec
        orig = page.evaluate("JSON.stringify(meta.state.health_observations)")
        store_before = page.evaluate("JSON.stringify(__store)")

        rounds = []
        for rnd in (1, 2):
            open_confirm(page)
            if rnd == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'observation-delete-outside-retry-cancel-{width}.png'))
            dismissed = []
            for click in (1, 2):
                if page.locator('form[data-form=observationDelete]').count() == 0:
                    dismissed.append('already-closed')
                    continue
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                # Click well above the bottom sheet, on the backdrop itself.
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                gone = page.locator('form[data-form=observationDelete]').count() == 0
                dismissed.append(gone)
                assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
            rounds.append(dismissed)
            if page.locator('form[data-form=observationDelete]').count():
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                assert page.locator('form[data-form=observationDelete]').count() == 0, f'Esc after round{rnd} outside x2 should close'
            close_modals(page)
            assert_retained(page, orig, store_before, f'round{rnd}-closed')

        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.health_observations||[]).length===1")
        assert page.evaluate("JSON.stringify(meta.state.health_observations)") == orig
        health_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [d for r in rounds for d in r]
        finding = '' if all(d is True or d == 'already-closed' for d in flat) else '; FINDING backdrop/outside click does NOT dismiss confirmation (record kept, Esc then closes, reopened for retry round)'
        RESULTS.append(f'PASS width={width} urine withdraw-confirm outside/backdrop x2 per round, reopened retry round, dismissed per round={rounds}, record kept (deleted_at null), storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

def pr201():
    """PR #201 observation-edit-outside-retry-cancel (head f543f374). QA: urine observation edit - outside/backdrop click cancel x2, close, reopen, retry x2 (item 125).

Distinct from item 95 / PR #171 (stool edit outside-cancel x2 x2
rounds) and item 111 (urine withdraw-confirmation delete outside
retry): here a urine record (kind=urine, status=more, event_count=3,
original note) is edited via form[data-form=observation], its note
changed, then the backdrop outside the sheet is clicked twice in a
row, recording honestly whether each outside click closes the sheet
or shows the unsaved-changes discard warning. The sheet is then
closed without saving, the edit is reopened, the note changed again,
and the backdrop clicked twice again (retry round). The changed note
must never be saved either way.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr201')
    RESULTS = []
    CLOCK = '2026-12-23T17:31:00+08:00'
    ORIG_NOTE = 'QA原始備註觀察編輯點外二次取消'
    NEW_NOTE = 'QA不應儲存的觀察編輯點外二次修改'
    RETRY_NOTE = 'QA不應儲存的觀察編輯點外二次重試修改'



    def close_without_saving(page):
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
        assert page.locator('form[data-form=observation]').count() == 0, 'edit sheet should be closed'

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA觀察編輯點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create urine observation via UI: status=more, count=3, original note
        page.evaluate("observationForm('urine')")
        form = page.locator('form[data-form=observation]')
        form.locator('input[name=status][value=more]').check()
        form.locator('[name=event_count]').fill('3')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function("meta.state.health_observations.filter(r=>r.kind==='urine').length===1")
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='urine'))")
        rec = json.loads(orig)
        assert rec['kind'] == 'urine' and rec['status'] == 'more', orig
        assert ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen = health_screen(page)
        assert ORIG_NOTE in screen, screen[:1000]

        all_outcomes = []
        for attempt, new_note in ((1, NEW_NOTE), (2, RETRY_NOTE)):
            # round 2 is the retry: edit reopened after round 1 sheet was closed
            page.locator('[data-action=editObservation]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=observation]')
            assert form.count() == 1, 'observation edit form expected'
            assert form.locator('input[name=status][value=more]').is_checked()
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(new_note)
            assert form.locator('[name=note]').input_value() == new_note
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
                assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='urine'))") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 2:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'observation-edit-outside-retry-cancel-{width}.png'))
            # close the sheet without saving (explicit close before retry round)
            close_without_saving(page)
            assert page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='urine'))") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-retry-cancel'

        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen and RETRY_NOTE not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && meta.state.health_observations.filter(r=>r.kind==='urine').length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.health_observations.find(r=>r.kind==='urine'))")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen = health_screen(page)
        assert ORIG_NOTE in screen and NEW_NOTE not in screen and RETRY_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for round_ in all_outcomes for o in round_]
        if all(not closed and warning == 0 for closed, warning in flat):
            finding = '; FINDING backdrop/outside click does NOT close dirty edit sheet and shows NO discard warning in either round incl. retry after close/reopen (form stays, nothing saved; blur+Esc warning then discardDraft needed to leave)'
        elif all(not closed and warning == 1 for closed, warning in flat):
            finding = '; backdrop click shows discard warning without closing/saving'
        elif all(closed for closed, warning in flat):
            finding = '; backdrop click closes dirty edit sheet without saving'
        else:
            finding = f'; FINDING mixed backdrop outcomes (closed,warning)={flat}'
        RESULTS.append(f'PASS width={width} urine more count=3 edit note change outside/backdrop click x2, close sheet, reopen edit, note change again, outside/backdrop click x2 (retry) outcomes(closed,warning)={all_outcomes}, note changes not saved, record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(110, 'observation-batch-delete-cancel', pr110), (111, 'observation-withdraw-delete-cancel', pr111), (116, 'observation-delete-confirm-cancel', pr116), (127, 'observation-delete-esc-cancel', pr127), (141, 'observation-delete-outside-cancel', pr141), (155, 'observation-edit-esc-cancel', pr155), (171, 'observation-edit-outside-cancel', pr171), (187, 'observation-delete-outside-retry-cancel', pr187), (201, 'observation-edit-outside-retry-cancel', pr201)]
