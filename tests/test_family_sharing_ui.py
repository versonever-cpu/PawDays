"""PD-13 family sharing v2 (app side, fake cloud client, fake data only):
- primary caregiver: family sheet lists members, toggles per-area write permissions, invites (only the SHA-256 hash of a
  random 28-character code is sent; link carries the code after '#'), removes (two taps), hands over (pet name typed);
- member: shared-pet note lists what they may add; writes for an area that is off are refused before any network call;
  allowed writes are sent with owner_id = the pet's owner and recorded_by = themselves; they can only change their own
  entries; pet, medicines, fund and routines stay owner-only; the diary shows who recorded each entry;
- invite link: '#join=' code is moved into sessionStorage and removed from the address bar; joining calls
  pawdays_accept_invite with the code and the chosen name;
- full backup / JSON export of a cloud account contain only pets the account owns;
- guest mode and a database without v28 show plain "not available" notes instead of broken buttons."""
from pathlib import Path
import os, shutil, tempfile, json, hashlib, re, subprocess
subprocess.check_call(['node','scripts/check_family_rehearsal.cjs'], cwd=Path(__file__).resolve().parents[1])
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def launch(pw):
    return pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
# A recording fake of the Supabase query builder: every call chain is logged; results come from window.__reply.
MOCK="""()=>{
 window.__calls=[];window.__reply=(c)=>({data:c.table==='pet_members'&&c.op==='select'?window.__members:c.op==='insert'?{...c.values,id:c.values.id||('new-'+__calls.length),created_at:new Date().toISOString()}:c.op==='update'?{...c.values}:c.op==='delete'?[{}]:null,error:null});
 const builder=(table)=>{const c={table,op:null,values:null,filters:[]};const q={
   select(){if(!c.op)c.op='select';return q},insert(v){c.op='insert';c.values=v;return q},update(v){c.op='update';c.values=v;return q},delete(){c.op='delete';return q},
   eq(k,v){c.filters.push([k,v]);return q},order(){return q},range(){return q},limit(){return q},maybeSingle(){return q},single(){return q},
   then(res,rej){window.__calls.push(c);return Promise.resolve(window.__reply(c)).then(res,rej)}};return q};
 getClient=async()=>({from:builder,rpc:async(fn,args)=>{window.__calls.push({rpc:fn,args});return window.__rpcReply?window.__rpcReply(fn,args):{data:null,error:null}},storage:{from:()=>({upload:async()=>({error:null}),remove:async()=>({error:null})})}});
 window.__reloaded=0;loadCloud=async()=>{window.__reloaded++};
}"""
SEED="""([me,members])=>{const now=new Date().toISOString();
 meta.mode='cloud';meta.user={id:me,email:me+'@example.invalid'};meta.cloudStatus='ready';meta.cloudStale=false;meta.schemaV25=true;meta.observationSchema=true;
 meta.state=fresh();window.__members=members;meta.sharing={available:true,rows:members};
 meta.state.pets.push({id:'p-own',owner_id:'u-owner',name:'麻糬',species:'cat',joined_on:'2025-01-01',created_at:now,updated_at:now});
 meta.state.pets.push({id:'p-other',owner_id:'u-member',name:'自己的狗',species:'dog',joined_on:'2025-01-01',created_at:now,updated_at:now});
 if(me==='u-owner')meta.state.pets=meta.state.pets.filter(p=>p.owner_id==='u-owner');
 meta.state.diary_entries.push({id:'d-owner',pet_id:'p-own',owner_id:'u-owner',recorded_by:'u-owner',occurred_on:'2026-11-01',mood:'happy',note:'主人寫的',created_at:now});
 meta.state.diary_entries.push({id:'d-mom',pet_id:'p-own',owner_id:'u-owner',recorded_by:'u-member',occurred_on:'2026-11-02',mood:'happy',note:'媽媽寫的',created_at:now});
 meta.state.medications.push({id:'m1',pet_id:'p-own',owner_id:'u-owner',name:'假保健品',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],reminder_time:'08:00',alarm_offsets:[0],created_at:now});
 meta.state.fund_transactions.push({id:'f1',pet_id:'p-own',owner_id:'u-owner',kind:'expense',amount_minor:500,note:'假支出',occurred_on:'2026-11-01',created_at:now});
 meta.currentPet='p-own';meta.tab='home';__calls.length=0;render()}"""
