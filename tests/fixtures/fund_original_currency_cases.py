"""CC4: exact original-currency contracts and real local-trial controls/downloads.

The browser case requires root to embed the frozen module first. It performs no
cloud request and never treats source-only or VM checks as browser evidence.
"""
import csv
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


CONTRACT = r"""
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const context={crypto:require('node:crypto').webcrypto};
vm.createContext(context);vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.F=PawDaysFundOriginalCurrency;',context);
const F=context.F,eq=(a,b)=>assert.equal(JSON.stringify(a),JSON.stringify(b)),raises=fn=>assert.throws(fn);
const now='2026-11-16T04:00:00.000Z',day='2026-11-16';let seq=0;
let state={pets:[{id:'mochi',name:'Synthetic Mochi',fund_target_minor:99999,profile_details:{currency:'TWD',emergency:{phone:'PRIVATE PHONE'},visit_agendas:{secret:'PRIVATE AGENDA'}}},{id:'biscuit',name:'Synthetic Biscuit',profile_details:{currency:'USD'}}],fund_transactions:[{id:'legacy-split',pet_id:'mochi',kind:'expense',occurred_on:day,amount_minor:125,note:'legacy split cents'},{id:'legacy-unknown',pet_id:'mochi',kind:'deposit',occurred_on:day,amount_minor:555,note:'unknown currency'}]};
function run(kind,values={},record_id,operation_id='op-'+(++seq)){const before=JSON.stringify(state),result=F.change(state,'mochi',{kind,record_id,values,operation_id},now,day);assert.equal(JSON.stringify(state),before,'pure changes must not mutate source');if(result.next)state=result.next;return result;}
// CC4-01: create owns its currency; invalid amount/date/currency inputs reject.
eq(F.amount('１２．３４','USD'),1234);raises(()=>F.amount('1e3','USD'));raises(()=>F.amount('1,200','TWD'));raises(()=>F.amount('1.5','TWD'));raises(()=>F.amount('0','USD'));raises(()=>F.amount('1.234','USD'));
raises(()=>run('entry',{currency:'JPY',amount_minor:100,kind:'deposit',date:day,note:''}));raises(()=>run('entry',{currency:'USD',amount_minor:100,kind:'deposit',date:'2026-02-30',note:''}));raises(()=>run('entry',{currency:'USD',amount_minor:100,kind:'deposit',date:'2026-11-17',note:''}));
const first=run('entry',{currency:'USD',amount_minor:100,kind:'deposit',date:day,note:'=SUM(1,2)'}).receipt.record_ids[0];assert.equal(state.fund_transactions.find(r=>r.id===first).record_currency,'USD');
// CC4-02: future default, never a history rewrite.
run('default',{currency:'USD'});run('default',{currency:'TWD'});assert.equal(state.fund_transactions.find(r=>r.id===first).record_currency,'USD');assert.equal(state.fund_transactions.find(r=>r.id===first).amount_minor,100);
// CC4-03: explicitly review a legacy fractional TWD amount, exact units retained.
raises(()=>run('review',{currency:'TWD',original_minor:126,confirm:true},'legacy-split'));raises(()=>run('review',{currency:'TWD',original_minor:125,confirm:false},'legacy-split'));
run('review',{currency:'TWD',original_minor:125,confirm:true},'legacy-split');assert.equal(state.fund_transactions.find(r=>r.id==='legacy-split').amount_minor,125);assert.equal(state.fund_transactions.find(r=>r.id==='legacy-unknown').record_currency,undefined);
// CC4-04: known same-currency balances exclude unknown.
eq(F.totals(F.known(state.fund_transactions,'mochi','TWD')),{deposit:0,expense:125,net:-125});eq(F.totals(F.known(state.fund_transactions,'mochi','USD')),{deposit:100,expense:0,net:100});
// CC4-05: currency-pinned goal + achievement survive default changes.
run('goal',{currency:'USD',amount_minor:100});run('default',{currency:'USD'});const g=F.settings(state.pets[0]).goals[0];assert.equal(g.currency,'USD');assert.equal(g.history.length,1);assert.equal(g.history[0].currency,'USD');
// CC4-06: correction preserves row ID, changes no amount without explicit input.
raises(()=>run('edit',{currency:'TWD',amount_minor:200,kind:'deposit',date:day,note:'correction'},first));run('edit',{currency:'TWD',amount_minor:200,kind:'deposit',date:day,note:'correction',confirm_currency_change:true},first);assert.equal(state.fund_transactions.find(r=>r.id===first).amount_minor,200);
// CC4-07: classifications can be calculated only after explicit currency scope.
run('entry',{currency:'USD',amount_minor:250,kind:'expense',date:day,note:'分類：Vet\ncheckup'});run('entry',{currency:'TWD',amount_minor:500,kind:'expense',date:day,note:'分類：Vet\ncheckup'});assert.equal(F.totals(F.known(state.fund_transactions,'mochi','USD')).expense,250);
// CC4-08: period grouping retains each transaction's currency despite pet default.
const period=F.known(state.fund_transactions,'mochi','TWD').filter(r=>r.occurred_on>=day&&r.occurred_on<=day);assert.equal(F.totals(period).expense,625);
// CC4-09: scheduled template is pinned to USD; future default doesn't change use.
run('template',{currency:'USD',amount_minor:125,name:'Pinned food',category:'Food',repeat:'month',start:day,time:'09:30',count:2});const tid=F.settings(state.pets[0]).templates[0].id;run('default',{currency:'TWD'});const templateRow=run('template_use',{date:day},tid).receipt.record_ids[0];assert.equal(state.fund_transactions.find(r=>r.id===templateRow).record_currency,'USD');raises(()=>run('template_use',{date:day},tid));
// CC4-10: exact household shares, with fractional TWD preserved.
const splitId=run('split',{currency:'TWD',amount_minor:100,kind:'expense',date:day,note:'shared',names:['A','B','C'],weights:[1,1,1]}).receipt.record_ids[0];eq(state.fund_transactions.find(r=>r.id===splitId).record_household.shares.map(r=>r.amount_minor),[34,33,33]);
// CC4-11: paired manual exchange is one atomic pure result with shared source.
const fx={from_currency:'TWD',to_currency:'USD',from_minor:30000,to_minor:1000,date:day,rate:'0.03333333',rate_source:'Synthetic receipt',rate_date:day,rounding:'half-up',note:'manual exchange'};
const made=run('exchange',fx),fxIds=made.receipt.record_ids,fxGroup=state.fund_transactions.find(r=>r.id===fxIds[0]).record_fx.group_id;assert.equal(fxIds.length,2);eq(state.fund_transactions.filter(r=>fxIds.includes(r.id)).map(r=>r.record_currency),['TWD','USD']);raises(()=>run('edit',{currency:'TWD',amount_minor:100,kind:'expense',date:day,note:''},fxIds[0]));
// CC4-12: both endpoints corrected under their original stable IDs.
raises(()=>run('exchange_edit',{...fx,from_minor:31000},fxGroup));run('exchange_edit',{...fx,from_minor:31000,confirm:true},fxGroup);eq(state.fund_transactions.filter(r=>r.record_fx?.group_id===fxGroup).map(r=>r.id),fxIds);assert.equal(state.fund_transactions.find(r=>r.id===fxIds[0]).amount_minor,31000);
// CC4-13: withdrawal retains both originals but excludes both from active totals.
raises(()=>run('exchange_withdraw',{confirm:false},fxGroup));run('exchange_withdraw',{confirm:true},fxGroup);assert(state.fund_transactions.filter(r=>fxIds.includes(r.id)).every(r=>r.record_withdrawn_at===now));assert(!F.known(state.fund_transactions,'mochi','USD').some(r=>fxIds.includes(r.id)));
// CC4-14: deterministic entered-rate conversion is reference only.
const saved=JSON.stringify(state);assert.equal(F.converted(100,'0.335','half-up'),34);assert.equal(F.converted(100,'0.335','floor'),33);assert.equal(F.converted(100,'0.335','ceil'),34);raises(()=>F.converted(100,'0','floor'));assert.equal(JSON.stringify(state),saved);
// CC4-15: portable fund projection, safe CSV, exact cents and FX survive validation.
const fund=F.portable(state,'mochi'),encoded=JSON.stringify(fund);assert(!encoded.includes('PRIVATE PHONE'));assert(!encoded.includes('PRIVATE AGENDA'));eq(F.validatePortable(JSON.parse(encoded)),fund);assert(encoded.includes('legacy-unknown'));assert(encoded.includes('record_fx'));assert(encoded.includes('"amount_minor":125'));
const exported=F.csv([{...state.fund_transactions.find(r=>r.id===first),note:'=SUM(1,2)'}]);assert(exported.includes("'"+'=SUM(1,2)'));assert(exported.includes('record_currency'));assert(exported.includes('currency_metadata'));
// P1: same operation ID is accepted only with the exact canonical request.
const op='fixed-replay',req={currency:'USD'};run('default',req,undefined,op);const replay=run('default',{currency:'USD'},undefined,op);assert(replay.replayed);raises(()=>run('default',{currency:'TWD'},undefined,op));raises(()=>run('goal',{currency:'USD',amount_minor:0},undefined,op));
// P1: explicit household currency and all required metadata keys, no legacy bypass.
const bad=JSON.parse(JSON.stringify(state));const sh=bad.fund_transactions.find(r=>r.id===splitId);delete sh.record_household.currency;raises(()=>F.validateRows(bad.fund_transactions,bad.pets));const untagged=JSON.parse(JSON.stringify(state));const u=untagged.fund_transactions.find(r=>r.id==='legacy-unknown');u.record_household={version:1,total_minor:555,shares:[{name:'A',weight:1,amount_minor:555}]};raises(()=>F.validateRows(untagged.fund_transactions,untagged.pets));
const missing=JSON.parse(JSON.stringify(state));delete missing.fund_transactions.find(r=>r.id===first).record_currency_meta.operation_id;raises(()=>F.validateRows(missing.fund_transactions,missing.pets));const foreign=JSON.parse(JSON.stringify(state));foreign.fund_transactions.find(r=>r.id===first).pet_id='not-in-file';raises(()=>F.validateRows(foreign.fund_transactions,foreign.pets));
const missingPair=JSON.parse(JSON.stringify(state));missingPair.fund_transactions=missingPair.fund_transactions.filter(r=>r.id!==fxIds[0]);raises(()=>F.validateRows(missingPair.fund_transactions,missingPair.pets));
const privacy=JSON.parse(encoded);privacy.pet.profile_details={emergency:'leak'};raises(()=>F.validatePortable(privacy));
// Existing record-review source now honors original currency without BASE guessing.
const review={meta:{mode:'guest',user:null,busy:false,state},currentPet:()=>state.pets[0],uiCopy:(_z,en)=>en,petCurrency:p=>p.profile_details.currency,localDate:()=>day};
vm.createContext(review);vm.runInContext(fs.readFileSync(process.argv[2],'utf8')+';globalThis.R=PawDaysRecordReview;',review);
const snapshot=review.R.snapshot(),unknown=snapshot.rows.find(r=>r.key.includes('legacy-unknown'));
assert.equal(unknown.currency,'UNKNOWN');assert.equal(review.R.project(unknown,{}).currency,'unknown');
const reviewed=review.R.fundStats(snapshot.rows),scoped=F.totals(F.known(state.fund_transactions,'mochi',state.pets[0].profile_details.currency));assert.equal(reviewed.deposit,String(scoped.deposit));assert.equal(reviewed.expense,String(scoped.expense));assert.equal(reviewed.unknown,1);
const originallyUsd=snapshot.rows.find(r=>r.key.includes(templateRow));assert.equal(originallyUsd.currency,'USD');assert.equal(review.R.project(snapshot.rows.find(r=>r.key.includes(fxIds[0])),{}).status,'Withdrawn');
assert(!review.R.categoryStats(snapshot.rows).some(r=>r.category==='manual exchange'));
// Native multi-pet shared expenses remain one atomic known-currency batch.
const gs={pets:[{id:'ga',name:'A',profile_details:{currency:'TWD'}},{id:'gb',name:'B',profile_details:{currency:'TWD'}},{id:'gc',name:'C',profile_details:{currency:'TWD'}}],fund_transactions:[]},gp={currency:'TWD',confirm:true,amount_minor:100,split:'even',date:day,group_name:'Synthetic pets',category:'Food',note:'group test'};
const untouched=JSON.stringify(gs),gr=F.petGroupChange(gs,['ga','gb','gc'],gp,'group-op',now,day);assert.equal(JSON.stringify(gs),untouched);eq(gr.shares,[34,33,33]);assert.equal(gr.record_ids.length,3);assert(gr.next.fund_transactions.every(r=>r.record_currency==='TWD'));assert.equal(gr.next.fund_transactions.reduce((n,r)=>n+r.amount_minor,0),100);
raises(()=>F.petGroupChange(gs,['ga','gb'],{...gp,confirm:false},'group-unreviewed',now,day));const mixed=JSON.parse(untouched);mixed.pets[1].profile_details.currency='USD';raises(()=>F.petGroupChange(mixed,['ga','gb'],gp,'group-mixed',now,day));assert.equal(mixed.fund_transactions.length,0);raises(()=>F.petGroupChange(gs,['ga','missing'],gp,'group-foreign',now,day));raises(()=>F.petGroupChange(gs,['ga','ga'],gp,'group-duplicatepet',now,day));raises(()=>F.petGroupChange(gs,['ga','gb'],{...gp,amount_minor:1},'group-tiny',now,day));
const same=F.petGroupChange(gr.next,['ga','gb','gc'],gp,'group-op',now,day);assert.equal(same.next.fund_transactions.length,3);raises(()=>F.petGroupChange(gr.next,['ga','gb','gc'],{...gp,amount_minor:200},'group-op',now,day));
const firstOnly=F.petGroupChange(gs,['ga','gb'],{...gp,split:'first'},'group-first',now,day);assert.equal(firstOnly.record_ids.length,1);assert.equal(firstOnly.next.fund_transactions[0].amount_minor,100);
console.log('CC4 pure contract: 15 capabilities + invalid inputs, exact replay, privacy, strict metadata, scope, paired exchange and existing record-review unknown/original currency PASS; browser NOT RUN by this contract.');
"""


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
        expect(page.locator('[data-fc-legacy-bucket]')).to_contain_text('125')
        open_book()
        page.locator('[data-fc-unknown=cc4-legacy] [data-action=fcReview]').click()
        expect(page.locator('[data-fc-original-minor]')).to_contain_text('125')
        form('Review').locator('[name=currency]').select_option('TWD')
        save('Review')
        expect(page.locator('[data-fc-error]')).to_be_visible()
        form('Review').locator('[name=confirm]').check()
        save('Review')
        assert page.evaluate("meta.state.fund_transactions.find(r=>r.id==='cc4-legacy').amount_minor") == 125

        # Currency-aware edit retains ID and fractional TWD; explicit currency correction.
        page.locator('[data-fc-row=cc4-legacy] [data-action=fcEdit]').click()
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
        expect(form('Filter').locator('[name=from]')).to_have_value('2026-11-16')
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
        click('TemplateEdit')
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
            page.locator(f'.tabbar [data-tab={tab}]').click()
            assert page.evaluate('currentPet().id') == biscuit_id
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        open_book()
        expect(page.locator('[data-fc-sheet]')).not_to_contain_text('Synthetic USD')
        record('USD', '5', kind='deposit', note='Biscuit USD')
        page.locator('.modal [data-action=close]').first.click()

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
        page.evaluate('Storage.prototype.setItem=window.__fcSet')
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

        # English, all 20 themes, narrow screens, 200% text, real target rectangles.
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        open_book()
        expect(page.locator('.modal h2')).to_contain_text('Original-currency')
        for mode in ['light', 'dark']:
            for accent in page.evaluate('ACCENTS.map(r=>r[0])'):
                page.evaluate("([mode,accent])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode,accent}));applyAppearance()}", [mode, accent])
                for width in [320, 390, 430]:
                    page.set_viewport_size({'width': width, 'height': 844})
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                failures = page.locator('[data-fc-sheet] button,[data-fc-sheet] input,[data-fc-sheet] select').evaluate_all("els=>els.filter(e=>e.getClientRects().length&&e.type!=='checkbox').map(e=>({tag:e.tagName,h:e.getBoundingClientRect().height})).filter(e=>e.h<43.5)")
                assert not failures, failures
        page.evaluate("document.documentElement.style.fontSize='200%'")
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert not errors, errors
        return {'browser': 'real controls', 'served_app_sha256': served_sha256, 'pet_id': pet_id, 'capabilities': 15,
                'downloads': ['csv', 'json'], 'themes': 20, 'source_guard': True}
