"""Unfinished walk reminder (Verso 2026-12-22): coming back asks once "上一次的散步尚未結束" and offers
接續計時 or 重新計時. Signing out keeps the draft and the signed-out time is not counted. Another account
never sees it. Also: two pets, a group walk, reload, 390/320, Chinese/English. Fake data only."""
from pathlib import Path
import os,re,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
SETUP="""
getClient=async()=>({auth:{signOut:async()=>{if(window.__signOutError)return {error:Error(__signOutError)};if(window.__event)returnToGuest();return {error:null}}}});
window.__pets=(...ids)=>ids.map(id=>({id,name:{p1:'假犬甲',p2:'假貓乙',b1:'帳號乙的狗',g1:'訪客狗',g2:'訪客貓'}[id],species:'dog',joined_on:'2025-01-01',profile_details:{}}));
window.__login=(user,...ids)=>{enterCloudUser({id:user,email:user+'@example.invalid'});meta.state.pets=__pets(...ids);meta.currentPet=ids[0];meta.cloudStatus='ready';render()};
window.__walks=()=>Object.keys(localStorage).filter(k=>k.startsWith('pawdays-activity-draft:')).sort().map(k=>[JSON.parse(k.slice(k.indexOf(':')+1)),JSON.parse(localStorage.getItem(k))]);
void 0;"""
T0='2026-12-22T10:%02d:%02d+08:00'
def at(p,m,s=0):p.clock.set_fixed_time(T0%(m,s))
def launch(pw):
 return pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
def boot(p,locale):
 """A real (fake-origin) page, so localStorage survives p.reload() exactly like the app."""
 p.goto('http://pawdays.test/');p.set_content(HTML);p.add_style_tag(content=CSS)
 p.evaluate("l=>{window.PAWDAYS_CONFIG={};for(const s of ['guest','cloud:acct-a','cloud:acct-b'])localStorage.setItem('pawdays-locale:'+s,l)}",locale)
 p.add_script_tag(content=JS);p.evaluate(SETUP)
 if p.evaluate("currentLocale()")!=locale:p.evaluate("l=>{const base=appearanceScope;localStorage.setItem('pawdays-locale:'+base(),l);render()}",locale)
