"""Background Web Push client (fake Supabase client, fake Notification/PushManager; no network):
guest explanation, v39 missing, key warming, iPhone not on home screen, permission denied, enable registers
the device and uploads a 7-day plan (no doses, memorial pets / taken doses / paused routines / finished daily
check-in excluded), preferences validation, test notification, daily-reminder toast reflects real status,
disable and logout remove the device. Fake data only."""
from pathlib import Path
import os, shutil, json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
UID='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.install(time='2026-11-05T07:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((R/'index.html').read_text());page.add_style_tag(content=(R/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={};
      window.__perm='default';window.__sub=null;window.__subCalls=0;
      window.Notification=function(){};Object.defineProperty(Notification,'permission',{get:()=>__perm});Notification.requestPermission=async()=>{__perm=window.__permAnswer||'granted';return __perm};
      window.PushManager=function(){};
      const pm={getSubscription:async()=>__sub,subscribe:async(o)=>{__subCalls++;window.__subOpts=o;__sub={toJSON:()=>({endpoint:'https://web.push.apple.com/fake-endpoint',keys:{p256dh:'B'+'x'.repeat(86),auth:'a'.repeat(22)}}),unsubscribe:async()=>{__sub=null;return true}};return __sub}};
      Object.defineProperty(navigator,'serviceWorker',{configurable:true,value:{ready:Promise.resolve({pushManager:pm}),register:async()=>({}),addEventListener(){} ,controller:null}})}""")
    page.add_script_tag(content=(R/'app.js').read_text()+"""
    window.__calls=[];window.__key={data:'BPUBLICKEY',error:null};
    const table=name=>{const q={_n:name,_op:'select',_v:null,_f:[],delete(){q._op='delete';return q},update(v){q._op='update';q._v=v;return q},eq(k,v){q._f.push([k,v]);return q},select(){return q},
      then(res,rej){__calls.push(['from',q._n,q._op,q._v,q._f]);return Promise.resolve(window.__fromReply||{data:[{id:'s1'}],error:null}).then(res,rej)}};return q};
    window.__client={rpc:async(fn,args)=>{__calls.push(['rpc',fn,args]);if(fn==='pawdays_push_public_key')return window.__key;if(fn==='pawdays_push_replace')return {data:args.p_rows.length,error:null};return {data:'id',error:null}},
      from:table,functions:{invoke:async(n,o)=>{__calls.push(['invoke',n,o]);return window.__invoke||{data:{ok:true,sent:1},error:null}}},
      auth:{signOut:async()=>{__calls.push(['signOut']);return {error:null}}}};
    getClient=async()=>window.__client;
    window.__cloud=()=>{meta.mode='cloud';meta.user={id:'%s',email:'fake@example.invalid'};meta.cloudStatus='ready';meta.schemaV25=true;
      meta.state.pets=[{id:'p1',name:'小白',species:'dog',owner_id:meta.user.id,joined_on:'2025-01-01'},{id:'p2',name:'阿嬤貓',species:'cat',owner_id:meta.user.id,joined_on:'2010-01-01',profile_details:{stopped_on:'2026-10-01'}}];
      meta.state.medications=[{id:'m1',pet_id:'p1',name:'假保健品',dose:'5 mg',active:true,repeat_kind:'daily',dose_times:['08:00','20:00'],start_on:'2026-11-01'},
        {id:'m2',pet_id:'p2',name:'紀念貓的藥',active:true,repeat_kind:'daily',dose_times:['09:00'],start_on:'2026-11-01'},
        {id:'m3',pet_id:'p1',name:'停用的藥',active:false,repeat_kind:'daily',dose_times:['10:00'],start_on:'2026-11-01'}];
      meta.state.medication_logs=[{id:'l1',pet_id:'p1',medication_id:'m1',dose_on:'2026-11-05',dose_time:'20:00',status:'taken'}];
      meta.state.care_routines=[{id:'r1',pet_id:'p1',title:'點驅蟲',next_due_on:'2026-11-06',reminder_time:'09:00:00',paused:false},{id:'r2',pet_id:'p1',title:'暫停的照護',next_due_on:'2026-11-06',reminder_time:'09:00',paused:true},{id:'r3',pet_id:'p1',title:'很久以後',next_due_on:'2026-12-30',reminder_time:'09:00',paused:false}];
      meta.state.health_observations=[];meta.currentPet='p1';render()};
    """%UID)
    ev=lambda js:page.evaluate(js)
    sheet=lambda:page.locator('.modal').inner_text()
    # guest
    ev("handleAction('pushSettings')");assert '需要雲端帳號' in sheet(),sheet()
    ev("close()")
    ev("__cloud()")
    ev("handleAction('account')");assert page.locator('[data-action=pushSettings]').count()==1
    # v39 missing
    ev("window.__key={data:null,error:{code:'PGRST202',message:'not found'}}")
    page.locator('[data-action=pushSettings]').click();page.wait_for_function("document.querySelector('.modal')?.innerText.includes('雲端背景通知尚未開通')");assert 'v39' not in page.locator('.modal').inner_text()
    assert page.locator('[data-action=pushEnable]').count()==0
    ev("window.__key={data:null,error:null}");ev("handleAction('pushSettings')");page.wait_for_function("document.querySelector('.modal')?.innerText.includes('10 分鐘')")
    print('ok   guest / v39 missing / key warming explained, no enable button')
    ev("window.__key={data:'BPUBLICKEY',error:null}")
    ev("Object.defineProperty(navigator,'userAgent',{configurable:true,get:()=>'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X)'})")
    ev("handleAction('pushSettings')");page.wait_for_function("document.querySelector('.modal')?.innerText.includes('加入主畫面')")
    assert page.locator('[data-action=pushEnable]').count()==0 and page.locator('.modal [data-action=installHelp]').count()==1
    ev("Object.defineProperty(navigator,'standalone',{configurable:true,get:()=>true})")
    ev("window.__perm='denied'");ev("handleAction('pushSettings')");page.wait_for_function("document.querySelector('.modal')?.innerText.includes('設定 › 通知')")
    ev("window.__perm='default'");ev("handleAction('pushSettings')");page.wait_for_function("!!document.querySelector('[data-action=pushEnable]')")
    print('ok   iPhone outside home screen and denied permission guided; home-screen app may enable')
    # daily reminder for p1 at 20:00, enabled
    ev("""localStorage.setItem(dailyReminderKey(),JSON.stringify({enabled:true,time:'20:00',kinds:['water','stool']}))""")
    ev("window.__permAnswer='denied'")
    r=ev("handleAction('pushEnable').then(()=>'ok',e=>e.message)");assert '拒絕' in r,r
    assert not any(c[0]=='rpc' and c[1]=='pawdays_push_register' for c in ev('__calls'))
    ev("window.__perm='default';window.__permAnswer='granted';__calls=[]")
    ev("handleAction('pushSettings')");page.wait_for_function("!!document.querySelector('[data-action=pushEnable]')")
    page.locator('[data-action=pushEnable]').click()
    page.wait_for_function("document.querySelector('.modal')?.innerText.includes('已開啟背景通知')")
    calls=ev('__calls')
    reg=[c for c in calls if c[0]=='rpc' and c[1]=='pawdays_push_register'][0][2]
    assert reg['p_endpoint']=='https://web.push.apple.com/fake-endpoint' and reg['p_time_zone']=='Asia/Taipei' and reg['p_label']=='iPhone',reg
    assert ev("__subOpts.userVisibleOnly===true&&__subOpts.applicationServerKey instanceof Uint8Array")
    plan=[c for c in calls if c[0]=='rpc' and c[1]=='pawdays_push_replace'][0][2]['p_rows']
    keys=[(p['kind'],p['ref_id'],p['slot_on'],p['slot_time']) for p in plan]
    assert ('med','m1','2026-11-05','08:00') in keys,'today 08:00 dose not yet taken'
    assert ('med','m1','2026-11-05','20:00') not in keys,'already taken dose skipped'
    assert ('med','m1','2026-11-06','20:00') in keys
    assert not any(p['ref_id'] in ('m2','m3') for p in plan),'memorial pet and inactive med excluded'
    assert ('routine','r1','2026-11-06','09:00') in keys and not any(p['ref_id'] in ('r2','r3') for p in plan),'paused and >7 days excluded'
    assert ('daily',None,'2026-11-05','20:00') in keys
    assert not any(p['pet_id']=='p2' for p in plan)
    assert all('mg' not in p['label'] and '5' not in p['label'] for p in plan),'no dose in labels'
    assert all(p['fire_at']>'2026-11-04T23:00:00' for p in plan) and len(plan)<=500
    assert ev("JSON.parse(localStorage.getItem(pushKey())).endpoint")=='https://web.push.apple.com/fake-endpoint'
    print('ok   enable: permission, subscribe with VAPID key, register device, 7-day plan without doses/memorial/taken/paused')
    # once today's selected check-ins are filled, the daily slot for today drops
    ev("""meta.state.health_observations=[{id:'o1',pet_id:'p1',kind:'water',status:'normal',occurred_on:'2026-11-05',occurred_at:'2026-11-05T06:00:00+08:00'},{id:'o2',pet_id:'p1',kind:'stool',status:'formed',occurred_on:'2026-11-05',occurred_at:'2026-11-05T06:00:00+08:00'}]""")
    plan2=ev("pushPlan()");assert not any(p['kind']=='daily' and p['slot_on']=='2026-11-05' for p in plan2) and any(p['kind']=='daily' and p['slot_on']=='2026-11-06' for p in plan2)
    print('ok   daily reminder cancelled for today after the chosen items are filled')
    # vet revisit: evening before 20:00 and 2 hours before; birthday only when switched on; per-pet mute
    ev("""meta.state.health_records=[{id:'h1',pet_id:'p1',occurred_on:'2026-10-30',title:'假複診',next_visit_at:'2026-11-07T10:30:00+08:00'},
      {id:'h2',pet_id:'p2',occurred_on:'2026-10-01',title:'紀念貓',next_visit_at:'2026-11-07T10:30:00+08:00'},
      {id:'h3',pet_id:'p1',occurred_on:'2026-10-01',title:'太久',next_visit_at:'2026-11-30T10:30:00+08:00'}];
      meta.state.pets[0].birthday='2020-11-08'""")
    keys=[(p['kind'],p['ref_id'],p['slot_on'],p['slot_time'],p['label']) for p in ev("pushPlan()")]
    assert ('visit','h1','2026-11-06','20:00','小白：明天 10:30 回診') in keys and ('visit','h1','2026-11-07','08:30','小白：今天 10:30 回診') in keys,keys
    assert not any(k[1] in ('h2','h3') for k in keys),'memorial pet visit and >7 days excluded'
    assert not any(k[0]=='anniversary' for k in keys),'anniversary off by default'
    ev("""localStorage.setItem('pawdays-anniversary:'+JSON.stringify(['cloud','%s','p1'])+':birthday',JSON.stringify({enabled:true,time:'09:00',ahead:1}));
      localStorage.setItem('pawdays-anniversary:'+JSON.stringify(['cloud','%s','p1'])+':joined',JSON.stringify({enabled:true,time:'09:00',ahead:0}))"""%(UID,UID))
    keys=[(p['kind'],p['slot_on'],p['slot_time'],p['label']) for p in ev("pushPlan()")]
    assert ('anniversary','2026-11-07','09:00','小白：生日還有 1 天') in keys,keys
    assert not any(k[0]=='anniversary' and '收編' in k[3] for k in keys),'joined day is not within 7 days'
    ev("meta.state.pets[0].joined_on='2025-11-07'")
    keys=[(p['kind'],p['slot_on'],p['slot_time']) for p in ev("pushPlan()")]
    assert ('anniversary','2026-11-07','09:00') in keys and ('anniversary','2026-11-07','09:01') in keys,'birthday and joined on the same minute do not collide'
    ev("handleAction('pushSettings')");page.wait_for_selector('.modal [data-action=pushMute]')
    assert page.locator('.modal [data-action=pushMute]').count()==1,'only living pets listed'
    page.locator('.modal [data-action=pushMute]').click()
    assert ev("pushMuted()")==['p1'] and not any(p['pet_id']=='p1' for p in ev("pushPlan()"))
    page.locator('.modal [data-action=pushMute]').click();assert ev("pushMuted()")==[] and any(p['pet_id']=='p1' for p in ev("pushPlan()"))
    ev("meta.state.health_records=[];meta.state.pets[0].birthday=null;meta.state.pets[0].joined_on='2025-01-01'")
    print('ok   revisit (evening before + 2 h before), opt-in birthday/joined, per-pet mute')
    assert ev("pushOpened()")=='hint' and '新的照護提醒' in ev("document.getElementById('toast').textContent"),'open sheet kept'
    ev("close();meta.tab='diary';render()");assert ev("pushOpened()")=='tasks' and ev("meta.tab")=='home' and ev("meta.modal")=='今日待辦'
    ev("close()");ev("handleAction('pushSettings')");page.wait_for_selector('form[data-form=pushPrefs]');print('ok   tapping a notification while open shows today tasks, never clobbers an open sheet')
    # preferences
    form="document.querySelector('form[data-form=pushPrefs]')"
    page.locator('form[data-form=pushPrefs] [name=quiet_start]').fill('22:00')
    r=ev(f"handleSubmit({form}).then(()=>'ok',e=>e.message)");assert '同時填' in r,r
    page.locator('form[data-form=pushPrefs] [name=quiet_end]').fill('07:00');page.locator('form[data-form=pushPrefs] [name=detail]').check()
    ev("__calls=[]");r=ev(f"handleSubmit({form}).then(()=>'ok',e=>e.message)");assert r=='ok',r
    upd=[c for c in ev('__calls') if c[0]=='from' and c[1]=='push_subscriptions' and c[2]=='update'][0]
    assert upd[3]=={'detail':True,'quiet_start':'22:00','quiet_end':'07:00'} and upd[4]==[['endpoint','https://web.push.apple.com/fake-endpoint']],upd
    assert ev("JSON.parse(localStorage.getItem(pushKey())).detail")==True
    ev("window.__fromReply={data:[],error:null}");ev("handleAction('pushSettings')");page.wait_for_selector('form[data-form=pushPrefs]')
    r=ev(f"handleSubmit({form}).then(()=>'ok',e=>e.message)");assert '失效' in r,r
    assert ev("pushLocal()") is None
    ev("window.__fromReply=null")
    print('ok   preferences: quiet hours validated, saved by endpoint; vanished registration detected')
    # re-enable quickly for test/logout paths
    ev("localStorage.setItem(pushKey(),JSON.stringify({endpoint:'https://web.push.apple.com/fake-endpoint',detail:false}))")
    ev("__calls=[]");r=ev("handleAction('pushTest').then(()=>'ok',e=>e.message)");assert r=='ok',r
    inv=[c for c in ev('__calls') if c[0]=='invoke'][0];assert inv[1]=='push-dispatch' and inv[2]['body']=={'action':'test'}
    assert '測試通知' in ev("document.getElementById('toast').textContent")
    ev("window.__invoke={data:null,error:{message:'x',context:{status:404}}}")
    r=ev("handleAction('pushTest').then(()=>'ok',e=>e.message)");assert '尚未部署' in r or '找不到' in r,r
    ev("window.__invoke=null")
    print('ok   test notification calls push-dispatch; failures explained')
    # daily reminder toast reflects real status
    ev("handleAction('dailyReminder')");page.wait_for_selector('form[data-form=dailyReminder]')
    assert '已在這台裝置開啟' in page.locator('.modal').inner_text()
    ev("handleSubmit(document.querySelector('form[data-form=dailyReminder]'))");page.wait_for_timeout(100)
    t=ev("document.getElementById('toast').textContent");assert '已在這台裝置開啟' in t and '尚未開通' not in t,t
    # sync is debounced after cloud reload
    ev("__calls=[]");page.clock.run_for(2000)
    assert any(c[0]=='rpc' and c[1]=='pawdays_push_replace' for c in ev('__calls')),'resync after reminder change'
    print('ok   reminder settings show the real push status and resync the plan')
    # disable
    ev("__calls=[]");r=ev("handleAction('pushDisable').then(()=>'ok',e=>e.message)");assert r=='ok',r
    assert any(c[0]=='from' and c[2]=='delete' for c in ev('__calls')) and ev("pushLocal()") is None and ev("window.__sub") is None
    # logout removes the device first
    ev("handleAction('pushSettings')");page.wait_for_function("!!document.querySelector('[data-action=pushEnable]')")
    page.locator('[data-action=pushEnable]').click();page.wait_for_function("!!pushLocal()")
    ev("__calls=[]");ev("handleAction('confirmLogout')");page.wait_for_function("meta.mode==='guest'")
    seq=[c[0]+':'+(c[2] if c[0]=='from' else '') for c in ev('__calls')]
    assert seq.index('from:delete')<seq.index('signOut:'),seq
    assert ev("window.__sub") is None
    print('ok   disable and logout remove this device before signing out')
    # guest daily reminder toast is honest
    ev("handleAction('addPet')");page.locator('[name=name]').fill('本機狗');page.locator('form[data-form=pet] button:not([type=button])').click();page.wait_for_function('meta.state.pets.length===1')
    ev("handleAction('dailyReminder')");page.wait_for_selector('form[data-form=dailyReminder]')
    ev("handleSubmit(document.querySelector('form[data-form=dailyReminder]'))");page.wait_for_timeout(100)
    t=ev("document.getElementById('toast').textContent");assert '需登入雲端帳號' in t,t
    assert not errors,errors
    browser.close()
print('PASS web push client: support checks, enable/register/plan, prefs, test, honest status, disable/logout')
