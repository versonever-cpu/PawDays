"""QA cancel scenarios: custom-tracker (#101, #120, #134, #148, #161, #177, #194). Merged verbatim from their PRs; see tests/qa_cancel/MAPPING.md."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .harness import *

def pr101():
    """PR #101 custom-tracker-delete-cancel (head fd4a8fff). QA: custom tracker delete-cancel keeps data.
Two delete paths, both confirm modals (form[data-form=customState]):
1) record withdraw: history 撤回 (customWithdrawAsk) -> 確認撤回這筆紀錄;
   cancelling (close X, no submit) must keep record not-withdrawn.
2) unused definition drop: edit sheet 刪除這個未使用項目… (customDropDefinition,
   only when no history) -> 確認刪除未使用項目; cancelling must keep definition.
Storage byte-identical, present after reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr101')
    RESULTS = []

    def load(page):
        def route(r):
            url = r.request.url
            if url.endswith('/style.css'):
                r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
            elif url.endswith(('/backup.js', '/config.js')):
                r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
            elif url.endswith('/app.js'):
                r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
            else:
                r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))
        page.route('https://pawdays.test/**', route)
        page.goto('https://pawdays.test/')
        page.wait_for_timeout(500)




    def cancel_confirm(page, confirm_label):
        form = page.locator('form[data-form=customState]'); form.wait_for()
        btn = form.locator('button[type=submit]')
        assert confirm_label in btn.inner_text(), btn.inner_text()
        page.locator('.modal [data-action=close]').first.click()
        page.wait_for_timeout(400)
        assert page.locator('form[data-form=customState]').count() == 0, 'confirm modal should be closed'

    def run(pw, width):
        browser = launch(pw)
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page = ctx.new_page()
        page.clock.set_fixed_time('2026-12-23T09:02:00+08:00')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA追蹤刪除')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        open_manager(page)
        define(page, 'QA原始追蹤', 'ml')
        # record 180 on first tracker
        page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customRecord]')
        form.locator('[name=custom_value]').fill('180')
        form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        text = page.locator('.modal').inner_text()
        assert 'QA原始追蹤' in text and '180' in text, text[:1000]
        # second, unused tracker (no history -> droppable)
        open_manager(page)
        define(page, 'QA未使用追蹤', '次')
        before = snapshot(page)
        # 1) record withdraw-cancel via history
        page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        assert page.locator('[data-action=customWithdrawAsk]').count() == 1
        page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
        assert '撤回這筆紀錄' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
        cancel_confirm(page, '確認撤回這筆紀錄')
        assert snapshot(page) == before, 'storage changed after withdraw-cancel'
        # record still active (not withdrawn) in history
        open_manager(page)
        page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        text = page.locator('.modal').inner_text()
        assert 'QA原始追蹤' in text and '180' in text and '· 已撤回' not in text, text[:1200]  # filter label 顯示已撤回紀錄 excluded
        assert page.locator('[data-action=customWithdrawAsk]').count() == 1
        # 2) unused definition drop-cancel via edit sheet
        open_manager(page)
        # tracker with history must NOT offer drop; unused one must
        page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
        assert page.locator('[data-action=customDropDefinition]').count() == 0, 'tracker with history must not be droppable'
        assert '已有歷史的項目只能停用' in page.locator('.modal').inner_text()
        open_manager(page)
        page.locator('[data-action=customEditDefinition]').nth(1).click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        assert form.locator('[name=custom_name]').input_value() == 'QA未使用追蹤'
        drop = page.locator('[data-action=customDropDefinition]')
        assert drop.count() == 1 and '刪除這個未使用項目' in drop.inner_text()
        drop.click(); page.wait_for_timeout(600)
        assert '刪除未使用項目' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
        cancel_confirm(page, '確認刪除未使用項目')
        assert snapshot(page) == before, 'storage changed after drop-cancel'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert 'QA原始追蹤' in text and 'QA未使用追蹤' in text and '180' in text, text[:1200]
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-delete-cancel-{width}.png'))
        page.close()
        # reload same context (IndexedDB + localStorage persist)
        page = ctx.new_page()
        page.clock.set_fixed_time('2026-12-23T09:02:00+08:00')
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page) == before, 'storage changed after reload'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert 'QA原始追蹤' in text and 'QA未使用追蹤' in text and '180' in text, text[:1200]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} record withdraw-cancel + unused-definition drop-cancel; both trackers/record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr120():
    """PR #120 custom-tracker-delete-confirm-cancel (head 965feaa1). QA: custom tracker delete confirmation - Esc / backdrop paths.

Distinct from PR #101 which cancels both confirmation modals via the
close X. This item verifies the other two dismissal paths on both
delete confirmations (form[data-form=customState]):
  1. record withdraw confirm (customWithdrawAsk, 確認撤回這筆紀錄)
  2. unused-definition drop confirm (customDropDefinition,
     確認刪除未使用項目)
Paths: Esc -> confirmation closes, data retained. Click outside the
modal (backdrop) -> FINDING: backdrop action is a no-op in baseline
(handleAction 'backdrop' returns), so the confirmation stays open and
data is retained; Esc then closes it. Recorded honestly, not asserted
as a cancel. Fake data, guest. Storage byte-identical, unchanged
after same-context reload. Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable in this environment)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr120')
    RESULTS = []
    CLOCK = '2026-12-23T10:37:00+08:00'

    def load(page):
        def route(r):
            url = r.request.url
            if url.endswith('/style.css'):
                r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
            elif url.endswith(('/backup.js', '/config.js')):
                r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
            elif url.endswith('/app.js'):
                r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
            else:
                r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))
        page.route('https://pawdays.test/**', route)
        page.goto('https://pawdays.test/')
        page.wait_for_timeout(500)




    def open_withdraw_confirm(page):
        open_manager(page)
        page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        assert page.locator('[data-action=customWithdrawAsk]').count() == 1
        page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
        form = page.locator('form[data-form=customState]'); form.wait_for()
        assert '撤回這筆紀錄' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
        assert '確認撤回這筆紀錄' in form.locator('button[type=submit]').inner_text()

    def open_drop_confirm(page):
        open_manager(page)
        page.locator('[data-action=customEditDefinition]').nth(1).click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        assert form.locator('[name=custom_name]').input_value() == 'QA確認取消未使用'
        drop = page.locator('[data-action=customDropDefinition]')
        assert drop.count() == 1 and '刪除這個未使用項目' in drop.inner_text()
        drop.click(); page.wait_for_timeout(600)
        form = page.locator('form[data-form=customState]'); form.wait_for()
        assert '刪除未使用項目' in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
        assert '確認刪除未使用項目' in form.locator('button[type=submit]').inner_text()

    def esc_cancel(page, before, label):
        page.keyboard.press('Escape')
        page.wait_for_timeout(400)
        assert page.locator('form[data-form=customState]').count() == 0, f'{label}: Esc should close confirmation'
        assert snapshot(page) == before, f'{label}: storage changed after Esc-cancel'

    def backdrop_noop(page, before, width, label):
        box = page.locator('.modal').bounding_box()
        assert box and box['y'] > 50, f'{label}: modal bounding box {box}'
        page.mouse.click(width // 2, max(5, int(box['y']) - 40))
        page.wait_for_timeout(400)
        assert page.locator('form[data-form=customState]').count() == 1, \
            f'{label}: backdrop unexpectedly dismissed (baseline finding changed)'
        assert snapshot(page) == before, f'{label}: storage changed after backdrop click'
        esc_cancel(page, before, label + '+esc')

    def run(pw, width):
        browser = launch(pw)
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA追蹤確認取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        open_manager(page)
        define(page, 'QA確認取消追蹤', 'ml')
        page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customRecord]')
        form.locator('[name=custom_value]').fill('180')
        form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        text = page.locator('.modal').inner_text()
        assert 'QA確認取消追蹤' in text and '180' in text, text[:1000]
        open_manager(page)
        define(page, 'QA確認取消未使用', '次')
        before = snapshot(page)
        # 1) record withdraw confirm: Esc, then backdrop
        open_withdraw_confirm(page)
        (HERE / 'evidence').mkdir(exist_ok=True)
        page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-delete-confirm-cancel-{width}.png'))
        esc_cancel(page, before, 'withdraw-esc')
        open_withdraw_confirm(page)
        backdrop_noop(page, before, width, 'withdraw-backdrop')
        # record still active (not withdrawn) in history
        open_manager(page)
        page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        text = page.locator('.modal').inner_text()
        assert 'QA確認取消追蹤' in text and '180' in text and '· 已撤回' not in text, text[:1200]
        assert page.locator('[data-action=customWithdrawAsk]').count() == 1
        # 2) unused definition drop confirm: Esc, then backdrop
        open_drop_confirm(page)
        esc_cancel(page, before, 'drop-esc')
        open_drop_confirm(page)
        backdrop_noop(page, before, width, 'drop-backdrop')
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert 'QA確認取消追蹤' in text and 'QA確認取消未使用' in text and '180' in text, text[:1200]
        page.close()
        # reload same context (IndexedDB + localStorage persist)
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page) == before, 'storage changed after reload'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert 'QA確認取消追蹤' in text and 'QA確認取消未使用' in text and '180' in text, text[:1200]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} Esc cancels withdraw-confirm and drop-confirm, both trackers/record kept, storage byte-identical, present after reload; FINDING backdrop click does NOT dismiss either confirmation (data kept, Esc then closes)')
        print(RESULTS[-1])
    return run

def pr134():
    """PR #134 custom-tracker-delete-esc-cancel (head e6db1990). QA: custom sleep-tracker record withdraw - Esc cancel twice.
