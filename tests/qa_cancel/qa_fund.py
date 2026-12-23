"""QA cancel scenarios: fund (#115, #130, #144, #158, #174, #190, #204). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr115():
    """PR #115 fund-delete-confirm-cancel (head a6fb4a6f). QA: fund record delete-confirm cancel paths keep the record.
Distinct from qa-aries-fund-delete-cancel (PR #72, Esc path): here the armed
two-tap confirm state (data-action=recordDelete data-table=fund_transactions
inside the fundEdit sheet, '再按一次確認刪除，無法復原', data-confirm=1,
.pd-armed) is cancelled by (1) the 5 s auto-cancel timer and (2) tapping
elsewhere in the sheet. Both must disarm, restore the original label, keep
the NT$500 deposit, balance and localStorage byte-identical, and the record
must survive reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr115')
    RESULTS = []





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:12:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundDeposit]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('500')
        form.locator('[name=note]').fill('QA確認取消不刪除')
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'deposit' and rec['amount_minor'] == 50000, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '500' in balance and 'QA確認取消不刪除' in screen, (balance, screen[:1000])
        # open edit sheet, arm delete confirm (force-assert), screenshot armed state
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
        assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-confirm-cancel-{width}.png'))
        # (1) 5 s auto-cancel: advance clock past the arm timer
        page.clock.run_for(5100)
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after auto-cancel'
        # (2) re-arm, then tap elsewhere in the sheet (modal title) to cancel
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.locator('.modal .modal-top h3').first.click()
        page.wait_for_timeout(200)
        assert_disarmed(btn)
        # record + storage untouched by both cancel paths
        assert page.evaluate("meta.state.fund_transactions.length") == 1
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        screen, balance2 = fund_screen(page)
        assert balance2 == balance and 'QA確認取消不刪除' in screen, (balance2, screen[:1000])
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:12:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and 'QA確認取消不刪除' in screen, (balance3, screen[:1000])
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} fund deposit NT$500 delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
        print(RESULTS[-1])
    return run

def pr130():
    """PR #130 fund-delete-esc-cancel (head 21502ab0). QA: fund income (deposit NT$800) delete Esc-cancel twice keeps the record (PR72 was single Esc). Fund delete is a two-tap
arm (data-action=recordDelete data-table=fund_transactions inside the
fundEdit sheet, wide button '刪除這筆紀錄'), not a confirm dialog: first tap
arms it ('再按一次確認刪除，無法復原', data-confirm=1, .pd-armed);
cancelling (Esc here; tap-elsewhere / 5 s auto-cancel also exist) must
disarm, keep the deposit, balance and localStorage byte-identical, and the
record must still exist after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr130')
    RESULTS = []



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:23:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金收入Esc')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        # create fund deposit NT$800 via UI
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundDeposit]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('800')
        form.locator('[name=note]').fill('QA收入Esc取消不刪除')
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'deposit' and rec['amount_minor'] == 80000, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '800' in balance and 'QA收入Esc取消不刪除' in screen, (balance, screen[:1000])
        # open edit sheet, tap delete once -> armed confirm state (force-assert)
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
        assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-esc-cancel-{width}.png'))
        # cancel the armed delete with Esc -> disarmed, original label restored
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')
        # second cycle: re-arm then Esc again
        btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1' and '再按一次確認刪除' in btn.inner_text()
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None and '刪除這筆紀錄' in btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
        # record + storage untouched by arm/cancel
        assert page.evaluate("meta.state.fund_transactions.length") == 1
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after delete-cancel'
        # close edit sheet without changes; record + balance still listed
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        screen, balance2 = fund_screen(page)
        assert balance2 == balance and 'QA收入Esc取消不刪除' in screen, (balance2, screen[:1000])
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after close'
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T11:23:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and 'QA收入Esc取消不刪除' in screen, (balance3, screen[:1000])
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} fund deposit NT$800 income/deposit delete armed then Esc-cancelled twice; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
        print(RESULTS[-1])
    return run

def pr144():
    """PR #144 fund-delete-outside-cancel (head cd4824cc). QA: medical fund expense delete tap-outside cancel twice keeps record.
