"""Cycle 1: actual controls, canonical IndexedDB snapshots and version-safe exports."""
from pathlib import Path
import csv,io,json,os,hashlib
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui,assert_workbench_sync


def seed_tracking(p):
    seed(p)
    p.evaluate("""async()=>{
      let s=CT.empty(),i=0;const now='2026-11-09T04:00:00.000Z';
      const apply=(pet,kind,id,base,values)=>{s=CT.apply(s,pet,{op_id:'tr-op-'+(++i),kind,id,base,values},now).snapshot};
      const def=(pet,id,name,kind,unit='')=>apply(pet,'define',id,0,{name,kind,unit,min:null,max:null});
      const record=(tracker,id,on,at,offset,value,note='',pet='wb-a')=>{const d=CT.pet(s,pet).definitions.find(d=>d.id===tracker);apply(pet,'record',id,d.revision,{tracker_id:tracker,definition_version:d.versions.at(-1).version,event:{occurred_on:on,occurred_at:at,utc_offset_minutes:offset,value,note}})};
      def('wb-a','tr-water','Water','number','mL');
      record('tr-water','tr-zero','2026-11-03','2026-11-03T00:00:00.000Z',480,0,'PRIVATE NOTE');
      record('tr-water','tr-decimal-a','2026-11-04','2026-11-04T00:00:00.000Z',480,0.1);
      record('tr-water','tr-decimal-b','2026-11-04','2026-11-04T01:00:00.000Z',480,0.2);
      record('tr-water','tr-prior','2026-10-31','2026-10-31T00:00:00.000Z',480,2);
      record('tr-water','tr-withdrawn','2026-11-05','2026-11-05T00:00:00.000Z',480,999);
      apply('wb-a','withdraw','tr-withdrawn',1,null);
      apply('wb-a','revise','tr-water',1,{definition:{name:'Water','kind':'number',unit:'L',min:null,max:null},confirm_schema_change:true});
      record('tr-water','tr-litres','2026-11-09','2026-11-08T16:30:00.000Z',480,0.5);
      def('wb-a','tr-flag','Training','check');
      record('tr-flag','tr-false','2026-11-07','2026-11-07T02:00:00.000Z',480,false);
      record('tr-flag','tr-true','2026-11-08','2026-11-08T02:00:00.000Z',480,true);
      def('wb-a','tr-food','=Food','text');
      record('tr-food','tr-text','2026-11-08','2026-11-09T03:30:00.000Z',-480,'<script>window.__trackingXss=1</script>','PRIVATE FOOD');
      record('tr-food','tr-text-repeat','2026-11-07','2026-11-07T02:00:00.000Z',480,'<script>window.__trackingXss=1</script>');
      def('wb-a','tr-time','Sleep time','time');
      record('tr-time','tr-time-value','2026-11-06','2026-11-06T03:00:00.000Z',480,'23:15');
      def('wb-a','tr-archived','待吃藥','text');
      record('tr-archived','tr-old','2026-11-06','2026-11-06T00:00:00.000Z',480,'Archived value');
      apply('wb-a','active','tr-archived',1,{active:false});
      def('wb-b','tr-foreign','FOREIGN PRIVATE','text');
      record('tr-foreign','tr-foreign-record','2026-11-06','2026-11-06T00:00:00.000Z',480,'FOREIGN PRIVATE','','wb-b');
      await replaceCustomSnapshot(JSON.stringify(s),null);
      window.__trackingRaw=await customStoredRaw();window.__trackingData=JSON.stringify(meta.state);
    }""")


def load_tracking(p,tool='tracking'):
    open_tool(p,tool)
    p.locator('[data-wb-action=load-tracking]').click()
    expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 5 trackers / 12 entries')


def set_window(p,start='2026-11-03',end='2026-11-09'):
    p.locator('[data-wb-input=from]').fill(start);p.locator('[data-wb-input=to]').fill(end)


def instrument_tracking(p):
    p.evaluate("""()=>{window.__trackingOps=[];for(const type of ['click','input','change'])window.addEventListener(type,e=>{const n=e.target.closest?.('[data-wb-input],[data-wb-action],[data-wb-export],[data-wb-download],[data-wb-tool]');if(!n)return;__trackingOps.push({event:type,field:n.dataset.wbInput||'',action:n.dataset.wbAction||'',export:n.dataset.wbExport||'',download:n.hasAttribute('data-wb-download'),tool:n.dataset.wbTool||'',value:n.type==='checkbox'?n.checked:n.value??'',option:n.type==='checkbox'?n.value:''})},true)}""")


