"""Cycle 10: real readonly IndexedDB binary presence and format-coverage controls."""
from pathlib import Path
import csv,io,json,os
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import open_tool,download,check_workbench_ui
from fixtures.tracking_review_cases import seed_tracking,instrument_tracking,tracking_evidence,assert_tracking_english


def run_ten_coverage_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p)
        p.evaluate("""async nativeLegacy=>{
          const put=async(name,storeName,rows,keyPath=null)=>{const db=await new Promise((resolve,reject)=>{const r=indexedDB.open(name,1);r.onupgradeneeded=()=>r.result.createObjectStore(storeName,keyPath?{keyPath}:{});r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});await new Promise((resolve,reject)=>{const tx=db.transaction(storeName,'readwrite'),s=tx.objectStore(storeName);for(const [k,v] of rows){const request=keyPath?s.put(v):s.put(v,k);request.onerror=()=>reject(Error('seed '+name+'/'+k+': '+(request.error?.name||'unknown')+' '+(request.error?.message||'')))}tx.oncomplete=resolve;tx.onerror=()=>reject(Error('seed '+name+': '+(tx.error?.name||'unknown')));tx.onabort=()=>reject(Error('seed '+name+' aborted: '+(tx.error?.name||'unknown')))});db.close()};
          window.__coveragePut=put;
          const doc=(id,size=3,pet_id='wb-a')=>({id,pet_id,category:'other',title:id==='cov-d-present'?'=PRIVATE DOCUMENT':'PRIVATE '+id,doc_date:'2026-11-09',note:'PRIVATE NOTE',mime_type:'application/pdf',size_bytes:size,file_name:'private-'+id+'.pdf',created_at:'2026-11-09T00:00:00Z'});
          const docs=[doc('cov-d-present',5),doc('cov-d-missing',4),doc('cov-d-size',4),doc('cov-d-type'),doc('cov-d-empty'),doc('cov-d-foreign',7,'wb-b')];saveDocs(docs);
          await put(DOC_DB,'files',[
            ['cov-d-present',{type:'application/pdf',bytes:new Uint8Array(5)}],['cov-d-size',{type:'application/pdf',bytes:new Uint8Array(3)}],['cov-d-type',{type:'image/png',bytes:new Uint8Array(3)}],['cov-d-empty',{type:'application/pdf',bytes:new Uint8Array(0)}],['cov-d-foreign',{type:'application/pdf',bytes:new Uint8Array(7)}],['unindexed-private',{type:'application/pdf',bytes:new Uint8Array(9)}]]);
          meta.state.media_assets=[
            {id:'cov-p-bytes',pet_id:'wb-a',mime_type:'image/png',size_bytes:4,file_name:'PRIVATE PHOTO',object_path:'local:cov-p-bytes'},
            {id:'cov-p-blob',pet_id:'wb-a',mime_type:'image/jpeg',size_bytes:3,object_path:'local:cov-p-blob'},
            {id:'cov-p-missing',pet_id:'wb-a',mime_type:'image/png',size_bytes:6,object_path:'local:cov-p-missing'},
            {id:'cov-p-foreign',pet_id:'wb-b',mime_type:'image/png',size_bytes:8,object_path:'local:cov-p-foreign'}];
          await put('pawdays-v2-photos','images',[
            ['cov-p-bytes',{version:1,mime_type:'image/png',bytes:new Uint8Array(4)}],['cov-p-blob',nativeLegacy?new Blob([new Uint8Array(3)],{type:'image/jpeg'}):{version:1,mime_type:'image/jpeg',bytes:new Uint8Array(3)}],['cov-p-foreign',{version:1,mime_type:'image/png',bytes:new Uint8Array(8)}],['unindexed-photo',{version:1,mime_type:'image/png',bytes:new Uint8Array(10)}]]);
          const clip=(id,pet_id='wb-a',scope=b11Scope())=>({id,pet_id,scope,name:'PRIVATE '+id,mime:'audio/wav',duration:1,created_at:'2026-11-09T00:00:00Z'});
          await put(VOICE_DB,'clips',[
            ['cov-v-bytes',{...clip('cov-v-bytes'),bytes:new Uint8Array(4)}],['cov-v-blob',{...clip('cov-v-blob'),...(nativeLegacy?{blob:new Blob([new Uint8Array(2)],{type:'audio/wav'})}:{bytes:new Uint8Array(2)})}],['cov-v-foreign',{...clip('cov-v-foreign','wb-b'),bytes:new Uint8Array(5)}],['cov-v-other-scope',{...clip('cov-v-other-scope','wb-a','FOREIGN PRIVATE'),bytes:new Uint8Array(6)}],['cov-v-orphan',{...clip('cov-v-orphan',null),bytes:new Uint8Array(7)}]],'id');
          saveGuest();window.__coverageBefore=JSON.stringify(meta.state);window.__coverageStored=localStorage.getItem(STORE_KEY);window.__coverageDocs=localStorage.getItem(DOC_KEY);window.__coverageTracking=await customStoredRaw();
          window.__coverageFingerprint=async()=>{const out=[];for(const [name,store] of [['pawdays-v2-photos','images'],[DOC_DB,'files'],[VOICE_DB,'clips']]){const db=await new Promise((resolve,reject)=>{const r=indexedDB.open(name);r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});const rows=await new Promise((resolve,reject)=>{const tx=db.transaction(store,'readonly'),s=tx.objectStore(store),r=s.getAll(),keys=s.getAllKeys();tx.oncomplete=()=>resolve([keys.result,r.result]);tx.onerror=()=>reject(tx.error)});db.close();const values=[];for(const v of rows[1]){if(v instanceof Blob)values.push({blob:Array.from(new Uint8Array(await v.arrayBuffer())),type:v.type});else{const value={...v};if(v.blob instanceof Blob)value.blob={bytes:Array.from(new Uint8Array(await v.blob.arrayBuffer())),type:v.blob.type};if(v.bytes)value.bytes=Array.from(new Uint8Array(v.bytes.buffer||v.bytes));values.push(value)}}out.push([name,rows[0],values])}return JSON.stringify(out)};window.__coverageBinary=await __coverageFingerprint();
        }""",os.environ.get('PAWDAYS_BROWSER')!='webkit')
        instrument_tracking(p);open_tool(p,'coverage')
        box=lambda key:p.locator(f'[data-wb-input="{key}"]');action=lambda key:p.locator(f'[data-wb-action="{key}"]')
        action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Read a local footprint snapshot first')
        def scan():
            action('scan-coverage').click();expect(p.locator('[data-coverage-loaded]')).to_contain_text('Read 5 components / 10 file references.')
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');return json.loads(download(p,'json'))
        scan();report=build();assert report['schema']=='pawdays-backup-coverage-review'
        assert len(report['files'])==10 and 'PRIVATE' not in json.dumps(report) and 'foreign' not in json.dumps(report)
        assert all('id' not in r and 'title' not in r and 'file_name' not in r for r in report['files'])
        components={r['kind']:r for r in report['components']}
        assert components['photos']['count']==3 and components['photos']['unknown_files']==1 and components['photos']['known_bytes'] is None
        assert components['documents']['count']==5 and components['documents']['unknown_files']==1
        assert components['recordings']['count']==2 and components['recordings']['known_bytes']==6
        assert components['trackers']['count']==12 and report['custom_tracking']['definitions']==5 and report['custom_tracking']['withdrawn']==1
        assert report['binary_limit_state']=='not_determined' and report['checked_pet_binary_bytes'] is None
        assert {'present','missing','size_mismatch','type_mismatch','empty','not_in_zip'}=={r['state'] for r in report['files']}
        expected_storage='byte_array' if os.environ.get('PAWDAYS_BROWSER')=='webkit' else 'legacy_blob'
        assert any(r['storage']==expected_storage and r['actual_bytes']==3 for r in report['files'])
        assert next(r for r in report['format_coverage'] if r['component']=='recordings')['included'] is False
        box('format').select_option('json');report=build();assert {r['component'] for r in report['format_coverage'] if r['included']}=={'records'}
        box('format').select_option('csv');report=build();assert 'selected CSV record category' in next(r for r in report['format_coverage'] if r['component']=='records')['notice']
        box('format').select_option('zip');box('kind').select_option('photos');report=build();assert len(report['files'])==3
        box('kind').select_option('documents');report=build();assert len(report['files'])==5
        box('kind').select_option('recordings');report=build();assert len(report['files'])==2 and all(r['state']=='not_in_zip' for r in report['files'])
        box('kind').select_option('');box('review-only').check();report=build();assert len(report['files'])==7
        box('review-only').uncheck();box('query').fill('PRIVATE');report=build();assert not report['files']
        box('names').check();box('ids').check();report=build();assert len(report['files'])==8 and all('id' in r for r in report['files'])
        assert 'FOREIGN' not in json.dumps(report) and 'orphan' not in json.dumps(report) and 'unindexed' not in json.dumps(report)
        box('query').fill('')
        for table in ['files','counts','summary','format','limits']:
            box('csv-table').select_option(table);report=build();rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))));assert rows
            if table=='files':assert len(rows)==10 and next(r for r in rows if r['id']=='cov-d-present')['title']=="'=PRIVATE DOCUMENT"
        assert_tracking_english(p);check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__coverageBefore && localStorage.getItem(STORE_KEY)===__coverageStored && localStorage.getItem(DOC_KEY)===__coverageDocs')
        assert p.evaluate('async()=>await customStoredRaw()===__coverageTracking && await __coverageFingerprint()===__coverageBinary')
        # Component changes invalidate a loaded snapshot; no stale file is prepared.
        p.locator('[data-wb-input=component][value=photos]').uncheck();action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Read a local footprint snapshot first')
        p.locator('[data-wb-input=component][value=photos]').check();scan();report=build()
        # Same-size mutations are explicitly outside this tool; size changes invalidate exports.
        p.evaluate("async()=>{await __coveragePut(DOC_DB,'files',[['cov-d-present',{type:'application/pdf',bytes:new Uint8Array(6)}]])}")
        p.locator('[data-wb-export=json]').click();expect(p.locator('[data-wb-error]')).to_contain_text('Local files or selected components changed');expect(p.locator('[data-wb-download]')).to_have_count(0)
        action('reset').click();expect(box('names')).not_to_be_checked();expect(box('ids')).not_to_be_checked()
        for node in box('component').all():node.uncheck()
        action('scan-coverage').click();expect(p.locator('[data-wb-error]')).to_contain_text('at least one component')
        for node in box('component').all():node.check()
        # A delayed read cannot keep the scan button stuck when a field changes.
        p.evaluate("""()=>{window.__coverageOpen=indexedDB.open.bind(indexedDB);indexedDB.open=function(name,...rest){const r=__coverageOpen(name,...rest);if(name!==VOICE_DB)return r;const q={get result(){return r.result},get error(){return r.error},get transaction(){return r.transaction}};for(const event of ['onupgradeneeded','onerror','onblocked'])r[event]=e=>q[event]?.(e);r.onsuccess=e=>{window.__coverageLate=()=>q.onsuccess?.(e)};return q}}""")
        action('scan-coverage').click();p.wait_for_function('!!window.__coverageLate')
        box('query').fill('new input');expect(action('scan-coverage')).to_be_enabled()
        p.evaluate("()=>{indexedDB.open=__coverageOpen;__coverageLate();__coverageLate=null}")
        expect(p.locator('[data-coverage-loaded]')).to_contain_text('Components changed. Read a new snapshot.')
        action('reset').click();scan();report=build()
        # Known byte totals remain measured amounts, never a claim of restore readiness.
        p.evaluate("async()=>{await __coveragePut('pawdays-v2-photos','images',[['cov-p-missing',{version:1,mime_type:'image/png',bytes:new Uint8Array(6)}]]);await __coveragePut(DOC_DB,'files',[['cov-d-missing',{type:'application/pdf',bytes:new Uint8Array(4)}]])}")
        scan();report=build();assert report['checked_pet_binary_bytes']==29 and report['binary_limit_state']=='checked_pet_within_limit' and 'not a restorable backup' in report['notice']
        # Identity switch disposes the complete panel before any further download.
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()");expect(p.locator('[data-wb-tool=coverage]')).to_be_visible()
        p.locator('[data-wb-tool=coverage]').click();action('scan-coverage').click();expect(p.locator('[data-coverage-loaded]')).to_contain_text('Read 5 components')
        p.evaluate("meta.currentPet='wb-b';render()")
        expect(p.locator('[data-care-workbench]')).to_have_count(0)
        assert not errors,errors
        tracking_evidence(p,root,10,['component','format','kind','review-only','names','ids','query','csv-table'],['build','scan-coverage','reset','launcher'])
        print('PASS cycle 10 coverage: ten readonly storage/format capabilities, missing/unknown/zero/mismatch, supported bytes plus Chromium legacy Blob, private-scoped recordings/tracking, five CSV downloads, source/race guards, 20 themes and unchanged originals',flush=True)
    # Absent stores are inspected without creating a new DB; read failure remains unknown.
    with document_test_page(pw,root) as (p,_):
        from fixtures.care_workbench_cases import seed
        seed(p)
        p.evaluate("""()=>{saveDocs([{id:'absent-file',pet_id:'wb-a',category:'other',title:'Missing synthetic file',doc_date:'',note:'',mime_type:'application/pdf',size_bytes:3,file_name:'absent.pdf',created_at:'2026-11-09T00:00:00Z'}])}""")
        before=p.evaluate('async()=>typeof indexedDB.databases===\'function\'?(await indexedDB.databases()).map(d=>d.name).sort():null')
        open_tool(p,'coverage');p.locator('[data-wb-action=scan-coverage]').click();expect(p.locator('[data-coverage-loaded]')).to_contain_text('Read 5 components')
        p.locator('[data-wb-action=build]').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');report=json.loads(download(p,'json'))
        doc=next(r for r in report['components'] if r['kind']=='documents');assert doc['state']=='not_found' and doc['known_bytes'] is None and doc['unknown_files']==1
        voice=next(r for r in report['components'] if r['kind']=='recordings');assert voice['state']=='not_found' and voice['count']==0 and voice['known_bytes']==0
        after=p.evaluate('async()=>typeof indexedDB.databases===\'function\'?(await indexedDB.databases()).map(d=>d.name).sort():null');assert before==after,(before,after)
        p.evaluate("""()=>{window.__coverageOpen=indexedDB.open.bind(indexedDB);indexedDB.open=function(name,...rest){if(name!==DOC_DB)return __coverageOpen(name,...rest);const request={error:Error('synthetic storage read failure')};queueMicrotask(()=>request.onerror?.());return request}}""")
        p.locator('[data-wb-action=scan-coverage]').click();expect(p.locator('[data-coverage-loaded]')).to_contain_text('Read 5 components')
        p.locator('[data-wb-action=build]').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');report=json.loads(download(p,'json'))
        doc=next(r for r in report['components'] if r['kind']=='documents');assert doc['state']=='read_failed' and doc['known_bytes'] is None and doc['unknown_files']==1 and not doc['checked']
        p.evaluate('indexedDB.open=__coverageOpen;undefined')
        print('PASS cycle 10 absence/failure: no database creation, missing binary is unknown, unreadable storage is not zero',flush=True)
