"""Cycle 8: real CSV column mapping controls with an explicitly read-only validation result."""
from pathlib import Path
import csv,io,json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import instrument_tracking,tracking_evidence,assert_tracking_english


def run_ten_mapping_cases(pw,root):
    with document_test_page(pw,root) as (p,site):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        p.evaluate("meta.state.health_records=[{id:'map-weight',pet_id:'wb-a',kind:'weight',occurred_on:'2026-11-01',weight_kg:4.2,note:'PRIVATE EXISTING'}];meta.state.fund_transactions=[{id:'map-fund',pet_id:'wb-a',occurred_on:'2026-11-01',kind:'expense',amount_minor:125,note:'PRIVATE EXISTING'}];saveGuest();window.__mapOriginal=JSON.stringify(meta.state);window.__mapStored=localStorage.getItem(STORE_KEY)")
        instrument_tracking(p);open_tool(p,'mapping');box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        def choose(raw,name='map.csv'):
            box('mapping-file').set_input_files({'name':name,'mimeType':'text/csv','buffer':raw.encode() if isinstance(raw,str) else raw})
        def load(raw,name='map.csv'):
            choose(raw,name);action('read-columns').click();expect(p.locator('[data-mapping-source]')).to_contain_text('Map the columns explicitly')
        def columns():
            box('date-column').select_option('0');box('value-column').select_option('1');box('note-column').select_option('2')
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('headers first')
        raw='Date,Value,Note,Other\n2026-11-01,4200,PRIVATE NOTE,UNMAPPED PRIVATE\n2026-11-01,4200,Second,UNMAPPED PRIVATE\n2026-11-02,0,Zero,UNMAPPED PRIVATE\nwrong,banana,PRIVATE BAD,UNMAPPED PRIVATE\n'
        load(raw);columns();box('weight-unit').select_option('g');report=build();assert report['valid_format_rows']==2 and report['rejected_rows']==2
        assert [r['weight_kg'] for r in report['items'][:2]]==[4.2,4.2]
        assert all(r['existing_candidate_count']==1 and r['file_candidate_rows']=='2,3' for r in report['items'][:2])
        assert 'PRIVATE' not in json.dumps(report) and 'map-weight' not in json.dumps(report)
        assert all('raw_value' not in r and 'note' not in r for r in report['items'])
        box('raw-values').check();box('notes').check();box('candidate-ids').check();box('pet-name').check();report=build()
        assert report['pet_name']=='Mochi' and report['items'][0]['existing_candidate_ids']=='map-weight' and report['items'][3]['raw_value']=='banana'
        assert 'PRIVATE NOTE' in json.dumps(report) and 'UNMAPPED PRIVATE' not in json.dumps(report)
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert all(r['pet_name']=='Mochi' for r in rows)
        for mode,count in [('ready',2),('rejected',2),('candidate',2),('all',4)]:
            box('row-view').select_option(mode);assert len(build()['items'])==count
        box('query').fill('PRIVATE NOTE');assert len(build()['items'])==1
        box('notes').uncheck();assert not build()['items'];box('query').fill('');box('raw-values').uncheck();box('candidate-ids').uncheck();box('pet-name').uncheck()
        box('weight-unit').select_option('kg');report=build();assert report['valid_format_rows']==0
        load('Day,Value,Note\n2026-11-01,4.2,"Quoted, comma and ""quote""\nsecond line"\n2026-11-01,500.000001,Too large\n2026-11-01,1e2,Exponent\n');columns();box('notes').check();report=build()
        assert report['valid_format_rows']==1 and report['rejected_rows']==2
        assert report['items'][0]['note']=='Quoted, comma and "quote"\nsecond line'
        assert list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))[0]['note']==report['items'][0]['note']
        box('notes').uncheck()
        load('Day,Value,Note\n2026-11-01,0.01,Lower valid\n2026-11-01,499.99,Upper valid\n2026-11-01,500,Upper rejected\n2026-11-01,0.001,Too small\n2026-11-01,1.001,Too precise\n');columns();report=build()
        assert [r['status'] for r in report['items']]==['ready','ready','rejected','rejected','rejected']
        assert [r['weight_kg'] for r in report['items'][:2]]==[0.01,499.99]
        box('weight-unit').select_option('g');load('Day,Value,Note\n2026-11-01,10,Valid grams\n2026-11-01,1,Invalid gram increment\n2026-11-01,1001,Invalid gram increment\n');columns();report=build()
        assert [r['status'] for r in report['items']]==['ready','rejected','rejected'] and report['items'][0]['weight_kg']==0.01
        load('Day,Value,Note\n2026-11-01,0.000001,Precision\n');columns();assert build()['items'][0]['reasons']=='precision_loss'
        box('weight-unit').select_option('kg')
        load('Day,Value,Note\n01/02/2026,4.2,Original\n');columns();box('date-layout').select_option('dmy');assert build()['items'][0]['date']=='2026-02-01'
        box('date-layout').select_option('mdy');assert build()['items'][0]['date']=='2026-01-02'
        box('date-layout').select_option('ymd');load('Day,Value,Note\n2026/11/01,4.2,Original\n');columns();assert build()['items'][0]['date']=='2026-11-01'
        box('date-layout').select_option('iso');box('target').select_option('fund');box('currency').select_option('USD')
        load('Day,Amount,Note,Direction,Currency\n2026-11-01,1.25,PRIVATE FUND,expense,USD\n2026-11-02,1.234,Too precise,deposit,USD\n2026-11-02,2.00,Wrong currency,deposit,TWD\n2026-11-02,3.00,Wrong direction,other,USD\n');columns();box('direction-column').select_option('3');box('currency-column').select_option('4')
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Explicitly confirm')
        box('currency-confirmed').check();report=build();assert report['valid_format_rows']==1 and report['items'][0]['amount_minor']==125 and report['items'][0]['existing_candidate_count']==1
        assert {r['reasons'] for r in report['items'][1:]}=={'currency_precision','currency_mismatch','invalid_direction'}
        load('Day,Amount,Note\n2026-11-01,999999999,Maximum\n2026-11-01,999999999.01,Above maximum\n2026-11-01,0.01,One cent\n2026-11-01,0,Zero\n');columns();report=build()
        assert [r['status'] for r in report['items']]==['ready','rejected','ready','rejected'] and report['items'][0]['amount_minor']==99999999900 and report['items'][2]['amount_minor']==1
        box('currency').select_option('TWD');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('this pet');box('currency').select_option('USD')
        box('delimiter').select_option('semicolon');box('decimal').select_option('comma');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('headers first')
        load('Day;Amount;Note\n2026-11-01;1,25;=SUM(1,2)\n');columns();box('direction').select_option('expense');box('notes').check();report=build();assert report['items'][0]['amount_minor']==125
        assert list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))[0]['note']=="'=SUM(1,2)"
        box('direction').select_option('deposit');assert build()['items'][0]['kind']=='deposit'
        box('delimiter').select_option('tab');box('decimal').select_option('dot');load('Day\tAmount\tNote\n2026-11-01\t2.5\tPlain\n');columns();assert build()['items'][0]['amount_minor']==250
        assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__mapOriginal && localStorage.getItem(STORE_KEY)===__mapStored')
        box('delimiter').select_option('comma')
        for content,name,message in [(b'\xff','bad.csv','valid UTF-8'),('a,b\n1','bad.csv','same number'),('a\n"bad','bad.csv','unclosed'),('a,b\n1,2','bad.pdf','.csv file')]:
            choose(content,name);action('read-columns').click();expect(p.locator('[data-wb-error]')).to_contain_text(message)
        action('reset').click();assert box('mapping-file').evaluate('n=>n.files.length')==0
        load('Date,Value,Note\n2026-11-01,4.2,Plain\n');columns();build()
        # A late header-read failure cannot clear a newer file and successful report.
        p.evaluate("()=>{window.__mapBuffer=File.prototype.arrayBuffer;let first=true;File.prototype.arrayBuffer=function(){if(first){first=false;return new Promise((resolve,reject)=>window.__mapReject=reject).finally(()=>window.__mapSettled=true)}return __mapBuffer.call(this)}}")
        action('read-columns').click();load('Date,Value,Note\n2026-11-01,4.3,Newer\n');columns();report=build();assert report['items'][0]['weight_kg']==4.3
        p.evaluate("()=>{File.prototype.arrayBuffer=__mapBuffer;__mapReject(Error('superseded read'))}")
        p.wait_for_function('window.__mapSettled===true');p.evaluate('async()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
        expect(p.locator('[data-wb-error]')).to_be_hidden();expect(p.locator('[data-wb-download]')).to_have_count(1)
        p.evaluate("meta.state.health_records[0].note='Changed elsewhere'")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=mapping]')).to_be_visible()
        assert not errors,errors
        tracking_evidence(p,site,8,['mapping-file','delimiter','target','date-column','value-column','note-column','date-layout','decimal','weight-unit','currency','currency-column','direction','direction-column','currency-confirmed','notes','raw-values','candidate-ids','pet-name','row-view','query'],['read-columns','build','reset','launcher'])
        print('PASS cycle 8: explicit CSV mapping, date layouts/units/currency, accepted/rejected candidates, privacy, real exports and unchanged originals',flush=True)