def tracking_evidence(p,root,cycle,required_fields,required_actions):
    events=p.evaluate('window.__trackingOps')
    fields={e['field'] for e in events if e['event'] in ['input','change']}
    actions={e['action'] for e in events if e['event']=='click' and e['action']}
    assert set(required_fields)<=fields,(cycle,'unoperated fields',set(required_fields)-fields)
    assert set(required_actions)<=actions,(cycle,'unclicked actions',set(required_actions)-actions)
    assert {'csv','json'}<={e['export'] for e in events if e['event']=='click'}
    assert any(e['download'] and e['event']=='click' for e in events)
    print('TRACKING_CONTROL_EVIDENCE '+json.dumps({'cycle':cycle,'engine':os.environ.get('PAWDAYS_BROWSER','chromium'),'app_sha256':hashlib.sha256((Path(root)/'app.js').read_bytes()).hexdigest(),'fields':sorted(fields),'actions':sorted(actions),'events':events},ensure_ascii=False),flush=True)


def assert_tracking_english(p):
    bad=p.locator('[data-care-workbench]').evaluate("""n=>{const out=[],w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT);while(w.nextNode()){const t=w.currentNode,e=t.parentElement;if(!e||e.closest('[data-no-translate],script,style')||!e.getClientRects().length)continue;if(/[㐀-鿿]/.test(t.textContent))out.push(t.textContent)}return out}""")
    assert not bad,('English tool copy contains CJK',bad)


