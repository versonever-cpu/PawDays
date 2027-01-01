"""Cloud completed-record retention wired to the v29 RPCs (fake client, fake data, no network):
family member read-only; v29 missing; status card; preview shows server counts; enabling blocked until the
v40 snapshot exists; ack + backup checkboxes; stale preview (40001) refused; enable runs batches until done;
turning off; archive list labels + restore with conflict report; daily auto-run once per day for owned,
enabled pets only. Guest keeps the local pending-plan behaviour."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
UID='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-05T09:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((R/'index.html').read_text());page.add_style_tag(content=(R/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(R/'app.js').read_text()+"""
    window.__calls=[];window.__db={setting:[],archive:[],enabled:[]};window.__snapshot=true;window.__runs=[{archived:250,has_more:true},{archived:12,has_more:false}];
    const chain=name=>{const q={_n:name,_f:[],select(){return q},eq(k,v){q._f.push(['eq',k,v]);return q},is(k,v){q._f.push(['is',k,v]);return q},order(){return q},limit(){return q},
      then(res,rej){__calls.push(['from',q._n,q._f]);let r;
        if(q._n==='completed_record_retention')r=window.__settingErr?{data:null,error:window.__settingErr}:{data:q._f.some(f=>f[1]==='enabled')?__db.enabled:__db.setting,error:null};
        else if(q._n==='record_archive')r={data:__db.archive,error:null};else r={data:[],error:null};
        return Promise.resolve(r).then(res,rej)}};return q};
    window.__client={from:chain,rpc:async(fn,a)=>{__calls.push(['rpc',fn,a]);
      if(fn==='pawdays_backup_snapshot')return window.__snapshot?{data:null,error:{code:'42501',message:'SNAPSHOT_PET_DENIED'}}:{data:null,error:{code:'PGRST202',message:'missing'}};
      if(fn==='pawdays_retention_preview')return {data:{cutoff:'2026-05-09',count:262,medication:200,care:62,oldest:'2025-01-02',protected:2,fingerprint:'fp1',zone:a.p_zone},error:null};
      if(fn==='pawdays_save_retention')return window.__saveErr?{data:null,error:window.__saveErr}:{data:{revision:(a.p_expected_revision||0)+1,enabled:a.p_enabled},error:null};
      if(fn==='pawdays_run_retention')return {data:__runs.shift()||{archived:0,has_more:false},error:null};
      if(fn==='pawdays_restore_archived')return {data:{items:a.p_items.map((x,i)=>({...x,status:i===1?'conflict':'restored'}))},error:null};
      return {data:null,error:null}},auth:{signOut:async()=>({error:null})}};
    getClient=async()=>window.__client;
    loadCloud=async()=>{__calls.push(['loadCloud'])};
    window.__cloud=()=>{meta.mode='cloud';meta.user={id:'%s',email:'fake@example.invalid'};meta.cloudStatus='ready';
      meta.state.pets=[{id:'p1',name:'小白',species:'dog',owner_id:meta.user.id,joined_on:'2025-01-01'},{id:'p2',name:'媽媽的貓',species:'cat',owner_id:'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',joined_on:'2025-01-01'}];
      meta.state.medications=[{id:'m1',pet_id:'p1',name:'假保健品',active:true}];meta.currentPet='p1';render()};
    """%UID)
    ev=page.evaluate
    sheet=lambda:page.locator('.modal').inner_text()
    open_=lambda:(ev("handleAction('retentionSettings')"),page.wait_for_function("!document.querySelector('.modal')?.innerText.includes('正在讀取')"))
    ev("__cloud()")
    # family member's pet
    ev("meta.currentPet='p2';render()");open_();assert '主照顧者' in sheet() and page.locator('form[data-form=retentionCloud]').count()==0
    ev("meta.currentPet='p1';render()")
    ev("window.__settingErr={code:'42P01',message:'missing'}");open_();assert 'v29' in sheet()
    ev("window.__settingErr=null")
    print('ok   family member read-only; missing v29 explained')
    # snapshot missing: preview allowed, enable blocked
    ev("window.__snapshot=false");open_()
    assert '自動處理：關閉' in sheet() and page.locator('[data-retention-snapshot]').count()==1
    page.locator('#retention-method').select_option('archive')
    assert page.locator('[data-retention-review]').inner_text()=='下一步：預覽影響筆數'
    page.locator('[data-retention-review]').click();page.wait_for_selector('[data-retention-count]')
    assert '262 筆' in page.locator('[data-retention-count]').inner_text() and '2 筆仍可按綠色按鈕還原' in sheet()
    assert page.locator('[data-action=retentionCloudConfirm]').count()==0 and '一致備份快照尚未開通' in sheet() and 'v40' not in sheet()
    prev=[c for c in ev('__calls') if c[0]=='rpc' and c[1]=='pawdays_retention_preview'][0][2]
    assert prev=={'p_pet_id':'p1','p_days':180,'p_kinds':['medication','care'],'p_zone':'Asia/Taipei'},prev
    assert not any(c[0]=='rpc' and c[1] in ('pawdays_save_retention','pawdays_run_retention') for c in ev('__calls'))
    print('ok   without v40 snapshot: real preview counts shown, enable not offered, nothing saved')
    # snapshot ready: enable with delete needs both boxes
    ev("window.__snapshot=true;__calls=[]");open_()
    page.locator('#retention-method').select_option('delete');page.locator('#retention-days').select_option('90')
    page.locator('[data-retention-review]').click();page.wait_for_selector('[data-action=retentionCloudConfirm]')
    r=ev("retentionCloudConfirm().then(()=>'ok',e=>e.message)");assert '確認範圍' in r,r
    page.locator('[name=retention_ack]').check()
    r=ev("retentionCloudConfirm().then(()=>'ok',e=>e.message)");assert '完整備份' in r,r
    page.locator('[name=retention_backup]').check()
    # changing an option after preview invalidates it
    page.locator('#retention-days').select_option('180')
    assert page.locator('[data-action=retentionCloudConfirm]').count()==0,'preview cleared after change'
    page.locator('#retention-days').select_option('90');page.locator('[data-retention-review]').click();page.wait_for_selector('[data-action=retentionCloudConfirm]')
    page.locator('[name=retention_ack]').check();page.locator('[name=retention_backup]').check()
    ev("window.__saveErr={code:'40001',message:'Preview or confirmation changed'}")
    r=ev("retentionCloudConfirm().then(()=>'ok',e=>e.message)");assert '重新預覽' in r,r
    assert not any(c[0]=='rpc' and c[1]=='pawdays_run_retention' for c in ev('__calls'))
    ev("window.__saveErr=null;__calls=[]")
    page.locator('[data-action=retentionCloudConfirm]').click();page.wait_for_function("!document.querySelector('.modal')")
    calls=ev('__calls');save=[c for c in calls if len(c)>1 and c[1]=='pawdays_save_retention'][0][2]
    assert save['p_enabled'] and save['p_strategy']=='delete' and save['p_days']==90 and save['p_fingerprint']=='fp1' and save['p_ack'] and save['p_grace_days']==30 and save['p_expected_revision']==0,save
    runs=[c[2] for c in calls if len(c)>1 and c[1]=='pawdays_run_retention'];assert len(runs)==2 and runs[0]['p_expected_revision']==1 and runs[0]['p_run_id']!=runs[1]['p_run_id'],runs
    assert ['loadCloud'] in calls
    t=ev("document.getElementById('toast').textContent");assert '262 筆' in t,t
    print('ok   enable: ack + backup required, changed options need a new preview, stale fingerprint refused, batches run until done')
    # enabled status + archive list + restore
    ev("""__db.setting=[{pet_id:'p1',enabled:true,strategy:'archive',keep_days:180,purge_grace_days:30,kinds:['medication'],time_zone:'Asia/Taipei',revision:3,last_run_at:'2026-11-05T01:00:00Z',last_count:12}];
      __db.archive=[{source_table:'medication_logs',id:'a1',record_on:'2026-03-01',row_data:{id:'a1',medication_id:'m1',dose_time:'08:00:00'},purge_after:null},
       {source_table:'health_records',id:'a2',record_on:'2026-02-01',row_data:{id:'a2',note:'例行照護｜刷牙\\n備註'},purge_after:'2026-12-01T00:00:00Z'},
       {source_table:'health_records',id:'a3',record_on:'2026-01-01',row_data:{id:'a3',note:'例行照護｜梳毛'},purge_after:null}]""")
    open_();assert '自動處理：開啟' in sheet() and '12 筆' in sheet() and '查看封存紀錄（3 筆）' in sheet()
    assert page.locator('#retention-method').input_value()=='archive'
    page.locator('[data-action=retentionArchive]').click();page.wait_for_selector('form[data-form=retentionRestore]')
    txt=sheet();assert '假保健品 08:00' in txt and '刷牙' in txt and '備註' not in txt and '2026-12-01 後刪除' in txt,txt
    r=ev("handleSubmit(document.querySelector('form[data-form=retentionRestore]')).then(()=>'ok',e=>e.message)");assert '勾選' in r,r
    page.locator('input[name=item][value="medication_logs:a1"]').check();page.locator('input[name=item][value="health_records:a2"]').check()
    ev("__calls=[]");r=ev("handleSubmit(document.querySelector('form[data-form=retentionRestore]')).then(()=>'ok',e=>e.message)");assert r=='ok',r
    rest=[c for c in ev('__calls') if len(c)>1 and c[1]=='pawdays_restore_archived'][0][2]
    assert rest=={'p_pet_id':'p1','p_items':[{'table':'medication_logs','id':'a1'},{'table':'health_records','id':'a2'}]},rest
    t=ev("document.getElementById('toast').textContent");assert '已還原 1 筆' in t and '1 筆因' in t,t
    print('ok   status card, archive list labels and purge date, restore reports conflicts')
    # turn off
    open_();page.locator('#retention-method').select_option('off')
    ev("__calls=[]");r=ev("handleSubmit(document.querySelector('form[data-form=retentionCloud]')).then(()=>'ok',e=>e.message)");assert r=='ok',r
    off=[c for c in ev('__calls') if len(c)>1 and c[1]=='pawdays_save_retention'][0][2];assert off['p_enabled']==False and off['p_expected_revision']==3,off
    print('ok   turning off saves enabled=false against the current revision')
    # daily auto-run
    ev(f"""__db.enabled=[{{pet_id:'p1',revision:3,last_run_at:'2026-11-04T01:00:00Z'}},{{pet_id:'p2',revision:1,last_run_at:null}},{{pet_id:'p1x',revision:1,last_run_at:null}}];__runs=[{{archived:5,has_more:false}}];__calls=[];localStorage.removeItem('pawdays-retention-ran:{UID}')""")
    ev("retentionAutoRun()");page.wait_for_timeout(200)
    runs=[c[2]['p_pet_id'] for c in ev('__calls') if len(c)>1 and c[1]=='pawdays_run_retention'];assert runs==['p1'],runs
    assert '封存 5 筆' in ev("document.getElementById('toast').textContent")
    ev("__calls=[]");ev("retentionAutoRun()");page.wait_for_timeout(100)
    assert not any(len(c)>1 and c[1]=='pawdays_run_retention' for c in ev('__calls')),'once per day'
    print('ok   auto-run once a day, only for owned enabled pets')
    # guest keeps the local plan
    ev("returnToGuest()");page.wait_for_function("meta.mode==='guest'")
    ev("handleAction('addPet')");page.locator('[name=name]').fill('本機狗');page.locator('form[data-form=pet] button:not([type=button])').click();page.wait_for_function('meta.state.pets.length===1')
    ev("handleAction('retentionSettings')");assert page.locator('form[data-form=retention]').count()==1 and '尚未開通' in sheet()
    assert not errors,errors
    browser.close()
print('PASS cloud retention: preview, snapshot gate, enable/run, restore, off, daily auto-run; guest unchanged')
