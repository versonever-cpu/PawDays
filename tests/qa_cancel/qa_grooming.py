"""QA cancel scenarios: grooming (#103, #122, #136, #150, #165, #181, #196). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr103():
    """PR #103 grooming-delete-cancel (head dfe995c0). QA: grooming/bath record delete-cancel keeps the record.
Grooming shares diary form (groomingMenu->groomingDiary, note prefix
'美容／護理｜洗澡'), stored as diary_entries. Delete is two-tap arm
(data-action=diaryDelete inside diaryEdit sheet), no confirm dialog:
first tap arms ('再按一次確認刪除日記（照片保留）', data-confirm=1,
.pd-armed); Esc cancels/disarm, record+localStorage byte-identical,
present after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr103')
    RESULTS = []



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:12:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA美容刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="洗澡"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜洗澡' in form.locator('[name=note]').input_value()
        form.locator('[name=occurred_on]').fill('2026-12-20')
        form.locator('[name=note]').fill('美容／護理｜洗澡\nQA原始洗澡不刪除')
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('occurred_on') == '2026-12-20' and 'QA原始洗澡不刪除' in rec.get('note',''), orig
        screen = diary_screen(page)
        assert 'QA原始洗澡不刪除' in screen, screen[:1000]
        store_before = page.evaluate("JSON.stringify(__store)")
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=diaryDelete]')
        assert btn.count() == 1, 'diaryDelete button expected in edit sheet'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
        assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        _sb,_sa=json.loads(store_before),json.loads(page.evaluate("JSON.stringify(__store)")); assert _sa==_sb, 'storage changed: '+str({k:(_sb.get(k),_sa.get(k)) for k in set(_sb)|set(_sa) if _sb.get(k)!=_sa.get(k)})[:1500]
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        screen = diary_screen(page)
        assert 'QA原始洗澡不刪除' in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        # scroll record into view for screenshot evidence
        page.evaluate("(()=>{const els=[...document.querySelectorAll('#screen *')];const el=els.find(e=>e.children.length===0&&e.textContent.includes('QA原始洗澡不刪除'));if(el)el.scrollIntoView({block:'center'})})()")
        page.wait_for_timeout(200)
        page.screenshot(path=str(HERE / 'evidence' / f'grooming-delete-cancel-{width}.png'))
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:12:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        screen = diary_screen(page)
        assert 'QA原始洗澡不刪除' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} grooming/bath 2026-12-20 delete armed then Esc-cancelled; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr122():
    """PR #122 grooming-delete-confirm-cancel (head b32b368e). QA: grooming/bath delete-confirm cancel paths keep the record.
Distinct from qa-aries-grooming-delete-cancel (PR #103, Esc path): here the
armed two-tap confirm state (data-action=diaryDelete inside the diaryEdit
sheet, '再按一次確認刪除日記（照片保留）', data-confirm=1, .pd-armed) is
cancelled by (1) the 5 s auto-cancel timer and (2) tapping elsewhere in the
sheet. Grooming shares the diary form (groomingMenu->groomingDiary, note
prefix '美容／護理｜洗澡'), stored as diary_entries. Both cancel paths must
disarm, restore the original label, keep the record and localStorage
byte-identical, and the record must survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr122')
    RESULTS = []



    def assert_armed(btn):
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def assert_disarmed(btn):
        assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:46:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA美容確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="洗澡"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜洗澡' in form.locator('[name=note]').input_value()
        form.locator('[name=occurred_on]').fill('2026-12-20')
        form.locator('[name=note]').fill('美容／護理｜洗澡\nQA確認取消不刪除洗澡')
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('occurred_on') == '2026-12-20' and 'QA確認取消不刪除洗澡' in rec.get('note', ''), orig
        assert 'QA確認取消不刪除洗澡' in diary_screen(page)
        store_before = page.evaluate("JSON.stringify(__store)")
        # open edit sheet, arm delete confirm (force-assert), screenshot armed state
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=diaryDelete]')
        assert btn.count() == 1, 'diaryDelete button expected in diaryEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'grooming-delete-confirm-cancel-{width}.png'))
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
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert 'QA確認取消不刪除洗澡' in diary_screen(page)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:46:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert 'QA確認取消不刪除洗澡' in diary_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} grooming/bath 2026-12-20 delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr136():
    """PR #136 grooming-delete-esc-cancel (head 80e729ff). QA: grooming haircut record delete Esc-cancel x2 keeps the record.