Distinct from qa-aries-fund-delete-confirm-cancel (PR #115, NT$500 deposit,
5s auto-cancel + one tap-elsewhere) and qa-aries-fund-delete-esc-cancel
(deposit, Esc x2): here a medical expense NT$1,200 (kind=expense, default
category 醫療, note 'QA醫療支出點外取消不刪除') armed two-tap confirm
(data-action=recordDelete data-table=fund_transactions inside fundEdit
sheet) is cancelled by tapping elsewhere twice (arm -> tap modal title ->
re-arm -> tap elsewhere again). Both must disarm, restore label, keep
record/balance and localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr144')
    RESULTS = []
    NOTE = 'QA醫療支出點外取消不刪除'





    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:26:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundExpense]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('1200')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_timeout(400)
        if page.evaluate('meta.state.fund_transactions.length') == 0:
            # expense-over-balance warning: press save again to keep it
            form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'expense' and rec['amount_minor'] == 120000, orig
        assert NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '1,200' in balance and NOTE in screen, (balance, screen[:1000])
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
        assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        for i in (1, 2):
            btn.click()
            page.wait_for_timeout(200)
            assert_armed(btn)
            if i == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-outside-cancel-{width}.png'))
            page.locator('.modal .modal-top h3').first.click()
            page.wait_for_timeout(200)
            assert_disarmed(btn)
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside-cancel {i}'
        assert page.evaluate("meta.state.fund_transactions.length") == 1
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        screen, balance2 = fund_screen(page)
        assert balance2 == balance and NOTE in screen, (balance2, screen[:1000])
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:26:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and NOTE in screen, (balance3, screen[:1000])
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} medical fund expense NT$1,200 delete armed, cancelled by tap-outside x2; record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}')
        print(RESULTS[-1])
    return run

def pr158():
    """PR #158 fund-edit-esc-cancel (head 1bd3ad1f). QA: fund expense edit - Esc cancel twice, amount change not saved (item 82).

Fund edit uses form[data-form=fundEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the amount then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING (recorded
as-is, same as items 79-81): Esc while the amount field is focused
shows no warning (focused-Esc warning count recorded, form stays,
nothing saved); blur+Esc is required. Distinct from PR #56 fund
edit-cancel via close button (deposit NT$500 -> 750/expense), PR #130
fund delete Esc x2 (deposit) and PR #144 fund delete outside-cancel
(medical expense): here a medical expense NT$1,200 (kind=expense,
note QA原始備註基金編輯Esc取消) is edited to NT$1,500 and cancelled
with Escape twice (edit -> change amount -> Esc -> warning -> Esc
again, warning kept -> discardDraft; then reopen and repeat). The
changed amount must never be saved: record, balance and localStorage
byte-identical, present unchanged after a same-storage reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr158')
    RESULTS = []
    CLOCK = '2026-12-23T13:36:00+08:00'
    NOTE = 'QA原始備註基金編輯Esc取消'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundExpense]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('1200')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_timeout(400)
        if page.evaluate('meta.state.fund_transactions.length') == 0:
            # expense-over-balance warning: press save again to keep it
            form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'expense' and rec['amount_minor'] == 120000, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '1,200' in screen, screen[:1000]

        for attempt in (1, 2):
            page.locator('[data-action=editFund]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=fundEdit]')
            assert form.count() == 1, 'fund edit form expected'
            assert form.locator('[name=amount]').input_value() == '-1200', form.locator('[name=amount]').input_value()
            assert form.locator('[name=kind]').input_value() == 'expense'
            form.locator('[name=amount]').fill('-1500')
            assert form.locator('[name=amount]').input_value() == '-1500'
            # Esc while amount field focused: recorded as-is (no save, no silent close)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=fundEdit]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=fundEdit]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'fund-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=fundEdit]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=fundEdit]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        screen, balance2 = fund_screen(page)
        assert balance2 == balance and '1,200' in screen and '1,500' not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and '1,200' in screen and '1,500' not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} medical expense NT$1,200 edit to 1,500 Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), amount change not saved, record/balance kept, storage byte-identical, unchanged after reload; FINDING Esc while amount field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr174():
    """PR #174 fund-edit-outside-cancel (head 9d04f670). QA: fund deposit edit - outside/backdrop click cancel x2 (item 98).

