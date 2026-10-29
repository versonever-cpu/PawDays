"""PD-21-04 guest mode: delete one pet with all of its records and local photos (fake data only).
Preview counts, exact-name confirmation, changed-data refusal, running-activity refusal, other pet untouched,
single commit with rollback on storage failure, photo bytes cleaned, cloud mode not offered."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
SEED="""()=>{const t=localDate();
 meta.state.pets=[{id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'小黑',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='p1';
 for(const pid of ['p1','p2']){
  meta.state.diary_entries.push({id:'d-'+pid,pet_id:pid,occurred_on:t,mood:'happy',note:'日記'});
  meta.state.health_records.push({id:'h-'+pid,pet_id:pid,kind:'weight',occurred_on:t,note:'體重',weight_kg:4});
  meta.state.medications.push({id:'m-'+pid,pet_id:pid,name:'藥',instructions:'',reminder_time:'08:00',active:true});
  meta.state.medication_logs.push({id:'l-'+pid,pet_id:pid,medication_id:'m-'+pid,dose_on:t,status:'taken'});
  meta.state.fund_transactions.push({id:'f-'+pid,pet_id:pid,kind:'expense',amount_minor:100,note:'x',occurred_on:t});
  meta.state.walk_sessions.push({id:'w-'+pid,pet_id:pid,started_at:new Date(Date.now()-600e3).toISOString(),ended_at:new Date().toISOString(),duration_seconds:600});
  meta.state.media_assets.push({id:'img-'+pid,pet_id:pid,diary_id:'d-'+pid,object_path:'local:img-'+pid,mime_type:'image/png',size_bytes:10,created_at:new Date().toISOString()});
  meta.state.health_observations.push({id:'o-'+pid,pet_id:pid,kind:'stool',status:'formed',occurred_at:new Date().toISOString(),occurred_on:t,utc_offset_minutes:480,revision:1});
  meta.state.care_routines.push({id:'r-'+pid,pet_id:pid,kind:'brush',title:'梳毛',repeat_unit:'day',repeat_every:1,next_due_on:t,paused:false,repeat_times:1});
 }
 window.__deleted=[];idbDelete=async id=>{if(window.__idbFail)throw Error('idb down');__deleted.push(id)};
 saveGuest();render()}"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(HTML);p.add_style_tag(content=CSS)
    p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{if(window.__lsFail)throw Error('quota');__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
    p.add_script_tag(content=JS);p.evaluate(SEED);ev=p.evaluate
    rows=lambda pid:ev(f"()=>TABLES.reduce((n,t)=>n+meta.state[t].filter(r=>(t==='pets'?r.id:r.pet_id)==='{pid}').length,0)")
    stored=lambda:ev("()=>JSON.parse(__store['"+"'+'\".join([])+'"+"']||'null')") if False else None
    def open_delete(pid='p1'):
        ev(f"()=>{{close();openModal('editPet','{pid}')}}")
        p.locator('[data-action=deletePetStart]').click()
        return p.locator('form[data-form=petDelete]')
    def submit(f,name):
        f.locator('[name=confirm_name]').fill(name);f.locator('button[type=submit]').click();p.wait_for_timeout(300)
        return ev("()=>document.getElementById('toast')?.textContent||''")
    assert rows('p1')==10 and rows('p2')==10
    f=open_delete()
    text=p.locator('.modal').inner_text()
    assert '無法復原' in text and '日記：1 筆' in text and '照片：1 筆' in text and '吃藥紀錄：1 筆' in text, text
    print('ok   preview lists every affected record type with counts')
    msg=submit(f,'大橘 ');assert '名字不相符' in msg and rows('p1')==10
    print('ok   name must match exactly (trailing space rejected), nothing deleted')
    # Editing an existing row is equally important: a count-only fingerprint was unsafe.
    f=open_delete()
    ev("()=>{meta.state.diary_entries.find(r=>r.id==='d-p1').note='預覽後修改但不增加筆數';saveGuest()}")
    msg=submit(f,'大橘')
    assert '有變動' in msg and rows('p1')==10
    print('ok   in-place edit after preview -> stale deletion confirmation rejected')
    ev("()=>{meta.state.diary_entries.push({id:'late',pet_id:'p1',occurred_on:localDate(),mood:'calm',note:'確認期間新增'});saveGuest()}")
    msg=submit(f,'大橘');assert '有變動' in msg and rows('p1')==11
    print('ok   records added after preview -> refuse, ask to review again')
    ev("()=>{__store['pawdays-activity-draft:'+JSON.stringify(['guest',null,'p1'])]='{}'}")
    f=open_delete();msg=submit(f,'大橘');assert '活動計時' in msg and rows('p1')==11
    ev("()=>{delete __store['pawdays-activity-draft:'+JSON.stringify(['guest',null,'p1'])]}")
    print('ok   running/unsaved activity for that pet blocks deletion')
    ev("()=>{window.__lsFail=true}")
    f=open_delete();msg=submit(f,'大橘');ev("()=>{window.__lsFail=false}")
    assert '原有紀錄已保留' in msg and rows('p1')==11 and rows('p2')==10 and ev("()=>meta.currentPet")=='p1'
    print('ok   storage failure rolls everything back in memory (nothing half-deleted)')
    f=open_delete();msg=submit(f,'大橘')
    assert '已刪除「大橘」' in msg and rows('p1')==0 and rows('p2')==10, msg
    saved=ev("()=>{const k=Object.keys(__store).find(k=>k.startsWith('pawdays')&&__store[k].includes('\"pets\"'));return JSON.parse(__store[k]).state.pets.map(p=>p.id)}")
    assert saved==['p2'] and ev("()=>meta.currentPet")=='p2' and ev("()=>__deleted")==['img-p1']
    print('ok   pet and all its records removed and persisted; photo bytes deleted; other pet untouched; switched to remaining pet')
    ev("()=>{window.__idbFail=true}")
    ev("()=>{meta.state.pets.push({id:'p3',name:'三號',species:'cat',joined_on:'2024-01-01'});meta.state.media_assets.push({id:'img-p3',pet_id:'p3',object_path:'local:img-p3',mime_type:'image/png',size_bytes:10,created_at:new Date().toISOString()});saveGuest()}")
    f=open_delete('p3');msg=submit(f,'三號');assert rows('p3')==0 and '1 張照片檔未能清除' in msg, msg
    print('ok   photo-byte cleanup failure is reported but records stay deleted')
    ev("()=>{meta.mode='cloud';meta.user={id:'u1'};close();openModal('editPet','p2')}")
    assert p.locator('[data-action=deletePetStart]').count()==0 and '尚未開通' in p.locator('.modal').inner_text()
    print('ok   cloud mode does not offer deletion (server flow not yet applied)')
    assert not errors,errors
    b.close()
print('PASS guest pet deletion')
