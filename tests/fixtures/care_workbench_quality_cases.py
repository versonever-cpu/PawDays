from playwright.sync_api import expect
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.document_browser_cases import document_test_page
import csv,io,json


def run_quality_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        p.evaluate("""()=>{
          meta.state.health_records=[{id:'h1',pet_id:'wb-a',kind:'weight',weight_kg:0,occurred_on:'2026-11-08',next_visit_at:'2026-11-07T01:00:00Z',note:'PRIVATE HEALTH'},{id:'h2',pet_id:'wb-a',kind:'weight',weight_kg:2,occurred_on:'2030-01-01'},{id:'h3',pet_id:'wb-a',kind:'other',occurred_on:'broken'},{id:'foreign-h',pet_id:'wb-b',kind:'weight',weight_kg:-1,occurred_on:'broken',note:'FOREIGN'}];
          meta.state.medications.push({id:'empty-med',pet_id:'wb-a',name:'',dose:'',instructions:''});
          meta.state.care_routines=[{id:'bad-care',pet_id:'wb-a',title:'Care example',next_due_on:'2026-11-09',repeat_unit:'day',repeat_every:0}];
          meta.state.diary_entries=[{id:'d1',pet_id:'wb-a',occurred_on:'2026-11-09',mood:'Happy',note:'PRIVATE DIARY'},{id:'d2',pet_id:'wb-a',occurred_on:'2026-11-09',mood:'Happy',note:'PRIVATE DIARY'}];
          meta.state.fund_transactions=[{id:'f1',pet_id:'wb-a',kind:'deposit',amount_minor:500,occurred_on:'2030-01-01',note:'PRIVATE FUND'}];
          meta.state.walk_sessions=[{id:'w1',pet_id:'wb-a',started_at:'2026-11-08T01:00:00Z',ended_at:'2026-11-08T01:01:00Z',duration_seconds:-1},{id:'w2',pet_id:'wb-a',started_at:'2026-11-08T01:00:00Z',ended_at:'2026-11-08T01:10:00Z',duration_seconds:60}];
          meta.state.medication_logs=[{id:'l1',pet_id:'wb-a',medication_id:'wb-med-a',dose_on:'2026-11-08'},{id:'l2',pet_id:'wb-a',medication_id:'foreign-med',dose_on:'2026-11-08'},{id:'l3',pet_id:'wb-a',medication_id:'old-deleted',dose_on:'2026-11-08'}];
          saveDocs([{id:'docq1',pet_id:'wb-a',title:'=Vaccine',doc_date:'',file_name:'same.pdf',created_at:'2026-11-01',category:'other',mime_type:'application/pdf',size_bytes:12,note:'PRIVATE DOCUMENT'},{id:'docq2',pet_id:'wb-a',title:'Second',doc_date:'',file_name:'SAME.PDF',created_at:'2026-11-01',category:'other',mime_type:'application/pdf',size_bytes:12,note:''},{id:'docq3',pet_id:'wb-b',title:'FOREIGN',doc_date:'',file_name:'FOREIGN',created_at:'2026-11-01',category:'other',mime_type:'application/pdf',size_bytes:12,note:''}]);
          saveGuest();window.__wbOriginal=JSON.stringify(meta.state);window.__wbStored=localStorage.getItem(STORE_KEY);window.__wbDocs=JSON.stringify(readDocs());
        }""")
        open_tool(p,'quality');box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        action('build').click();report=json.loads(download(p,'json'))
        expected={'profile':4,'followup':1,'weight':1,'medicine':2,'care':1,'documents':4,'similar':2,'dates':3,'activity':1,'links':2}
        assert {r['check']:r['items'] for r in report['checks']}==expected,report['checks']
        assert len(report['items'])==21
        text=json.dumps(report);assert 'PRIVATE' not in text and 'FOREIGN' not in text and 'pet_id' not in text
        assert all(not r['note'] for r in report['items'])
        expect(p.locator('[data-wb-output]')).to_contain_text('No matching items is not a health clearance')
        for category,count in expected.items():
            box('category').select_option(category);action('build').click()
            filtered=json.loads(download(p,'json'));assert len(filtered['items'])==count and all(r['category']==category for r in filtered['items'])
        box('category').select_option('documents');action('build').click()
        rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert rows[0]['title']=="'=Vaccine"
        box('category').select_option('');box('level').select_option('info');action('build').click();report=json.loads(download(p,'json'));assert len(report['items'])==7 and all(r['level']=='info' for r in report['items'])
        box('level').select_option('review');action('build').click();assert len(json.loads(download(p,'json'))['items'])==14
        box('level').select_option('');box('query').fill('PRIVATE');action('build').click();assert not json.loads(download(p,'json'))['items']
        box('notes').check();action('build').click();report=json.loads(download(p,'json'));assert len(report['items'])==7 and all('PRIVATE' in r['note'] for r in report['items'])
        assert 'PRIVATE DOCUMENT' in download(p,'csv').decode()
        action('reset').click();assert box('query').input_value()=='';expect(box('notes')).not_to_be_checked()
        action('build').click();check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal && localStorage.getItem(STORE_KEY)===__wbStored && JSON.stringify(readDocs())===__wbDocs')
        p.evaluate("meta.state.diary_entries[0].note='Changed elsewhere'")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed')
        expect(p.locator('[data-wb-download]')).to_have_count(0);expect(p.locator('[data-wb-export=json]')).to_be_disabled()
        assert not errors,errors
        print('PASS cycle 4: ten metadata checks, every category/filter, optional notes, duplicate candidates, source guards, exports and unchanged data',flush=True)
