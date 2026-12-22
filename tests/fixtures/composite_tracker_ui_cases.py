"""CC3: fifteen composite capabilities through real form entry and canonical IndexedDB reads."""
from pathlib import Path
import base64,csv,hashlib,io,json,os
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()


def run_composite_tracker_ui_cases(pw,root):
    root=Path(root)
    source=(root/'features/tracker-composite-ui.js').read_text().rstrip()
    app=(root/'app.js').read_text()
    begin,end='/* CONTINUATION_GENERATED_BEGIN */','/* CONTINUATION_GENERATED_END */'
    assert app.count(begin)==app.count(end)==1
    assert source in app[app.index(begin):app.index(end)+len(end)]
    with document_test_page(pw,root) as (p,site):
        p.set_default_timeout(10000);p.clock.set_fixed_time('2026-11-11T12:00:00+08:00')
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.locator('[data-action=addPet]').click();p.locator('form[data-form=pet] [name=name]').fill('Mochi composite');p.locator('form[data-form=pet] button[type=submit]').click();p.wait_for_function('meta.state.pets.length===1')
        p.evaluate("""async()=>{
          window.__cfPet=currentPet().id;meta.state.pets[0].profile_details={currency:'USD',memo:'PRIVATE PROFILE SIBLING'};
          meta.state.pets.push({id:'cf-other',name:'Biscuit composite',species:'dog',joined_on:'2024-01-01',profile_details:{currency:'TWD'}});
          const canvas=document.createElement('canvas');canvas.width=4;canvas.height=6;canvas.getContext('2d').fillRect(0,0,4,6);const blob=await new Promise(r=>canvas.toBlob(r,'image/png'));await idbPut('cf-image',blob);
          meta.state.media_assets.push({id:'cf-image',pet_id:__cfPet,diary_id:null,object_path:'local:cf-image',mime_type:'image/png',size_bytes:blob.size,file_name:'composite.png',created_at:'2026-11-11T04:00:00.000Z'});
          saveGuest();localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render();window.__cfEvents=[];
          for(const type of ['click','input','change'])document.addEventListener(type,e=>{const n=e.target.closest?.('input,select,textarea,button,a,summary');if(n?.closest('.modal'))__cfEvents.push({event:type,field:n.name||'',action:n.dataset.action||'',download:n.hasAttribute('data-custom-download')||n.classList.contains('backup-save-link')})},true);
        }""")
        def state():return p.evaluate('async()=>{await refreshCustomTrackers();return CT.pet(readCustomTrackers(),__cfPet)}')
        def manager():
            p.evaluate('async()=>{close();await customManager()}');expect(p.locator('.custom-definition-list')).to_have_count(1)
        def definition(tracker):
            manager();p.locator(f'[data-action=customEditDefinition][data-id="{tracker}"]').click();return p.locator('form[data-form=customDefinition]')
        def record(tracker):
            manager();p.locator(f'[data-action=customRecord][data-id="{tracker}"]').click();return p.locator('form[data-form=customRecord]')
        def history():
            p.evaluate('async()=>{close();await customHistoryModal()}');expect(p.locator('#custom-history-results')).to_be_visible()
        def edit(record_id):
            history();p.locator(f'[data-action=customEditRecord][data-id="{record_id}"]').click();return p.locator('form[data-form=customRecord]')
        def save_definition(f):
            f.locator('button[type=submit]').click();expect(p.locator('.custom-definition-list')).to_have_count(1)
        def save_record(f):
            f.locator('button[type=submit]').click()
            try:expect(p.locator('#custom-history-results')).to_be_visible()
            except Exception:
                if f.count():print('CC3_SAVE_DIAGNOSTIC '+json.dumps(f.locator('input,select,textarea').evaluate_all("ns=>ns.filter(n=>!n.checkValidity()).map(n=>({name:n.name,type:n.type,value:n.value,required:n.required,outer:n.outerHTML,validity:Object.fromEntries(['valueMissing','typeMismatch','patternMismatch','tooLong','tooShort','rangeUnderflow','rangeOverflow','stepMismatch','badInput','customError','valid'].map(k=>[k,n.validity[k]])),message:n.validationMessage}))")),flush=True)
                raise
        def row(f,field):return f.locator(f'[data-composite-field="{field}"]')
        def prop(f,field,key):return row(f,field).locator(f'[data-cf-property="{key}"]')
        def value(f,field):return f.locator(f'[data-composite-value="{field}"]')
        def add_field(f,name,kind='number',required=True,unit='',minimum='',maximum=''):
            if f.locator('[data-composite-field]').count() and f.locator('[data-cf-property=name]').last.input_value():f.locator('[data-action=customFormAdd]').click()
            r=f.locator('[data-composite-field]').last;field=r.get_attribute('data-composite-field');r.locator('[data-cf-property=name]').fill(name);r.locator('[data-cf-property=kind]').select_option(kind);r=row(f,field);r.locator('[data-cf-property=required]').set_checked(required)
            if kind=='number':
                for key,v in [('unit',unit),('min',minimum),('max',maximum)]:r.locator(f'[data-cf-property={key}]').fill(v)
            return field

        manager();p.locator('[data-action=customDefine]').click();f=p.locator('form[data-form=customDefinition]');f.locator('[name=custom_name]').fill('Daily composite');f.locator('[name=custom_kind]').select_option('form')
        expect(f.locator('[data-composite-field]')).to_have_count(1)
        weight=add_field(f,'Weight','number',True,'g','0','10')
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('2–6');assert not state()['definitions']
        ate=add_field(f,'Ate','check');clock=add_field(f,'Sleep time','time',False);text=add_field(f,'Original text','text',False);mood=add_field(f,'Mood','choice')
        options=row(f,mood).locator('[data-cf-option-label]');options.first.fill('Calm');row(f,mood).locator('[data-action=customFormOptionAdd]').click();row(f,mood).locator('[data-cf-option-label]').last.fill('=1+1')
        choice_ids=row(f,mood).locator('[data-cf-option]').evaluate_all('ns=>ns.map(n=>n.dataset.cfOption)');chosen=choice_ids[1]
        option=row(f,mood).locator(f'[data-cf-option="{chosen}"]');option.locator('[data-action=customFormOptionUp]').click();option=row(f,mood).locator(f'[data-cf-option="{chosen}"]');option.locator('[data-action=customFormOptionDown]').click();option.locator('[data-action=customFormOptionToggle]').click();option.locator('[data-action=customFormOptionToggle]').click()
        row(f,mood).locator('[data-action=customFormOptionAdd]').click();row(f,mood).locator('[data-cf-option-label]').last.fill('Unused choice');unused=row(f,mood).locator('[data-cf-option]').last
        unused.locator('[data-action=customFormOptionRemoveAsk]').click();unused.locator('[data-action=customFormOptionKeep]').click();unused.locator('[data-action=customFormOptionRemoveAsk]').click();unused.locator('[data-action=customFormOptionRemoveNow]').click()
        temporary=add_field(f,'Unused field','text',False);expect(f.locator('[data-action=customFormAdd]')).to_be_disabled();row(f,temporary).locator('[data-action=customFormRemoveAsk]').click();row(f,temporary).locator('[data-action=customFormRemoveKeep]').click();row(f,temporary).locator('[data-action=customFormRemoveAsk]').click();row(f,temporary).locator('[data-action=customFormRemoveNow]').click()
        save_definition(f);tracker=state()['definitions'][0]['id'];v1=state()['definitions'][0]['versions'][0];assert len(v1['fields'])==5 and {x['kind'] for x in v1['fields']}=={'number','check','time','text','choice'}
        print('PASS CC3 definition: mixed five-type fields,2–6 limits,required/optional,units/limits,choice editing and confirmed unused removals',flush=True)

        f=record(tracker);value(f,weight).fill('0');f.locator('[name=custom_note]').fill('Original composite note');f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('Ate');assert not state()['records'];expect(value(f,weight)).to_have_value('0')
        value(f,ate).select_option('no');value(f,clock).fill('23:15');value(f,text).fill('=RAW TEXT 數值');value(f,mood).select_option(chosen);value(f,weight).fill('11');f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('outside');assert not state()['records'];expect(value(f,mood)).to_have_value(chosen)
        value(f,weight).fill('0');f.locator('[name=occurred_on]').fill('2026-11-10');f.locator('[name=event_time]').fill('09:30');pending=f.evaluate('f=>({id:f._customContext.id,op:f._customContext.opId})')
        p.evaluate("()=>{window.__cfWrite=writeCustomCommand;writeCustomCommand=async()=>{throw new DOMException('synthetic quota','QuotaExceededError')}}")
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_be_visible();assert not state()['records'];expect(value(f,weight)).to_have_value('0');expect(value(f,ate)).to_have_value('no');assert f.evaluate('f=>f._customContext.opId')==pending['op']
        p.evaluate('()=>{writeCustomCommand=__cfWrite}');save_record(f);original=state()['records'][0];assert original['id']==pending['id'] and original['value'][weight]==0 and original['value'][ate] is False and original['value'][clock]=='23:15' and original['value'][text]=='=RAW TEXT 數值';assert original['occurred_on']=='2026-11-10' and original['utc_offset_minutes']==480
        f=record(tracker);before=(f.locator('[name=occurred_on]').input_value(),f.locator('[name=event_time]').input_value());f.locator('[data-action=customSameLast]').click();expect(value(f,ate)).to_have_value('no');expect(value(f,weight)).to_have_value('0');assert len(state()['records'])==1;assert before==(f.locator('[name=occurred_on]').input_value(),f.locator('[name=event_time]').input_value())
        f.locator(f'[data-action=customFormClear][data-id="{clock}"]').click();value(f,text).fill('');save_record(f);second=state()['records'][1];assert clock not in second['value'] and text not in second['value'] and second['value'][ate] is False and second['value'][weight]==0
        manager();expect(p.locator('[data-composite-summary]')).to_contain_text('Yes 0; no 1');assert p.locator('[data-composite-summary]').inner_text().count('0')>=1
        print('PASS CC3 atomic events: required-field correction,explicit0/false,optional omission,bounded numbers,quota retry withsameID,last-value draft and independent field summaries',flush=True)

        # Attach an existing real PNG through the previous round's normal source editor.
        f=edit(original['id']);p.locator('[data-action=rpFor]').click();expect(p.locator('[data-record-photo-editor]')).to_be_visible();p.locator('[data-rp-pick=cf-image]').check();p.locator('[data-action=rpAttach]').click();p.locator('[data-rp-caption=cf-image]').fill('數值 ORIGINAL PHOTO');p.locator('[data-action=rpSave]').click();expect(p.locator('[data-rp-status]')).to_contain_text('Relationships saved')
        photo_state=p.evaluate('JSON.stringify(currentPet().profile_details.record_photos)');assert p.evaluate('currentPet().profile_details.memo')=='PRIVATE PROFILE SIBLING'
        f=definition(tracker);f.locator('[name=custom_name]').fill('待吃藥');prop(f,weight,'name').fill('數值');row(f,weight).locator('[data-action=customFormDown]').click();row(f,weight).locator('[data-action=customFormUp]').click();row(f,weight).locator('[data-action=customFormDown]').click()
        prop(f,mood,'name').fill('Mood renamed');row(f,mood).locator(f'[data-cf-option="{chosen}"] [data-cf-option-label]').fill('數值');expect(row(f,clock).locator('[data-action=customFormRemoveAsk]')).to_be_disabled();row(f,clock).locator('[data-action=customFormToggle]').click()
        water=add_field(f,'Water','number',False,'mL','0','100');expect(f.locator('[data-action=customFormAdd]')).to_be_disabled();save_definition(f)
        d=state()['definitions'][0];assert len(d['versions'])==2 and d['versions'][0]==v1 and state()['records'][0]==original and state()['records'][1]==second
        assert [x['id'] for x in d['versions'][1]['fields']][:2]==[ate,weight]
        assert p.evaluate('JSON.stringify(currentPet().profile_details.record_photos)')==photo_state
        history();entry=p.locator('#custom-history-results>.entry').filter(has=p.locator(f'[data-action=customEditRecord][data-id="{original["id"]}"]'));entry.locator('[data-composite-details] summary').click();expect(entry.locator('[data-composite-details]')).to_contain_text('Weight');expect(entry.locator('[data-composite-details]')).to_contain_text('Not in this saved version')
        form=p.locator('form[data-form=customHistory]');form.locator('[name=composite_primary_tracker]').select_option(tracker);form.locator('[name=composite_primary_field]').select_option(water);form.locator('[data-action=customFormPrimarySave]').click();expect(entry.locator('.entry-text>small').first).to_have_text('Water: Not provided')
        f=edit(original['id']);expect(value(f,clock)).to_have_value('23:15');assert f.locator('[data-composite-value]').count()==5;assert not value(f,water).count();value(f,weight).fill('1');f.locator('[name=custom_note]').fill('Original version edited');save_record(f);edited=state()['records'][0];assert edited['definition_version']==1 and edited['id']==original['id'] and edited['occurred_at']==original['occurred_at'] and edited['value'][weight]==1
        f=edit(original['id']);f.locator('[name=composite_rebind]').check();expect(f.locator('[data-composite-rebind-preview]')).to_contain_text('Weight');expect(f.locator('[data-composite-rebind-preview]')).to_contain_text('Water');assert not value(f,clock).count();expect(value(f,water)).to_have_value('')
        f.locator('[name=composite_rebind]').uncheck();expect(value(f,clock)).to_have_value('23:15');f.locator('[name=composite_rebind]').check();value(f,water).fill('5');f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('Confirm');assert state()['records'][0]==edited
        f.locator('[name=composite_rebind_confirm]').check();value(f,water).fill('6');expect(f.locator('[name=composite_rebind_confirm]')).not_to_be_checked();f.locator('[name=composite_rebind_confirm]').check();save_record(f);rebound=state()['records'][0];assert rebound['definition_version']==2 and rebound['value'][water]==6 and clock not in rebound['value'] and rebound['value'][mood]['label']=='數值' and rebound['id']==original['id'] and rebound['created_at']==original['created_at'];assert p.evaluate('JSON.stringify(currentPet().profile_details.record_photos)')==photo_state
        f=definition(tracker);row(f,clock).locator('[data-action=customFormToggle]').click();save_definition(f);assert state()['definitions'][0]['versions'][-1]['fields'][next(i for i,x in enumerate(state()['definitions'][0]['versions'][-1]['fields']) if x['id']==clock)]['active'] is True
        f=definition(tracker);f.locator('[data-action=customFormClone]').click();assert f.evaluate('f=>f._customContext.base')==0;save_definition(f);data=state();clone=data['definitions'][1];assert len(data['definitions'])==2 and len(data['records'])==2;assert not {x['id'] for x in clone['versions'][0]['fields']}&{x['id'] for x in data['definitions'][0]['versions'][-1]['fields']};assert not any(r['tracker_id']==clone['id'] for r in data['records']);assert p.evaluate('currentPet().profile_details.memo')=='PRIVATE PROFILE SIBLING'
        print('PASS CC3 immutable history: rename/reorder/add/deactivate/reactivate,old-version edit,explicitstable-IDrebind,main-field/full-history,structure-onlyfreshclone andunchangedphoto/profile siblings',flush=True)

        # Normal manage-choices escape keeps input until the user confirms leaving.
        f=record(tracker);f.locator('[name=custom_note]').fill('Keep unsaved composite');f.locator('[data-action=customFormManage]').click();f.locator('[data-action=customFormManageKeep]').click();expect(f.locator('[name=custom_note]')).to_have_value('Keep unsaved composite');f.locator('[data-action=customFormManage]').click();f.locator('[data-action=customFormManageNow]').click();expect(p.locator('form[data-form=customDefinition]')).to_be_visible();assert len(state()['records'])==2
        # Resolve an older Use-last-value request after a different record draft
        # has opened. The callback must leave that newer draft alone.
        f=record(tracker);old_draft=f.evaluate('f=>f._customContext.id')
        p.evaluate("()=>{window.__cfRefresh=refreshCustomTrackers;window.__cfWaiters=[];refreshCustomTrackers=()=>new Promise(resolve=>__cfWaiters.push(resolve))}")
        f.locator('[data-action=customSameLast]').click();p.wait_for_function('__cfWaiters.length===1')
        p.evaluate('id=>{close();window.__cfNextOpen=customRecordForm(id);return true}',tracker);p.wait_for_function('__cfWaiters.length===2')
        p.evaluate('async()=>{refreshCustomTrackers=__cfRefresh;__cfWaiters[1]();await __cfNextOpen}')
        newer=p.locator('form[data-form=customRecord]');assert newer.evaluate('f=>f._customContext.id')!=old_draft;value(newer,weight).fill('3');newer.locator('[name=custom_note]').fill('NEW DRAFT MUST STAY')
        p.evaluate('()=>{__cfWaiters[0]()}');p.wait_for_timeout(30);expect(value(newer,weight)).to_have_value('3');expect(newer.locator('[name=custom_note]')).to_have_value('NEW DRAFT MUST STAY');assert len(state()['records'])==2
        manager();p.locator('[data-action=customExport][data-id=csv]').click()
        with p.expect_download() as task:p.locator('[data-custom-download]').click()
        rows=list(csv.DictReader(io.StringIO(Path(task.value.path()).read_text(encoding='utf-8-sig'))));assert len(rows)==11 and all(r['欄位編號'] for r in rows);assert {r['紀錄編號'] for r in rows}=={original['id'],second['id']};assert any(r['數值或內容']=='false' for r in rows) and any(r['數值或內容']=='0' for r in rows);assert any(r['當時欄位名稱']=='Weight' for r in rows) and any(r['當時欄位名稱']=='數值' for r in rows)
        manager();p.locator('[data-action=customExport][data-id=json]').click()
        with p.expect_download() as task:p.locator('[data-custom-download]').click()
        portable=json.loads(Path(task.value.path()).read_text());assert portable['version']==3 and len(portable['pets'][0]['records'])==2;assert 'operations' not in portable['pets'][0]
        f=record(tracker);value(f,weight).fill('0');before=state();p.evaluate("()=>{meta.currentPet='cf-other';saveGuest();render()}");f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_be_visible();assert state()==before and p.evaluate("CT.pet(readCustomTrackers(),'cf-other').records.length")==0
        p.evaluate("()=>{meta.mode='cloud';meta.user={id:'cf-fake-account'};render()}");f.locator('button[type=submit]').click();assert p.evaluate("localStorage.getItem(CT.scopeKey('cloud','cf-fake-account'))") is None
        p.evaluate("()=>{close();meta.mode='guest';meta.user=null;meta.currentPet=__cfPet;saveGuest();render()}")
        p.locator('#account-btn').click();p.locator('[data-action=exportFull]').click();expect(p.locator('.backup-save-link')).to_be_visible()
        with p.expect_download() as task:p.locator('.backup-save-link').click()
        backup=site/task.value.suggested_filename;task.value.save_as(str(backup));assert backup.read_bytes()[:2]==b'PK';p.evaluate('close()')
        target_context=p.context.browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',service_workers='block');target=target_context.new_page();target.on('pageerror',lambda e:errors.append(str(e)));origin=p.url
        target.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort());target.goto(origin,wait_until='domcontentloaded');target.wait_for_selector('[data-action=addPet]');target.evaluate("openModal('restoreGuest')");restore=target.locator('form[data-form=restoreGuest]');restore.locator('[name=archive]').set_input_files(str(backup));restore.locator('[name=accept]').check();restore.locator('button[type=submit]').click();expect(restore.locator('[data-restore-review]')).to_be_visible();restore.locator('button[type=submit]').click();restore.wait_for(state='detached')
        restored=target.evaluate('async()=>{await refreshCustomTrackers();return CT.pet(readCustomTrackers(),currentPet().id)}');assert restored['definitions']==state()['definitions'] and restored['records']==state()['records'];assert target.evaluate('JSON.stringify(currentPet().profile_details.record_photos)')==photo_state;assert target.evaluate('async()=>!!(await idbGet("cf-image"))');target_context.close()
        prior_events=p.evaluate('__cfEvents');pet_id=p.evaluate('__cfPet');p.reload(wait_until='domcontentloaded');p.wait_for_function('!!currentPet()');p.evaluate('id=>{window.__cfPet=id}',pet_id);assert state()['records']==restored['records'];p.evaluate("events=>{window.__cfEvents=events;for(const type of ['click','input','change'])document.addEventListener(type,e=>{const n=e.target.closest?.('input,select,textarea,button,a,summary');if(n?.closest('.modal'))__cfEvents.push({event:type,field:n.name||'',action:n.dataset.action||'',download:n.hasAttribute('data-custom-download')||n.classList.contains('backup-save-link')})},true)}",prior_events)
        print('PASS CC3 portability: actualper-fieldCSV/portablev3JSON/fullZIPfiles,emptyguestrestore/reload,scope/accountrefusal andphotooriginalpreservation',flush=True)

        # The root's whole-site sweep complements these newly changed scenes.
        p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text());themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        scenes=[]
        for scene in ['definition','record','history']:
            if scene=='definition':f=definition(tracker)
            elif scene=='record':f=record(tracker)
            else:history();f=p.locator('form[data-form=customHistory]')
            for mode,accent,surface in themes:
                p.evaluate('x=>{localStorage.setItem("pawdays-appearance:"+appearanceScope(),JSON.stringify(x));applyAppearance()}',{'mode':mode,'accent':accent,'surface':surface});issues=p.evaluate("PawDaysControlAudit.inspect({scope:document.querySelector('.modal')}).issues.filter(i=>i.kind!=='possible-duplicate-action')");assert not issues,(scene,mode,accent,surface,issues)
            for width in [320,390,430]:p.set_viewport_size({'width':width,'height':844});assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            p.set_viewport_size({'width':390,'height':844});p.add_style_tag(content='html{font-size:200%!important}');assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1');p.add_style_tag(content='html{font-size:100%!important}')
            bad=p.locator('.modal').evaluate("""n=>{const out=[],w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT);while(w.nextNode()){const t=w.currentNode,e=t.parentElement;if(e&&!e.closest('[data-no-translate],script,style')&&e.getClientRects().length&&/[㐀-鿿]/.test(t.textContent))out.push(t.textContent)}return out}""");assert not bad,(scene,bad);scenes.append(scene)
        p.evaluate('close()')
        for pet in [p.evaluate('__cfPet'),'cf-other']:
            p.evaluate('id=>{meta.currentPet=id;saveGuest();render()}',pet)
            for tab in ['home','diary','health','walk','fund']:
                pd_nav(p,tab);assert p.evaluate('currentPet().id')==pet
                if pet=='cf-other':assert p.evaluate("CT.pet(readCustomTrackers(),'cf-other').records.length")==0
        assert not errors,errors
        events=p.evaluate('__cfEvents');actions={e['action'] for e in events if e['event']=='click' and e['action']};fields={e['field'] for e in events if e['event'] in ['input','change']}
        required_actions={'customFormClear','customFormAdd','customFormUp','customFormDown','customFormToggle','customFormRemoveAsk','customFormRemoveNow','customFormRemoveKeep','customFormClone','customFormOptionAdd','customFormOptionUp','customFormOptionDown','customFormOptionToggle','customFormOptionRemoveAsk','customFormOptionRemoveNow','customFormOptionKeep','customFormManage','customFormManageNow','customFormManageKeep','customFormPrimarySave','customSameLast'};assert required_actions<=actions,(required_actions-actions)
        assert {'composite_rebind','composite_rebind_confirm','composite_primary_tracker','composite_primary_field','occurred_on','event_time','custom_note','custom_kind','custom_name'}<=fields
        print('CC3_COMPOSITE_UI_EVIDENCE '+json.dumps({'engine':os.environ.get('PAWDAYS_BROWSER','chromium'),'app_sha256':hashlib.sha256((site/'app.js').read_bytes()).hexdigest(),'fields':sorted(fields),'actions':sorted(actions),'events':len(events),'scenes':scenes,'themes':20,'capabilities':15}),flush=True)
        print('PASS CC3 composite15:normalcontrols,oneeventatomicCAS,immutablefieldhistory,explicitrebind,freshclones,realCSV/JSON/ZIP+restore,photo/scopes,20themes/mobile/English',flush=True)
