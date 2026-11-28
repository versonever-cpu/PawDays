"""CC4: exact original-currency contracts and real local-trial controls/downloads.

The browser case requires root to embed the frozen module first. It performs no
cloud request and never treats source-only or VM checks as browser evidence.
"""
import csv
import hashlib
import io
import json
import os
import subprocess
import zipfile
from pathlib import Path

from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()


CONTRACT = Path(__file__).with_name('fund_original_currency_contract_cases.cjs').read_text()


def run_fund_original_currency_contract_cases(root):
    result = subprocess.run(
        ['node', '-e', CONTRACT, str(Path(root) / 'features/fund-original-currency.js'), str(Path(root) / 'features/record-review.js')],
        text=True, capture_output=True, check=True,
    )
    return result.stdout.strip()


def run_fund_original_currency_cases(pw, root):
    """Operate CC4 through normal guest forms, with synthetic records only."""
    with document_test_page(pw, root) as (page, site):
        served_sha256 = hashlib.sha256((site / 'app.js').read_bytes()).hexdigest()
        print('CC4 served app SHA256 ' + served_sha256, flush=True)
        page.set_default_timeout(10000)
        page.clock.set_fixed_time('2026-11-16T12:00:00+08:00')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        expect(page.locator('[data-action=addPet]').first).to_be_visible()
        page.locator('[data-action=addPet]').first.click()
        pet = page.locator('form[data-form=pet]')
        pet.locator('[name=name]').fill('Synthetic Mochi')
        pet.locator('[name=species]').select_option('cat')
        pet.locator('button[type=submit]').click()
        expect(pet).to_have_count(0)
        pet_id = page.evaluate('currentPet().id')
        page.locator('.tabbar [data-tab=fund]').click()
        expect(page.locator('[data-action=fcOpen]')).to_be_visible()

        def open_book():
            page.locator('#screen [data-action=fcOpen]').click()
            expect(page.locator('[data-fc-sheet]')).to_be_visible()

        def click(action):
            page.locator(f'[data-fc-sheet] [data-action=fc{action}]').first.click()

        def form(kind):
            return page.locator(f'form[data-form=fc{kind}]')

        def save(kind):
            form(kind).locator('button[type=submit]').click()

        def rejected(kind, field, invalid, valid):
            f = form(kind)
            original = page.evaluate('JSON.stringify(meta.state)')
            f.locator(f'[name={field}]').fill(invalid)
            save(kind)
            expect(f).to_be_visible()
            assert page.evaluate('JSON.stringify(meta.state)') == original
            f.locator(f'[name={field}]').fill(valid)

        def back():
            page.locator('.modal [data-action=close]').first.click()
            open_book()

        def record(currency, amount, kind='expense', note='Synthetic entry', category=''):
            click('Entry')
            f = form('Entry')
            f.locator('[name=currency]').select_option(currency)
            f.locator('[name=kind]').select_option(kind)
            f.locator('[name=amount]').fill(amount)
            f.locator('[name=date]').fill('2026-11-16')
            f.locator('[name=category]').fill(category)
            f.locator('[name=note]').fill(note)
            save('Entry')
            expect(form('Filter')).to_be_visible()

        # Normal preexisting form keeps calculator/shortcuts, and saves original TWD.
        page.locator('#screen [data-action=fundDeposit]').click()
        native = page.locator('form[data-form=fund]')
        expect(native.locator('[data-fc-native-currency]')).to_contain_text('TWD')
        native.locator('[name=amount]').fill('100')
        native.locator('[name=note]').fill('Native TWD deposit')
        native.locator('button:not([type]),button[type=submit]').first.click()
        expect(native).to_have_count(0)
        assert page.evaluate("meta.state.fund_transactions.at(-1).record_currency") == 'TWD'
        open_book()

        # Invalid fields reject with no state change, followed by valid USD entry.
        click('Entry')
        f = form('Entry')
        expect(f.locator('[data-quick-for]')).to_have_count(0)
        f.locator('[name=currency]').select_option('USD')
        f.locator('[name=kind]').select_option('deposit')
        for invalid in ['0', '-1', '1e3', '1.234', '1,000']:
            f.locator('[name=amount]').fill(invalid)
            before = page.evaluate('JSON.stringify(meta.state.fund_transactions)')
            save('Entry')
            expect(page.locator('[data-fc-error]')).to_be_visible()
            assert page.evaluate('JSON.stringify(meta.state.fund_transactions)') == before
        f.locator('[name=amount]').fill('12.34')
        f.locator('[name=date]').fill('2026-11-17')
        save('Entry')
        expect(f).to_be_visible()
        f.locator('[name=date]').fill('2026-11-16')
        f.locator('[name=category]').fill('Food')
        f.locator('[name=note]').fill('Synthetic USD')
        save('Entry')
        expect(form('Filter')).to_be_visible()
        usd_id = page.evaluate("meta.state.fund_transactions.find(r=>r.note.endsWith('Synthetic USD')).id")
        assert page.evaluate("meta.state.fund_transactions.find(r=>r.id===%s).amount_minor" % json.dumps(usd_id)) == 1234

        # Default only changes future drafts; original USD remains unchanged.
        click('Default')
        form('Default').locator('[name=currency]').select_option('USD')
        save('Default')
        assert page.evaluate("meta.state.fund_transactions.find(r=>r.id===%s).record_currency" % json.dumps(usd_id)) == 'USD'
        record('USD', '2.50', note='USD Vet', category='Vet')
        click('Goal')
        form('Goal').locator('[name=currency]').select_option('USD')
        form('Goal').locator('[name=amount]').fill('10')
        rejected('Goal', 'amount', '1e3', '10')
        save('Goal')
        expect(page.locator('[data-fc-goal]')).to_contain_text('10.00')

        # Legacy fixtures represent pre-update records, not a guessed migration.
        page.locator('.modal [data-action=close]').first.click()
        page.evaluate("""()=>{meta.state.fund_transactions.push({id:'cc4-legacy',pet_id:currentPet().id,kind:'expense',amount_minor:125,occurred_on:'2026-11-16',note:'Legacy split cents'});saveGuest();render()}""")
        bucket=page.locator('[data-fc-legacy-bucket]')
        expect(bucket).to_contain_text('1 筆舊帳待核對')
        expect(bucket.locator('[data-action=fcReview]')).to_have_count(1)
        bucket.locator('[data-action=fcReview]').click()
        expect(page.locator('[data-fc-review-heading]')).to_be_focused()
        review_link=page.locator('[data-fc-unknown=cc4-legacy] [data-action=fcReview]')
        expect(review_link).to_have_count(1)
        review_link.click()
        expect(page.locator('[data-fc-original-minor]')).to_contain_text('125')
        form('Review').locator('[name=currency]').select_option('TWD')
        save('Review')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        form('Review').locator('[name=confirm]').check()
        save('Review')
        assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='cc4-legacy').amount_minor") == 125

        # Currency-aware edit retains ID and fractional TWD; explicit currency correction.
        edit_link=page.locator('[data-fc-row=cc4-legacy] [data-action=fcEdit]')
        expect(edit_link).to_have_count(1)
        expect(edit_link).to_have_text('更正交易')
        edit_link.click()
        f = form('Edit')
        expect(f.locator('[name=amount]')).to_have_value('1.25')
        f.locator('[name=currency]').select_option('USD')
        f.locator('[name=amount]').fill('1.25')
        rejected('Edit', 'amount', '1.234', '1.25')
        save('Edit')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        f.locator('[name=confirm_currency_change]').check()
        save('Edit')
        assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='cc4-legacy').record_currency") == 'USD'

        # Explicit filters, category percentages and cross-pet periods.
        ff = form('Filter')
        ff.locator('[name=currency]').select_option('USD')
        ff.locator('[name=from]').fill('2026-11-01')
        ff.locator('[name=to]').fill('2026-11-16')
        ff.locator('[name=all_pets]').check()
        rejected('Filter', 'to', '2026-10-31', '2026-11-16')
        ff.locator('button[type=submit]').click()
        expect(page.locator('[data-fc-sheet]')).to_contain_text('Vet')
        click('Week')
        expect(form('Filter').locator('[name=from]')).to_have_value(page.evaluate("p26WeekStart('2026-11-16')"))
        click('Month')
        expect(form('Filter').locator('[name=from]')).to_have_value('2026-11-01')
        click('Reset')
        expect(form('Filter').locator('[name=from]')).to_have_value('')

        # Pinned recurring template, changed default, explicit occurrence posting.
        click('Templates')
        click('TemplateEdit')
        t = form('Template')
        t.locator('[name=currency]').select_option('USD')
        t.locator('[name=name]').fill('Synthetic pinned food')
        t.locator('[name=amount]').fill('1.25')
        t.locator('[name=category]').fill('Food')
        t.locator('[name=repeat]').select_option('month')
        t.locator('[name=start]').fill('2026-11-16')
        t.locator('[name=time]').fill('09:30')
        t.locator('[name=count]').fill('2')
        rejected('Template', 'amount', '0', '1.25')
        rejected('Template', 'count', '121', '2')
        rejected('Template', 'start', '', '2026-11-16')
        rejected('Template', 'time', '', '09:30')
        save('Template')
        click('Default')
        form('Default').locator('[name=currency]').select_option('TWD')
        save('Default')
        click('Templates')
        page.locator('[data-fc-sheet] [data-action=fcTemplateEdit]:not([data-id=""])').first.click()
        expect(form('Template').locator('[name=currency]')).to_have_value('USD')
        save('Template')
        click('Templates')
        click('TemplateUse')
        form('TemplateUse').locator('[name=date]').select_option('2026-11-16')
        save('TemplateUse')
        assert page.evaluate("meta.state.fund_transactions.at(-1).record_currency") == 'USD'

        # One initial share and '+', exact remainder, no separate extra posting.
        click('Split')
        sp = form('Split')
        expect(sp.locator('[data-fc-share]')).to_have_count(1)
        sp.locator('[name=currency]').select_option('TWD')
        sp.locator('[name=kind]').select_option('expense')
        sp.locator('[name=amount]').fill('1')
        sp.locator('[name=date]').fill('2026-11-16')
        sp.locator('[name=category]').fill('Shared')
        sp.locator('[name=note]').fill('Synthetic household')
        sp.locator('[name=share_name]').fill('A')
        click('AddShare')
        sp.locator('[data-fc-share]').nth(1).locator('[name=share_name]').fill('B')
        sp.locator('[data-fc-share]').nth(1).locator('[name=share_weight]').fill('2')
        rejected('Split', 'amount', '0', '1')
        first_weight = sp.locator('[data-fc-share]').first.locator('[name=share_weight]')
        first_weight.fill('0')
        save('Split')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        first_weight.fill('1')
        rejected('Split', 'date', '', '2026-11-16')
        save('Split')
        shares = page.evaluate('meta.state.fund_transactions.at(-1).record_household.shares')
        assert [v['amount_minor'] for v in shares] == [33, 67]

        # Exchange pair creation, paired edit, two-step withdrawal.
        click('Exchange')
        x = form('Exchange')
        x.locator('[name=from_currency]').select_option('TWD')
        x.locator('[name=from_amount]').fill('300')
        x.locator('[name=to_currency]').select_option('USD')
        x.locator('[name=to_amount]').fill('10')
        x.locator('[name=date]').fill('2026-11-16')
        x.locator('[name=rate]').fill('0.03333333')
        x.locator('[name=rate_source]').fill('Synthetic receipt')
        x.locator('[name=rate_date]').fill('2026-11-16')
        x.locator('[name=rounding]').select_option('floor')
        x.locator('[name=note]').fill('Synthetic FX')
        rejected('Exchange', 'from_amount', '0', '300')
        rejected('Exchange', 'to_amount', '1.234', '10')
        rejected('Exchange', 'rate', '0', '0.03333333')
        rejected('Exchange', 'rate_date', '', '2026-11-16')
        rejected('Exchange', 'date', '', '2026-11-16')
        save('Exchange')
        fx_ids = page.evaluate('meta.state.fund_transactions.filter(r=>r.record_fx).map(r=>r.id)')
        assert len(fx_ids) == 2
        click('ExchangeEdit')
        form('ExchangeEdit').locator('[name=from_amount]').fill('310')
        rejected('ExchangeEdit', 'from_amount', '1e3', '310')
        rejected('ExchangeEdit', 'to_amount', '0', '10')
        rejected('ExchangeEdit', 'rate', '0', '0.03333333')
        rejected('ExchangeEdit', 'rate_date', '', '2026-11-16')
        rejected('ExchangeEdit', 'date', '', '2026-11-16')
        save('ExchangeEdit')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        form('ExchangeEdit').locator('[name=confirm]').check()
        save('ExchangeEdit')
        assert page.evaluate('meta.state.fund_transactions.filter(r=>r.record_fx).map(r=>r.id)') == fx_ids
        click('ExchangeEdit')
        click('WithdrawAsk')
        click('WithdrawConfirm')
        save('ExchangeWithdraw')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        form('ExchangeWithdraw').locator('[name=confirm]').check()
        save('ExchangeWithdraw')
        assert page.evaluate('meta.state.fund_transactions.filter(r=>r.record_fx).every(r=>!!r.record_withdrawn_at)')

        # Reference conversion never posts; all rounding controls exercised.
        before = page.evaluate('JSON.stringify(meta.state)')
        click('Reference')
        rf = form('Reference')
        rf.locator('[name=from_currency]').select_option('TWD')
        rf.locator('[name=amount]').fill('1')
        rf.locator('[name=to_currency]').select_option('USD')
        rf.locator('[name=rate]').fill('0.335')
        rf.locator('[name=rate_source]').fill('Owner-entered synthetic rate')
        rf.locator('[name=rate_date]').fill('2026-11-16')
        rejected('Reference', 'amount', '0', '1')
        rejected('Reference', 'rate', '0', '0.335')
        rejected('Reference', 'rate_date', '', '2026-11-16')
        for rounding, expected in [('floor', '0.33'), ('ceil', '0.34'), ('half-up', '0.34')]:
            rf.locator('[name=rounding]').select_option(rounding)
            save('Reference')
            expect(page.locator('[data-fc-reference]')).to_contain_text(expected)
        assert page.evaluate('JSON.stringify(meta.state)') == before
        back()

        # Actual user-tap CSV/JSON downloads, bytes/content independent assertions.
        click('Export')
        def downloaded(action):
            click(action)
            link = page.locator('[data-fc-download]')
            with page.expect_download() as task:
                link.click()
            return Path(task.value.path()).read_bytes()
        raw_csv = downloaded('DownloadCSV')
        rows = list(csv.DictReader(io.StringIO(raw_csv.decode('utf-8-sig'))))
        assert rows and all(row['record_currency'] == 'TWD' for row in rows)
        document = json.loads(downloaded('DownloadJSON'))
        assert document['schema'] == 'pawdays-fund-original-currency'
        assert document['pet']['id'] == pet_id
        assert 'profile_details' not in document['pet']
        assert len([r for r in document['fund_transactions'] if r.get('record_fx')]) == 2
        assert any(r['amount_minor'] == 125 for r in document['fund_transactions'])
        back()

        # Source guard: a stale form cannot overwrite a newer fund source.
        click('Entry')
        form('Entry').locator('[name=amount]').fill('1')
        page.evaluate("meta.state.fund_transactions[0].note+=' source changed';saveGuest()")
        saved = page.evaluate('JSON.stringify(meta.state)')
        save('Entry')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        assert page.evaluate('JSON.stringify(meta.state)') == saved
        page.locator('.modal [data-action=close]').first.click()
        page.reload()
        page.locator('.tabbar [data-tab=fund]').click()
        assert page.evaluate('meta.state.fund_transactions.some(r=>r.record_currency===\'USD\')')

        # A second pet is created normally; each tab keeps its selected pet.
        page.locator('#screen .heading [data-action=pets]').click()
        page.locator('.modal [data-action=addPet]').click()
        second = page.locator('form[data-form=pet]')
        second.locator('[name=name]').fill('Synthetic Biscuit')
        second.locator('[name=species]').select_option('dog')
        second.locator('button:not([type=button])').click()
        expect(second).to_have_count(0)
        biscuit_id = page.evaluate('currentPet().id')
        for tab in ['home', 'diary', 'health', 'walk', 'fund']:
            pd_nav(page,tab)
            assert page.evaluate('currentPet().id') == biscuit_id
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        open_book()
        expect(page.locator('[data-fc-sheet]')).not_to_contain_text('Synthetic USD')
        record('USD', '5', kind='deposit', note='Biscuit USD')
        form('Filter').locator('[name=all_pets]').check()
        form('Filter').locator('button[type=submit]').click()
        page.locator('[data-fc-sheet] [data-action=fcPetRecord]').first.click()
        assert page.evaluate('currentPet().id') == pet_id
        expect(form('Edit').locator('[name=currency]')).to_have_value('USD')
        page.locator('.modal [data-action=close]').first.click()
        page.locator('#screen .heading [data-action=pets]').click()
        page.locator(f'.modal [data-action=choosePet][data-id="{biscuit_id}"]').click()

        # Native multi-pet group controls retain even and first-pet allocation.
        page.locator('#screen .heading [data-action=pets]').click()
        page.locator('.modal [data-action=petGroupEdit]:not([data-id])').click()
        gf = page.locator('form[data-form=petGroup]')
        gf.locator('[name=group_name]').fill('Synthetic pair')
        gf.locator(f'[name=member][value="{pet_id}"]').check()
        gf.locator(f'[name=member][value="{biscuit_id}"]').check()
        gf.locator('button:not([type=button])').click()
        gid = page.evaluate("readPetGroups().groups.find(g=>g.name==='Synthetic pair').id")

        def group_form():
            if page.locator('.modal').count():
                page.locator('.modal [data-action=close]').first.click()
            page.locator('#screen .heading [data-action=pets]').click()
            page.locator(f'.modal [data-action=petGroupRecord][data-id="{gid}"]').click()
            page.locator('.modal [data-action=petGroupFund]').click()
            return page.locator('form[data-form=petGroupFund]')

        group = group_form()
        group.locator('[name=amount]').fill('1')
        group.locator('[name=split][value=even]').check()
        group.locator('[name=occurred_on]').fill('2026-11-16')
        group.locator('[name=note]').fill('Native group even')
        original = page.evaluate('JSON.stringify(meta.state)')
        group.locator('button:not([type=button])').click()
        expect(group).to_be_visible()
        assert page.evaluate('JSON.stringify(meta.state)') == original  # not reviewed
        group.locator('[name=fc_group_currency]').select_option('USD')
        group.locator('[name=fc_group_confirm]').check()
        group.locator('[name=fc_group_duplicate]').check()
        group.locator('button:not([type=button])').click()
        expect(group).to_be_visible()
        assert page.evaluate('JSON.stringify(meta.state)') == original  # different currency
        group.locator('[name=fc_group_currency]').select_option('TWD')
        group.locator('button:not([type=button])').click()
        expect(group).to_have_count(0)
        shared = page.evaluate("meta.state.fund_transactions.filter(r=>r.note.includes('Native group even'))")
        assert len(shared) == 2 and {r['pet_id'] for r in shared} == {pet_id, biscuit_id}
        assert all(r['record_currency'] == 'TWD' for r in shared)
        assert sum(r['amount_minor'] for r in shared) == 100

        # A storage failure cannot leave the first pet posted without the other.
        group = group_form()
        group.locator('[name=amount]').fill('2')
        group.locator('[name=split][value=first]').check()
        group.locator('[name=occurred_on]').fill('2026-11-16')
        group.locator('[name=note]').fill('Native group first')
        group.locator('[name=fc_group_confirm]').check()
        original = page.evaluate('JSON.stringify(meta.state)')
        page.evaluate("""()=>{window.__fcSet=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===STORE_KEY)throw Error('Synthetic quota');return window.__fcSet.call(this,k,v)}}""")
        group.locator('button:not([type=button])').click()
        expect(group).to_be_visible()
        assert page.evaluate('JSON.stringify(meta.state)') == original
        page.evaluate('()=>{Storage.prototype.setItem=window.__fcSet}')
        group.locator('button:not([type=button])').click()
        expect(group).to_have_count(0)
        first_rows = page.evaluate("meta.state.fund_transactions.filter(r=>r.note.includes('Native group first'))")
        assert len(first_rows) == 1 and first_rows[0]['amount_minor'] == 200
        assert first_rows[0]['record_currency'] == 'TWD'

        # Real full ZIP output preserves new metadata without a schema migration.
        page.locator('#account-btn').click()
        page.locator('.modal [data-action=exportFull]').click()
        expect(page.locator('.backup-save-link')).to_be_visible()
        with page.expect_download() as task:
            page.locator('.backup-save-link').click()
        zipped = Path(task.value.path()).read_bytes()
        with zipfile.ZipFile(io.BytesIO(zipped)) as archive:
            manifest = json.loads(archive.read('records.json'))
        exported_fund = manifest['tables']['fund_transactions']
        assert len(exported_fund) == page.evaluate('meta.state.fund_transactions.length')
        assert len([r for r in exported_fund if r.get('record_fx')]) == 2
        inspected = page.evaluate("bytes=>{const r=inspectGuestArchive(PawDaysBackup.readZip(new Uint8Array(bytes)));return r.data.fund_transactions}", list(zipped))
        assert inspected == exported_fund
        page.locator('.modal [data-action=close]').first.click()

        # The existing review report must not relabel old unknown or original USD.
        page.evaluate("""()=>{meta.state.fund_transactions.push({id:'cc4-report-unknown',pet_id:currentPet().id,kind:'expense',amount_minor:999,occurred_on:'2026-11-16',note:'Unknown report currency'});saveGuest();render()}""")
        page.locator('.tabbar [data-tab=health]').click()
        page.locator('[data-record-review-entry]').click()
        expect(page.locator('[data-record-review-root]')).to_contain_text('幣別未知')
        page.locator('[data-review-export=csv]').click()
        expect(page.locator('[data-review-download]')).to_be_visible()
        with page.expect_download() as task:
            page.locator('[data-review-download]').click()
        review_rows = list(csv.DictReader(io.StringIO(Path(task.value.path()).read_text(encoding='utf-8-sig'))))
        assert any(r['幣別'] == 'unknown' and r['金額最小單位'] == '999' for r in review_rows)
        assert any(r['幣別'] == 'USD' and r['金額最小單位'] == '500' for r in review_rows)
        page.locator('.modal [data-action=close]').first.click()
        page.locator('.tabbar [data-tab=fund]').click()

        # English, all 20 themes, narrow screens, 200% text, real target rectangles.
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        open_book()
        expect(page.get_by_role('dialog').get_by_role('heading', name='Original-currency ledger', exact=True)).to_be_visible()
        for mode in ['light', 'dark']:
            for accent in page.evaluate('ACCENTS.map(r=>r[0])'):
                page.evaluate("([mode,accent])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode,accent}));applyAppearance()}", [mode, accent])
                for width in [320, 390, 430]:
                    page.set_viewport_size({'width': width, 'height': 844})
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                failures = page.locator('[data-fc-sheet] button,[data-fc-sheet] input,[data-fc-sheet] select').evaluate_all("els=>els.filter(e=>e.getClientRects().length&&e.type!=='checkbox').map(e=>({tag:e.tagName,h:e.getBoundingClientRect().height})).filter(e=>e.h<43.5)")
                assert not failures, failures
                click('Entry')
                expect(form('Entry').locator('[data-quick-for]')).to_have_count(0)
                for kind in ['deposit', 'expense']:
                    form('Entry').locator('[name=kind]').select_option(kind)
                    colors = page.evaluate(r"""kind=>{
                      const rgb=s=>{const a=s.match(/[\d.]+/g)?.map(Number)||[0,0,0];return [a[0],a[1],a[2],a[3]??1]};
                      const over=(fg,bg)=>fg.slice(0,3).map((n,i)=>n*fg[3]+bg[i]*(1-fg[3]));
                      const luminance=c=>c.map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4).reduce((n,v,i)=>n+v*[0.2126,0.7152,0.0722][i],0);
                      const sample=(element,token)=>{let bg=[255,255,255];const chain=[];for(let p=element;p;p=p.parentElement)chain.push(p);for(const p of chain.reverse())bg=over(rgb(getComputedStyle(p).backgroundColor),bg);const c=getComputedStyle(element),fg=over(rgb(c.color),bg),a=luminance(fg),b=luminance(bg),probe=document.createElement('span');probe.style.color='var('+token+')';document.body.append(probe);const wanted=getComputedStyle(probe).color;probe.remove();return {color:c.color,wanted,contrast:(Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)};};
                      return {kind:sample(document.querySelector('[data-fc-sheet] [name=kind]'),kind==='expense'?'--money-neg':'--money-pos'),expense:sample(document.querySelector('[data-fund-entry-actions] [data-action=fundExpense]'),'--money-neg'),deposit:sample(document.querySelector('[data-fund-entry-actions] [data-action=fundDeposit]'),'--paper')};
                    }""", kind)
                    for key, sampled in colors.items():
                        assert sampled['color'] == sampled['wanted'], (mode, accent, kind, key, sampled)
                        assert sampled['contrast'] >= 4.5, (mode, accent, kind, key, sampled)
                page.locator('.modal [data-action=close]').first.click()
                open_book()
        page.evaluate("document.documentElement.style.fontSize='200%'")
        for width in [320, 390, 430]:
            page.set_viewport_size({'width': width, 'height': 844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        page.evaluate("document.documentElement.style.fontSize=''")
        page.set_viewport_size({'width': 390, 'height': 844})
        shots = Path('/tmp') / ('cc4-' + os.environ.get('PAWDAYS_BROWSER', 'chromium') + '-' + served_sha256[:12])
        shots.mkdir(exist_ok=True)
        for mode in ['light', 'dark']:
            page.evaluate("mode=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode,accent:ACCENTS[0][0]}));applyAppearance()}", mode)
            page.screenshot(path=str(shots / (mode + '-ledger.png')), full_page=True)
            click('Entry')
            page.screenshot(path=str(shots / (mode + '-entry.png')), full_page=True)
            page.locator('.modal [data-action=close]').first.click()
            for tab in ['home', 'diary', 'health', 'walk', 'fund']:
                pd_nav(page,tab)
                assert page.evaluate('currentPet().id') == biscuit_id
                page.screenshot(path=str(shots / (mode + '-' + tab + '.png')), full_page=True)
            open_book()
        assert not errors, errors
        return {'browser': 'real controls', 'served_app_sha256': served_sha256, 'pet_id': pet_id, 'capabilities': 15,
                'downloads': ['csv', 'json', 'full_zip', 'existing_review_csv'], 'themes': 20, 'source_guard': True,
                'screenshots': str(shots)}