Distinct from PR #158/item 82 (medical expense NT$1,200 edit Esc-cancel),
PR #171/item 95 (observation edit backdrop x2), PR #172/item 96
(health edit backdrop x2), PR #173/item 97 (diary edit backdrop x2)
and PR #56 (fund edit-cancel via close button): here a fund deposit
NT$2,000 (kind=deposit, original note) is edited via
form[data-form=fundEdit] (in sheetHasUnsavedChanges whitelist),
amount changed to NT$2,500, then the backdrop outside the sheet is
clicked twice in a row, recording honestly whether each outside
click closes the sheet or shows the unsaved-changes discard warning.
Changed amount must never be saved; round repeated a second time.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr174')
    RESULTS = []
    CLOCK = '2026-12-23T15:00:00+08:00'
    NOTE = 'QA原始備註基金編輯點外取消'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundDeposit]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('2000')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'deposit' and rec['amount_minor'] == 200000, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '2,000' in screen, screen[:1000]

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editFund]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=fundEdit]')
            assert form.count() == 1, 'fund edit form expected'
            assert form.locator('[name=amount]').input_value() == '2000', form.locator('[name=amount]').input_value()
            assert form.locator('[name=kind]').input_value() == 'deposit'
            form.locator('[name=amount]').fill('2500')
            assert form.locator('[name=amount]').input_value() == '2500'
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=fundEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig, 'amount change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=fundEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'fund-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=fundEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=fundEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen, balance2 = fund_screen(page)
        assert balance2 == balance and '2,000' in screen and '2,500' not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and '2,000' in screen and '2,500' not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} fund deposit NT$2,000 edit to 2,500 outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, amount change not saved, record/balance kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr190():
    """PR #190 fund-delete-outside-retry-cancel (head bb345d1d). QA: fund delete outside/backdrop retry cancel.
Distinct from fund delete-outside (PR #144, medical expense NT$1,200,
tap modal title twice with re-arm between), fund delete confirm-cancel
(PR #115, deposit NT$500), fund delete Esc-cancel: here a deposit
NT$3,500 (kind=deposit, note 'QA原始備註基金刪除點外二次取消') armed
two-tap delete confirm (data-action=recordDelete
data-table=fund_transactions inside fundEdit sheet) receives TWO
backdrop/outside clicks in a row per round; the edit sheet is then
closed/reopened and the double outside click is repeated (retry
round). Each outside click's effect (sheet open? still armed?) is
recorded honestly; record/balance must be kept and localStorage
byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr190')
    RESULTS = []
    NOTE = 'QA原始備註基金刪除點外二次取消'



    def sheet_state(page):
        form = page.locator('form[data-form=fundEdit]')
        if form.count() == 0:
            return (False, None)
        btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
        armed = btn.count() == 1 and btn.get_attribute('data-confirm') == '1'
        return (True, armed)

    def assert_retained(page, orig, store_before, where):
        assert page.evaluate("meta.state.fund_transactions.length") == 1, where
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig, where
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed {where}'

    def open_edit_and_arm(page, width, screenshot=False):
        page.locator('[data-action=editFund]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=recordDelete][data-table=fund_transactions]')
        assert btn.count() == 1, 'recordDelete button expected in fundEdit sheet'
        assert btn.get_attribute('data-confirm') is None, 'must start disarmed'
        assert '刪除這筆紀錄' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if screenshot:
            page.screenshot(path=str(HERE / 'evidence' / f'fund-delete-outside-retry-cancel-{width}.png'))
        return btn

    def close_sheet(page):
        if page.locator('form[data-form=fundEdit]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=fundEdit]').count() == 0

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:24:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金刪除點外二次')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundDeposit]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('3500')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'deposit' and rec['amount_minor'] == 350000, orig
        assert NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '3,500' in balance and NOTE in screen, (balance, screen[:1000])
        rounds = []
        for rnd in (1, 2):
            open_edit_and_arm(page, width, screenshot=(rnd == 1))
            outcomes = []
            for click in (1, 2):
                open_now, _ = sheet_state(page)
                if not open_now:
                    outcomes.append('already-closed')
                    continue
                box = page.locator('.modal').first.bounding_box()
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(250)
                outcomes.append(sheet_state(page))
                assert_retained(page, orig, store_before, f'round{rnd}-outside{click}')
            rounds.append(outcomes)
            close_sheet(page)
            screen, balance2 = fund_screen(page)
            assert balance2 == balance and NOTE in screen, (balance2, screen[:1000])
            assert_retained(page, orig, store_before, f'round{rnd}-closed')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T16:24:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and NOTE in screen, (balance3, screen[:1000])
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for r in rounds for o in r]
        if all(o == (True, False) or o == 'already-closed' for o in flat):
            finding = '; backdrop/outside click disarms the armed delete (sheet state per click recorded above)'
        elif any(o == (True, True) for o in flat):
            finding = '; FINDING backdrop/outside click does NOT disarm armed delete in at least one click (record kept, sheet closed/reopened for retry round)'
        else:
            finding = '; backdrop/outside click closes the edit sheet (record kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} fund deposit NT$3,500 delete armed, outside/backdrop x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, record/balance kept, storage byte-identical, present after reload; balance {balance.strip()}{finding}')
        print(RESULTS[-1])
    return run

def pr204():
    """PR #204 fund-edit-outside-retry-cancel (head 7b3ffed1). QA: fund deposit edit - outside/backdrop retry cancel (item 128).

