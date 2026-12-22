"""Cycle 3 browser acceptance. Run only after the parent integrates the new module."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english


def seed_doses(p):
    seed(p)
    p.evaluate("""()=>{
      const baseMed={pet_id:'wb-a',repeat_kind:'daily',start_on:'2026-01-01',reminder_time:'08:00',dose_times:['08:00','23:30']};
      const a={...baseMed,id:'dh-a',name:'=Supplement A',active:true,dose:'PRIVATE DOSE',instructions:'PRIVATE DIRECTIONS'},b={...baseMed,id:'dh-b',name:'待吃藥',active:false,dose:'',instructions:''};
      meta.state.medications=[a,b,{id:'dh-foreign',pet_id:'wb-b',name:'FOREIGN PRIVATE',active:true}];
      const base={pet_id:'wb-a',dose_time:'08:00',status:'taken',created_at:'2026-11-09T01:00:00.000Z'};
      meta.state.medication_logs=[
       {...base,id:'dh-1',medication_id:a.id,dose_on:'2026-11-03',given_at:'2026-11-03T00:10:00.000Z',note:'PRIVATE NOTE',recorded_by_name:'PRIVATE RECORDER',recorded_by:'private-recorder-id'},
       {...base,id:'dh-2',medication_id:a.id,dose_on:'2026-11-03',status:'skipped',given_at:null},
       {...base,id:'dh-3',medication_id:a.id,dose_on:'2026-11-04',dose_time:'23:30',given_at:'2026-11-04T16:15:00.000Z'},
       {...base,id:'dh-4',medication_id:b.id,dose_on:'2026-11-05',dose_time:'20:00',given_at:null},
       {...base,id:'dh-5',medication_id:b.id,dose_on:'2026-11-06',dose_time:'',status:'legacy',given_at:'not-a-date'},
       {...base,id:'dh-6',medication_id:'dh-foreign',dose_on:'2026-11-07',given_at:'2026-11-07T00:00:00.000Z'},
       {...base,id:'dh-7',medication_id:b.id,dose_on:'',given_at:'2026-11-08T00:00:00.000Z'},
       {...base,id:'dh-8',pet_id:'wb-b',medication_id:'dh-foreign',dose_on:'2026-11-08',note:'FOREIGN PRIVATE',given_at:'2026-11-08T00:00:00.000Z'}
      ];saveGuest();render();window.__doseHistoryOriginal=JSON.stringify(meta.state);window.__doseHistoryStored=localStorage.getItem(STORE_KEY);
    }""")


def run_ten_doses_cases(pw,root):
    with document_test_page(pw,root) as (p,site):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_doses(p);instrument_tracking(p);open_tool(p,'doses')
        box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        for field in box('medicine').all():
            old=field.is_checked();field.set_checked(not old);field.set_checked(old)
        box('from').fill('2026-11-03');box('to').fill('2026-11-09');box('offset').fill('480')
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        report=build();rows=report['tables']['details']['rows'];assert len(rows)==6,rows
        assert not any(s in json.dumps(report) for s in ['PRIVATE','FOREIGN','private-recorder-id']) and 'pet_name' not in report
        assert all('id' not in r and 'note' not in r and 'recorder' not in r for r in rows)
        assert sorted(r['comparison_minutes'] for r in rows if r['comparison_minutes'] is not None)==[10,45]
        cross=next(r for r in rows if r['cross_day'] is True);assert cross['original_date']=='2026-11-04' and cross['actual_local_date']=='2026-11-05' and cross['actual_local_time']=='00:15:00'
        missing=next(r for r in rows if r['original_date']=='2026-11-05');assert missing['given_at']=='' and missing['comparison_minutes'] is None
        assert len(report['tables']['duplicates']['rows'])==2
        summary=report['tables']['medicine']['rows'];assert sum(r['given'] for r in summary)==4 and sum(r['skipped'] for r in summary)==1 and sum(r['unknown'] for r in summary)==1
        for state,count in [('taken',4),('skipped',1),('unknown',1)]:
            box('status').select_option(state);assert len(build()['tables']['details']['rows'])==count
        box('status').select_option('')
        for state,count in [('known',3),('missing',2),('invalid',1)]:
            box('time-state').select_option(state);assert len(build()['tables']['details']['rows'])==count
        box('time-state').select_option('');box('cross-day').check();assert len(build()['tables']['details']['rows'])==1;box('cross-day').uncheck()
        box('duplicates').check();assert len(build()['tables']['details']['rows'])==2;box('duplicates').uncheck()
        box('minimum').fill('0');box('maximum').fill('10');assert len(build()['tables']['details']['rows'])==1
        box('maximum').fill('-1');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('at least the minimum');assert box('maximum').input_value()=='-1'
        box('minimum').fill('1e3');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('six decimal');box('minimum').fill('');box('maximum').fill('')
        box('offset').fill('0');report=build();assert any(r['comparison_minutes']==-470 for r in report['tables']['details']['rows']);box('offset').fill('900');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('840');assert box('offset').input_value()=='900';box('offset').fill('480')
        box('query').fill('PRIVATE');report=build();assert not report['tables']['details']['rows']
        box('notes').check();assert len(build()['tables']['details']['rows'])==1;box('notes').uncheck();box('recorder').check();assert len(build()['tables']['details']['rows'])==1
        box('recorder').uncheck();box('directions').check();assert len(build()['tables']['details']['rows'])==3
        box('directions').uncheck();box('query').fill('supplement');box('case').check();assert not build()['tables']['details']['rows'];box('case').uncheck();assert len(build()['tables']['details']['rows'])==3;box('query').fill('')
        box('orphans').check();report=build();assert len(report['tables']['details']['rows'])==7 and any(not r['linked'] for r in report['tables']['details']['rows']);assert 'FOREIGN' not in json.dumps(report)
        box('undated').uncheck();assert len(build()['tables']['details']['rows'])==6;box('undated').check()
        box('notes').check();box('recorder').check();box('directions').check();box('identifiers').check();box('pet-name').check()
        for order in ['date','actual','medicine','difference']:
            box('order').select_option(order);report=build();assert len(report['tables']['details']['rows'])==7
        assert report['pet_name']=='Mochi' and any(r.get('recorder_id')=='private-recorder-id' for r in report['tables']['details']['rows'])
        assert any(r['medicine']=='待吃藥' for r in report['tables']['details']['rows'])
        for table in ['details','medicine','day','duplicates','issues']:
            box('csv-table').select_option(table);report=build();csv_rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert len(csv_rows)==len(report['tables'][table]['rows']);assert all(r['pet_name']=='Mochi' for r in csv_rows)
            if table=='details':assert any(r['medicine']=="'=Supplement A" for r in csv_rows)
        for key,span in [('dose-seven',6),('dose-thirty',29)]:
            action(key).click();assert p.evaluate('([a,b])=>dayNumber(b)-dayNumber(a)',[box('from').input_value(),box('to').input_value()])==span
        box('from').fill('2026-11-09');box('to').fill('2026-11-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('on or after')
        action('reset').click();build();assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__doseHistoryOriginal && localStorage.getItem(STORE_KEY)===__doseHistoryStored')
        p.evaluate("meta.state.medication_logs[0].given_at='2026-11-03T01:00:00.000Z'")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        # Reopening accepts a fresh source snapshot, preserving an entered offset
        # exactly while deriving the comparison independently of that spelling.
        p.evaluate("meta.state.medication_logs[0].given_at='2026-11-03T08:10:00+08:00'")
        action('reset').click();report=build();offset_row=next(r for r in report['tables']['details']['rows'] if r['given_at']=='2026-11-03T08:10:00+08:00');assert offset_row['comparison_minutes']==10
        p.evaluate("meta.state.medication_logs[0].given_at='2026-02-30T08:10:00+08:00'")
        action('reset').click();report=build();invalid=next(r for r in report['tables']['details']['rows'] if r['given_at']=='2026-02-30T08:10:00+08:00');assert invalid['time_state']=='invalid' and invalid['comparison_minutes'] is None and invalid['actual_local_date']==''
        action('reset').click();action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=doses]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,site,3,['medicine','from','to','offset','status','time-state','order','minimum','maximum','query','case','orphans','undated','cross-day','duplicates','notes','recorder','directions','identifiers','pet-name','csv-table'],['build','reset','launcher','dose-seven','dose-thirty'])
        print('PASS cycle 3 doses: actual-offset comparisons, cross-date/unknown-time review, candidate slots, status matrices, privacy, five CSV tables/JSON and unchanged source',flush=True)
