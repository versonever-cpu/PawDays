"""Claude batch 18 (2026-11-06), PD-13-03: the primary caregiver sees open family invites (unused, unexpired) in the family
sheet and can cancel one with two taps; a member never sees the list; a race where the link was used meanwhile refreshes the
family list instead of claiming success. Fake cloud client and fake data only."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
MOCK="""()=>{
 window.__calls=[];window.__reply=(c)=>c.table==='pet_invites'?window.__inviteReply(c):({data:c.table==='pet_members'&&c.op==='select'?window.__members:c.op==='insert'?{...c.values,id:c.values.id||('new-'+__calls.length),created_at:new Date().toISOString()}:c.op==='update'?{...c.values}:c.op==='delete'?[{}]:null,error:null});
 const builder=(table)=>{const c={table,op:null,values:null,filters:[]};const q={
   select(){if(!c.op)c.op='select';return q},insert(v){c.op='insert';c.values=v;return q},update(v){c.op='update';c.values=v;return q},delete(){c.op='delete';return q},
   eq(k,v){c.filters.push([k,v]);return q},is(k,v){c.filters.push(['is:'+k,v]);return q},gt(k,v){c.filters.push(['gt:'+k,v]);return q},order(){return q},range(){return q},limit(){return q},maybeSingle(){return q},single(){return q},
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
MEMBER={'pet_id':'p-own','owner_id':'u-owner','member_id':'u-member','display_name':'媽媽','can_diary':False,'can_observe':False,'can_dose':False,'can_health':False,'can_activity':False,'created_at':'2026-11-01T00:00:00Z'}
INVITES="""()=>{const d=n=>new Date(Date.now()+n*864e5).toISOString();
 window.__invites=[{id:'i-new',created_at:d(-1),expires_at:d(6)},{id:'i-old',created_at:d(-5),expires_at:d(2)}];window.__deleteGone=true;
 window.__inviteReply=(c)=>{if(c.op==='select')return {data:window.__invites.slice(),error:null};
  if(c.op==='delete'){const id=(c.filters.find(f=>f[0]==='id')||[])[1];if(!window.__deleteGone)return {data:[],error:null};window.__invites=window.__invites.filter(x=>x.id!==id);return {data:[{id}],error:null}}
  return {data:{id:'new-invite'},error:null}}}"""
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url);page.wait_for_function("typeof familySheet==='function'")
            page.evaluate(MOCK);page.evaluate(INVITES)
            seed="""(me)=>{const now=new Date().toISOString();meta.mode='cloud';meta.user={id:me,email:me+'@example.invalid'};meta.cloudStatus='ready';meta.state=fresh();
             window.__members=[MEMBER];meta.sharing={available:true,rows:[MEMBER]};
             meta.state.pets.push({id:'p-own',owner_id:'u-owner',name:'麻糬',species:'cat',joined_on:'2025-01-01',created_at:now,updated_at:now});
             meta.currentPet='p-own';meta.tab='home';__calls.length=0;render()}""".replace('MEMBER',repr(MEMBER).replace('False','false'))
            # ---- primary caregiver: open invites listed under the invite button, newest first, with days left
            page.evaluate(seed,'u-owner')
            page.evaluate("handleAction('family','p-own')");page.wait_for_selector('.modal [data-invite-list] li')
            rows=page.locator('.modal [data-invite-row]');assert rows.count()==2
            assert '還有 6 天有效' in rows.nth(0).inner_text() and '還有 2 天有效' in rows.nth(1).inner_text(),rows.all_inner_texts()
            q=[c for c in page.evaluate("__calls") if c.get('table')=='pet_invites'][0]
            keys=[f[0] for f in q['filters']];assert ['pet_id','p-own'] in q['filters'] and 'is:used_at' in keys and 'gt:expires_at' in keys,q
            assert page.evaluate("document.querySelector('.modal [data-invite-box]').compareDocumentPosition(document.querySelector('.modal form[data-form=familyPerms]'))&Node.DOCUMENT_POSITION_FOLLOWING")
            box=page.locator('.modal [data-action=familyInviteCancel]').first.bounding_box();assert box['height']>=44,box
            # cancel needs two taps; first tap sends nothing
            btn=page.locator('.modal [data-action=familyInviteCancel][data-id=i-new]');btn.click()
            assert '再按一次' in btn.inner_text();assert not [c for c in page.evaluate("__calls") if c.get('op')=='delete']
            btn.click();page.wait_for_function("!document.querySelector('.modal [data-invite-row=i-new]')")
            d=[c for c in page.evaluate("__calls") if c.get('op')=='delete'][0]
            assert d['table']=='pet_invites' and ['id','i-new'] in d['filters'] and ['pet_id','p-own'] in d['filters'] and ['is:used_at',None] in d['filters'],d
            assert '已取消邀請' in page.evaluate("document.getElementById('toast').textContent")
            # cancelling the last one shows the empty note
            b=page.locator('.modal [data-action=familyInviteCancel][data-id=i-old]');b.click();b.click()
            page.wait_for_selector('.modal [data-invite-none]');assert page.locator('.modal [data-invite-row]').count()==0
            # re-opening shows the server state (both gone), sheet re-renders do not duplicate the box
            page.evaluate("handleAction('family','p-own')");page.wait_for_selector('.modal [data-invite-none]')
            page.evaluate("familySheet('p-own')");page.wait_for_selector('.modal [data-invite-none]');assert page.locator('.modal [data-invite-box]').count()==1
            # ---- race: the link was used meanwhile -> no success claim, family list refreshed
            page.evaluate(INVITES);page.evaluate("window.__deleteGone=false");page.evaluate("handleAction('family','p-own')");page.wait_for_selector('.modal [data-invite-row=i-new]')
            b=page.locator('.modal [data-action=familyInviteCancel][data-id=i-new]');b.click();b.click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('已被使用或過期')")
            assert '已取消邀請' not in page.evaluate("document.getElementById('toast').textContent")
            assert any(c.get('table')=='pet_members' and c.get('op')=='select' for c in page.evaluate("__calls")),'family list re-read'
            # ---- read failure: plain note, sheet still usable
            page.evaluate("window.__inviteReply=()=>({data:null,error:{message:'boom'}})");page.evaluate("handleAction('family','p-own')")
            page.wait_for_selector('.modal [data-invite-error]');assert page.locator('.modal form[data-form=familyPerms]').count()==1
            # ---- member: no invite list and no invite query
            page.evaluate(INVITES);page.evaluate(seed,'u-member');page.evaluate("handleAction('family','p-own')");page.wait_for_timeout(200)
            assert page.locator('.modal [data-invite-box]').count()==0
            assert not [c for c in page.evaluate("__calls") if c.get('table')=='pet_invites'],'member must not query invites'
            # a member cannot cancel even by calling the action directly
            page.evaluate("handleAction('familyInviteCancel','i-new','p-own').catch(e=>window.__err=e.message)");page.wait_for_timeout(100)
            assert '主照顧者' in (page.evaluate("window.__err") or '') and not [c for c in page.evaluate("__calls") if c.get('op')=='delete']
            # ---- guest: nothing extra
            page.evaluate("meta.mode='guest';meta.user=null;handleAction('family','p-own')");page.wait_for_timeout(100)
            assert page.locator('.modal [data-invite-box]').count()==0
            assert not page.evaluate("document.documentElement.scrollWidth>innerWidth+1")
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS open invites: owner lists unused/unexpired invites, two-tap cancel deletes only that unused row, used-meanwhile race refreshes family, read failure note, member and guest see nothing')
