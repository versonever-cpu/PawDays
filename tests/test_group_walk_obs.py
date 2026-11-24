"""PD-24-01 guest pet groups: shared walk/play timer and shared observation (fake data only).
Walk: explicit start/pause/resume/save/cancel, device-clock source, survives re-open, per-account key,
one row per member with fixed ids (no duplicates on retry), coexistence with the single-pet timer,
membership/deletion locks while running, rollback on storage failure, invalid draft and >24 h refusal.
Observation: one validated row per member, no amounts invented, none=0 count, unknown+count refused,
future time refused, membership change and batch replay refused, medication never offered."""
from pathlib import Path
import os,shutil,json
from playwright.sync_api import expect,sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(HTML);p.add_style_tag(content=CSS)
    p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{if(window.__lsFail&&k.startsWith('pawdays-v'))throw Error('quota');__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
    p.add_script_tag(content=JS);ev=p.evaluate
    ev("()=>{meta.state.pets=[{id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'小黑',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();savePetGroups({groups:[{id:'g1',name:'家裡的貓',members:['p1','p2']}],batches:[]});render()}")
    def act(a,i='g1',slot=None):
        return ev("async([a,i,s])=>{try{await handleAction(a,i,s);return ''}catch(e){return String(e.message||e)}}",[a,i,slot])
    draft=lambda:ev("()=>readGroupWalk('g1')")
    modal=lambda:p.locator('.modal').inner_text()
    # --- record menu: no medication path ---
    act('petGroupRecord');t=modal()
    assert '共同散步' in t and '共同觀察' in t and '不提供群組一鍵記錄' in t and 'medication' not in p.locator('.modal').inner_html()
    print('ok   group menu offers walk/observation; medication is explicitly not offered')
    # --- walk: start refused while a member has a single-pet draft ---
    ev("()=>{__store['pawdays-activity-draft:'+JSON.stringify(['guest',null,'p2'])]='{}'}")
    act('petGroupWalk');msg=act('groupWalkStart');assert '小黑' in msg and '進行中' in msg and draft() is None,msg
    ev("()=>{delete __store['pawdays-activity-draft:'+JSON.stringify(['guest',null,'p2'])]}")
    ev("()=>{meta.state.pets[1].profile_details={stopped_on:'2026-10-01'};saveGuest()}")
    act('petGroupWalk');msg=act('groupWalkStart');assert '紀念模式' in msg and '小黑' in msg and draft() is None,msg
    ev("()=>{delete meta.state.pets[1].profile_details;saveGuest();close()}")
    print('ok   group walk refused while a member is in memorial mode')
    print('ok   cannot start a group timer while a member already has a single-pet timer')
    act('petGroupWalk');p.locator('.modal input[name=group_walk_type][value=play]').check(force=True)
    assert act('groupWalkStart')=='';d=draft()
    assert d['members']==['p1','p2'] and d['type']=='play' and d['run_since'] and d['clock']=='device' and len(set(d['row_ids']))==2
    key=ev("()=>groupWalkKey('g1')");assert key=='pawdays-group-activity:["guest",null,"g1"]',key
    assert '計時中' in modal() and p.locator('[data-group-timer=g1]').count()==1
    print('ok   start stores an account/mode-scoped draft with device clock and fixed row ids')
    assert act('groupWalkStart')!=''
    msg=act('walkToggle','');assert '共同活動' in msg and not ev("()=>meta.activeWalk"),msg
    print('ok   double start refused; single-pet timer refuses a pet that is in a running group activity')
    # Re-open after "refresh": draft is read back from storage.
    ev("()=>{close()}");act('petGroupWalk');assert '計時中' in modal()
    # Pause freezes the clock.
    ev("()=>{const k=groupWalkKey('g1'),d=JSON.parse(__store[k]);d.run_since=Date.now()-120000;__store[k]=JSON.stringify(d)}")
    act('groupWalkPause');d=draft();assert d['run_since'] is None and 118<=d['accum']<=125,d
    p.wait_for_timeout(1200);assert draft()['accum']==d['accum'] and '已暫停' in modal()
    act('groupWalkResume');assert draft()['run_since'] is not None
    print('ok   pause stops counting; resume continues; state survives re-open')
    # Locks while running.
    assert '計時' in act('petGroupDelete')
    ev("()=>{meta.state.pets.push({id:'p3',name:'阿白',species:'dog',joined_on:'2024-01-01'});close()}")
    act('petGroupEdit');f=p.locator('form[data-form=petGroup]');f.locator('input[name=member][value=p3]').check()
    f.locator('button[type=submit]').click();p.wait_for_timeout(200)
    assert '計時結束前不能更改成員' in (f.locator('[data-form-error]').inner_text() if f.locator('[data-form-error]').count() else ''),'member edit while running must be refused'
    ev("()=>{meta.state.pets.pop();close()}")
    assert ev("()=>petHasRunningActivity('p1')")
    print('ok   group delete, member edit and pet deletion are blocked while the group timer runs')
    # Members changed underneath (e.g. other tab) -> save refused, draft kept.
    ev("()=>{const d=readPetGroups();d.groups[0].members=['p2','p1'];savePetGroups(d)}")
    msg=act('groupWalkSave');assert '成員已變動' in msg and draft() is not None,msg
    ev("()=>{const d=readPetGroups();d.groups[0].members=['p1','p2'];savePetGroups(d)}")
    # Storage failure -> nothing written, timer kept.
    ev("()=>{const k=groupWalkKey('g1'),d=JSON.parse(__store[k]);d.accum=600;d.run_since=null;__store[k]=JSON.stringify(d);window.__lsFail=true}")
    msg=act('groupWalkSave');ev("()=>{window.__lsFail=false}")
    assert '全部未寫入' in msg and ev("()=>meta.state.walk_sessions.length")==0 and draft() is not None,msg
    print('ok   membership change or storage failure: nothing written, timer kept for retry')
    d=draft();assert act('groupWalkSave')==''
    rows=ev("()=>meta.state.walk_sessions.map(r=>[r.id,r.pet_id,r.duration_seconds,r.activity_type,r.entry_mode,r.started_at])")
    assert [r[1] for r in rows]==['p1','p2'] and all(r[2]==600 and r[3]=='play' and r[4]=='timer' for r in rows) and [r[0] for r in rows]==d['row_ids'] and rows[0][5]==rows[1][5],rows
    assert draft() is None
    print('ok   save writes one play session per member with the paused-excluded duration; draft cleared')
    # Retry with the same draft (e.g. crash after write before clearing) does not duplicate.
    ev("(d)=>{__store[groupWalkKey('g1')]=JSON.stringify(d)}",d)
    act('groupWalkSave');assert ev("()=>meta.state.walk_sessions.length")==2
    print('ok   replaying the same timer never creates duplicate sessions')
    ev("()=>{__store[groupWalkKey('g1')]='{broken'}");act('petGroupWalk');assert '無法讀取' in modal()
    cancel=p.locator('.modal [data-action=groupWalkCancel]')
    confirm=p.locator('.modal [data-action=confirmGroupWalkCancel]')
    assert act('groupWalkSave')!=''
    cancel.click()
    assert draft()=={'invalid':True}
    p.locator('.modal [data-keep-walk]').click()
    assert '無法讀取' in modal() and draft()=={'invalid':True}
    cancel.click();confirm.click();assert draft() is None
    ev("(d)=>{d.accum=90000;d.run_since=null;d.row_ids=['x1','x2'];__store[groupWalkKey('g1')]=JSON.stringify(d)}",d)
    assert '24 小時' in act('groupWalkSave');act('petGroupWalk');cancel.click()
    assert draft()['row_ids']==['x1','x2']
    ev("(d)=>{d.row_ids=['y1','y2'];__store[groupWalkKey('g1')]=JSON.stringify(d)}",draft())
    confirm.click()
    expect(p.locator('#toast')).to_contain_text('計時狀態已變更')
    assert draft()['row_ids']==['y1','y2']
    p.locator('.modal [data-keep-walk]').click();cancel.click();confirm.click()
    assert draft() is None and ev("()=>meta.state.walk_sessions.length")==2
    print('ok   unreadable draft can only be cancelled; over 24 hours refused')
    print('ok   cancel confirmation keeps drafts and refuses to discard a timer replaced after opening')
    # --- observations ---
    def obs(kind,status,count='',time=None,note='一起觀察'):
        ev("()=>close()");act('groupObsKind','g1',kind)
        f=p.locator('form[data-form=petGroupObs]')
        f.locator(f'input[name=status][value={status}]').check(force=True)
        if count and f.locator('[name=event_count]').count():f.locator('[name=event_count]').evaluate("(e,v)=>e.value=v",count)
        if time:f.locator('[name=event_time]').evaluate("(e,v)=>e.value=v",time)
        f.locator('[name=note]').fill(note)
        return f
    def submit(f):
        f.locator('button[type=submit]').click();p.wait_for_timeout(200)
        e=f.locator('[data-form-error]');return (e.inner_text() if e.count() else '')+'|'+ev("()=>document.getElementById('toast')?.textContent||''")
    n=lambda:ev("()=>meta.state.health_observations.length")
    f=obs('stool','formed','2');batch=f.locator('[name=batch_id]').input_value()
    assert '將為 2 隻各記一筆' in modal()
    msg=submit(f);rows=ev("()=>meta.state.health_observations.map(r=>({...r}))")
    assert len(rows)==2 and [r['pet_id'] for r in rows]==['p1','p2'] and all(r['event_count']==2 and r['amount'] is None and r['unit'] is None and r['revision']==1 for r in rows),rows
    assert ev("()=>meta.state.health_observations.every(r=>{try{validateObservation(r);return true}catch{return false}})")
    print('ok   shared observation writes one schema-valid row per member, no invented amount')
    f=obs('water','usual');msg=submit(f);r=ev("()=>meta.state.health_observations.at(-1)");assert r['kind']=='water' and r['amount'] is None and n()==4,msg
    f=obs('vomit','none');submit(f);assert ev("()=>meta.state.health_observations.at(-1).event_count")==0 and n()==6
    print('ok   no amount for food/water (unknown stays empty, not zero); "none" stored as 0 times')
    f=obs('urine','unknown','3');msg=submit(f);assert '不要填次數' in msg and n()==6,msg
    f=obs('stool','formed','',time='23:59');
    f.locator('[name=occurred_on]').evaluate("(e)=>e.value=localDate()")
    late=ev("()=>new Date().getHours()<23||new Date().getMinutes()<54")
    if late:
        msg=submit(f);assert '晚於現在' in msg and n()==6,msg
    f=obs('energy','tired');f.locator('[name=batch_id]').evaluate("(e,v)=>e.value=v",batch);msg=submit(f);assert '已經保存過' in msg and n()==6,msg
    f=obs('energy','tired');ev("()=>{const d=readPetGroups();d.groups[0].members=['p2','p1'];savePetGroups(d)}");msg=submit(f);assert '成員已變動' in msg and n()==6,msg
    print('ok   unknown+count, future time, replayed batch and changed membership all refused with nothing written')
    ev("()=>{meta.mode='cloud';meta.user={id:'u1'}}")
    assert '尚未開通' in act('petGroupWalk') and '尚未開通' in act('groupWalkStart') and '尚未開通' in act('groupObsKind','g1','stool')
    print('ok   cloud mode refuses every group action')
    assert not errors,errors
    b.close()
print('PASS group walk and observation')
