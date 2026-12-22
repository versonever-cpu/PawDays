"""Cycle 5: real activity controls and independently expected original-time totals."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english


def run_activity_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p);instrument_tracking(p)
        p.evaluate("""()=>{
          const row=(id,type,start,end,duration,note='',pet='wb-a')=>({id,pet_id:pet,activity_type:type,started_at:start,ended_at:end,duration_seconds:duration,note});
          meta.state.walk_sessions=[
            row('act-zero','walk','2026-11-03T00:00:00.000Z','2026-11-03T00:00:00.000Z',0),
            row('act-paused','walk','2026-11-03T23:50:00.000Z','2026-11-04T00:20:00.000Z',1200,'PRIVATE WALK'),
            row('act-unknown','play','2026-11-04T01:00:00.000Z','2026-11-04T01:15:00.000Z',null),
            row('act-overlap','walk','2026-11-03T23:55:00.000Z','2026-11-04T00:05:00.000Z',600),
            row('act-long','play','2026-11-06T00:00:00.000Z','2026-11-06T02:00:00.000Z',7200,'<script>window.__activityXss=1</script> PRIVATE PLAY'),
            row('act-string','other','2026-11-07T07:00:00.000Z','broken','12','=FORMULA'),
            row('act-unplaced','walk','broken','',10),
            row('act-prior','walk','2026-11-02T10:00:00.000Z','2026-11-02T10:10:00.000Z',600),
            row('act-foreign','walk','2026-11-03T00:00:00.000Z','2026-11-03T01:00:00.000Z',3600,'FOREIGN PRIVATE','wb-b')];
          saveGuest();window.__activityOriginal=JSON.stringify(meta.state);window.__activityStored=localStorage.getItem(STORE_KEY);
        }""")
        open_tool(p,'activity');box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        box('from').fill('2026-11-03');box('to').fill('2026-11-09')
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        report=build();assert report['summary']=={'entries':6,'known_durations':4,'unknown_durations':2,'seconds':9000,'precision_limited':False},report['summary']
        assert 'PRIVATE' not in json.dumps(report) and 'FOREIGN' not in json.dumps(report)
        assert all('record_id' not in r and 'note' not in r for r in report['tables']['detail'])
        paused=next(r for r in report['tables']['detail'] if r['duration_seconds']==1200);assert paused['elapsed_seconds']==1800 and paused['unrecorded_elapsed_seconds']==600 and paused['interval_state']=='elapsed_exceeds_recorded'
        assert len(report['tables']['crossing'])==2 and report['tables']['overlaps']==[{'first_entry':2,'second_entry':4,'overlap_seconds':600}]
        missing=next(r for r in report['tables']['daily'] if r['date']=='2026-11-05');assert missing['entries']==0 and missing['seconds'] is None and missing['state']=='no_saved_entries'
        assert next(r for r in report['tables']['bins'] if r['band']=='zero')['entries']==1
        assert next(r for r in report['tables']['bins'] if r['band']=='unknown')['unknown_durations']==2
        assert next(r for r in report['tables']['hours'] if r['start_hour']==23)['entries']==2
        previous=next(r for r in report['tables']['comparison'] if r['type']=='walk');assert previous['current_known_seconds']==1800 and previous['previous_known_seconds']==600
        assert {'unreadable_start','unreadable_end','unknown_recorded_duration'}<={r['issue'] for r in report['tables']['review']}
        box('basis').select_option('device');report=build();assert report['calendar_basis']=='device' and report['device_zone']=='Asia/Taipei' and not report['tables']['crossing']
        assert next(r for r in report['tables']['detail'] if r['duration_seconds']==1200)['date']=='2026-11-04'
        box('basis').select_option('utc');box('unit').select_option('minutes');report=build();row=next(r for r in report['tables']['detail'] if r['duration_seconds']==1200);assert row['preview_duration']==20 and row['preview_unit']=='minutes' and row['duration_seconds']==1200
        for kind,count in [('walk',3),('play',2),('unknown',1)]:
            box('kind').select_option(kind);report=build();assert report['summary']['entries']==count
            if kind=='unknown':assert report['summary']['seconds'] is None
        box('kind').select_option('');box('unit').select_option('seconds');box('minimum').fill('0');box('maximum').fill('0');report=build();assert report['summary']['entries']==3 and report['summary']['known_durations']==1 and report['summary']['seconds']==0
        box('unknown').uncheck();report=build();assert report['summary']['entries']==1
        box('minimum').fill('10');box('maximum').fill('2');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('at least the minimum');assert box('maximum').input_value()=='2'
        box('minimum').fill('1e3');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('non-negative seconds')
        box('minimum').fill('');box('maximum').fill('');box('unknown').check();box('query').fill('PRIVATE');report=build();assert report['summary']['entries']==0
        box('notes').check();report=build();assert report['summary']['entries']==2 and 'PRIVATE' in json.dumps(report)
        assert p.evaluate('window.__activityXss') is None
        box('query').fill('');box('ids').check()
        for name in ['detail','daily','weekly','hours','bins','overlaps','crossing','comparison','review']:
            box('csv-table').select_option(name);report=build();actual=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert len(actual)==len(report['tables'][name])
            if name=='detail':assert next(r for r in actual if r['record_id']=='act-string')['note']=="'=FORMULA"
        assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__activityOriginal && localStorage.getItem(STORE_KEY)===__activityStored')
        for key,span in [('seven',6),('thirty',29)]:
            action(key).click();assert p.evaluate('([a,b])=>dayNumber(b)-dayNumber(a)',[box('from').input_value(),box('to').input_value()])==span
        box('from').fill('2026-11-09');box('to').fill('2026-11-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('on or after')
        action('reset').click();expect(box('notes')).not_to_be_checked();expect(box('ids')).not_to_be_checked();report=build()
        p.evaluate("meta.state.walk_sessions[0].duration_seconds=1")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        # Unsupported fractional source precision remains unknown, never rounded to a false total.
        p.evaluate("meta.state.walk_sessions=[{id:'sub-ms',pet_id:'wb-a',activity_type:'walk',started_at:'2026-11-04T00:00:00.000Z',ended_at:'2026-11-04T00:00:01.000Z',duration_seconds:0.0004},{id:'exact-ms',pet_id:'wb-a',activity_type:'walk',started_at:'2026-11-04T01:00:00.000Z',ended_at:'2026-11-04T01:00:02.000Z',duration_seconds:1.001}]")
        action('reset').click();box('from').fill('2026-11-03');box('to').fill('2026-11-09');report=build()
        assert report['summary']['known_durations']==1 and report['summary']['unknown_durations']==1 and report['summary']['seconds']==1.001
        assert next(r for r in report['tables']['detail'] if r['started_at']=='2026-11-04T00:00:00.000Z')['duration_seconds'] is None
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=activity]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,root,5,['from','to','basis','kind','minimum','maximum','unit','csv-table','query','notes','unknown','ids'],['build','reset','launcher','seven','thirty'])
        print('PASS cycle 5 activity: ten interval/statement capabilities, UTC/device dates, pauses/unknown/zero, overlaps, nine real CSV tables, JSON, privacy and original records',flush=True)
