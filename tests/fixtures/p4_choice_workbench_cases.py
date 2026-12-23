"""P4 choice integration: canonical IDB, actual review/statistics controls and real files."""
import csv
import io
import json
from pathlib import Path
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import open_tool,download,check_workbench_ui,assert_workbench_sync
from fixtures.tracking_review_cases import seed_tracking,set_window,instrument_tracking,tracking_evidence,assert_tracking_english


def seed_choices(page):
    seed_tracking(page)
    page.evaluate("""async()=>{
      const before=await customStoredRaw();let s=JSON.parse(before),n=0;const now='2026-11-09T04:00:00.000Z';
      const apply=(pet,kind,id,base,values)=>{s=CT.apply(s,pet,{op_id:'p4-wb-op-'+(++n),kind,id,base,values},now).snapshot};
      const options=[{id:'normal',label:'OLD LABEL',active:true},{id:'low',label:'待吃藥',active:true}];
      const def=(pet,id,name,choices)=>apply(pet,'define',id,0,{name,kind:'choice',unit:'',min:null,max:null,options:choices});
      const record=(pet,tracker,id,on,option,at=on+'T04:00:00.000Z',offset=480)=>{const d=CT.pet(s,pet).definitions.find(d=>d.id===tracker),v=d.versions.at(-1);apply(pet,'record',id,d.revision,{tracker_id:tracker,definition_version:v.version,event:{occurred_on:on,occurred_at:at,utc_offset_minutes:offset,value:CT.choiceValue(v,option),note:'PRIVATE CHOICE NOTE'}})};
      def('wb-a','p4-choice','State choice',options);
      record('wb-a','p4-choice','choice-old','2026-11-03','normal','2026-11-04T03:30:00.000Z',-480);
      record('wb-a','p4-choice','choice-low','2026-11-04','low');
      apply('wb-a','revise','p4-choice',1,{definition:{name:'State choice',kind:'choice',unit:'',min:null,max:null,options:[{id:'normal',label:'=NEW LABEL',active:true},{id:'low',label:'待吃藥',active:false},{id:'unused',label:'SECRET UNUSED',active:true}]},confirm_schema_change:false});
      record('wb-a','p4-choice','choice-new','2026-11-05','normal');
      record('wb-a','p4-choice','choice-withdrawn','2026-11-06','normal');apply('wb-a','withdraw','choice-withdrawn',1,null);
      def('wb-a','p4-other','Other choice',[{id:'normal',label:'Other saved',active:true},{id:'other',label:'Unused other',active:true}]);record('wb-a','p4-other','choice-other','2026-11-05','normal');
      def('wb-b','p4-foreign','FOREIGN choices',[{id:'normal',label:'FOREIGN LABEL',active:true},{id:'other',label:'FOREIGN OTHER',active:true}]);record('wb-b','p4-foreign','choice-foreign','2026-11-05','normal');
      await replaceCustomSnapshot(JSON.stringify(s),before);window.__p4WBSource=await customStoredRaw();window.__p4WBState=JSON.stringify(meta.state);
    }""")


