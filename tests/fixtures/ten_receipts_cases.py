"""Cycle 4 browser acceptance; never changes receipts or repairs history links."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english


def seed_receipts(p):
    seed(p)
    p.evaluate("""()=>{
      const record=(id,on,note,pet='wb-a')=>({id,pet_id:pet,kind:'other',occurred_on:on,note,created_at:on+'T01:00:00.000Z'});
      const h1=record('rh-1','2026-11-03','Routine care | Brushing PRIVATE'),h2=record('rh-2','2026-11-04','Routine care | Brushing PRIVATE OLD'),h3=record('rh-3','2026-11-07','Routine care | Bath');
      const routine=(id,title,kind='brush')=>({id,pet_id:'wb-a',title,kind,repeat_unit:'week',repeat_every:1,repeat_times:1,anchor:'after_done',next_due_on:'2026-11-10',last_done_on:'2026-11-03',reminder_time:'09:00',paused:false,note:'PRIVATE CARE'});
      const log=(on,entries,version=1)=>({version,period_on:on,previous:{next_due_on:on,last_done_on:null,paused:false,schedule_anchor_on:null},entries});
      meta.state.health_records=[h1,{...h2,note:'Routine care | Brushing PRIVATE NEW'},h3,{...h3},record('rh-candidate','2026-11-06','Routine care | PRIVATE CANDIDATE'),record('rh-ordinary','2026-11-06','Ordinary original note'),record('rh-foreign','2026-11-07','Routine care | FOREIGN PRIVATE','wb-b')];
      meta.state.care_routines=[
       {...routine('rc-a','=Brushing'),repeat_times:2,completion_log:log('2026-11-03',[{slot:0,on:'2026-11-03',record:{...h1}},{slot:1,on:'2026-11-04',record:{...h2}}])},
       {...routine('rc-b','Bath','bath'),completion_log:log('2026-11-05',[{slot:0,on:'2026-11-05',record:record('rh-missing','2026-11-05','PRIVATE MISSING')}])},
       {...routine('rc-legacy','待梳毛','nail'),repeat_times:null,last_done_on:'2026-11-06',completion_log:null},
       {...routine('rc-shared','Shared reference'),completion_log:log('2026-11-03',[{slot:0,on:'2026-11-03',record:{...h1}}])},
       {...routine('rc-duplicate','Duplicate slots','bath'),repeat_times:2,completion_log:log('2026-11-07',[{slot:0,on:'2026-11-07',record:{...h3}},{slot:0,on:'2026-11-08',record:record('FOREIGN-EMBED','2026-11-08','FOREIGN EMBEDDED SECRET','wb-b')}])},
       {...routine('rc-version','Unsupported version'),completion_log:log('2026-11-08',[],2)},
       {...routine('rc-foreign','FOREIGN PRIVATE'),pet_id:'wb-b',completion_log:null}
      ];saveGuest();window.__receiptOriginal=JSON.stringify(meta.state);window.__receiptStored=localStorage.getItem(STORE_KEY);
    }""")


def run_ten_receipts_cases(pw,root):
    with document_test_page(pw,root) as (p,site):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_receipts(p);instrument_tracking(p);open_tool(p,'receipts')
        box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        for field in box('routine').all():
            old=field.is_checked();field.set_checked(not old);field.set_checked(old)
        box('from').fill('2026-11-03');box('to').fill('2026-11-09')
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        report=build();tables=report['tables'];rows=tables['details']['rows'];assert len(rows)==7,rows
        assert not any(s in json.dumps(report) for s in ['PRIVATE','FOREIGN','rh-1','rc-a']) and 'pet_name' not in report
        expected={'match':2,'changed':1,'missing':1,'legacy':1,'duplicate':1,'foreign':1}
        assert {state:sum(r['link']==state for r in rows) for state in expected}==expected
        assert len(tables['changes']['rows'])==1 and tables['changes']['rows'][0]['field']=='note' and tables['changes']['rows'][0]['before'] is None and tables['changes']['rows'][0]['values_included'] is False
        assert sum(r['claim_count']==2 for r in rows)==2
        unsupported=next(r for r in tables['periods']['rows'] if r['routine']=='Unsupported version');assert unsupported['retained_receipts'] is None and unsupported['receipt_version']==2
        legacy=next(r for r in tables['periods']['rows'] if r['routine']=='待梳毛');assert legacy['legacy_date_only'] is True and legacy['effective_repetitions']==1 and legacy['repetition_source']=='documented_legacy_default'
        assert not tables['candidates']['rows']
        for state,count in expected.items():
            box('link').select_option(state);assert len(build()['tables']['details']['rows'])==count
        box('link').select_option('unreadable');assert not build()['tables']['details']['rows'];box('link').select_option('')
        box('kind').select_option('bath');assert len(build()['tables']['details']['rows'])==3
        box('kind').select_option('nail');assert len(build()['tables']['details']['rows'])==1
        box('kind').select_option('brush');assert len(build()['tables']['details']['rows'])==3;box('kind').select_option('')
        box('review').check();assert len(build()['tables']['details']['rows'])==6;box('review').uncheck()
        box('undated').uncheck();assert len(build()['tables']['details']['rows'])==6;box('undated').check()
        box('query').fill('PRIVATE');report=build();assert not report['tables']['details']['rows'] and not report['tables']['issues']['rows']
        box('notes').check();report=build();assert report['tables']['details']['rows'] and 'PRIVATE' in json.dumps(report) and 'FOREIGN' not in json.dumps(report)
        box('query').fill('brushing');box('case').check();assert not build()['tables']['details']['rows'];box('case').uncheck();matching=build()['tables']['details']['rows'];assert len(matching)==3,matching
        box('query').fill('');box('candidates').check();report=build();assert len(report['tables']['candidates']['rows'])==1 and report['tables']['candidates']['rows'][0]['relationship']=='unconfirmed_candidate'
        assert 'PRIVATE OLD' in report['tables']['changes']['rows'][0]['before'] and 'PRIVATE NEW' in report['tables']['changes']['rows'][0]['after']
        box('identifiers').check();box('pet-name').check();report=build();assert report['pet_name']=='Mochi' and any(r.get('health_id')=='rh-1' for r in report['tables']['details']['rows'])
        assert 'FOREIGN-EMBED' not in json.dumps(report) and 'FOREIGN EMBEDDED SECRET' not in json.dumps(report)
        for order in ['date','routine','link']:
            box('order').select_option(order);assert len(build()['tables']['details']['rows'])==7
        for table in ['details','linkage','changes','periods','issues','candidates']:
            box('csv-table').select_option(table);report=build();rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert len(rows)==len(report['tables'][table]['rows']) and all(r['pet_name']=='Mochi' for r in rows)
            if table=='details':assert any(r['routine']=="'=Brushing" for r in rows)
        for key,span in [('receipt-seven',6),('receipt-thirty',29)]:
            action(key).click();assert p.evaluate('([a,b])=>dayNumber(b)-dayNumber(a)',[box('from').input_value(),box('to').input_value()])==span
        box('from').fill('2026-11-09');box('to').fill('2026-11-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('on or after')
        action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');build();assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__receiptOriginal && localStorage.getItem(STORE_KEY)===__receiptStored')
        p.evaluate("meta.state.health_records[0].note='Changed externally'")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        # A parseable-but-impossible calendar date must stay an issue; JavaScript
        # Date.parse alone silently normalizes February 30 into March.
        p.evaluate("meta.state.care_routines[0].completion_log.entries[0].record.created_at='2026-02-30T01:00:00.000Z'")
        action('reset').click();report=build();assert any(r['issue']=='time' for r in report['tables']['issues']['rows']);assert any(r['field']=='created_at' and r['before']=='2026-02-30T01:00:00.000Z' for r in report['tables']['changes']['rows'])
        p.evaluate("meta.state.care_routines[0].completion_log.entries[0].record.created_at='2026-11-03T01:00:00'")
        action('reset').click();report=build();assert any(r['issue']=='time' for r in report['tables']['issues']['rows'])
        action('reset').click();action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=receipts]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,site,4,['routine','from','to','link','kind','order','csv-table','query','case','undated','review','candidates','notes','identifiers','pet-name'],['build','reset','launcher','receipt-seven','receipt-thirty'])
        print('PASS cycle 4 receipts: supported snapshot/live linkage, explicit unknown periods, slot/shared-ID issues, legacy markers, opt-in candidates, six actual CSV tables/JSON, privacy and unchanged source',flush=True)
