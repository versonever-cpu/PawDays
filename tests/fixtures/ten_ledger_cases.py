"""Cycle 6: actual saved-ledger statements, exact integer strings and true downloads."""
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english


def run_ledger_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p);instrument_tracking(p)
        p.evaluate("""()=>{
          const r=(id,kind,minor,on,cat='',note='',currency,pet='wb-a')=>({id,pet_id:pet,kind,amount_minor:minor,occurred_on:on,category:cat,note,created_at:on+'T01:00:00.000Z',...(currency?{currency}:{})});
          meta.state.fund_transactions=[r('led-opening','deposit',10000,'2026-10-31'),r('led-food','expense',2500,'2026-11-03','Food','PRIVATE FOOD'),r('led-deposit','deposit',1200,'2026-11-04'),r('led-repeat-a','expense',500,'2026-11-04','Food','=FORMULA'),r('led-repeat-b','expense',500,'2026-11-06','Food'),r('led-zero','expense',0,'2026-11-07','Other','ZERO'),r('led-vet','expense',700,'2026-11-08','=Vet','<script>window.__ledgerXss=1</script>'),r('led-final','deposit',200,'2026-11-09'),r('led-euro','deposit',999,'2026-11-05','','','EUR'),r('led-foreign','deposit',99999,'2026-11-04','','FOREIGN PRIVATE','USD','wb-b')];
          saveGuest();window.__ledgerOriginal=JSON.stringify(meta.state);window.__ledgerStored=localStorage.getItem(STORE_KEY);
        }""")
        open_tool(p,'ledger');box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        box('from').fill('2026-11-03');box('to').fill('2026-11-09')
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        report=build();assert report['currency']=='USD' and report['opening_minor']=='10000' and report['closing_minor']=='7200' and report['closing']=='72.00'
        assert report['period_totals']=={'entries':7,'valid_entries':7,'unusable_entries':0,'deposits_minor':'1400','expenses_minor':'4200','net_minor':'-2800'}
        assert 'PRIVATE' not in json.dumps(report) and 'FOREIGN' not in json.dumps(report) and '<script>' not in json.dumps(report)
        assert all('record_id' not in r and 'note' not in r for r in report['tables']['detail'])
        assert report['tables']['foreign']==[{'entry':9,'original_date':'2026-11-05','currency':'EUR','kind':'deposit','amount_minor':'999'}]
        assert next(r for r in report['tables']['detail'] if r['amount_minor']=='0')['balance_minor']=='7700'
        assert next(r for r in report['tables']['daily'] if r['date']=='2026-11-05')['closing_minor']=='8200'
        pattern=report['tables']['patterns'][0];assert pattern['entries']==2 and pattern['amount_minor']=='500' and pattern['distinct_dates']==2 and pattern['shortest_interval_days']==2
        categories=report['tables']['categories'];assert next(r for r in categories if r['category']=='Food')['expense_minor']=='3500'
        assert sum(int(r['expense_minor']) for r in categories)==4200
        # Detail filters retain full-book running and closing balances.
        box('kind').select_option('expense');report=build();assert len(report['tables']['detail'])==5 and report['closing_minor']=='7200'
        assert next(r for r in report['tables']['detail'] if r['date']=='2026-11-04')['balance_minor']=='8200'
        box('kind').select_option('deposit');report=build();assert len(report['tables']['detail'])==2 and report['closing_minor']=='7200'
        box('kind').select_option('');box('query').fill('Food');report=build();assert len(report['tables']['detail'])==3 and report['closing_minor']=='7200' and report['visible_detail_totals']['expenses_minor']=='3500'
        box('query').fill('PRIVATE');report=build();assert not report['tables']['detail'] and report['closing_minor']=='7200'
        box('notes').check();report=build();assert len(report['tables']['detail'])==1 and report['tables']['detail'][0]['note']=='PRIVATE FOOD'
        box('query').fill('');box('minimum').fill('5');box('maximum').fill('5');report=build();assert len(report['tables']['detail'])==2 and report['closing_minor']=='7200'
        box('minimum').fill('10');box('maximum').fill('2');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('at least the minimum');assert box('maximum').input_value()=='2'
        box('minimum').fill('1e3');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('book currency')
        box('minimum').fill('');box('maximum').fill('');box('expected').fill('72.00');report=build();assert report['reconciliation']['state']=='arithmetic_matches' and report['reconciliation']['ledger_minus_external_minor']=='0'
        box('expected').fill('0');report=build();assert report['reconciliation']['external_closing_minor']=='0' and report['reconciliation']['ledger_minus_external_minor']=='7200'
        box('expected').fill('-1.00');report=build();assert report['reconciliation']['ledger_minus_external_minor']=='7300'
        box('bucket').select_option('month');report=build();assert len(report['tables']['cashflow'])==1 and report['tables']['cashflow'][0]['net_minor']=='-2800'
        box('bucket').select_option('week');report=build();assert len(report['tables']['cashflow'])==2
        box('ids').check()
        for name in ['detail','daily','cashflow','categories','patterns','foreign','review']:
            box('csv-table').select_option(name);report=build();actual=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert len(actual)==len(report['tables'][name])
            if name=='detail':assert next(r for r in actual if r['record_id']=='led-repeat-a')['note']=="'=FORMULA"
            if name=='categories':assert next(r for r in actual if r['expense_minor']=='700')['category']=="'=Vet"
            if name=='cashflow':assert all(not r['net_minor'].startswith("'") for r in actual)
        assert p.evaluate('window.__ledgerXss') is None
        assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__ledgerOriginal && localStorage.getItem(STORE_KEY)===__ledgerStored')
        action('month').click();assert box('from').input_value()=='2026-11-01'
        action('thirty').click();assert p.evaluate('([a,b])=>dayNumber(b)-dayNumber(a)',[box('from').input_value(),box('to').input_value()])==29
        box('from').fill('2026-11-09');box('to').fill('2026-11-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('on or after')
        action('reset').click();expect(box('notes')).not_to_be_checked();expect(box('ids')).not_to_be_checked()
        # A malformed earlier amount must make balances unknown, not silently zero.
        p.evaluate("meta.state.fund_transactions[0].amount_minor='10000'")
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed');action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');box('expected').fill('72');report=build()
        assert report['opening_known'] is False and report['opening_minor'] is None and report['closing_minor'] is None and report['reconciliation']['state']=='ledger_incomplete'
        assert all(r['closing_minor'] is None for r in report['tables']['daily'])
        # Large, individually safe source integers retain exact totals beyond Number precision.
        p.evaluate("""()=>{meta.state=JSON.parse(__ledgerOriginal);meta.state.fund_transactions=[{id:'big-a',pet_id:'wb-a',kind:'deposit',amount_minor:Number.MAX_SAFE_INTEGER,occurred_on:'2026-11-03'},{id:'big-b',pet_id:'wb-a',kind:'deposit',amount_minor:Number.MAX_SAFE_INTEGER,occurred_on:'2026-11-04'}]}""")
        action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');box('expected').fill('180143985094819.82');report=build();assert report['closing_minor']=='18014398509481982' and report['closing']=='180143985094819.82' and report['reconciliation']['state']=='arithmetic_matches'
        # Negative trusted arithmetic stays numeric text in CSV; untrusted notes remain escaped.
        p.evaluate("meta.state.fund_transactions=[{id:'negative',pet_id:'wb-a',kind:'expense',amount_minor:5,occurred_on:'2026-11-03',note:'-123'}]")
        action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');box('notes').check();report=build();actual=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert report['closing_minor']=='-5' and actual[0]['balance_minor']=='-5' and actual[0]['balance']=='-0.05' and actual[0]['note']=="'-123"
        # Unknown relevant dates are not silently discarded from the balance contract.
        p.evaluate("meta.state.fund_transactions=[{id:'undated',pet_id:'wb-a',kind:'deposit',amount_minor:100,occurred_on:'broken'}]")
        action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');report=build()
        assert report['opening_known'] is False and report['closing_minor'] is None and report['tables']['review']==[{'entry':1,'issue':'unreadable_date'}]
        # Whole-number NT$ inputs follow the same stored hundredths contract, without conversion.
        p.evaluate("meta.state.pets[0].profile_details.currency='TWD';meta.state.fund_transactions=[{id:'twd',pet_id:'wb-a',kind:'deposit',amount_minor:10000,occurred_on:'2026-11-03'}]")
        action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');box('expected').fill('100');report=build()
        assert report['currency']=='TWD' and report['closing_minor']=='10000' and report['reconciliation']['state']=='arithmetic_matches'
        box('expected').fill('100.5');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('whole numbers for NT$')
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=ledger]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,root,6,['from','to','kind','bucket','minimum','maximum','expected','csv-table','query','notes','ids'],['build','reset','launcher','month','thirty'])
        print('PASS cycle 6 ledger: ten statement/reconciliation capabilities, full-book balances under filters, exact large/negative minor units, unknown opening, zero, no currency conversion, seven real CSV tables/JSON and unchanged original records',flush=True)