Grooming shares diary form (groomingMenu->groomingDiary, note prefix
'美容／護理｜梳毛'), stored as diary_entries. Delete is two-tap arm
(data-action=diaryDelete inside diaryEdit sheet), no confirm dialog:
first tap arms ('再按一次確認刪除日記（照片保留）', data-confirm=1,
.pd-armed); Esc cancels/disarm, record+localStorage byte-identical,
present after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr136')
    RESULTS = []



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:12:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA剪毛美容刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="梳毛"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜梳毛' in form.locator('[name=note]').input_value()
        form.locator('[name=occurred_on]').fill('2026-12-21')
        form.locator('[name=note]').fill('美容／護理｜梳毛\nQA剪毛美容Esc取消不刪除')
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('occurred_on') == '2026-12-21' and 'QA剪毛美容Esc取消不刪除' in rec.get('note',''), orig
        screen = diary_screen(page)
        assert 'QA剪毛美容Esc取消不刪除' in screen, screen[:1000]
        store_before = page.evaluate("JSON.stringify(__store)")
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=diaryDelete]')
        assert btn.count() == 1, 'diaryDelete button expected in edit sheet'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed after first tap'
        assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None, 'Esc must disarm delete'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        # second time: re-arm, screenshot armed state, Esc again
        btn.click(); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1' and '再按一次確認刪除日記' in btn.inner_text() and 'pd-armed' in (btn.get_attribute('class') or '')
        page.screenshot(path=str(HERE / 'evidence' / f'grooming-delete-esc-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') is None and '刪除這篇日記' in btn.inner_text() and 'pd-armed' not in (btn.get_attribute('class') or '')
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        _sb,_sa=json.loads(store_before),json.loads(page.evaluate("JSON.stringify(__store)")); assert _sa==_sb, 'storage changed: '+str({k:(_sb.get(k),_sa.get(k)) for k in set(_sb)|set(_sa) if _sb.get(k)!=_sa.get(k)})[:1500]
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        screen = diary_screen(page)
        assert 'QA剪毛美容Esc取消不刪除' in screen, screen[:1000]
        assert page.evaluate("JSON.stringify(__store)") == store_before
        # scroll record into view for screenshot evidence
        page.evaluate("(()=>{const els=[...document.querySelectorAll('#screen *')];const el=els.find(e=>e.children.length===0&&e.textContent.includes('QA剪毛美容Esc取消不刪除'));if(el)el.scrollIntoView({block:'center'})})()")
        page.wait_for_timeout(200)
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time('2026-12-23T09:12:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        screen = diary_screen(page)
        assert 'QA剪毛美容Esc取消不刪除' in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} grooming haircut 2026-12-21 delete armed then Esc-cancelled twice; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr150():
    """PR #150 grooming-delete-outside-cancel (head 974f8ddf). QA: nail-trim grooming diary delete tap-outside cancel x2 keeps record.
Distinct from qa-aries-grooming-delete-cancel (PR #103, bath Esc),
qa-aries-grooming-delete-confirm-cancel (PR #122, 5s auto-cancel + one
tap-elsewhere) and qa-aries-grooming-delete-esc-cancel (PR #136, combing
Esc x2): here a nail-trim grooming entry (groomingMenu->groomingDiary
剪指甲, note prefix '美容／護理｜剪指甲', stored as diary_entries)
armed two-tap confirm (data-action=diaryDelete inside diaryEdit sheet)
is cancelled by tapping elsewhere twice (arm -> tap modal title ->
re-arm -> tap elsewhere again). Both must disarm, restore label, keep
record and localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr150')
    RESULTS = []
    NOTE = 'QA剪指甲美容點外取消不刪除'



    def assert_armed(btn):
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def assert_disarmed(btn):
        assert btn.get_attribute('data-confirm') is None, 'delete must be disarmed'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' not in (btn.get_attribute('class') or ''), btn.get_attribute('class')

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:54:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA剪指甲美容點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="剪指甲"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜剪指甲' in form.locator('[name=note]').input_value()
        form.locator('[name=occurred_on]').fill('2026-12-22')
        form.locator('[name=note]').fill('美容／護理｜剪指甲\n' + NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('occurred_on') == '2026-12-22' and NOTE in rec.get('note', ''), orig
        assert NOTE in diary_screen(page)
        store_before = page.evaluate("JSON.stringify(__store)")
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=diaryDelete]')
        assert btn.count() == 1, 'diaryDelete button expected in diaryEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        for i in (1, 2):
            btn.click()
            page.wait_for_timeout(200)
            assert_armed(btn)
            if i == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'grooming-delete-outside-cancel-{width}.png'))
            page.locator('.modal .modal-top h3').first.click()
            page.wait_for_timeout(200)
            assert_disarmed(btn)
            assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed after outside-cancel {i}'
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert NOTE in diary_screen(page)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T12:54:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert NOTE in diary_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} nail-trim grooming diary 2026-12-22 delete armed, cancelled by tap-outside x2; record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr165():
    """PR #165 grooming-edit-esc-cancel (head e9c94191). QA: grooming diary edit - Esc cancel twice, note change not saved (item 89).

Grooming is diary-backed: groomingMenu->groomingDiary 刷牙 creates a
diary_entries record (note prefix '美容／護理｜刷牙'); editing uses
form[data-form=diaryEdit], in the sheetHasUnsavedChanges whitelist.
Changing the note then Escape routes through requestModalClose and
shows the unsaved-changes warning ('還有未儲存的修改' / keepDraft
'繼續編輯' / discardDraft '放棄修改'). FINDING recorded as-is: Esc
while the note field is focused shows no warning (form stays, nothing
saved); blur+Esc is required, same as items 79-87. Distinct from
PR #70 grooming edit-cancel via close, PR #136 grooming delete Esc x2
(combing) and PR #150 grooming delete outside-cancel (nail trim):
here a toothbrushing grooming entry (note
美容／護理｜刷牙 QA原始備註美容編輯Esc取消) is edited to
QA不應儲存的美容備註修改 and cancelled with Escape twice (edit ->
change note -> Esc -> warning -> Esc again, warning kept ->
discardDraft; then reopen and repeat). Changed note never saved:
entry and localStorage byte-identical, unchanged after same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr165')
    RESULTS = []
    CLOCK = '2026-12-23T14:13:00+08:00'
    ORIG_NOTE = '美容／護理｜刷牙\nQA原始備註美容編輯Esc取消'
    NEW_NOTE = '美容／護理｜刷牙\nQA不應儲存的美容備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA美容編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="刷牙"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜刷牙' in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert 'QA原始備註美容編輯Esc取消' in (rec.get('note') or ''), orig
        assert 'QA原始備註美容編輯Esc取消' in diary_screen(page)
        page.wait_for_timeout(500)
        store_before = page.evaluate("JSON.stringify(__store)")

        for attempt in (1, 2):
            page.locator('[data-action=editDiary]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=diaryEdit]')
            assert form.count() == 1, 'diary edit form expected'
            assert 'QA原始備註美容編輯Esc取消' in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert 'QA不應儲存的美容備註修改' in form.locator('[name=note]').input_value()
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=diaryEdit]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=diaryEdit]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-esc-cancel-{width}.png'))
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=diaryEdit]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=diaryEdit]').count() == 0, 'discardDraft should close edit sheet'
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit Esc-cancel'

        screen = diary_screen(page)
        assert 'QA原始備註美容編輯Esc取消' in screen and 'QA不應儲存的美容備註修改' not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        assert reloaded == orig, f'entry missing/changed after reload: {reloaded} vs {orig}'
        screen = diary_screen(page)
        assert 'QA原始備註美容編輯Esc取消' in screen and 'QA不應儲存的美容備註修改' not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} toothbrushing grooming diary note edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), note change not saved, entry kept, storage byte-identical, unchanged after reload; FINDING Esc while note field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr181():
    """PR #181 grooming-edit-outside-cancel (head 942d548f). QA: grooming diary edit - outside/backdrop click cancel x2 (item 105).

Grooming is diary-backed: groomingMenu->groomingDiary 洗澡 creates a
diary_entries record (note prefix '美容／護理｜洗澡'); editing uses
form[data-form=diaryEdit], in the sheetHasUnsavedChanges whitelist.
Distinct from PR #165/item 89 (toothbrushing grooming edit Esc-cancel),
PR #171-#180 (observation/health/diary/fund/medication/routine/custom
tracker/vaccine/deworm/food edit backdrop x2), PR #70 (grooming
edit-cancel via close) and PR #150 (nail-trim grooming delete outside
cancel): here a bath grooming entry is edited, its note changed, then
the backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed note must never be saved;
round repeated a second time. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr181')
    RESULTS = []
    CLOCK = '2026-12-23T15:35:00+08:00'
    ORIG_NOTE = '美容／護理｜洗澡\nQA原始備註美容編輯點外取消'
    NEW_NOTE = '美容／護理｜洗澡\nQA不應儲存的美容點外備註修改'
    ORIG_TAG = 'QA原始備註美容編輯點外取消'
    NEW_TAG = 'QA不應儲存的美容點外備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA美容編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="洗澡"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜洗澡' in form.locator('[name=note]').input_value()
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert ORIG_TAG in (rec.get('note') or ''), orig
        assert ORIG_TAG in diary_screen(page)
        page.wait_for_timeout(500)
        store_before = page.evaluate("JSON.stringify(__store)")

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editDiary]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=diaryEdit]')
            assert form.count() == 1, 'diary edit form expected'
            assert ORIG_TAG in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert NEW_TAG in form.locator('[name=note]').input_value()
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=diaryEdit]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig, 'note change saved by outside click'
                assert page.evaluate("JSON.stringify(__store)") == store_before
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=diaryEdit]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'grooming-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
            elif page.locator('form[data-form=diaryEdit]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(300)
            assert page.locator('form[data-form=diaryEdit]').count() == 0, 'edit sheet should be closed at round end'
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
            assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after edit outside-cancel'

        screen = diary_screen(page)
        assert ORIG_TAG in screen and NEW_TAG not in screen, screen[:1000]
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function("meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1")
        reloaded = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        assert reloaded == orig, f'entry missing/changed after reload: {reloaded} vs {orig}'
        screen = diary_screen(page)
        assert ORIG_TAG in screen and NEW_TAG not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} bath grooming diary edit note change outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, entry kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr196():
    """PR #196 grooming-delete-outside-retry-cancel (head e2427031). QA item 120: grooming delete outside/backdrop retry cancel.
