"""QA cancel scenarios: diary (#114, #129, #143, #157, #173, #189, #203). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr114():
    """PR #114 diary-delete-confirm-cancel (head affe8d8d). QA: diary delete-confirm cancel paths keep the entry.
Distinct from qa-aries-diary-delete-cancel (PR #71, Esc path): here the armed
two-tap confirm state (data-action=diaryDelete inside the diaryEdit sheet,
'再按一次確認刪除日記（照片保留）', data-confirm=1, .pd-armed) is cancelled by
(1) the 5 s auto-cancel timer and (2) tapping elsewhere in the sheet.
Both must disarm, restore the original label, keep the entry and
localStorage byte-identical, and the entry must survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr114')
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
        page.clock.install(time='2026-12-23T10:10:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('happy')
        form.locator('[name=note]').fill('QA確認取消不刪除日記')
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'happy' and 'QA確認取消不刪除日記' in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert 'QA確認取消不刪除日記' in diary_screen(page)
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
        page.screenshot(path=str(HERE / 'evidence' / f'diary-delete-confirm-cancel-{width}.png'))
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
        # entry + storage untouched by both cancel paths
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after tap-elsewhere cancel'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert 'QA確認取消不刪除日記' in diary_screen(page)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T10:10:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert 'QA確認取消不刪除日記' in diary_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} diary delete-confirm armed, cancelled by 5s auto-cancel and tap-elsewhere; entry kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr129():
    """PR #129 diary-delete-esc-cancel (head 7501725c). QA: diary delete Esc-cancel twice keeps the entry.
Distinct from qa-aries-diary-delete-cancel (PR #71): this uses a low-mood
diary entry (mood=other, note 'QA心情低落Esc取消不刪除日記'; baseline mood
options are happy/calm/playful/tired/other, no dedicated low/sad value) and
cancels the armed two-tap delete confirm (data-action=diaryDelete inside
the diaryEdit sheet, '再按一次確認刪除日記（照片保留）', data-confirm=1,
.pd-armed) with Escape twice (arm -> Esc -> re-arm -> Esc).
Both must disarm, restore the original label, keep the entry and
localStorage byte-identical, and the entry must survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr129')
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
        page.clock.install(time='2026-12-23T11:20:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('other')
        form.locator('[name=note]').fill('QA心情低落Esc取消不刪除日記')
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'other' and 'QA心情低落Esc取消不刪除日記' in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert 'QA心情低落Esc取消不刪除日記' in diary_screen(page)
        page.locator('[data-action=editDiary]').first.click()
        page.wait_for_timeout(200)
        btn = page.locator('[data-action=diaryDelete]')
        assert btn.count() == 1, 'diaryDelete button expected in diaryEdit sheet'
        assert_disarmed(btn)
        btn.scroll_into_view_if_needed()
        # Esc cancel #1
        btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        page.screenshot(path=str(HERE / 'evidence' / f'diary-delete-esc-cancel-{width}.png'))
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc #1'
        # Esc cancel #2 (re-arm)
        btn.click(); page.wait_for_timeout(200); assert_armed(btn)
        page.keyboard.press('Escape'); page.wait_for_timeout(200)
        assert_disarmed(btn)
        assert page.evaluate("(meta.state.diary_entries||[]).length") == 1
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert page.evaluate("JSON.stringify(__store)") == store_before, 'storage changed after Esc #2'
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(300)
        assert 'QA心情低落Esc取消不刪除日記' in diary_screen(page)
        assert page.evaluate("JSON.stringify(__store)") == store_before
        store = json.loads(store_before)
        page.close()
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.install(time='2026-12-23T11:20:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert 'QA心情低落Esc取消不刪除日記' in diary_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} low-mood diary delete armed, cancelled by Escape twice; entry kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr143():
    """PR #143 diary-delete-outside-cancel (head e6c9b40c). QA: happy diary delete tap-outside cancel twice keeps the entry.
Distinct from qa-aries-diary-delete-confirm-cancel (PR #114, 5s auto-cancel
+ one tap-elsewhere) and qa-aries-diary-delete-esc-cancel (mood=other,
Esc x2): here a happy diary (mood=happy, note 'QA開心點外取消不刪除日記')
armed two-tap confirm (data-action=diaryDelete inside diaryEdit sheet) is
cancelled by tapping elsewhere twice (arm -> tap modal title -> re-arm ->
tap elsewhere again). Both must disarm, restore label, keep entry and
localStorage byte-identical, survive reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr143')
    RESULTS = []
    NOTE = 'QA開心點外取消不刪除日記'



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
        page.clock.install(time='2026-12-23T12:22:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('happy')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'happy' and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert NOTE in diary_screen(page)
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
                page.screenshot(path=str(HERE / 'evidence' / f'diary-delete-outside-cancel-{width}.png'))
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
        page.clock.install(time='2026-12-23T12:22:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page, store)
        page.wait_for_function('meta.state.pets.length===1 && (meta.state.diary_entries||[]).length===1')
        assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
        assert NOTE in diary_screen(page)
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} happy diary delete armed, cancelled by tap-outside x2; entry kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr157():
    """PR #157 diary-edit-esc-cancel (head f5b96508). QA: diary (mood) entry edit - Esc cancel twice, note change not saved (item 81).

Diary edit uses form[data-form=diaryEdit], which is in the
sheetHasUnsavedChanges whitelist: changing the note then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING: Esc while
the note field is focused shows no warning (focused-Esc warning=0,
form stays, nothing saved); blur+Esc is required, same as items 79/80. Distinct
from PR #59 diary edit-cancel via close button, PR #129 diary delete
Esc x2 (mood=other) and PR #143 diary delete outside-cancel
(mood=happy): here a happy-mood diary entry (note
QA原始備註心情日記編輯Esc取消) is edited to QA不應儲存的日記備註修改
and cancelled with Escape twice (edit -> change note -> Esc ->
warning -> Esc again, warning kept -> discardDraft; then reopen and
repeat). The changed note must never be saved: entry and
localStorage byte-identical, present unchanged after a same-storage
reload. Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr157')
    RESULTS = []
    CLOCK = '2026-12-23T13:30:00+08:00'
    ORIG_NOTE = 'QA原始備註心情日記編輯Esc取消'
    NEW_NOTE = 'QA不應儲存的日記備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('happy')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'happy' and ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert ORIG_NOTE in diary_screen(page)

        for attempt in (1, 2):
            page.locator('[data-action=editDiary]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=diaryEdit]')
            assert form.count() == 1, 'diary edit form expected'
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert NEW_NOTE in form.locator('[name=note]').input_value()
            # Esc while note field focused: recorded as-is (no save, no silent close)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=diaryEdit]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert page.evaluate("JSON.stringify(meta.state.diary_entries[0])") == orig
            # blur, then Esc: unsaved-changes warning, not saved, not closed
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
                page.screenshot(path=str(HERE / 'evidence' / f'diary-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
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
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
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
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} happy diary note edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), note change not saved, entry kept, storage byte-identical, unchanged after reload; FINDING Esc while note field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr173():
    """PR #173 diary-edit-outside-cancel (head 8d6534d4). QA: diary entry edit - outside/backdrop click cancel x2 (item 97).

Distinct from PR #157/item 81 (happy diary edit Esc-cancel),
PR #171/item 95 (stool observation edit backdrop x2),
PR #172/item 96 (weight health edit backdrop x2) and PR #59
(diary edit-cancel via close button): here a calm-mood diary entry
(original note) is edited via form[data-form=diaryEdit] (in
sheetHasUnsavedChanges whitelist), its note changed, then the
backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed note must never be saved;
round repeated a second time. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr173')
    RESULTS = []
    CLOCK = '2026-12-23T14:55:00+08:00'
    ORIG_NOTE = 'QA原始備註日記編輯點外取消'
    NEW_NOTE = 'QA不應儲存的日記點外備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('calm')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'calm' and ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert ORIG_NOTE in diary_screen(page)

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editDiary]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=diaryEdit]')
            assert form.count() == 1, 'diary edit form expected'
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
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
                page.screenshot(path=str(HERE / 'evidence' / f'diary-edit-outside-cancel-{width}.png'))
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
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} calm diary edit note change outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, note change not saved, entry kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr189():
    """PR #189 diary-delete-outside-retry-cancel (head f538a7d8). QA: diary delete outside/backdrop retry cancel.
Distinct from diary delete-outside (happy, tap modal title
twice with re-arm between), diary delete confirm-cancel,
diary delete Esc x2: here a calm diary (mood=calm, note
'QA原始備註日記刪除點外二次取消') armed two-tap delete confirm
(data-action=diaryDelete inside diaryEdit sheet) receives TWO
backdrop/outside clicks in a row per round; the edit sheet is then
closed/reopened and the double outside click is repeated (retry
round). Each outside click's effect (sheet open? still armed?) is
recorded honestly; the entry must be kept and localStorage
byte-identical, surviving reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr189')
    RESULTS = []
    NOTE = 'QA原始備註日記刪除點外二次取消'



    def sheet_state(page):
        form = page.locator('form[data-form=diaryEdit]')
        if form.count() == 0:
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
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_timeout(200)
        assert btn.get_attribute('data-confirm') == '1', 'delete must be armed'
        assert '再按一次確認刪除日記' in btn.inner_text(), btn.inner_text()
        assert 'pd-armed' in (btn.get_attribute('class') or '')
        if screenshot:
            page.screenshot(path=str(HERE / 'evidence' / f'diary-delete-outside-retry-cancel-{width}.png'))
        return btn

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
        page.clock.install(time='2026-12-23T16:19:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記刪除點外二次')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('calm')
        form.locator('[name=note]').fill(NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'calm' and NOTE in rec.get('note', ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert NOTE in diary_screen(page)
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
                # Click well above the bottom sheet, on the backdrop itself.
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
        page.clock.install(time='2026-12-23T16:19:00+08:00')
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
            finding = '; backdrop/outside click disarms the armed delete (sheet state per click recorded above)'
        elif any(o == (True, True) for o in flat):
            finding = '; FINDING backdrop/outside click does NOT disarm armed delete in at least one click (entry kept, sheet closed/reopened for retry round)'
        else:
            finding = '; backdrop/outside click closes the edit sheet (entry kept, reopened for retry round)'
        RESULTS.append(f'PASS width={width} calm diary delete armed, outside/backdrop x2 per round, reopened retry round, (sheet_open,armed) per round={rounds}, entry kept, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

def pr203():
    """PR #203 diary-edit-outside-retry-cancel (head b4956eee). QA: diary entry edit - outside/backdrop click x2, close/reopen retry x2 (item 127).