Distinct from PR #101 (close-X) and PR #120 (Esc/backdrop on two
confirmations): this item uses a sleep tracker (QA睡眠追蹤, 7.5 小時)
and Esc-cancels the withdraw confirmation twice (reopen, Esc again).
Fake data, guest. Storage byte-identical, reload unchanged.
Baseline 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit NOT verified."""
    ROOT = HARNESS_ROOT; HERE = evidence_dir('pr134')
    RESULTS=[]; CLOCK='2026-12-23T11:42:00+08:00'
    def load(page):
        def route(r):
            u=r.request.url
            if u.endswith('/style.css'): r.fulfill(content_type='text/css',body=(ROOT/'style.css').read_text())
            elif u.endswith(('/backup.js','/config.js')): r.fulfill(content_type='text/javascript',body='window.PAWDAYS_CONFIG={}')
            elif u.endswith('/app.js'): r.fulfill(content_type='text/javascript',body=(ROOT/'app.js').read_text())
            else: r.fulfill(content_type='text/html',body=(ROOT/'index.html').read_text().replace('<script type="module" src="app.js">','<script src="app.js">'))
        page.route('https://pawdays.test/**',route); page.goto('https://pawdays.test/'); page.wait_for_timeout(500)
    def snapshot(page):
        return page.evaluate("""async()=>{await refreshCustomTrackers();const s={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);s[k]=localStorage.getItem(k)}return JSON.stringify({s,c:readCustomTrackers()})}""")
    def open_confirm(page):
        manager(page)
        page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        assert page.locator('[data-action=customWithdrawAsk]').count()==1
        page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
        f=page.locator('form[data-form=customState]'); f.wait_for()
        t=page.locator('.modal').inner_text()
        assert '撤回這筆紀錄' in t and 'QA睡眠追蹤' in t, t[:800]
        assert '確認撤回這筆紀錄' in f.locator('button[type=submit]').inner_text()
    def run(pw,width):
        b=launch(pw)
        ctx=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
        page=ctx.new_page(); page.clock.set_fixed_time(CLOCK)
        errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA睡眠Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        manager(page)
        page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
        f=page.locator('form[data-form=customDefinition]')
        f.locator('[name=custom_name]').fill('QA睡眠追蹤'); f.locator('[name=custom_unit]').fill('小時')
        f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        assert 'QA睡眠追蹤' in page.locator('.modal').inner_text()
        page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
        f=page.locator('form[data-form=customRecord]'); f.locator('[name=custom_value]').fill('7.5')
        f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        t=page.locator('.modal').inner_text(); assert 'QA睡眠追蹤' in t and '7.5' in t, t[:1000]
        before=snapshot(page)
        for i in (1,2):
            open_confirm(page)
            if i==1: page.screenshot(path=str(HERE/'evidence'/f'custom-tracker-delete-esc-cancel-{width}.png'))
            page.keyboard.press('Escape'); page.wait_for_timeout(400)
            assert page.locator('form[data-form=customState]').count()==0, f'Esc{i} should close'
            assert snapshot(page)==before, f'storage changed Esc{i}'
        manager(page); page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        t=page.locator('.modal').inner_text()
        assert 'QA睡眠追蹤' in t and '7.5' in t and '· 已撤回' not in t, t[:1200]
        page.close(); page=ctx.new_page(); page.clock.set_fixed_time(CLOCK)
        page.on('pageerror',lambda e:errors.append(str(e))); load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page)==before
        manager(page); t=page.locator('.modal').inner_text()
        assert 'QA睡眠追蹤' in t and '7.5' in t, t[:1200]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        assert not errors, errors
        b.close()
        RESULTS.append(f'PASS width={width} sleep tracker withdraw Esc-cancel x2, record kept, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr148():
    """PR #148 custom-tracker-delete-outside-cancel (head 2403d13a). QA: custom weight-tracker record withdraw - backdrop (outside) click twice.
