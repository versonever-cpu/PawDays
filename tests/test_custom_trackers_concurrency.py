"""100 real cross-tab commits and deletion guards, including a legacy ZIP restore.
This catches WebKit localStorage cache loss that Web Locks alone did not prevent.
All data lives on a temporary localhost origin with synthetic pets.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import os,shutil
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with TemporaryDirectory() as temp:
    root=Path(temp)
    for name in ['app.js','style.css','backup.js']:shutil.copy(ROOT/name,root/name)
    (root/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    (root/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        b=pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        ctx=b.new_context(timezone_id='Asia/Taipei');p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));url=f'http://127.0.0.1:{server.server_address[1]}/index.html';p.goto(url)
        p.evaluate("""async()=>{meta.state.pets=[{id:'p1',name:'並行測試貓',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'另一隻狗',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();await commitCustomTracker(customContext(),{kind:'define',id:'d1',base:0,values:{name:'文字追蹤',kind:'text',unit:'',min:null,max:null}});meta.currentPet='p2';await commitCustomTracker(customContext(),{kind:'define',id:'d2',base:0,values:{name:'保留項目',kind:'check',unit:'',min:null,max:null}});meta.currentPet='p1';saveGuest();render()}""")
        other=ctx.new_page();other.goto(url)
        original_guest=p.evaluate('localStorage.getItem(STORE_KEY)')
        queued="""tag=>{const at=new Date(),c=customContext();window.__queued=commitCustomTracker(c,{kind:'record',id:c.opId,base:1,values:{tracker_id:'d1',definition_version:1,event:{occurred_on:localDate(at),occurred_at:at.toISOString(),utc_offset_minutes:-at.getTimezoneOffset(),value:tag,note:''}}});return true}"""
        for i in range(50):
            p.evaluate("()=>{window.__held=navigator.locks.request('pawdays-custom-trackers:'+CUSTOM_GUEST_KEY,()=>new Promise(r=>window.__release=r));return true}");p.wait_for_function('typeof __release==="function"')
            p.evaluate(queued,'a-'+str(i));other.evaluate(queued,'b-'+str(i));p.evaluate('()=>__release()');p.evaluate('async()=>await __queued');other.evaluate('async()=>await __queued')
            assert p.evaluate("async()=>{await refreshCustomTrackers();return CT.pet(readCustomTrackers(),'p1').records.length}")==(i+1)*2
        p.reload();data=p.evaluate("async()=>{await refreshCustomTrackers();return readCustomTrackers()}");records=data['pets'][0]['records'];assert len(records)==100 and len({r['id'] for r in records})==100 and {r['value'] for r in records}=={f'{tab}-{i}' for tab in ['a','b'] for i in range(50)}
        other_pet=data['pets'][1]
        print('PASS 50 queued two-tab rounds keep all 100 records and fixed receipts in real IndexedDB, including reload',flush=True)
        # A queued old form must not attach its result to a different selected pet.
        p.evaluate("()=>{window.__held=navigator.locks.request('pawdays-custom-trackers:'+CUSTOM_GUEST_KEY,()=>new Promise(r=>window.__release=r));return true}");p.wait_for_function('typeof __release==="function"')
        other.evaluate("""()=>{const c=customContext();window.__stale=commitCustomTracker(c,{kind:'define',id:'wrong-scope',base:0,values:{name:'不得寫入',kind:'text',unit:'',min:null,max:null}}).then(()=>null,e=>e.message);meta.currentPet='p2';return true}""")
        p.evaluate('()=>__release()');message=other.evaluate('async()=>await __stale');assert message and '改變' in message;other.evaluate("()=>{meta.currentPet='p1'}")
        print('PASS a queued form that switches pets refuses its stale write',flush=True)
        other.evaluate('()=>{window.__beforeReset=customContext()}')
        # Exact-name deletion removes only p1, and persists a guard against a stale tab recreating p1 data.
        p.evaluate("()=>{close();openModal('editPet','p1')}");p.locator('[data-action=deletePetStart]').click();f=p.locator('form[data-form=petDelete]');expect(f).to_be_visible();f.locator('[name=confirm_name]').fill('並行測試貓');f.locator('button[type=submit]').click();f.wait_for(state='detached')
        after=p.evaluate('async()=>{await refreshCustomTrackers();return readCustomTrackers()}');assert after['pets']==[other_pet]
        message=other.evaluate("""async raw=>{window.__get=Storage.prototype.getItem;Storage.prototype.getItem=function(k){return k===STORE_KEY?raw:__get.call(this,k)};try{await commitCustomTracker(customContext(),{kind:'define',id:'stale-recreate',base:0,values:{name:'不能重建',kind:'text',unit:'',min:null,max:null}});return null}catch(e){return e.message}finally{Storage.prototype.getItem=__get}}""",original_guest)
        assert message and '已被刪除' in message;assert p.evaluate('async()=>{await refreshCustomTrackers();return readCustomTrackers().pets}')==[other_pet]
        print('PASS deleted-pet guard stops a stale tab even when its localStorage pet list is deliberately stale; other pet unchanged',flush=True)
        # Delete the remaining fake pet and restore an old v3 ZIP. Only restored IDs are unblocked.
        p.evaluate("()=>openModal('editPet','p2')");p.locator('[data-action=deletePetStart]').click();f=p.locator('form[data-form=petDelete]');expect(f).to_be_visible();f.locator('[name=confirm_name]').fill('另一隻狗');f.locator('button[type=submit]').click();f.wait_for(state='detached')
        p.evaluate("""async()=>{const tables=fresh();tables.pets=[{id:'p1',name:'並行測試貓',species:'cat',joined_on:'2024-01-01'}];const manifest={schema:'pawdays-v2-full-backup',version:3,mode:'guest',tables,photos:[]};const blob=PawDaysBackup.zip([{name:'records.json',data:new TextEncoder().encode(JSON.stringify(manifest))}]);await restoreGuestArchive(new File([blob],'legacy-v3.zip',{type:'application/zip'}));await commitCustomTracker(customContext(),{kind:'define',id:'restored-valid',base:0,values:{name:'還原後可記錄',kind:'text',unit:'',min:null,max:null}})}""")
        guard=p.evaluate('customStoredState()');assert 'p1' not in guard['deleted'] and 'p2' in guard['deleted'];assert p.evaluate("readCustomTrackers().pets[0].definitions[0].id")=='restored-valid'
        print('PASS legacy guest ZIP recovery clears only restored pet guards and allows new custom records',flush=True)
        stale=other.evaluate("""async()=>{try{await commitCustomTracker(__beforeReset,{kind:'define',id:'stale-after-recovery',base:0,values:{name:'還原前的舊表單',kind:'text',unit:'',min:null,max:null}});return null}catch(e){return e.message}}""");assert stale and '還原' in stale
        assert p.evaluate("async()=>{await refreshCustomTrackers();return readCustomTrackers().pets[0].definitions.map(d=>d.id)}")==['restored-valid']
        print('PASS restoring the same pet ID invalidates pre-deletion forms through a native generation guard',flush=True)
        check=p.evaluate("""async()=>{const before=await customStoredState();try{await replaceCustomSnapshot(before.raw,before.raw,{before:before.deleted,after:Array.from({length:5001},(_,i)=>'deleted-'+i)});return false}catch{const after=await customStoredState();return JSON.stringify(before)===JSON.stringify(after)}}""");assert check
        print('PASS deletion-guard capacity is checked before any stored value changes',flush=True)
        assert not errors,errors
        b.close()
    server.shutdown()
print('PASS custom tracker atomic multi-tab writes, scope/deletion isolation and legacy restore guards')