def run_p4_choice_workbench_cases(pw,root):
    assert_workbench_sync(Path(root))
    with document_test_page(pw,root) as (p,site):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_choices(p);instrument_tracking(p)
        box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        def load(tool):
            open_tool(p,tool);action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 7 trackers / 17 entries');set_window(p)
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        def csv_rows():return list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))
        def unchanged():
            assert p.evaluate('JSON.stringify(meta.state)===__p4WBState')
            assert p.evaluate('localStorage.getItem(STORE_KEY)===__wbStored')
            assert p.evaluate('customStoredRaw().then(raw=>raw===__p4WBSource)')

        load('tracking');box('kind').select_option('choice');report=build()
        assert report['version']==2 and len(report['entries'])==4
        assert all(r['entry_type']=='choice' and isinstance(r['value'],dict) for r in report['entries'])
        assert 'FOREIGN' not in json.dumps(report) and 'PRIVATE CHOICE NOTE' not in json.dumps(report)
        old=next(r for r in report['entries'] if r['value']['label']=='OLD LABEL')
        assert old['value']=={'option_id':'normal','label':'OLD LABEL'} and old['definition_version']==1
        assert old['original_time']=='19:30' and old['utc_offset_minutes']==-480 and old['occurred_at']=='2026-11-04T03:30:00.000Z'
        assert any(r['value']['label']=='待吃藥' for r in report['entries'])
        assert '[object Object]' not in p.locator('[data-wb-output]').inner_text()
        rows=csv_rows();assert len(rows)==4 and {'option_id','option_label'}<=set(rows[0])
        assert next(r for r in rows if r['definition_version']=='2')['value']=="'=NEW LABEL"
        assert next(r for r in rows if r['value']=="'=NEW LABEL")['option_label']=="'=NEW LABEL"
        assert next(r for r in rows if r['value']=='OLD LABEL')['option_id']=='normal'
        box('query').fill('OLD LABEL');report=build();assert len(report['entries'])==1 and report['entries'][0]['value']['label']=='OLD LABEL'
        box('query').fill('normal');report=build();assert len(report['entries'])==3
        box('query').fill('');box('version').select_option('latest');report=build();assert len(report['entries'])==2
        box('version').select_option('v:1');report=build();assert len(report['entries'])==3
        box('version').select_option('all');box('withdrawn').check();report=build();assert len(report['entries'])==5 and sum(r['withdrawn'] for r in report['entries'])==1
        box('withdrawn').uncheck();box('notes').check();report=build();assert all(r['note']=='PRIVATE CHOICE NOTE' for r in report['entries'])
        box('notes').uncheck();box('identifiers').check();box('pet-name').check();report=build();assert report['pet_name']=='Mochi' and {r['record_id'] for r in report['entries']}=={'choice-old','choice-low','choice-new','choice-other'}
        box('kind').select_option('number');report=build();assert report['version']==1 and any(r['value']==0 for r in report['entries']) and all('option_id' not in r for r in report['entries'])
        assert all('option_id' not in r for r in csv_rows())
        box('kind').select_option('check');report=build();assert any(r['value'] is False for r in report['entries'])
        box('kind').select_option('choice');report=build();assert_tracking_english(p);check_workbench_ui(p,root);unchanged()
        p.evaluate("for(const s of document.querySelectorAll('style'))if(s.textContent==='html{font-size:200%}')s.remove()")
        p.set_viewport_size({'width':390,'height':844})

        load('statistics');report=build();assert report['version']==2 and report['choice_labels_included'] is False
        assert 'OLD LABEL' not in json.dumps(report) and 'NEW LABEL' not in json.dumps(report) and 'SECRET UNUSED' not in json.dumps(report) and 'FOREIGN' not in json.dumps(report)
        assert '待吃藥' not in json.dumps(report) and 'PRIVATE CHOICE NOTE' not in json.dumps(report)
        choices=report['tables']['choice']['rows'];assert len(choices)==3 and sum(r['entries'] for r in choices)==4
        normal=next(r for r in choices if r['tracker']=='State choice' and r['option_id']=='normal')
        assert normal=={'tracker':'State choice','option_id':'normal','current_label':None,'current_active':True,'definition_versions':[1,2],'version_counts':[{'definition_version':1,'entries':1},{'definition_version':2,'entries':1}],'recorded_labels':None,'entries':2}
        low=next(r for r in choices if r['option_id']=='low');assert low['entries']==1 and low['current_active'] is False
        assert next(r for r in choices if r['tracker']=='Other choice')['entries']==1
        assert sum(r['entries'] for r in report['tables']['numeric']['rows'])==4
        flag=report['tables']['boolean']['rows'][0];assert flag['yes']==1 and flag['no']==1
        assert sum(r['entries'] for r in report['tables']['coverage']['rows'])==13
        box('csv-table').select_option('choice');report=build();rows=csv_rows();assert len(rows)==3
        assert all(not r['current_label'] and not r['recorded_labels'] for r in rows)
        assert '[object Object]' not in str(rows) and '[object Object]' not in p.locator('[data-wb-output]').inner_text()
        box('text-values').check();report=build();normal=next(r for r in report['tables']['choice']['rows'] if r['tracker']=='State choice' and r['option_id']=='normal')
        assert normal['current_label']=='=NEW LABEL' and {r['label']:r['entries'] for r in normal['recorded_labels']}=={'OLD LABEL':1,'=NEW LABEL':1}
        assert next(r for r in report['tables']['choice']['rows'] if r['option_id']=='low')['recorded_labels']==[{'label':'待吃藥','entries':1}]
        assert 'SECRET UNUSED' not in json.dumps(report) and 'PRIVATE CHOICE NOTE' not in json.dumps(report)
        rows=csv_rows();normal=next(r for r in rows if r['tracker']=='State choice' and r['option_id']=='normal')
        assert normal['current_label']=="'=NEW LABEL" and json.loads(normal['definition_versions'])==[1,2]
        assert json.loads(normal['version_counts'])==[{'definition_version':1,'entries':1},{'definition_version':2,'entries':1}]
        assert {r['label'] for r in json.loads(normal['recorded_labels'])}=={'OLD LABEL','=NEW LABEL'}
        box('text-values').uncheck();report=build();assert 'OLD LABEL' not in p.locator('[data-wb-output]').inner_text() and 'NEW LABEL' not in p.locator('[data-wb-output]').inner_text()
        for identifier in ['p4-choice','p4-other']:p.locator(f'[data-wb-input=tracker][value={identifier}]').uncheck()
        report=build();assert report['version']==1 and not report['tables']['choice']['rows'] and 'choice_labels_included' not in report
        assert sum(r['entries'] for r in report['tables']['coverage']['rows'])==9
        for identifier in ['p4-choice','p4-other']:p.locator(f'[data-wb-input=tracker][value={identifier}]').check()
        box('time-basis').select_option('value');report=build();assert len(report['tables']['time']['rows'])==1 and report['tables']['time']['rows'][0]['tracker']=='Sleep time'
        box('time-basis').select_option('event');report=build();assert_tracking_english(p);check_workbench_ui(p,root);unchanged()
        p.evaluate("""async()=>{const raw=await customStoredRaw();let s=JSON.parse(raw),d=CT.pet(s,'wb-a').definitions.find(d=>d.id==='p4-choice');const {version,...definition}=d.versions.at(-1);s=CT.apply(s,'wb-a',{op_id:'p4-wb-drift',kind:'revise',id:d.id,base:d.revision,values:{definition:{...definition,name:'Changed at source'},confirm_schema_change:false}},'2026-11-09T04:00:00.000Z').snapshot;await replaceCustomSnapshot(JSON.stringify(s),raw)}""")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Tracking sources changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        action('reset').click();action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 7 trackers / 17 entries')
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=tracking]')).to_be_visible()
        p.evaluate("close();meta.currentPet='wb-b';render()")
        open_tool(p,'tracking');expect(p.locator('[data-wb-download]')).to_have_count(0);action('load-tracking').click();expect(p.locator('[data-tracking-source]')).to_contain_text('Loaded 2 trackers / 2 entries');set_window(p)
        box('kind').select_option('choice');report=build();assert len(report['entries'])==1 and report['entries'][0]['value']['label']=='FOREIGN LABEL' and 'State choice' not in json.dumps(report)
        assert p.evaluate('JSON.stringify(meta.state)===__p4WBState')
        assert not errors,errors
        tracking_evidence(p,site,'P4-choice-workbench',['kind','query','version','withdrawn','notes','identifiers','pet-name','tracker','csv-table','text-values','time-basis','from','to'],['load-tracking','build','reset','launcher'])
        print('PASS P4 choice workbench: saved labels and stable IDs, canonical JSON, private cross-version frequency counts, exact zero/false, real CSV/JSON, source/pet isolation, 20 themes and original records',flush=True)