Distinct from grooming delete-outside (nail trim, tap modal title twice
with re-arm between), grooming delete confirm-cancel and Esc-cancel,
and items 111-119 delete-outside-retry: here a toothbrushing grooming
entry (groomingMenu->groomingDiary 刷牙, note prefix '美容／護理｜刷牙',
stored as diary_entries) armed two-tap delete confirm
(data-action=diaryDelete inside diaryEdit sheet) receives TWO
backdrop/outside clicks in a row per round; the edit sheet is then
closed/reopened, re-armed, and the double outside click is repeated
(retry round). Each outside click's effect (sheet open? still armed?)
is recorded honestly; record must be kept and localStorage
byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr196')
    RESULTS = []
    NOTE = 'QA刷牙美容刪除點外二次取消'



    def sheet_state(page):
        if page.locator('form[data-form=diaryEdit]').count() == 0:
            return (False, None)
        btn = page.locator('[data-action=diaryDelete]')
        armed = btn.count() == 1 and btn.get_attribute('data-confirm') == '1'
        return (True, armed)

    def assert_retained(page, orig, store_before, where):
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1, where
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig, where
        assert page.evaluate("JSON.stringify(__store)") == store_before, f'storage changed {where}'

    def open_edit_and_arm(page, width, screenshot=False):
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=diaryDelete]')
        assert btn.count() == 1, 'diaryDelete button expected in diaryEdit sheet'
        assert btn.get_attribute('data-confirm') is None, 'must start disarmed'
        assert '刪除這篇日記' in btn.inner_text(), btn.inner_text()
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if screenshot:
            page.screenshot(path=str(HERE / 'evidence' / f'grooming-delete-outside-retry-cancel-{width}.png'))

    def close_sheet(page):
        if page.locator('form[data-form=diaryEdit]').count():
            page.locator('.modal [data-action=close]').first.click()
            page.wait_for_timeout(300)
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(300)
        assert page.locator('form[data-form=diaryEdit]').count() == 0

    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T17:05:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA刷牙美容刪除點外二次')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        page.wait_for_timeout(300)
        page.evaluate("handleAction('groomingMenu')")
        page.wait_for_timeout(200)
        page.locator('[data-action=groomingDiary][data-id="刷牙"]').first.click()
        page.wait_for_timeout(200)
        form = page.locator('form[data-form=diary]')
        assert '美容／護理｜刷牙' in form.locator('[name=note]').input_value()
        form.locator('[name=occurred_on]').fill('2026-12-23')
        form.locator('[name=note]').fill('美容／護理｜刷牙\n' + NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('occurred_on') == '2026-12-23' and NOTE in rec.get('note', ''), orig
        assert NOTE in diary_screen(page)
        store_before = page.evaluate("JSON.stringify(__store)")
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
            assert NOTE in diary_screen(page)
            assert_retained(page, orig, store_before, f'round{rnd}-closed')
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T17:05:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert NOTE in diary_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        flat = [o for r in rounds for o in r]
        if all(o == (True, False) or o == 'already-closed' for o in flat):
            finding = '; backdrop/outside click disarms the armed delete, sheet stays open (state per click recorded above)'
        elif any(o == (True, True) for o in flat):
            finding = '; FINDING backdrop/outside click does NOT disarm armed delete in at least one click (record kept, sheet closed/reopened for retry round)'
        else:
            finding = '; backdrop/outside click closes the edit sheet (record kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} toothbrushing grooming diary 2026-12-23 delete armed, outside/backdrop x2 per round, close/reopen retry round, (sheet_open,armed) per round={rounds}, record kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(103, 'grooming-delete-cancel', pr103), (122, 'grooming-delete-confirm-cancel', pr122), (136, 'grooming-delete-esc-cancel', pr136), (150, 'grooming-delete-outside-cancel', pr150), (165, 'grooming-edit-esc-cancel', pr165), (181, 'grooming-edit-outside-cancel', pr181), (196, 'grooming-delete-outside-retry-cancel', pr196)]
