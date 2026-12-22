"""ZIP v9 custom definitions/history, real files, opt-in preferences and compensation.
Synthetic guest records only, on an isolated local origin with real IndexedDB.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import os,shutil,json,zipfile,base64,copy
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
PDF=b'%PDF-1.4\n1 0 obj << /Type /Catalog >> endobj\n2 0 obj << /Type /Page >> endobj\n%%EOF'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with TemporaryDirectory() as temp:
    root=Path(temp)
    for name in ['app.js','style.css','backup.js']:shutil.copy(ROOT/name,root/name)
    (root/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    (root/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_address[1]}/index.html'
    with sync_playwright() as pw:
        browser=pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        errors=[]
        def device():
            ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,accept_downloads=True,timezone_id='Asia/Taipei');p=ctx.new_page();p.set_default_timeout(8000);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);return ctx,p
        def target():
            ctx,p=device();p.evaluate("()=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'light',accent:'clay',surface:'soft'}));localStorage.setItem('another-app','preserve');render()}");return ctx,p
        def review(p,path):
            p.evaluate("()=>{close();openModal('restoreGuest')}");f=p.locator('form[data-form=restoreGuest]');f.locator('[name=archive]').set_input_files(path);f.locator('[name=accept]').check();f.locator('button[type=submit]').click();expect(f.locator('[data-restore-review]')).to_be_visible();assert p.evaluate('meta.state.pets.length')==0 and p.evaluate('customStoredRaw()') is None;return f
        def files(p,present):
            sizes=p.evaluate("async()=>[(await idbGet('ct-photo'))?.size||0,(await docGet('ct-doc'))?.size||0]");assert sizes==([len(PNG),len(PDF)] if present else [0,0]),sizes
        def empty(p):
            assert p.evaluate('TABLES.every(t=>!meta.state[t].length)');assert p.evaluate('[STORE_KEY,PET_GROUP_KEY,DOC_KEY].every(k=>localStorage.getItem(k)===null)');assert p.evaluate('customStoredRaw()') is None;files(p,False)
        source_ctx,source=device()
        expected=source.evaluate("""async([png,pdf])=>{
          meta.state.pets=[{id:'ct-p1',name:'備份測試貓',species:'cat',joined_on:'2024-01-01'},{id:'ct-p2',name:'備份測試狗',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='ct-p1';saveGuest();const at=new Date(),stamp=at.toISOString(),on=localDate(at),event=v=>({occurred_on:on,occurred_at:stamp,utc_offset_minutes:-at.getTimezoneOffset(),value:v,note:'合成紀錄'});let s=CT.empty(),i=0;
          const apply=(petId,kind,id,base,values)=>s=CT.apply(s,petId,{op_id:'seed-'+(++i),kind,id,base,values},stamp).snapshot;
          apply('ct-p1','define','ct-number',0,{name:'喝水量',kind:'number',unit:'ml',min:null,max:null});
          apply('ct-p1','record','ct-r1',1,{tracker_id:'ct-number',definition_version:1,event:event(0)});
          apply('ct-p1','revise','ct-number',1,{definition:{name:'新的水量',kind:'number',unit:'L',min:null,max:null},confirm_schema_change:true});
          apply('ct-p1','record','ct-r2',2,{tracker_id:'ct-number',definition_version:2,event:event(0.2)});apply('ct-p1','withdraw','ct-r2',1,null);
          apply('ct-p2','define','ct-check',0,{name:'有陪玩',kind:'check',unit:'',min:null,max:null});apply('ct-p2','record','ct-r3',1,{tracker_id:'ct-check',definition_version:1,event:event(false)});
          await replaceCustomSnapshot(JSON.stringify(s),null);localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'dark',accent:'forest',surface:'soft'}));
          meta.state.media_assets=[{id:'ct-photo',pet_id:'ct-p1',object_path:'local:ct-photo',mime_type:'image/png',size_bytes:png.length,created_at:stamp}];await idbPut('ct-photo',new Blob([new Uint8Array(png)],{type:'image/png'}));
          const d={id:'ct-doc',pet_id:'ct-p2',category:'vaccine',title:'合成證明',doc_date:on,note:'測試',mime_type:'application/pdf',size_bytes:pdf.length,file_name:'test.pdf',pages:1,created_at:stamp,updated_at:stamp};await docPutMany([{id:d.id,mime:d.mime_type,bytes:new Uint8Array(pdf)}]);saveDocs([d]);
          savePetGroups({version:1,groups:[{id:'ct-group',name:'合成群組',members:['ct-p1','ct-p2']}],batches:[]});saveGuest();render();return CT.toPortable(s,['ct-p1','ct-p2']);
        }""",[list(PNG),list(PDF)])
        source.evaluate('()=>exportPhotosAndRecords()')
        with source.expect_download() as download:source.locator('.backup-save-link').click()
        path=root/'full-v9.zip';download.value.save_as(str(path))
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None;manifest=json.loads(z.read('records.json'));assert manifest['version']==9 and manifest['custom_trackers']==expected and manifest['preferences'];assert 'operations' not in json.dumps(expected)
            assert z.read('photos/ct-photo.png')==PNG and z.read('documents/ct-doc.pdf')==PDF
        print('PASS genuine v9 download contains all definition versions, zero/false/withdrawn history, preferences, group and original image/PDF; excludes receipts',flush=True)
        ctx,p=target();f=review(p,path);expect(f.locator('[data-backup-custom-trackers]')).to_contain_text('2 個項目、3 筆紀錄');assert not f.locator('[name=restore_preferences]').is_checked();files(p,False);f.locator('[name=restore_preferences]').check();f.locator('button[type=submit]').click();f.wait_for(state='detached');files(p,True)
        assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==expected and p.evaluate('appearancePrefs().mode')=='dark';assert p.evaluate('readCustomTrackers().pets.every(p=>!p.operations.length)')
        p.reload();assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==expected;files(p,True);ctx.close()
        ctx,p=target();f=review(p,path);f.locator('button[type=submit]').click();f.wait_for(state='detached');assert p.evaluate('appearancePrefs().mode')=='light' and p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==expected;ctx.close()
        print('PASS read-only review and both preference choices restore custom business records, original versions and real files across reload',flush=True)

        def archive(m,name):
            contents=source.evaluate("""async([m,png,pdf])=>Array.from(new Uint8Array(await PawDaysBackup.zip([{name:'records.json',data:new TextEncoder().encode(JSON.stringify(m))},{name:'photos/ct-photo.png',data:new Uint8Array(png)},{name:'documents/ct-doc.pdf',data:new Uint8Array(pdf)}]).arrayBuffer()))""",[m,list(PNG),list(PDF)])
            target=root/name;target.write_bytes(bytes(contents));return target
        without=copy.deepcopy(manifest);without.pop('preferences');plain=archive(without,'no-preferences-v9.zip');ctx,p=target();f=review(p,plain);assert f.locator('[name=restore_preferences]').count()==0;f.locator('button[type=submit]').click();f.wait_for(state='detached');assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==expected;ctx.close()
        print('PASS preference-free v9 still reviews custom records; does not invent a preference checkbox',flush=True)

        # Reject wrong versions, unknown fields, cross-pet references and empty blocks with no writes.
        bads=[]
        for version in [3,7,8]:
            m=copy.deepcopy(manifest);m['version']=version;bads.append(m)
        m=copy.deepcopy(manifest);m.pop('custom_trackers');bads.append(m)
        m=copy.deepcopy(manifest);m['custom_trackers']['pets']=[];bads.append(m)
        m=copy.deepcopy(manifest);m['custom_trackers']['pets'][0]['owner_id']='other';bads.append(m)
        m=copy.deepcopy(manifest);m['custom_trackers']['pets'][0]['records'][0]['tracker_id']='ct-check';bads.append(m)
        m=copy.deepcopy(manifest);m['custom_trackers']['pets'][0]['records'][0]['definition_version']=99;bads.append(m)
        m=copy.deepcopy(manifest);m['custom_trackers']['pets'][0]['records'][0]['value']=None;bads.append(m)
        m=copy.deepcopy(manifest);m['custom_trackers']['pets'][0]['pet_id']='other-pet';bads.append(m)
        ctx,p=target();baseline=p.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')
        for i,m in enumerate(bads):
            file=archive(m,f'bad-{i}.zip');f=p.locator('form[data-form=restoreGuest]')
            p.evaluate("()=>{close();openModal('restoreGuest')}");f=p.locator('form[data-form=restoreGuest]');f.locator('[name=archive]').set_input_files(file);f.locator('[name=accept]').check();f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_be_visible();empty(p)
        assert p.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')==baseline;ctx.close()
        print('PASS forged v9 payloads refuse restore without record, setting or attachment writes',flush=True)

        # Fail after attachment + record/group/doc metadata staging; compensate every new value.
        ctx,p=target();f=review(p,path);p.evaluate("()=>{window.__put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){if(this.name==='scopes'&&k===CUSTOM_GUEST_KEY)throw new DOMException('full','QuotaExceededError');return __put.call(this,v,k)}}")
        f.locator('[name=restore_preferences]').check();f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('整份備份未還原');empty(p);assert f.locator('[name=archive]').evaluate('(e)=>e.files.length')==1 and p.evaluate('appearancePrefs().mode')=='light'
        p.evaluate('()=>{IDBObjectStore.prototype.put=__put}');f.locator('button[type=submit]').click();expect(f.locator('[data-restore-review]')).to_be_visible();f.locator('button[type=submit]').click();f.wait_for(state='detached');assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==expected;files(p,True);ctx.close()
        print('PASS custom-data quota failure compensates records/groups/doc metadata and real files; chosen ZIP remains and retry succeeds',flush=True)

        # A later preference failure must also compensate the already committed custom IDB snapshot.
        ctx,p=target();f=review(p,path);f.locator('[name=restore_preferences]').check();p.evaluate("()=>{window.__set=Storage.prototype.setItem;const key=backupPreferenceKeys('guest',null,[]).app.appearance;Storage.prototype.setItem=function(k,v){if(k===key)throw new DOMException('full','QuotaExceededError');return __set.call(this,k,v)}}")
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('整份備份未還原');empty(p);assert p.evaluate('appearancePrefs().mode')=='light';p.evaluate('()=>{Storage.prototype.setItem=__set}');ctx.close()
        print('PASS failure after custom IDB commit compensates that snapshot, all local metadata and attachments',flush=True)
        # An out-of-protocol newer IDB value must survive compensation and be reported, never overwritten.
        ctx,p=target();f=review(p,path);p.evaluate("""value=>{window.__replace=replaceCustomSnapshot;window.__foreign=JSON.stringify(CT.fromPortable(value,['ct-p1','ct-p2']));const parsed=JSON.parse(__foreign);parsed.pets[0].records[0].note='其他操作的較新資料';__foreign=JSON.stringify(parsed);window.__once=true;replaceCustomSnapshot=async(...args)=>{const result=await __replace(...args);if(__once&&args[0]!==null){__once=false;await __replace(__foreign,args[0])}return result}}""",expected)
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('其他操作');files(p,False);assert p.evaluate('localStorage.getItem(STORE_KEY)') is None and p.evaluate('customStoredRaw()')==p.evaluate('__foreign');ctx.close()
        print('PASS compensation preserves an unexpected newer IDB value and reports incomplete recovery instead of claiming success',flush=True)
        # The global lock covers all supported custom writers; a foreign write is still detected.
        ctx,p=target();f=review(p,path);p.evaluate("""()=>{const original=photosTransaction;photosTransaction=async(...args)=>{await original(...args);if(args[1]==='add')await replaceCustomSnapshot(JSON.stringify(CT.empty()),null)}}""")
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('改變');files(p,False);assert p.evaluate('localStorage.getItem(STORE_KEY)') is None and p.evaluate('async()=>JSON.parse(await customStoredRaw()).pets.length')==0;ctx.close()
        ctx,p=target();p.evaluate('async value=>await replaceCustomSnapshot(JSON.stringify(CT.fromPortable(value,["ct-p1","ct-p2"])),null)',expected);p.evaluate("()=>{close();openModal('restoreGuest')}");f=p.locator('form[data-form=restoreGuest]');f.locator('[name=archive]').set_input_files(path);f.locator('[name=accept]').check();f.locator('button[type=submit]').click();expect(f.locator('[data-restore-review]')).to_be_visible();f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('空白');assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==expected;ctx.close()
        print('PASS foreign custom-key changes during attachment work stop and clean staged files; existing custom-only data prevents overwrite',flush=True)

        # Deletion preview includes custom history and rolls it back with all other local records.
        source.evaluate("()=>{close();openModal('editPet','ct-p1')}");source.locator('[data-action=deletePetStart]').click();expect(source.locator('.modal')).to_contain_text('自訂追蹤：1 個項目、2 筆紀錄');f=source.locator('form[data-form=petDelete]')
        original=source.evaluate('customStoredRaw()');stored=source.evaluate('localStorage.getItem(STORE_KEY)')
        source.evaluate("()=>{window.__put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){if(this.name==='scopes'&&k===CUSTOM_GUEST_KEY)throw Error('synthetic quota');return __put.call(this,v,k)}}")
        f.locator('[name=confirm_name]').fill('備份測試貓');f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('原有紀錄已保留');assert source.evaluate('customStoredRaw()')==original and source.evaluate('localStorage.getItem(STORE_KEY)')==stored;files(source,True)
        source.evaluate('()=>{IDBObjectStore.prototype.put=__put}');other_pet=json.loads(original)['pets'][1];f.locator('button[type=submit]').click();f.wait_for(state='detached');assert source.evaluate('readCustomTrackers().pets')==[other_pet] and source.evaluate('meta.state.pets.map(p=>p.id)')==['ct-p2'];assert source.evaluate("async()=>await idbGet('ct-photo')") is None
        print('PASS exact-name pet deletion previews custom history; quota restores everything; successful deletion preserves the other pet verbatim',flush=True)
        assert not errors,errors
        browser.close()
    server.shutdown()
print('PASS custom tracker ZIP v9 round trip, strict file-picker restore and transactional failure protection')

# Additive P4 acceptance runs in the same two existing CI engine entries.
from fixtures.p4_choice_backup_cases import run_p4_choice_backup_cases
with sync_playwright() as pw:
    run_p4_choice_backup_cases(pw, ROOT)