Distinct from PR #101 (close-X), PR #120 (Esc/backdrop once on two
confirmations) and PR #134 (sleep tracker Esc x2): this item uses a
weight tracker (QA體重追蹤, 5.2 公斤) and clicks the backdrop outside
the withdraw confirmation twice, recording the actual outcome honestly.
FINDING (expected, baseline): backdrop action is a no-op
(handleAction 'backdrop' returns), so neither outside click dismisses
the confirmation; the record is kept and Esc then closes.
Fake data, guest. Storage byte-identical, reload unchanged.
Baseline 14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit NOT verified."""
    ROOT = HARNESS_ROOT; HERE = evidence_dir('pr148')
    RESULTS=[]; CLOCK='2026-12-23T12:45:00+08:00'
    def load(page):
        def route(r):
            u=r.request.url
            if u.endswith('/style.css'): r.fulfill(content_type='text/css',body=(ROOT/'style.css').read_text())
            elif u.endswith(('/backup.js','/config.js')): r.fulfill(content_type='text/javascript',body='window.PAWDAYS_CONFIG={}')
            elif u.endswith('/app.js'): r.fulfill(content_type='text/javascript',body=(ROOT/'app.js').read_text())
            else: r.fulfill(content_type='text/html',body=(ROOT/'index.html').read_text().replace('<script type="module" src="app.js">','<script src="app.js">'))
        page.route('https://pawdays.test/**',route); page.goto('https://pawdays.test/'); page.wait_for_timeout(500)
    def snapshot(page):
        return page.evaluate("""async()=>{await refreshCustomTrackers();const s={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);s[k]=localStorage.getItem(k)}return JSON.stringify({s,c:readCustomTrackers()})}""")
    def open_confirm(page):
        manager(page)
        page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        assert page.locator('[data-action=customWithdrawAsk]').count()==1
        page.locator('[data-action=customWithdrawAsk]').first.click(); page.wait_for_timeout(600)
        f=page.locator('form[data-form=customState]'); f.wait_for()
        t=page.locator('.modal').inner_text()
        assert '撤回這筆紀錄' in t and 'QA體重追蹤' in t, t[:800]
        assert '確認撤回這筆紀錄' in f.locator('button[type=submit]').inner_text()
    def run(pw,width):
        b=launch(pw)
        ctx=b.new_context(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
        page=ctx.new_page(); page.clock.set_fixed_time(CLOCK)
        errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click(); page.locator('[name=name]').fill('QA體重點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        manager(page)
        page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
        f=page.locator('form[data-form=customDefinition]')
        f.locator('[name=custom_name]').fill('QA體重追蹤'); f.locator('[name=custom_unit]').fill('公斤')
        f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        assert 'QA體重追蹤' in page.locator('.modal').inner_text()
        page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
        f=page.locator('form[data-form=customRecord]'); f.locator('[name=custom_value]').fill('5.2')
        f.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        t=page.locator('.modal').inner_text(); assert 'QA體重追蹤' in t and '5.2' in t, t[:1000]
        before=snapshot(page)
        open_confirm(page)
        page.screenshot(path=str(HERE/'evidence'/f'custom-tracker-delete-outside-cancel-{width}.png'))
        dismissed=[]
        for i in (1,2):
            box=page.locator('.modal').bounding_box()
            page.mouse.click(width//2, max(5,int(box['y'])-40)); page.wait_for_timeout(400)
            dismissed.append(page.locator('form[data-form=customState]').count()==0)
            assert snapshot(page)==before, f'storage changed backdrop{i}'
        assert dismissed==[False,False], f'backdrop outcome changed: dismissed={dismissed}'
        page.keyboard.press('Escape'); page.wait_for_timeout(400)
        assert page.locator('form[data-form=customState]').count()==0, 'Esc should close after backdrop no-op'
        assert snapshot(page)==before
        manager(page); page.locator('[data-action=customHistory]').click(); page.wait_for_timeout(700)
        t=page.locator('.modal').inner_text()
        assert 'QA體重追蹤' in t and '5.2' in t and '· 已撤回' not in t, t[:1200]
        page.close(); page=ctx.new_page(); page.clock.set_fixed_time(CLOCK)
        page.on('pageerror',lambda e:errors.append(str(e))); load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page)==before
        manager(page); t=page.locator('.modal').inner_text()
        assert 'QA體重追蹤' in t and '5.2' in t, t[:1200]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        assert not errors, errors
        b.close()
        RESULTS.append(f'PASS width={width} weight tracker withdraw backdrop-click x2 dismissed=[False, False] (FINDING outside click does NOT dismiss), record kept, Esc then closes, storage byte-identical, present after reload')
        print(RESULTS[-1])
    return run

def pr161():
    """PR #161 custom-tracker-edit-esc-cancel (head 23cb07f2). QA: sleep custom-tracker definition edit - Esc cancel twice, name change