with sync_playwright() as pw:
 b=launch(pw)
 for width,locale in ((390,'zh-TW'),(320,'zh-TW'),(390,'en'),(320,'en')):
  en=locale=='en';W=f'{width} {locale}'
  c=b.new_context(viewport={'width':width,'height':844});p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<!doctype html><title>t</title>') if r.request.is_navigation_request() else r.fulfill(content_type='text/javascript',headers={'access-control-allow-origin':'*'},body='export const createClient=()=>({auth:{onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}}),getSession:()=>window.__session}})') if 'esm.sh' in r.request.url else r.abort())
  ev=p.evaluate;prompt=p.locator('.modal [data-walk-unfinished]');go=p.locator('.modal [data-action=walkContinue]');restart=p.locator('.modal [data-action=walkRestart]')
  elapsed=lambda:ev('walkElapsed()')
  def asked(n=1):p.wait_for_function('n=>document.querySelectorAll(".modal [data-walk-unfinished]").length===n',arg=n)
  def quiet():p.wait_for_function("!document.querySelector('#toast.show')");p.wait_for_timeout(1200);assert prompt.count()==0,p.locator('.modal').all_inner_texts()
  def fits():
   assert ev('document.documentElement.scrollWidth<=innerWidth')
   for x in p.locator('.modal [data-action=walkContinue],.modal [data-action=walkRestart]').all():
    r=x.bounding_box();assert r['height']>=44 and r['x']>=0 and r['x']+r['width']<=width,r
  def start(minute):at(p,minute);ev("meta.tab='walk';render()");p.locator('#screen [data-action=walkToggle]').click();assert ev('!!meta.activeWalk')
  def lang(scope):ev("l=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);render()}",locale)
  at(p,0);boot(p,locale);quiet()
  # a timer started after opening is not "the last walk", and the opening sound screen goes first
  ev("meta.state.pets=__pets('g1');meta.currentPet='g1'");p.wait_for_function('meta.openingDone');ev("meta.walkPromptDue=Date.now();meta.openingDone=false");at(p,1);start(1);ev("meta.activeWalk=null;meta.walkScope=null;render()");quiet();assert ev('!!meta.walkPromptDue')
  ev("meta.openingDone=true");quiet();assert ev('!meta.walkPromptDue') and len(ev('__walks()'))==1
  ev("meta.walkPromptDue=Date.now()");quiet();assert ev('!meta.walkPromptDue')  # nor is one started in the very moment of opening
  ev("localStorage.removeItem('pawdays-activity-draft:'+JSON.stringify(['guest',null,'g1']));meta.state.pets=[];meta.walkSeconds=0;render()");at(p,0)

  # 1 signing out while walking: 5 minutes walked, 20 minutes signed out, only the 5 count
  ev("__login('acct-a','p1','p2')");lang('a');quiet();start(0);at(p,5)
  ev("window.__event=true;handleAction('confirmLogout')");p.wait_for_function("meta.mode==='guest'")
  d=ev('__walks()');assert len(d)==1 and d[0][0]==['cloud','acct-a','p1'] and d[0][1]['seconds']==300 and d[0][1]['runningSince'] is None,d
  quiet()  # a guest is not told about the account's walk
  at(p,15);ev("__login('acct-b','b1')");lang('b');quiet();assert ev('__walks()')==d  # neither is another account, and it stays untouched
  ev("returnToGuest()");at(p,25);ev("__login('acct-a','p2','p1')");asked()
  text=p.locator('.modal').inner_text()
  assert ('Your last walk is not finished' if en else '上一次的散步尚未結束') in text and '假犬甲' in text and '00:05:00' in text,text
  assert go.inner_text().strip()==('Continue' if en else '接續計時') and restart.inner_text().strip()==('Start over' if en else '重新計時');fits()
  go.click();assert ev('meta.currentPet')=='p1' and ev('meta.tab')=='walk' and ev('!!meta.activeWalk') and elapsed()==300
  at(p,26);assert elapsed()==360;quiet()
  print(f'ok   {W}: sign-out keeps the walk, signed-out time is not counted, other accounts and guests see nothing, continue goes on')

  # 2 the session expires (SIGNED_OUT without pressing sign out): same pause; "later" keeps it, the banner has the same two choices
  at(p,30);ev("returnToGuest()");at(p,50);assert ev('__walks()')[0][1]['seconds']==600
  ev("__login('acct-a','p1','p2')");asked();p.locator('.modal [data-action=close].wide').click();quiet()
  ev("meta.tab='walk';render()");box=p.locator('#screen .card-note').first.inner_text()
  assert '00:10:00' in box and ('Continue' if en else '接續計時') in box and ('Start over' if en else '重新計時') in box,box
  assert p.locator('#screen [data-action=resumeWalkDraft]').count()==1 and p.locator('#screen [data-action=discardWalkDraft]').count()==1
  # start over: the old draft goes only now, a new timer runs from zero, saved walks stay
  ev("meta.state.walk_sessions=[{id:'saved',pet_id:'p1',activity_type:'walk',duration_seconds:60,started_at:'2026-12-01T01:00:00Z',ended_at:'2026-12-01T01:01:00Z'}]")
  old=ev('__walks()')[0][1]['id'];p.locator('#screen [data-action=walkRestart]').click()
  d=ev('__walks()');assert len(d)==1 and d[0][1]['id']!=old and d[0][1]['seconds']==0 and ev('!!meta.activeWalk') and elapsed()==0
  assert ev("meta.state.walk_sessions.map(x=>x.id)")==['saved']
  # a sign-out that fails changes nothing
  at(p,51);ev("window.__signOutError='offline'");assert ev("handleAction('confirmLogout').then(()=>'',e=>e.message)")=='offline';assert ev('!!meta.activeWalk') and elapsed()==60
  ev("window.__signOutError=null;window.__event=false;handleAction('confirmLogout')");p.wait_for_function("meta.mode==='guest'");assert ev('__walks()')[0][1]['seconds']==60
  print(f'ok   {W}: expired session pauses too, later keeps it, start over clears only the old draft')

  # 3 two pets left unfinished: one sheet, one row each; stale row and storage failure lose nothing
  ev("""()=>{const mk=(pet,s)=>localStorage.setItem('pawdays-activity-draft:'+JSON.stringify(['cloud','acct-a',pet]),JSON.stringify({version:1,scope:['cloud','acct-a',pet],id:'d-'+pet,startedAt:Date.now()-s*1000,type:pet==='p2'?'play':'walk',seconds:s,runningSince:null,savedAt:Date.now(),attempt:null}));mk('p1',60);mk('p2',120)}""")
  ev("__login('acct-a','p1','p2')");asked(2);t=p.locator('.modal').inner_text();assert '00:01:00' in t and '00:02:00' in t and '假貓乙' in t;fits()
  ev("window.__rm=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k.startsWith('pawdays-activity-draft:'))throw Error('quota');return __rm.call(this,k,v)};void 0")
  assert ev("handleAction('walkRestart','p2','d-p2').then(()=>'',e=>e.message)") and [x[1]['id'] for x in ev('__walks()')]==['d-p1','d-p2']
  ev("Storage.prototype.setItem=__rm;void 0")
  assert ev("handleAction('walkRestart','p2','other').then(()=>'',e=>e.message)") and [x[1]['id'] for x in ev('__walks()')]==['d-p1','d-p2']
  p.locator('.modal [data-walk-unfinished=p2] [data-action=walkContinue]').click();assert ev('meta.currentPet')=='p2' and elapsed()==120
  assert ev("handleAction('walkContinue','p1','d-p1').then(()=>'',e=>e.message)") and ev('meta.currentPet')=='p2'  # one timer at a time
  ev("returnToGuest()")
  print(f'ok   {W}: two unfinished pets are listed separately; failure or a stale choice keeps both')

  # 4 a save whose result is unknown can only be retried, never dropped by starting over
  ev("""()=>{const a={id:'d-p1',pet_id:'p1',started_at:new Date(Date.now()-60000).toISOString(),ended_at:new Date().toISOString(),duration_seconds:60,activity_type:'walk',entry_mode:'timer',owner_id:'acct-a'};localStorage.clear();localStorage.setItem('pawdays-activity-draft:'+JSON.stringify(['cloud','acct-a','p1']),JSON.stringify({version:1,scope:['cloud','acct-a','p1'],id:'d-p1',startedAt:Date.parse(a.started_at),type:'walk',seconds:60,runningSince:null,savedAt:Date.now(),attempt:a}))}""")
  ev("__login('acct-a','p1')");asked();assert restart.count()==0 and go.count()==1
  assert ev("handleAction('walkRestart','p1','d-p1').then(()=>'',e=>e.message)") and len(ev('__walks()'))==1
  go.click();assert ev('meta.walkSaveAttempt.id')=='d-p1' and not ev('!!meta.activeWalk')
  ev("meta.walkSaveAttempt=null;returnToGuest();localStorage.clear()")

  # 5 reload as a guest: closing the app still counts, as before; the walk is offered again after the page comes back
  ev("meta.state.pets=__pets('g1','g2');meta.currentPet='g1';saveGuest()");lang('g');start(52);ev('checkpointWalk()')
  at(p,54);p.reload();boot(p,locale);asked();assert '00:02:00' in p.locator('.modal').inner_text();fits()
  go.click();assert elapsed()==120 and ev('!!meta.activeWalk')
  p.locator('#screen [data-action=walkSave]').click();p.wait_for_function('meta.state.walk_sessions.length===1');assert ev('meta.state.walk_sessions[0].duration_seconds')==120 and ev('__walks()')==[]
  p.reload();boot(p,locale);quiet()
  # not over another open sheet: it waits
  start(54);ev('checkpointWalk()');at(p,55);p.reload();boot(p,locale);asked();ev("close();meta.walkPromptDue=Date.now();handleAction('appearance')");p.wait_for_timeout(900);assert prompt.count()==0;ev('close()');asked()
  restart.click();assert elapsed()==0 and ev('!!meta.activeWalk') and len(ev('__walks()'))==1
  ev("meta.activeWalk=null;meta.walkSeconds=0;clearWalkDraft();render()")
  print(f'ok   {W}: reload offers the walk again, saving ends it, an open sheet is not replaced')

  # 6 a group walk (guest only) is offered too: continue keeps the time, start over gives every member a new row from zero
  ev("savePetGroups({groups:[{id:'grp',name:'一起走',members:['g1','g2']}],batches:[]});handleAction('groupWalkStart','grp')");at(p,57);rows=ev("readGroupWalk('grp').row_ids")
  p.reload();boot(p,locale);asked();t=p.locator('.modal').inner_text();assert '一起走' in t and '訪客狗' in t and '訪客貓' in t and '00:02:00' in t,t;fits()
  go.click() if go.count() else p.locator('.modal [data-action=groupWalkResume]').click();assert ev("groupWalkSeconds(readGroupWalk('grp'))")==120 and p.locator('.modal [data-group-timer=grp]').count()==1
  p.reload();boot(p,locale);asked();p.locator('.modal [data-action=groupWalkRestart]').click()
  d=ev("readGroupWalk('grp')");assert ev("groupWalkSeconds(readGroupWalk('grp'))")==0 and d['run_since'] and d['members']==['g1','g2'] and not set(d['row_ids'])&set(rows)
  # 7 the group walk screens read in the chosen language from start to finish; pet and group names stay as typed
  def screen(*want,sel='.modal'):
   p.wait_for_timeout(150);t=p.locator(sel).first.inner_text()
   if en:
    left=re.findall('[\u4e00-\u9fff]+',re.sub('一起走|訪客狗|訪客貓','',t));assert not left,(left,t)
    for x in want:assert x in t,(x,t)
   if sel=='.modal':assert ev('document.documentElement.scrollWidth<=innerWidth')
   return t
  zh=lambda x:en or x in p.locator('.modal').inner_text()
  screen('2 pets: 訪客狗, 訪客貓','Pause','Finish and save','Started at');assert zh('計時中，結束時將為 2 隻各記一筆：訪客狗、訪客貓') and zh('開始於 ')
  ev("handleAction('groupWalkPause','grp')");screen('Paused','Resume');assert zh('・已暫停')
  ev("close();meta.tab='home';render()");screen('一起走 (2 pets)','Group activity timer','Log together',sel='#screen .home-groups')
  ev("handleAction('petGroupRecord','grp')");screen('one entry for each of 2 pets: 訪客狗, 訪客貓'.replace("one","One"),'Group walk / play');assert zh('將為 2 隻各記一筆：訪客狗、訪客貓')
  ev("handleAction('groupWalkResume','grp')");at(p,59);ev("handleAction('groupWalkSave','grp')");p.wait_for_function('meta.state.walk_sessions.length===3')
  t=screen('Walk saved for 訪客狗, 訪客貓',sel='.toast');assert en or '已為 訪客狗、訪客貓 各記一筆散步' in t,t
  ev("handleAction('petGroupWalk','grp')");screen('Start timer','Group walk: 一起走');ev("localStorage.setItem(groupWalkKey('grp'),'{bad');handleAction('petGroupWalk','grp')");screen('Cancel this timer');ev("localStorage.removeItem(groupWalkKey('grp'));close()")
  print(f'ok   {W}: group walk offered with every member; continue and start over')

  # 8 the saved session answers slowly on opening (real initializeCloud and getClient, fake Supabase module)
  def slow(minute,drafts,guest=()):
   p.evaluate("localStorage.clear()");ev("([d,g,now])=>{for(const [scope,secs,run] of d)localStorage.setItem('pawdays-activity-draft:'+JSON.stringify(scope),JSON.stringify({version:1,scope,id:'d-'+scope[2],startedAt:now-secs*1000,type:'walk',seconds:secs,runningSince:run?now:null,savedAt:now,attempt:null}));meta.mode='guest';meta.user=null;meta.state.pets=__pets(...g);meta.currentPet=g[0]||null;meta.state.walk_sessions=[];saveGuest()}",[drafts,list(guest),ev('Date.now()')])
   at(p,minute);p.goto('http://pawdays.test/');p.set_content(HTML);p.add_style_tag(content=CSS)
   ev("l=>{window.PAWDAYS_CONFIG={supabaseUrl:'https://fake.example.invalid',supabasePublishableKey:'sb_publishable_fake'};window.__session=new Promise(r=>window.__answer=r);for(const s of ['guest','cloud:acct-a','cloud:acct-b'])localStorage.setItem('pawdays-locale:'+s,l)}",locale)
   p.add_script_tag(content=JS);ev("window.__pets=(...ids)=>ids.map(id=>({id,name:{p1:'假犬甲',b1:'帳號乙的狗',g1:'訪客狗'}[id],species:'dog',joined_on:'2025-01-01',profile_details:{}}));loadCloud=async()=>{meta.state.pets=__pets(meta.user.id==='acct-a'?'p1':'b1');meta.currentPet=meta.state.pets[0].id;meta.cloudStatus='ready';render()};window.__walks=()=>Object.keys(localStorage).filter(k=>k.startsWith('pawdays-activity-draft:')).sort().map(k=>[JSON.parse(k.slice(k.indexOf(':')+1)),JSON.parse(localStorage.getItem(k))]);void 0")
   p.wait_for_function('!!meta.cloudStarting')
  answer=lambda user:ev("u=>{__answer({data:{session:u?{user:{id:u,email:u+'@example.invalid'}}:null},error:null})}",user)
  cloud=['cloud','acct-a','p1'];mine=[cloud,300,False]
  # while waiting nothing is asked, not even about the guest's own walk; the same account then continues from the stopped time
  at(p,10);slow(20,[mine,[['guest',None,'g1'],60,False]],['g1']);quiet();at(p,20,6);quiet();at(p,21);quiet();assert ev('!!meta.walkPromptDue')  # 6 s and 1 min without an answer: still nothing
  answer('acct-a');asked();t=p.locator('.modal').inner_text();assert '假犬甲' in t and '00:05:00' in t and '訪客狗' not in t,t;go.click();assert ev('meta.currentPet')=='p1' and elapsed()==300
  # a sheet opened while waiting stays in front when the answer comes; the reminder waits until it is closed
  at(p,10);slow(20,[[['guest',None,'g1'],60,False]],['g1']);ev("handleAction('appearance')");sheet=p.locator('.modal').inner_text();answer(None);p.wait_for_function('!meta.cloudStarting');p.wait_for_timeout(1200)
  assert prompt.count()==0 and p.locator('.modal').inner_text()==sheet and ev('!!meta.walkPromptDue');ev('close()');asked();ev('close()')
  # the same for an account: a sheet opened while its records are still loading is not replaced
  at(p,10);slow(20,[mine]);ev("()=>{const load=loadCloud;window.__gate=new Promise(r=>window.__loaded=r);loadCloud=async()=>{await __gate;return load()}}");answer('acct-a');p.wait_for_function("meta.mode==='cloud'");ev("handleAction('appearance')");sheet=p.locator('.modal').inner_text()
  ev('__loaded()');p.wait_for_function("meta.cloudStatus==='ready'");p.wait_for_timeout(1200);assert prompt.count()==0 and p.locator('.modal').inner_text()==sheet;ev('close()');asked();assert '00:05:00' in p.locator('.modal').inner_text();ev('close()')
  # nobody signed in: the guest sees only the guest's walk; a clock left running on the account stops at the answer
  at(p,10);slow(20,[[cloud,300,True],[['guest',None,'g1'],60,False]],['g1']);quiet();answer(None);asked();t=p.locator('.modal').inner_text();assert '訪客狗' in t and '假犬甲' not in t,t
  d=[x for x in ev('__walks()') if x[0]==cloud][0][1];assert d['runningSince'] is None and d['seconds']==900,d;ev('close()')
  # another account: not asked, nothing on the activity page, and the walk is still there
  at(p,10);slow(20,[mine]);answer('acct-b');p.wait_for_function("meta.cloudStatus==='ready'");quiet();ev("meta.tab='walk';render()");assert p.locator('#screen [data-walk-draft]').count()==0 and ev('__walks()')[0][0]==cloud and ev('__walks()')[0][1]['seconds']==300
  # the answer is an error (offline): the guest is told so, the notice stays long enough to read, and only then the reminder comes
  at(p,10);slow(20,[mine,[['guest',None,'g1'],60,False]],['g1']);quiet();ev("__answer({data:{session:null},error:Error('offline')})");p.wait_for_function("document.querySelector('#toast.show')")
  p.wait_for_timeout(700)  # longer than the 0.2 s fade: a notice that a sheet has already dismissed is not readable
  n=ev("()=>{const t=document.querySelector('#toast'),s=getComputedStyle(t);return [t.classList.contains('show'),+s.opacity,t.innerText.trim()]}")
  assert n[0] and n[1]==1 and re.search('雲端尚未連線|沒有連上雲端|Not connected to the cloud',n[2]),n
  p.wait_for_function("!document.querySelector('#toast.show')");asked();t=p.locator('.modal').inner_text();assert '訪客狗' in t and '假犬甲' not in t,t;ev('close()')
  assert not errors,errors
  print(f'ok   {W}: a slow session answer asks only the right person, after it arrives, from the stopped time');c.close()
 b.close()
print('PASS: unfinished walk reminder')
