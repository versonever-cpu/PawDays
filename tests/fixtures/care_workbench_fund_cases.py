from playwright.sync_api import expect
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.document_browser_cases import document_test_page
import csv,io,json


def run_fund_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        p.evaluate("meta.state.fund_transactions=[{id:'fund-in',pet_id:'wb-a',kind:'deposit',amount_minor:10000,occurred_on:'2026-11-08',note:'Synthetic deposit'},{id:'fund-out',pet_id:'wb-a',kind:'expense',amount_minor:2500,occurred_on:'2026-11-08',note:'Synthetic expense'},{id:'fund-foreign',pet_id:'wb-b',kind:'expense',amount_minor:999999,occurred_on:'2026-11-08',note:'FOREIGN'}];saveGuest();window.__wbOriginal=JSON.stringify(meta.state);window.__wbStored=localStorage.getItem(STORE_KEY)")
        open_tool(p,'fund');box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        expect(box('opening')).to_be_disabled()
        box('deposit-0').fill('12.34');box('expense-0').fill('20');box('reserve').fill('10');box('target').fill('100');box('monthly-in').fill('15');box('monthly-out').fill('5');box('months').fill('3');box('start').fill('2027-01-31');box('split').fill('12.34');box('weights').fill('1,2,1');action('build').click()
        expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        report=json.loads(download(p,'json'))
        assert report['currency']=='USD' and report['opening_minor']==7500
        assert report['closing_minor']==6734 and report['available_minor']==5734 and report['gap_minor']==4266
        assert report['months_to_target']==5 and report['extra_monthly_minor']==422
        assert [r['amount_minor'] for r in report['shares']]==[309,617,308]
        assert sum(r['amount_minor'] for r in report['shares'])==1234
        assert [r['date'] for r in report['projection']]==['2027-02-28','2027-03-31','2027-04-30']
        assert report['projection'][-1]['closing_minor']==9734
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert rows[-1]['closing_amount']=='97.34'
        action('add-deposit').click();box('deposit-1').fill('0.29');action('build').click()
        assert json.loads(download(p,'json'))['closing_minor']==6763
        action('add-expense').click();box('expense-2').fill('0.01');action('build').click()
        assert json.loads(download(p,'json'))['closing_minor']==6762
        p.locator('[data-wb-scenario-row="expense-2"] [data-wb-action=remove]').click()
        p.locator('[data-wb-scenario-row="deposit-1"] [data-wb-action=remove]').click()
        box('weights').fill('1,0');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('positive whole-number weights')
        assert box('weights').input_value()=='1,0'
        box('weights').fill('1,2,1');box('split').fill('1.001');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('two decimal places')
        assert box('split').input_value()=='1.001'
        box('split').fill('0');box('months').fill('0');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('1 to 24')
        box('months').fill('3');box('override').check();expect(box('opening')).to_be_enabled();box('opening').fill('-100')
        while p.locator('[data-wb-scenario-row]').count():p.locator('[data-wb-scenario-row]').first.locator('[data-wb-action=remove]').click()
        box('monthly-in').fill('0');box('monthly-out').fill('5');action('build').click()
        report=json.loads(download(p,'json'));assert report['closing_minor']==-10000 and report['months_to_target'] is None
        assert report['available_minor']==-11000
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert rows[0]['closing_amount']=='-105'
        box('override').uncheck();expect(box('opening')).to_be_disabled()
        action('reset').click();assert box('reserve').input_value()=='0'
        check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal && localStorage.getItem(STORE_KEY)===__wbStored')
        p.evaluate("meta.currentPet='wb-b';render()")
        open_tool(p,'fund');box('split').fill('1.25');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('whole numbers for NT$')
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal')
        assert not errors,errors
        print('PASS cycle 3: ten hypothetical fund features, cents, weighted exact splits, negatives, currency isolation, date clamping and no ledger writes',flush=True)