not saved (item 85).

Custom tracker definition edit uses form[data-form=customDefinition], which
is in the sheetHasUnsavedChanges whitelist: changing the name then pressing
Escape routes through requestModalClose and shows the unsaved-changes
warning ('還有未儲存的修改' / keepDraft '繼續編輯' / discardDraft
'放棄修改') instead of saving or silently closing. FINDING (recorded
as-is, same as items 79-84): Esc while the name field is focused shows no
warning (focused-Esc warning count recorded, form stays, nothing saved);
blur+Esc is required.
Distinct from PR #65 custom-tracker edit-cancel via close button, PR #134
sleep tracker delete Esc x2 and PR #148 weight tracker delete tap-outside
x2: here a sleep tracker QA睡眠追蹤 (unit 小時, record 7.5) is edited to
QA不應儲存的追蹤名稱修改 and cancelled with Escape twice (edit -> change
name -> Esc -> warning -> Esc again, warning kept -> discardDraft; then
reopen and repeat). The changed name must never be saved: localStorage +
custom-tracker snapshot byte-identical, original present after reload
(new page, same browser context; IndexedDB persists).
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr161')
    RESULTS = []
    CLOCK = '2026-12-23T13:52:00+08:00'
    NAME = 'QA睡眠追蹤'
    NEW_NAME = 'QA不應儲存的追蹤名稱修改'

    def load(page):
        # route interception gives a real https origin (secure context: real
        # navigator.locks + IndexedDB + localStorage); sandboxed Chromium cannot
        # reach localhost/file://. No product code changed.
        def route(r):
            url = r.request.url
            if url.endswith('/style.css'):
                r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
            elif url.endswith(('/backup.js', '/config.js')):
                r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
            elif url.endswith('/app.js'):
                r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
            else:
                r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))  # harness: classic script exposes globals like prior QA
        page.route('https://pawdays.test/**', route)
        page.goto('https://pawdays.test/')
        page.wait_for_timeout(500)



    def run(pw, width):
        browser = launch(pw)
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA追蹤編輯Esc取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        open_manager(page)
        page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        form.locator('[name=custom_name]').fill(NAME)
        form.locator('[name=custom_unit]').fill('小時')
        form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        assert NAME in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
        page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customRecord]')
        form.locator('[name=custom_value]').fill('7.5')
        form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        text = page.locator('.modal').inner_text()
        assert NAME in text and '7.5' in text, text[:1000]
        before = snapshot(page)

        for attempt in (1, 2):
            open_manager(page)
            page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
            form = page.locator('form[data-form=customDefinition]')
            assert form.count() == 1, 'custom definition edit form expected'
            assert form.locator('[name=custom_name]').input_value() == NAME
            assert form.locator('[name=custom_unit]').input_value() == '小時'
            form.locator('[name=custom_name]').fill(NEW_NAME)
            assert form.locator('[name=custom_name]').input_value() == NEW_NAME
            # Esc while name field focused: recorded as-is (no save, no silent close)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=customDefinition]').count() == 1, 'Esc must not silently close dirty edit'
            focused_esc_warning = page.locator('[data-draft-warning]').count()
            assert snapshot(page) == before, 'storage changed after focused Esc'
            # blur, then Esc: unsaved-changes warning, not saved, not closed
            page.evaluate("document.activeElement && document.activeElement.blur()")
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=customDefinition]').count() == 1
            warning = page.locator('[data-draft-warning]')
            assert warning.count() == 1, 'discard warning expected after Esc on dirty edit'
            assert '還有未儲存的修改' in warning.inner_text(), warning.inner_text()
            assert '繼續編輯' in page.locator('[data-action=keepDraft]').inner_text()
            assert '放棄修改' in page.locator('[data-action=discardDraft]').inner_text()
            assert snapshot(page) == before
            if attempt == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-edit-esc-cancel-{width}.png'))
            # Esc #2 while warning shown: still not saved / not discarded
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert page.locator('form[data-form=customDefinition]').count() == 1
            assert page.locator('[data-draft-warning]').count() == 1
            assert snapshot(page) == before
            page.locator('[data-action=discardDraft]').click()
            page.wait_for_timeout(400)
            assert page.locator('form[data-form=customDefinition]').count() == 0, 'discardDraft should close edit sheet'
            assert snapshot(page) == before, 'storage changed after edit Esc-cancel'
            open_manager(page)
            text = page.locator('.modal').inner_text()
            assert NAME in text and NEW_NAME not in text and '7.5' in text, text[:1000]

        page.close()
        # reload: new page same context (IndexedDB persists), same localStorage
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page) == before, 'storage changed after reload'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert NAME in text and NEW_NAME not in text and '7.5' in text, text[:1200]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        browser.close()
        RESULTS.append(f'PASS width={width} sleep tracker {NAME} name edit Esc-cancel x2 (focused-Esc warning={focused_esc_warning}, blur+Esc warning + Esc again kept, discardDraft), name change not saved, original name/record kept, storage byte-identical, unchanged after reload; FINDING Esc while name field focused shows no discard warning (form stays, nothing saved), blur+Esc required')
        print(RESULTS[-1])
    return run