Distinct from item 97/PR #173 (calm diary edit backdrop x2 x2rounds),
item 81/PR #157 (diary edit Esc-cancel) and items 125-126
(observation/health edit outside-retry): here a playful-mood diary
entry is edited via form[data-form=diaryEdit] (in
sheetHasUnsavedChanges whitelist), its note changed, backdrop
clicked twice, then the sheet is explicitly closed (blur+Esc+
discardDraft if warning), edit reopened, note changed again and
backdrop clicked twice again (retry round), recording honestly
whether each outside click closes the sheet or shows the discard
warning. Changed note must never be saved. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr203')
    RESULTS = []
    CLOCK = '2026-12-23T17:42:00+08:00'
    ORIG_NOTE = 'QA原始備註日記編輯點外二次取消'
    NEW_NOTE = 'QA不應儲存的日記點外二次備註修改'



    def run(pw, width):
        browser = launch(pw)
        page = browser.new_page(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA日記編輯點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        diary_screen(page)
        page.locator('[data-action=addDiary]').first.click()
        form = page.locator('form[data-form=diary]')
        form.locator('[name=mood]').select_option('playful')
        form.locator('[name=note]').fill(ORIG_NOTE)
        form.locator('button[type=submit]').click()
        page.wait_for_function('(meta.state.diary_entries||[]).length===1')
        page.wait_for_timeout(300)
        orig = page.evaluate("JSON.stringify(meta.state.diary_entries[0])")
        rec = json.loads(orig)
        assert rec.get('mood') == 'playful' and ORIG_NOTE in (rec.get('note') or ''), orig
        store_before = page.evaluate("JSON.stringify(__store)")
        assert ORIG_NOTE in diary_screen(page)

        all_outcomes = []
        for attempt in (1, 2):
            page.locator('[data-action=editDiary]').first.click()
            page.wait_for_timeout(200)
            form = page.locator('form[data-form=diaryEdit]')
            assert form.count() == 1, 'diary edit form expected'
            assert ORIG_NOTE in form.locator('[name=note]').input_value()
            form.locator('[name=note]').fill(NEW_NOTE)
            assert form.locator('[name=note]').input_value() == NEW_NOTE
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
                page.screenshot(path=str(HERE / 'evidence' / f'diary-edit-outside-retry-cancel-{width}.png'))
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
        assert ORIG_NOTE in screen and NEW_NOTE not in screen, screen[:1000]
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
        RESULTS.append(f'PASS width={width} playful diary edit note change outside/backdrop click x2, close/reopen retry backdrop x2 outcomes(closed,warning)={all_outcomes}, note change not saved, entry kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(114, 'diary-delete-confirm-cancel', pr114), (129, 'diary-delete-esc-cancel', pr129), (143, 'diary-delete-outside-cancel', pr143), (157, 'diary-edit-esc-cancel', pr157), (173, 'diary-edit-outside-cancel', pr173), (189, 'diary-delete-outside-retry-cancel', pr189), (203, 'diary-edit-outside-retry-cancel', pr203)]
