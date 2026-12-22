"""Cycle 2: independently expected totals, missing data, versions and real files."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import download,check_workbench_ui
from fixtures.tracking_review_cases import seed_tracking,load_tracking,set_window,instrument_tracking,tracking_evidence,assert_tracking_english


def run_tracking_statistics_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p);instrument_tracking(p);load_tracking(p,'statistics');set_window(p)
        box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        for field in p.locator('[data-wb-input=tracker]:enabled').all():
            prior=field.is_checked();field.set_checked(not prior);field.set_checked(prior)
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        report=build();assert report['schema']=='pawdays-tracking-statistics'
        assert report['previous_from']=='2026-10-27' and report['previous_to']=='2026-11-02'
        assert 'PRIVATE' not in json.dumps(report) and 'FOREIGN' not in json.dumps(report) and '<script>' not in json.dumps(report)
        assert 'pet_name' not in report and report['text_values_included'] is False
        tables=report['tables'];numeric=tables['numeric']['rows'];assert len(numeric)==2,numeric
        ml=next(r for r in numeric if r['unit']=='mL');litres=next(r for r in numeric if r['unit']=='L')
        assert {k:ml[k] for k in ['entries','sum','mean','median','minimum','maximum','sum_precision_limited']}=={'entries':3,'sum':0.3,'mean':0.1,'median':0.1,'minimum':0,'maximum':0.2,'sum_precision_limited':False},ml
        assert litres['entries']==1 and litres['sum']==0.5 and litres['definition_version']==2
        previous=next(r for r in tables['previous']['rows'] if r['unit']=='mL');assert previous['current_entries']==3 and previous['previous_entries']==1 and previous['entry_change']==2 and previous['previous_mean']==2 and previous['mean_change']==-1.9
        no_previous=next(r for r in tables['previous']['rows'] if r['unit']=='L');assert no_previous['previous_entries']==0 and no_previous['previous_mean'] is None and no_previous['mean_change'] is None
        coverage=tables['coverage']['rows'];assert len(coverage)==7 and sum(r['entries'] for r in coverage)==9
        empty=next(r for r in coverage if r['original_date']=='2026-11-05');assert empty=={'original_date':'2026-11-05','entries':0,'trackers':0,'state':'no_entries'}
        bools=tables['boolean']['rows'];assert len(bools)==1 and bools[0]['yes']==1 and bools[0]['no']==1 and bools[0]['entries']==2
        assert tables['text']['rows'][0]['value'] is None and tables['text']['rows'][0]['entries']==2
        assert any(r['tracker']=='=Food' and r['bucket']=='19:00–19:59' for r in tables['time']['rows'])
        water=[r for r in tables['versions']['rows'] if r['tracker']=='Water'];assert {(r['definition_version'],r['unit'],r['entries']) for r in water}=={(1,'mL',3),(2,'L',1)}
        assert sum(r['calendar_days'] for r in tables['weekday']['rows'])==7 and sum(r['entries'] for r in tables['weekday']['rows'])==9
        # Date buckets do not combine definition versions or units.
        for bucket,expected in [('day',3),('week',2),('month',2)]:
            box('bucket').select_option(bucket);report=build();rows=report['tables']['buckets']['rows'];assert len(rows)==expected,(bucket,rows)
            assert sum(r['entries'] for r in rows)==4 and {r['unit'] for r in rows}=={'mL','L'}
        for width in ['1','3','6']:
            box('time-width').select_option(width);report=build();assert report['time_bin_hours']==int(width)
        box('time-basis').select_option('value');report=build();rows=report['tables']['time']['rows'];assert len(rows)==1 and rows[0]['tracker']=='Sleep time' and rows[0]['bucket']=='18:00–23:59' and rows[0]['basis']=='original_time_value'
        box('time-basis').select_option('event');box('text-values').check();report=build();assert report['tables']['text']['rows'][0]['value']=='<script>window.__trackingXss=1</script>'
        assert p.evaluate('window.__trackingXss') is None
        box('pet-name').check();report=build();assert report['pet_name']=='Mochi'
        # Every CSV section is really downloaded and compared to the JSON table.
        for name in ['numeric','buckets','previous','coverage','boolean','text','time','versions','weekday']:
            box('csv-table').select_option(name);report=build();rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))
            assert len(rows)==len(report['tables'][name]['rows']) and all(r['pet_name']=='Mochi' for r in rows)
            if name=='text':assert rows[0]['tracker']=="'=Food" and '<script>' in rows[0]['value']
        box('text-values').uncheck();box('pet-name').uncheck();box('previous').uncheck();report=build();assert report['previous_from'] is None and not report['tables']['previous']['rows']
        box('previous').check();box('archived').check();p.locator('[data-wb-input=tracker][value=tr-archived]').check();report=build();assert sum(r['entries'] for r in report['tables']['coverage']['rows'])==10
        assert any(r['tracker']=='待吃藥' and r['active'] is False for r in report['tables']['versions']['rows'])
        for key,span in [('range7',6),('range30',29),('range90',89)]:
            action(key).click();assert p.evaluate('([a,b])=>dayNumber(b)-dayNumber(a)',[box('from').input_value(),box('to').input_value()])==span
        box('from').fill('2026-11-09');box('to').fill('2026-11-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('on or after')
        box('from').fill('1900-01-01');box('to').fill('1900-01-02');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('previous window');assert box('from').input_value()=='1900-01-01'
        action('reset').click();expect(p.locator('[data-tracking-source]')).to_have_text('Not loaded.');action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 5');set_window(p)
        report=build();assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.locator('[data-wb-export=ics],[data-wb-export=txt]').count()==0
        assert p.evaluate('JSON.stringify(meta.state)===__trackingData') and p.evaluate('customStoredRaw().then(x=>x===__trackingRaw)')
        # Add valid synthetic precision/format transitions; the tools still never write.
        p.evaluate("""async()=>{const raw=await customStoredRaw();let s=JSON.parse(raw),i=0;const now='2026-11-09T04:00:00.000Z';const apply=(kind,id,base,values)=>{s=CT.apply(s,'wb-a',{op_id:'stats-extra-'+(++i),kind,id,base,values},now).snapshot};const def=(id,name,kind,unit)=>apply('define',id,0,{name,kind,unit,min:null,max:null});const record=(tracker,id,value,version=1)=>{const d=CT.pet(s,'wb-a').definitions.find(d=>d.id===tracker);apply('record',id,d.revision,{tracker_id:tracker,definition_version:version,event:{occurred_on:'2026-11-09',occurred_at:'2026-11-09T00:00:00.000Z',utc_offset_minutes:480,value,note:''}})};def('stats-huge','Large values','number','g');for(let n=0;n<10;n++)record('stats-huge','stats-big-'+n,1e9);def('stats-mixed','Format changed','number','g');record('stats-mixed','stats-number',0.4);apply('revise','stats-mixed',1,{definition:{name:'Format changed',kind:'check',unit:'',min:null,max:null},confirm_schema_change:true});record('stats-mixed','stats-check',false,2);await replaceCustomSnapshot(JSON.stringify(s),raw);window.__statsExtendedRaw=await customStoredRaw()}""")
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Tracking sources changed')
        action('reset').click();action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 7 trackers / 24 entries');set_window(p)
        report=build();big=next(r for r in report['tables']['numeric']['rows'] if r['tracker']=='Large values');assert big['entries']==10 and big['sum'] is None and big['sum_precision_limited'] is True and big['mean']==1e9
        mixed=next(r for r in report['tables']['numeric']['rows'] if r['tracker']=='Format changed');assert mixed['entries']==1 and mixed['sum']==0.4
        flag=next(r for r in report['tables']['boolean']['rows'] if r['tracker']=='Format changed');assert flag['entries']==1 and flag['no']==1 and flag['definition_version']==2
        assert p.evaluate('customStoredRaw().then(x=>x===__statsExtendedRaw)')
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=statistics]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,root,2,['archived','tracker','from','to','bucket','time-basis','time-width','csv-table','previous','text-values','pet-name'],['load-tracking','build','reset','launcher','range7','range30','range90'])
        print('PASS cycle 2 statistics: ten capabilities, exact decimal/zero/false and precision limits, equal prior windows, original date/time/units, opt-in text, all nine real CSV tables/JSON, version changes, 20 themes and unchanged data',flush=True)