def run_tracking_review_cases(pw,root):
    assert_workbench_sync(Path(root))
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p);instrument_tracking(p)
        open_tool(p,'tracking');box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Load a tracking snapshot first')
        action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 5 trackers / 12 entries')
        assert p.locator('[data-wb-input=tracker]:checked').count()==4
        for field in p.locator('[data-wb-input=tracker]:enabled').all():
            prior=field.is_checked();field.set_checked(not prior);field.set_checked(prior)
        set_window(p);action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        report=json.loads(download(p,'json'));rows=report['entries'];assert len(rows)==9,rows
        assert 'PRIVATE' not in json.dumps(report) and 'FOREIGN' not in json.dumps(report)
        assert 'pet_name' not in report and all('record_id' not in r and 'note' not in r for r in rows)
        assert any(r['value'] is False for r in rows) and any(r['value']==0 and r['entry_type']=='number' for r in rows)
        assert {(r['definition_version'],r['unit']) for r in rows if r['tracker']=='Water'}=={(1,'mL'),(2,'L')}
        west=next(r for r in rows if r['entry_type']=='text');assert west['original_date']=='2026-11-08' and west['original_time']=='19:30' and west['utc_offset_minutes']==-480
        assert p.evaluate('window.__trackingXss') is None
        exported=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert next(r for r in exported if r['entry_type']=='text')['tracker']=="'=Food"
        # Every kind selector and historical version, including old units.
        for kind,count in [('number',4),('check',2),('text',2),('time',1)]:
            box('kind').select_option(kind);action('build').click();assert len(json.loads(download(p,'json'))['entries'])==count
        box('kind').select_option('number');box('version').select_option('v:1');action('build').click();assert len(json.loads(download(p,'json'))['entries'])==3
        box('version').select_option('v:2');action('build').click();assert len(json.loads(download(p,'json'))['entries'])==1
        box('version').select_option('latest');action('build').click();assert len(json.loads(download(p,'json'))['entries'])==1
        box('version').select_option('all');box('minimum').fill('0');box('maximum').fill('0');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Choose one original unit')
        box('unit').select_option('u:mL');action('build').click();rows=json.loads(download(p,'json'))['entries'];assert len(rows)==1 and rows[0]['value']==0
        box('minimum').fill('');box('maximum').fill('');box('unit').select_option('u:L');action('build').click();assert len(json.loads(download(p,'json'))['entries'])==1
        box('unit').select_option('u:mL');box('minimum').fill('0')
        box('maximum').fill('-1');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('at least the minimum');assert box('maximum').input_value()=='-1'
        box('minimum').fill('1e3');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('six decimal');assert box('minimum').input_value()=='1e3'
        box('minimum').fill('');box('maximum').fill('');box('unit').select_option('all');box('kind').select_option('');box('boolean').select_option('no');action('build').click();rows=json.loads(download(p,'json'))['entries'];assert len(rows)==1 and rows[0]['value'] is False
        box('boolean').select_option('yes');action('build').click();assert json.loads(download(p,'json'))['entries'][0]['value'] is True
        box('boolean').select_option('');box('query').fill('PRIVATE');action('build').click();expect(p.locator('[data-wb-export=json]')).to_be_disabled()
        box('notes').check();action('build').click();rows=json.loads(download(p,'json'))['entries'];assert len(rows)==2 and all('PRIVATE' in r['note'] for r in rows)
        box('query').fill('water');box('case-sensitive').check();action('build').click();expect(p.locator('[data-wb-export=json]')).to_be_disabled()
        box('case-sensitive').uncheck();box('query').fill('');box('notes').uncheck();box('withdrawn').check();action('build').click();rows=json.loads(download(p,'json'))['entries'];assert len(rows)==10 and sum(r['withdrawn'] for r in rows)==1
        box('archived').check();p.locator('[data-wb-input=tracker][value=tr-archived]').check();box('pet-name').check();box('identifiers').check();action('build').click();report=json.loads(download(p,'json'));assert len(report['entries'])==11 and report['pet_name']=='Mochi' and all('record_id' in r for r in report['entries'])
        assert any(r['tracker']=='待吃藥' for r in report['entries'])
        assert all(r['pet_name']=='Mochi' for r in csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))
        expect(p.locator('[data-tracking-choice]').filter(has=p.locator('[value=tr-archived]')).locator('[data-no-translate]')).to_have_text('待吃藥')
        for order in ['oldest','tracker','date','newest']:
            box('order').select_option(order);action('build').click();rows=json.loads(download(p,'json'))['entries'];assert len(rows)==11
            if order=='oldest':assert [r['occurred_at'] for r in rows]==sorted(r['occurred_at'] for r in rows)
            if order=='newest':assert [r['occurred_at'] for r in rows]==sorted((r['occurred_at'] for r in rows),reverse=True)
        for key,span in [('range7',6),('range30',29),('range90',89)]:
            action(key).click();assert p.evaluate("([a,b])=>dayNumber(b)-dayNumber(a)",[box('from').input_value(),box('to').input_value()])==span
        box('from').fill('2026-11-09');box('to').fill('2026-11-01');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('on or after');assert box('to').input_value()=='2026-11-01'
        box('from').fill('2025-11-01');box('to').fill('2026-11-09');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('366 days')
        action('reset').click();expect(p.locator('[data-tracking-source]')).to_have_text('Not loaded.');action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 5');set_window(p)
        p.locator('[data-wb-input=tracker][value=tr-water]').uncheck();action('build').click();assert all(r['tracker']!='Water' for r in json.loads(download(p,'json'))['entries'])
        assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__trackingData')
        assert p.evaluate('customStoredRaw().then(x=>x===__trackingRaw)')
        # A superseded prepare failure cannot erase a newer successful preview/download.
        p.locator('[data-wb-input=tracker][value=tr-water]').check();action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        p.evaluate("""()=>{window.__trackingRead=customStoredState;let first=true;customStoredState=async(...args)=>{if(first){first=false;try{await new Promise((resolve,reject)=>window.__trackingReject=reject)}finally{window.__trackingSettled=true}}return __trackingRead(...args)}}""")
        p.locator('[data-wb-export=json]').click();box('query').fill('Water');action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        report=json.loads(download(p,'json'));assert all(r['tracker']=='Water' for r in report['entries'])
        p.evaluate("()=>{__trackingReject(Error('superseded read failure'));customStoredState=__trackingRead}")
        p.wait_for_function('window.__trackingSettled===true')
        p.evaluate('async()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
        expect(p.locator('[data-wb-error]')).to_be_hidden();expect(p.locator('[data-wb-download]')).to_have_count(1)
        # Source drift invalidates preparation; reset must still be usable.
        p.evaluate("""async()=>{const raw=await customStoredRaw();let s=JSON.parse(raw);const d=CT.pet(s,'wb-a').definitions.find(d=>d.id==='tr-food');s=CT.apply(s,'wb-a',{op_id:'tr-external-change',kind:'active',id:d.id,base:d.revision,values:{active:false}},'2026-11-09T04:00:00.000Z').snapshot;await replaceCustomSnapshot(JSON.stringify(s),raw)}""")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Tracking sources changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        action('reset').click();expect(p.locator('[data-tracking-source]')).to_have_text('Not loaded.')
        action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 5')
        # Both recovery controls work after the shared source fingerprint changes.
        p.evaluate("meta.state.diary_entries.push({id:'tr-change',pet_id:'wb-a',occurred_on:'2026-11-09',note:'Changed elsewhere'})")
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed')
        action('reset').click();expect(p.locator('[data-tracking-source]')).to_have_text('Not loaded.')
        p.evaluate("meta.state.diary_entries[0].note='Changed a second time'")
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Source records changed')
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=tracking]')).to_be_visible()
        p.locator('[data-wb-tool=tracking]').click()
        # A delayed canonical read cannot reopen the previous pet's view.
        p.evaluate("()=>{window.__trackingRead=customStoredState;customStoredState=async(...args)=>{await new Promise(resolve=>window.__trackingRelease=resolve);return __trackingRead(...args)}}")
        action('load-tracking').click();expect(action('load-tracking')).to_be_disabled()
        p.evaluate("meta.currentPet='wb-b';render()")
        expect(p.locator('[data-care-workbench]')).to_have_count(0)
        p.evaluate('customStoredState=__trackingRead;__trackingRelease()')
        expect(p.locator('[data-care-workbench]')).to_have_count(0)
        assert not errors,errors
        tracking_evidence(p,root,1,['archived','tracker','from','to','kind','version','unit','boolean','minimum','maximum','query','case-sensitive','notes','withdrawn','pet-name','identifiers','order'],['load-tracking','build','reset','launcher','range7','range30','range90'])
        print('PASS cycle 1 tracking: ten new capabilities, real canonical reads/controls/CSV/JSON, historical versions and units, explicit zero/false, privacy, source drift/reset, 20 themes and unchanged records',flush=True)