MEMBER=lambda **f:{'pet_id':'p-own','owner_id':'u-owner','member_id':'u-member','display_name':'媽媽','can_diary':False,'can_observe':False,'can_dose':False,'can_health':False,'can_activity':False,'created_at':'2026-11-01T00:00:00Z',**f}
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'features').mkdir(); shutil.copy(ROOT/'features'/'family-sharing.js', t/'features'/'family-sharing.js')
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=launch(pw);ctx=browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei');page=ctx.new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            # ---- invite link capture: code leaves the address bar, guest is asked to sign in first
            code='Abcdefghjkmnpqrstuvwxyz2345'
            page.goto(base+'#join='+code)
            assert page.locator('[data-family-rehearsal-entry]').count()==0,'rehearsal stays off without the local flag'
            assert page.evaluate('location.hash')=='',page.evaluate('location.hash')
            assert page.evaluate("sessionStorage.getItem('pawdays-join')")==code
            page.wait_for_selector('[data-join-needs-login]')
            page.evaluate("close()")
            # guest: family sharing needs a cloud account
            page.evaluate("handleAction('addPet')");page.locator('[name=name]').fill('本機貓');page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===1")
            page.evaluate("handleAction('family')");assert '需要登入雲端帳號' in page.locator('.modal').inner_text();page.evaluate("close()")
            page.evaluate(MOCK)
            # ---- database without v28: plain note
            page.evaluate(SEED,['u-owner',[]]);page.evaluate("meta.sharing={available:false,rows:[]}")
            page.evaluate("handleAction('family','p-own')");page.wait_for_selector('[data-family-unavailable]');page.evaluate("close()")
            # ---- primary caregiver
            page.evaluate(SEED,['u-owner',[MEMBER()]])
            assert page.locator('[data-shared-pet]').count()==0,'owner sees no shared-pet note'
            page.evaluate("handleAction('pets')");assert page.locator('.modal [data-action=family][data-id=p-own]').count()==1;page.evaluate("close()")
            page.evaluate("handleAction('family','p-own')");page.wait_for_selector('form[data-form=familyPerms]')
            sheet=page.locator('.modal').inner_text();assert '你是主照顧者' in sheet and '（1/15）' in sheet,sheet
            boxes=page.locator('form[data-form=familyPerms] input[type=checkbox]');assert boxes.count()==5 and all(not boxes.nth(i).is_checked() for i in range(5))
            page.locator('form[data-form=familyPerms] [name=can_diary]').check();page.locator('form[data-form=familyPerms] [name=can_dose]').check()
            page.locator('form[data-form=familyPerms] [name=display_name]').fill('媽咪')
            page.locator('form[data-form=familyPerms] button[type=submit]').click();page.wait_for_function("meta.sharing.rows[0].can_diary===true")
            upd=[c for c in page.evaluate('__calls') if c.get('op')=='update'][-1]
            assert upd['table']=='pet_members' and upd['values']=={'display_name':'媽咪','can_diary':True,'can_observe':False,'can_dose':True,'can_health':False,'can_activity':False},upd
            assert ['pet_id','p-own'] in upd['filters'] and ['member_id','u-member'] in upd['filters'],upd
            # invite: only a hash leaves the device, link has the code after '#'
            page.evaluate("__calls.length=0");page.locator('.modal [data-action=familyInvite]').click();page.wait_for_selector('[data-invite-link]')
            ins=[c for c in page.evaluate('__calls') if c.get('op')=='insert'][0];link=page.locator('[data-invite-link]').input_value()
            m=re.search(r'#join=([A-Za-z0-9]+)$',link);assert m and len(m.group(1))==28,link
            assert ins['table']=='pet_invites' and ins['values']['code_hash']==hashlib.sha256(m.group(1).encode()).hexdigest() and 'code' not in json.dumps(ins['values']).replace('code_hash',''),ins
            days=page.evaluate("(Date.parse(%s)-Date.now())/864e5"%json.dumps(ins['values']['expires_at']));assert 6.9<days<7,days
            assert m.group(1) not in json.dumps(page.evaluate('__calls'))
            # remove: first tap only asks
            page.evaluate("handleAction('family','p-own')");page.evaluate("__calls.length=0")
            page.locator('.modal [data-action=familyRemove]').click();assert page.evaluate('__calls.length')==0;assert '再按一次' in page.locator('.modal [data-action=familyRemove]').inner_text()
            page.locator('.modal [data-action=familyRemove]').click();page.wait_for_function("meta.sharing.rows.length===0")
            dele=page.evaluate('__calls')[0];assert dele['table']=='pet_members' and dele['op']=='delete' and ['member_id','u-member'] in dele['filters'],dele
            assert page.locator('[data-family-empty]').count()==1
            # hand-over: wrong name refused, right name calls the RPC and reloads
            page.evaluate(SEED,['u-owner',[MEMBER()]]);page.evaluate("handleAction('family','p-own')")
            page.locator('.modal [data-action=familyTransferAsk]').click();page.wait_for_selector('form[data-form=familyTransfer]')
            assert '你會自動變成家人' in page.locator('.modal').inner_text()
            page.locator('[name=confirm_name]').fill('別的名字');page.locator('form[data-form=familyTransfer] button[type=submit]').click()
            page.wait_for_selector('.form-error');assert '不一致' in page.locator('.form-error').inner_text();assert not any(c.get('rpc') for c in page.evaluate('__calls'))
            page.locator('[name=confirm_name]').fill('麻糬');page.locator('form[data-form=familyTransfer] button[type=submit]').click();page.wait_for_function('__reloaded===1')
            assert [c for c in page.evaluate('__calls') if c.get('rpc')]==[{'rpc':'pawdays_transfer_pet','args':{'target_pet':'p-own','new_owner':'u-member'}}]
            # ---- member with diary + dose on
            page.evaluate(SEED,['u-member',[MEMBER(can_diary=True,can_dose=True)]])
            note=page.locator('[data-shared-pet]').inner_text();assert '寫日記' in note and '吃藥打勾' in note and '健康觀察' not in note,note
            page.evaluate("meta.tab='diary';render()");txt=page.locator('#screen').inner_text()
            assert '記錄：主照顧者' in txt and '記錄：我' in txt,txt
            obs=page.evaluate("(()=>{meta.observationSchema=true;const r={id:'o-x',pet_id:'p-own',kind:'stool',status:'soft',occurred_at:'2026-11-03T01:00:00.000Z',occurred_on:'2026-11-03',utc_offset_minutes:480,recorded_by:'u-owner',note:'',revision:1};meta.state.health_observations=[r];return observationHistory()})()")
            assert '記錄：主照顧者' in obs and '本人記錄' not in obs,obs[:300]
            # off area: refused locally, nothing sent
            r=page.evaluate("write('health_records',{pet_id:'p-own',owner_id:'u-member',kind:'weight',occurred_on:'2026-11-03',note:'4 kg'}).then(()=>'saved',e=>e.message)")
            assert '尚未開放「體重與健康紀錄」' in r and page.evaluate('__calls.length')==0,r
            # owner-only tables
            for sql in ["write('pets',{name:'x'},'update','p-own')","write('fund_transactions',{note:'x'},'update','f1')","write('medications',{name:'x'},'update','m1')"]:
                r=page.evaluate(sql+".then(()=>'saved',e=>e.message)");assert '只有主照顧者' in r,(sql,r)
            r=page.evaluate("writeRoutineTransaction({mode:'cloud',owner:'u-member',petId:'p-own'},{},null,'complete').then(()=>'saved',e=>e.message)")
            assert '只有主照顧者' in r or '已變更' in r,r
            assert page.evaluate('__calls.length')==0
            # allowed: diary insert is owned by the pet owner and recorded by the member
            page.evaluate("write('diary_entries',{pet_id:'p-own',owner_id:'u-member',occurred_on:'2026-11-03',mood:'happy',note:'媽媽新寫的'})")
            ins=page.evaluate('__calls')[-1];assert ins['op']=='insert' and ins['values']['owner_id']=='u-owner' and ins['values']['recorded_by']=='u-member',ins
            # own entry editable, owner's entry not
            r=page.evaluate("write('diary_entries',{note:'改',owner_id:'u-member'},'update','d-owner').then(()=>'saved',e=>e.message)");assert '只能修改' in r,r
            page.evaluate("__calls.length=0");page.evaluate("write('diary_entries',{note:'改過',owner_id:'u-member'},'update','d-mom')")
            u=page.evaluate('__calls')[0];assert u['op']=='update' and u['values']['owner_id']=='u-owner' and 'recorded_by' not in u['values'],u
            # dose tick goes to the owner's row space
            page.evaluate("__calls.length=0;meta.tab='health';render()");page.locator('#screen [data-action=dose][data-id=m1]').first.click();page.wait_for_function("__calls.some(c=>c.table==='medication_logs'&&c.op==='insert')")
            d=[c for c in page.evaluate('__calls') if c.get('table')=='medication_logs' and c.get('op')=='insert'][0];assert d['values']['owner_id']=='u-owner' and d['values']['recorded_by']=='u-member',d
            # member sheet: permissions shown, leave needs two taps
            page.evaluate("handleAction('family','p-own')");mine=page.locator('[data-family-mine]').inner_text();assert mine.count('✅')==2,mine
            page.evaluate("__calls.length=0");page.locator('.modal [data-action=familyLeave]').click();assert page.evaluate('__calls.length')==0
            page.locator('.modal [data-action=familyLeave]').click();page.wait_for_function('__reloaded>=2')
            lv=page.evaluate('__calls')[0];assert lv['op']=='delete' and ['member_id','u-member'] in lv['filters'],lv
            # backups contain only owned pets
            snap=page.evaluate("ownedSnapshot(JSON.parse(JSON.stringify(meta.state)),'u-member')")
            assert [p['id'] for p in snap['pets']]==['p-other'] and snap['diary_entries']==[] and snap['medications']==[],snap['pets']
            # ---- joining: accept RPC gets the code and the chosen name, the code is then forgotten
            page.evaluate("sessionStorage.setItem('pawdays-join',%s);window.__rpcReply=(fn)=>({data:'p-own',error:null});familyJoinSheet()"%json.dumps(code))
            page.locator('form[data-form=familyJoin] [name=display_name]').fill('爸爸');page.evaluate("__calls.length=0");page.locator('form[data-form=familyJoin] button[type=submit]').click()
            page.wait_for_function("!sessionStorage.getItem('pawdays-join')")
            assert page.evaluate('__calls')==[{'rpc':'pawdays_accept_invite','args':{'invite_code':code,'member_name':'爸爸'}}]
            # cloud: unused invite can be cancelled; the code itself is not stored in this list
            page.evaluate(SEED,['u-owner',[MEMBER()]])
            page.evaluate("""()=>{const base=window.__reply;window.__invites=[{id:'inv1',pet_id:'p-own',expires_at:new Date(Date.now()+864e5).toISOString(),used_at:null,created_at:new Date().toISOString()}];window.__reply=(c)=>{
              if(c.table==='pet_invites'&&c.op==='select')return {data:window.__invites,error:null};
              if(c.table==='pet_invites'&&c.op==='delete'){window.__invites=[];return {data:[{id:'inv1'}],error:null}}
              return base(c)};}""")
            page.evaluate("__calls.length=0");page.evaluate("handleAction('family','p-own')");page.wait_for_selector('[data-family-invite]')
            page.locator('.modal [data-action=familyInviteRevoke]').click();assert page.evaluate("__calls.filter(c=>c.op==='delete').length")==0
            assert '再按一次' in page.locator('.modal [data-action=familyInviteRevoke]').inner_text()
            page.locator('.modal [data-action=familyInviteRevoke]').click();page.wait_for_selector('[data-family-invites-empty]')
            deleted=[c for c in page.evaluate('__calls') if c.get('op')=='delete'][-1]
            assert deleted['table']=='pet_invites' and ['id','inv1'] in deleted['filters'] and ['pet_id','p-own'] in deleted['filters'],deleted
            page.locator('.modal [data-action=familyOwnerStay]').click();stay=page.locator('.modal').inner_text()
            assert '不能直接離開' in stay and '不會因為移交或退出而刪除' in stay,stay
            page.evaluate("close()")
            # an expired invite shows a plain message, never the raw error
            page.evaluate("sessionStorage.setItem('pawdays-join',%s);window.__rpcReply=()=>({data:null,error:{code:'22023',message:'invalid invite'}});familyJoinSheet()"%json.dumps(code))
            page.locator('form[data-form=familyJoin] [name=display_name]').fill('爸爸');page.locator('form[data-form=familyJoin] button[type=submit]').click()
            page.wait_for_selector('.form-error');e=page.locator('.form-error').inner_text();assert '重新邀請' in e and 'invalid invite' not in e,e
            assert not errors,errors
            ctx2=browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
            page2=ctx2.new_page();err2=[];page2.on('pageerror',lambda e:err2.append(str(e)))
            page2.goto(base+'?family-rehearsal=1')
            page2.wait_for_selector('[data-family-rehearsal-entry]')
            assert page2.evaluate('meta.state.pets.length')==0
            page2.locator('[data-family-rehearsal-entry]').click()
            page2.wait_for_selector('[data-family-rehearsal]')
            opened=page2.locator('.modal').inner_text()
            assert '本機預演' in opened and '你是主照顧者' in opened and '寫日記（含照片）' in page2.locator('[data-family-areas]').inner_text()
            page2.locator('[data-action=familyRehearsalInvite]').click();page2.wait_for_selector('[data-invite-link]')
            link=page2.locator('[data-invite-link]').input_value();found=re.search(r'#join=([A-Za-z0-9]{28})$',link)
            assert found,link
            book=page2.evaluate("localStorage.getItem('pawdays-family-rehearsal-book')")
            assert found.group(1) not in book and hashlib.sha256(found.group(1).encode()).hexdigest() in book
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-member]').click();page2.wait_for_selector('form[data-form=familyRehearsalJoin]')
            assert page2.locator('[name=invite_code]').input_value()==found.group(1)
            page2.locator('[name=display_name]').fill('媽媽');page2.locator('form[data-form=familyRehearsalJoin] button[type=submit]').click()
            page2.wait_for_selector('[data-family-mine]');assert page2.locator('[data-family-mine]').inner_text().count('✅')==0
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-owner]').click();page2.wait_for_selector('[data-action=familyRehearsalRemove]')
            page2.locator('[data-action=familyRehearsalRemove]').click();assert '再按一次' in page2.locator('[data-action=familyRehearsalRemove]').inner_text()
            page2.locator('[data-action=familyRehearsalRemove]').click();page2.wait_for_selector('[data-family-empty]')
            assert page2.locator('[data-family-cache]').count()==1
            page2.locator('[data-action=familyRehearsalInvite]').click();page2.wait_for_selector('[data-invite-link]')
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-member]').click();page2.wait_for_selector('form[data-form=familyRehearsalJoin]')
            page2.locator('[name=display_name]').fill('媽媽');page2.locator('form[data-form=familyRehearsalJoin] button[type=submit]').click();page2.wait_for_selector('[data-family-mine]')
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-owner]').click();page2.wait_for_selector('form[data-form=familyRehearsalPerms]')
            page2.locator('form[data-form=familyRehearsalPerms] [name=can_dose]').check();page2.locator('form[data-form=familyRehearsalPerms] [name=can_observe]').check()
            page2.locator('form[data-form=familyRehearsalPerms] button[type=submit]').click()
            page2.wait_for_function("JSON.parse(localStorage.getItem('pawdays-family-rehearsal-book')).members[0].can_dose===true")
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-member]').click();page2.wait_for_selector('[data-action=familyRehearsalDose]')
            assert page2.locator('[data-family-mine]').inner_text().count('✅')==2
            page2.locator('[data-action=familyRehearsalDose]').click();page2.locator('[data-action=familyRehearsalFeed]').click();page2.wait_for_selector('[data-family-trail]')
            page2.locator('[data-action=familyRehearsalDose]').click();page2.wait_for_selector('[data-family-rehearsal-error]')
            assert '沒有重複新增' in page2.locator('[data-family-rehearsal-error]').inner_text()
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-owner]').click();page2.wait_for_selector('[data-dose-family-hint]')
            owner_txt=page2.locator('.modal').inner_text()
            assert '記錄者：媽媽' in owner_txt and '避免重複給藥' in owner_txt and '避免重複餵食' in owner_txt,owner_txt
            page2.locator('[data-action=familyRehearsalInvite]').click();page2.wait_for_selector('[data-action=familyRehearsalRevoke]')
            page2.locator('[data-action=familyRehearsalRevoke]').click();assert '再按一次' in page2.locator('[data-action=familyRehearsalRevoke]').inner_text()
            page2.locator('[data-action=familyRehearsalRevoke]').click();page2.wait_for_selector('[data-family-invites-empty]')
            page2.locator('[data-action=familyRehearsalOwnerStay]').click();assert '不能直接離開' in page2.locator('[data-family-notice]').inner_text()
            page2.locator('[name=confirm_name]').fill('別的名字');page2.locator('form[data-form=familyRehearsalTransfer] button[type=submit]').click()
            page2.wait_for_selector('[data-family-rehearsal-error]');assert '不一致' in page2.locator('[data-family-rehearsal-error]').inner_text()
            page2.locator('[name=confirm_name]').fill('麻糬');page2.locator('form[data-form=familyRehearsalTransfer] button[type=submit]').click()
            page2.wait_for_function("JSON.parse(localStorage.getItem('pawdays-family-rehearsal-book')).pet.ownerId==='rehearsal-member'")
            assert '你是家人' in page2.locator('[data-family-role]').inner_text() and page2.locator('[data-family-mine]').inner_text().count('✅')==5
            page2.locator('[data-action=familyRehearsalLeave]').click();assert '再按一次' in page2.locator('[data-action=familyRehearsalLeave]').inner_text()
            page2.locator('[data-action=familyRehearsalLeave]').click();page2.wait_for_selector('[data-family-no-access]')
            assert page2.evaluate("PawDaysFamily.project(PawDaysFamily.parse(localStorage.getItem(PawDaysFamily.BOOK)),'rehearsal-owner')") is None
            assert page2.evaluate("PawDaysFamily.canSee(PawDaysFamily.parse(localStorage.getItem(PawDaysFamily.BOOK)),'stranger')") is False
            page2.locator('[data-action=familyRehearsalRole][data-id=rehearsal-member]').click();page2.wait_for_selector('[data-family-trail]')
            assert '記錄者' in page2.locator('[data-family-trail]').inner_text()
            assert page2.evaluate('meta.state.pets.length')==0 and page2.evaluate('meta.state.diary_entries.length')==0
            page2.locator('[data-action=familyRehearsalOff]').click()
            page2.wait_for_function("!localStorage.getItem('pawdays-family-rehearsal')")
            assert page2.locator('[data-family-rehearsal-entry]').count()==0
            assert not err2,err2
            ctx2.close()
            browser.close()
    finally:
        srv.shutdown()
print('PASS: family sharing app flow — permissions, invite hash, remove, hand-over, member write scope, join, owned-only backups, invite revoke, local rehearsal')