Distinct from item 98/PR #174 fund edit outside x2 (same amount both
rounds) and fund edit Esc-cancel: here a fund deposit NT$3,000 is
edited via form[data-form=fundEdit], amount changed to NT$3,500,
backdrop outside the sheet clicked twice; the sheet is then closed
(discard path), edit reopened (amount must be back to 3,000),
changed again to NT$3,800, and backdrop clicked twice again
(retry round), recording honestly whether each outside click
closes the sheet or shows the unsaved-changes discard warning.
Changed amounts must never be saved.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr204')
    RESULTS = []
    CLOCK = '2026-12-23T17:50:00+08:00'
    NOTE = 'QA原始備註基金編輯點外二次取消'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA基金編輯點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.evaluate("meta.tab='fund';render()")
        page.wait_for_timeout(200)
        page.locator('[data-action=fundDeposit]').first.click()
        form = page.locator('form[data-form=fund]')
        form.locator('[name=amount]').fill('3000')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit], button:not([type=button])').last.click()
        page.wait_for_function('meta.state.fund_transactions.length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        rec = json.loads(orig)
        assert rec['kind'] == 'deposit' and rec['amount_minor'] == 300000, orig
        store_before = page.evaluate("JSON.stringify(__store)")
        screen, balance = fund_screen(page)
        assert '3,000' in screen, screen[:1000]

        all_outcomes = []
        for attempt, changed in ((1, '3500'), (2, '3800')):
            page.locator('[data-action=editFund]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=fundEdit]')
            assert form.count() == 1, 'fund edit form expected'
            assert form.locator('[name=amount]').input_value() == '3000', 'reopened edit must show original amount, previous change unsaved: '+form.locator('[name=amount]').input_value()
            assert form.locator('[name=kind]').input_value() == 'deposit'
            form.locator('[name=amount]').fill(changed)
            assert form.locator('[name=amount]').input_value() == changed
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=fundEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig, 'amount change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=fundEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'fund-edit-outside-retry-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=fundEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=fundEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.fund_transactions[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen, balance2 = fund_screen(page)
        assert balance2 == balance and '3,000' in screen and '3,500' not in screen and '3,800' not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && meta.state.fund_transactions.length===1')
        reloaded = page.evaluate("JSON.stringify(meta.state.fund_transactions[0])")
        assert reloaded == orig, f'record missing/changed after reload: {reloaded} vs {orig}'
        screen, balance3 = fund_screen(page)
        assert balance3 == balance and '3,000' in screen and '3,500' not in screen and '3,800' not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} fund deposit NT$3,000 edit to 3,500 backdrop x2, close+reopen edit (amount reset 3,000) edit to 3,800 backdrop x2 retry outcomes(closed,warning)={all_outcomes}, amount change not saved, record/balance kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(115, 'fund-delete-confirm-cancel', pr115), (130, 'fund-delete-esc-cancel', pr130), (144, 'fund-delete-outside-cancel', pr144), (158, 'fund-edit-esc-cancel', pr158), (174, 'fund-edit-outside-cancel', pr174), (190, 'fund-delete-outside-retry-cancel', pr190), (204, 'fund-edit-outside-retry-cancel', pr204)]