def pr177():
    """PR #177 custom-tracker-edit-outside-cancel (head 68c3186c). QA: custom-tracker definition edit - outside/backdrop click cancel x2
(item 101).

Distinct from PR #161/item 85 (sleep tracker edit Esc-cancel),
PR #171-#176 (observation/health/diary/fund/medication/routine edit
backdrop x2), PR #65 (custom-tracker edit-cancel via close button),
PR #134 (sleep tracker delete Esc x2) and PR #148 (weight tracker
delete tap-outside x2): here a water-intake tracker QA飲水量追蹤
(unit mL, record 250) is edited via form[data-form=customDefinition]
(in sheetHasUnsavedChanges whitelist), its name changed, then the
backdrop outside the sheet is clicked twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning. Changed name must never be saved;
round repeated a second time; localStorage + custom-tracker snapshot
byte-identical, original present after reload (new page, same browser
context; IndexedDB persists). Baseline develop
14da2fd6f727c0d43f18afae537049c3e4371e3e. Chromium 390/320.
WebKit: NOT verified (binary unavailable)."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr177')
    RESULTS = []
    CLOCK = '2026-12-23T15:14:00+08:00'
    NAME = 'QA飲水量追蹤'
    NEW_NAME = 'QA不應儲存的追蹤點外名稱修改'

    def load(page):
        # route interception gives a real https origin (secure context: real
        # navigator.locks + IndexedDB + localStorage); sandboxed Chromium cannot
        # reach localhost/file://. No product code changed.
        def route(r):
            url = r.request.url
            if url.endswith('/style.css'):
                r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
            elif url.endswith(('/backup.js', '/config.js')):
                r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
            elif url.endswith('/app.js'):
                r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
            else:
                r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))  # harness: classic script exposes globals like prior QA
        page.route('https://pawdays.test/**', route)
        page.goto('https://pawdays.test/')
        page.wait_for_timeout(500)



    def run(pw, width):
        browser = launch(pw)
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('QA追蹤編輯點外取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        open_manager(page)
        page.locator('[data-action=customDefine]').click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customDefinition]')
        form.locator('[name=custom_name]').fill(NAME)
        form.locator('[name=custom_unit]').fill('mL')
        form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        assert NAME in page.locator('.modal').inner_text(), page.locator('.modal').inner_text()[:800]
        page.locator('[data-action=customRecord]').first.click(); page.wait_for_timeout(500)
        form = page.locator('form[data-form=customRecord]')
        form.locator('[name=custom_value]').fill('250')
        form.locator('button[type=submit]').click(); page.wait_for_timeout(800)
        text = page.locator('.modal').inner_text()
        assert NAME in text and '250' in text, text[:1000]
        before = snapshot(page)

        all_outcomes = []
        for attempt in (1, 2):
            open_manager(page)
            page.locator('[data-action=customEditDefinition]').first.click(); page.wait_for_timeout(500)
            form = page.locator('form[data-form=customDefinition]')
            assert form.count() == 1, 'custom definition edit form expected'
            assert form.locator('[name=custom_name]').input_value() == NAME
            assert form.locator('[name=custom_unit]').input_value() == 'mL'
            form.locator('[name=custom_name]').fill(NEW_NAME)
            assert form.locator('[name=custom_name]').input_value() == NEW_NAME
            outcomes = []
            for i in (1, 2):
                box = page.locator('.modal').bounding_box()
                assert box, 'modal bounding box'
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(300)
                closed = page.locator('form[data-form=customDefinition]').count() == 0
                warning = page.locator('[data-draft-warning]').count()
                outcomes.append((closed, warning))
                assert snapshot(page) == before, 'name change saved by outside click'
                if closed:
                    break
            all_outcomes.append(outcomes)
            if attempt == 1 and page.locator('form[data-form=customDefinition]').count() == 1:
                (HERE / 'evidence').mkdir(exist_ok=True)
                page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-edit-outside-cancel-{width}.png'))
            if page.locator('[data-action=discardDraft]').count():
                page.locator('[data-action=discardDraft]').click()
                page.wait_for_timeout(400)
            elif page.locator('form[data-form=customDefinition]').count() == 1:
                page.evaluate("document.activeElement && document.activeElement.blur()")
                page.keyboard.press('Escape')
                page.wait_for_timeout(300)
                if page.locator('[data-action=discardDraft]').count():
                    page.locator('[data-action=discardDraft]').click()
                    page.wait_for_timeout(400)
            assert page.locator('form[data-form=customDefinition]').count() == 0, 'edit sheet should be closed at round end'
            assert snapshot(page) == before, 'storage changed after edit outside-cancel'
            open_manager(page)
            text = page.locator('.modal').inner_text()
            assert NAME in text and NEW_NAME not in text and '250' in text, text[:1000]

        page.close()
        # reload: new page same context (IndexedDB persists), same localStorage
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page) == before, 'storage changed after reload'
        open_manager(page)
        text = page.locator('.modal').inner_text()
        assert NAME in text and NEW_NAME not in text and '250' in text, text[:1200]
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
        RESULTS.append(f'PASS width={width} water tracker {NAME} name edit outside/backdrop click x2 x2rounds outcomes(closed,warning)={all_outcomes}, name change not saved, original name/record kept, storage byte-identical, unchanged after reload{finding}')
        print(RESULTS[-1])
    return run

def pr194():
    """PR #194 custom-tracker-delete-outside-retry-cancel (head 672b1d93). QA item 118: custom tracker delete outside/backdrop retry cancel.
Distinct from custom-tracker delete-outside (weight tracker, backdrop x2
in a single round), custom-tracker delete confirm-cancel / Esc-cancel,
and items 111-117 delete-outside-retry (observation/health/diary/fund/
vaccine/deworm/routine): here a temperature tracker record
(QA體溫追蹤刪除點外二次, 38.6 度) withdraw confirmation
(form[data-form=customState]) receives TWO backdrop/outside clicks in a
row per round; the confirmation is then closed with Esc, reopened, and
the double outside click is repeated (retry round). Each outside
click's effect (confirmation dismissed?) is recorded honestly; record
must be kept (not withdrawn) and storage byte-identical, surviving
reload.
Baseline develop 14da2fd6f727c0d43f18afae537049c3e4371e3e.
Chromium 390/320. WebKit/cloud/real device: NOT_RUN."""
    ROOT = HARNESS_ROOT
    HERE = evidence_dir('pr194')
    RESULTS = []
    NAME, UNIT, VALUE = 'QA體溫追蹤刪除點外二次', '度', '38.6'
    CLOCK = '2026-12-23T16:45:00+08:00'

    def load(page):
        def route(r):
            u = r.request.url
            if u.endswith('/style.css'):
                r.fulfill(content_type='text/css', body=(ROOT / 'style.css').read_text())
            elif u.endswith(('/backup.js', '/config.js')):
                r.fulfill(content_type='text/javascript', body='window.PAWDAYS_CONFIG={}')
            elif u.endswith('/app.js'):
                r.fulfill(content_type='text/javascript', body=(ROOT / 'app.js').read_text())
            else:
                r.fulfill(content_type='text/html', body=(ROOT / 'index.html').read_text().replace('<script type="module" src="app.js">', '<script src="app.js">'))
        page.route('https://pawdays.test/**', route)
        page.goto('https://pawdays.test/')
        page.wait_for_timeout(500)

    def snapshot(page):
        return page.evaluate("""async()=>{await refreshCustomTrackers();const s={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);s[k]=localStorage.getItem(k)}return JSON.stringify({s,c:readCustomTrackers()})}""")


    def open_confirm(page):
        manager(page)
        page.locator('[data-action=customHistory]').click()
        page.wait_for_timeout(700)
        assert page.locator('[data-action=customWithdrawAsk]').count() == 1
        page.locator('[data-action=customWithdrawAsk]').first.click()
        page.wait_for_timeout(600)
        f = page.locator('form[data-form=customState]')
        f.wait_for()
        t = page.locator('.modal').inner_text()
        assert '撤回這筆紀錄' in t and NAME in t, t[:800]
        assert '確認撤回這筆紀錄' in f.locator('button[type=submit]').inner_text()

    def run(pw, width):
        b = launch(pw)
        ctx = b.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei')
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.locator('[data-action=addPet]').click()
        page.locator('[name=name]').fill('QA體溫點外二次取消')
        page.locator('form[data-form=pet] button:not([type=button])').click()
        page.wait_for_function('meta.state.pets.length===1')
        manager(page)
        page.locator('[data-action=customDefine]').click()
        page.wait_for_timeout(500)
        f = page.locator('form[data-form=customDefinition]')
        f.locator('[name=custom_name]').fill(NAME)
        f.locator('[name=custom_unit]').fill(UNIT)
        f.locator('button[type=submit]').click()
        page.wait_for_timeout(800)
        assert NAME in page.locator('.modal').inner_text()
        page.locator('[data-action=customRecord]').first.click()
        page.wait_for_timeout(500)
        f = page.locator('form[data-form=customRecord]')
        f.locator('[name=custom_value]').fill(VALUE)
        f.locator('button[type=submit]').click()
        page.wait_for_timeout(800)
        t = page.locator('.modal').inner_text()
        assert NAME in t and VALUE in t, t[:1000]
        before = snapshot(page)
        rounds = []
        for rnd in (1, 2):
            open_confirm(page)
            if rnd == 1:
                page.screenshot(path=str(HERE / 'evidence' / f'custom-tracker-delete-outside-retry-cancel-{width}.png'))
            dismissed = []
            for click in (1, 2):
                if page.locator('form[data-form=customState]').count() == 0:
                    dismissed.append('already-closed')
                    continue
                box = page.locator('.modal').bounding_box()
                page.mouse.click(width // 2, max(5, int(box['y']) - 40))
                page.wait_for_timeout(400)
                dismissed.append(page.locator('form[data-form=customState]').count() == 0)
                assert snapshot(page) == before, f'storage changed round{rnd}-backdrop{click}'
            rounds.append(dismissed)
            if page.locator('form[data-form=customState]').count():
                page.keyboard.press('Escape')
                page.wait_for_timeout(400)
            assert page.locator('form[data-form=customState]').count() == 0, f'Esc should close confirmation round{rnd}'
            assert snapshot(page) == before
            manager(page)
            page.locator('[data-action=customHistory]').click()
            page.wait_for_timeout(700)
            t = page.locator('.modal').inner_text()
            assert NAME in t and VALUE in t and '· 已撤回' not in t, t[:1200]
        page.close()
        page = ctx.new_page()
        page.clock.set_fixed_time(CLOCK)
        page.on('pageerror', lambda e: errors.append(str(e)))
        load(page)
        page.wait_for_function('meta.state.pets.length===1')
        assert snapshot(page) == before
        manager(page)
        t = page.locator('.modal').inner_text()
        assert NAME in t and VALUE in t, t[:1200]
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), 'horizontal overflow'
        assert not errors, errors
        b.close()
        flat = [d for r in rounds for d in r]
        if all(d is False for d in flat):
            finding = '; FINDING backdrop/outside clicks do NOT dismiss the withdraw confirmation in either round (record kept, Esc closes, reopened for retry round)'
        elif any(d is True for d in flat):
            finding = '; backdrop/outside click dismisses the withdraw confirmation in at least one click (record kept, reopened for retry round)'
        else:
            finding = '; confirmation already closed before an outside click (record kept)'
        RESULTS.append(f'PASS width={width} temperature tracker {NAME} {VALUE}{UNIT} withdraw confirm, outside/backdrop x2 per round, reopened retry round, dismissed per round={rounds}, record kept not withdrawn, storage byte-identical, present after reload{finding}')
        print(RESULTS[-1])
    return run

SCENARIOS = [(101, 'custom-tracker-delete-cancel', pr101), (120, 'custom-tracker-delete-confirm-cancel', pr120), (134, 'custom-tracker-delete-esc-cancel', pr134), (148, 'custom-tracker-delete-outside-cancel', pr148), (161, 'custom-tracker-edit-esc-cancel', pr161), (177, 'custom-tracker-edit-outside-cancel', pr177), (194, 'custom-tracker-delete-outside-retry-cancel', pr194)]
