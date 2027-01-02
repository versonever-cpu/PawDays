"""CC2: real local images, business records, relationship edits and genuine downloads."""
import base64,json
from pathlib import Path
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.tracking_review_cases import seed_tracking


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()

def run_record_photo_cases(pw,root):
    with document_test_page(pw,root) as (p,site):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p)
        p.evaluate("""async()=>{
          for(const table of TABLES)if(!['pets','health_records','fund_transactions','media_assets'].includes(table))meta.state[table]=[];
          meta.state.health_records=[{id:'rp-health',pet_id:'wb-a',kind:'checkup',occurred_on:'2026-11-09',note:'FAKE checkup'}];
          meta.state.fund_transactions=[{id:'rp-expense',pet_id:'wb-a',kind:'expense',occurred_on:'2026-11-09',amount_minor:12345,note:'FAKE receipt'}];
          window.__rpBusiness=JSON.stringify([meta.state.health_records,meta.state.fund_transactions]);window.__rpCT=await customStoredRaw();
          const canvas=document.createElement('canvas');canvas.width=4;canvas.height=6;canvas.getContext('2d').fillRect(0,0,4,6);window.__rpPng=canvas.toDataURL('image/png').split(',')[1];
          const blob=await new Promise(r=>canvas.toBlob(r,'image/png'));
          meta.state.media_assets=[];for(const id of ['rp-a','rp-b','rp-c','rp-d','rp-foreign']){await idbPut(id,blob);meta.state.media_assets.push({id,pet_id:id==='rp-foreign'?'wb-b':'wb-a',diary_id:null,object_path:'local:'+id,mime_type:'image/png',size_bytes:blob.size,file_name:id+'.png',created_at:'2026-11-09T04:00:00.000Z'})}
          meta.currentPet='wb-a';localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');saveGuest();meta.tab='health';render();
        }""")
        (site/'rp-new.png').write_bytes(base64.b64decode(p.evaluate('__rpPng')));(site/'rp-broken.png').write_bytes(b'not an image')
        action=lambda a:p.locator(f'[data-record-photo-editor] [data-action="{a}"]')
        def open_record(table='health_records',record='rp-health'):
            p.evaluate("close()")
            p.locator('[data-action=rpOpen]').click();expect(p.locator('[data-record-photo-editor]')).to_be_visible()
            p.locator('[data-rp-field=table]').select_option(table);p.locator('[data-rp-field=record]').select_option(record)
        def pick(*ids):
            for id in ids:p.locator(f'[data-rp-pick="{id}"]').check()
        def saved():
            action('rpSave').click();expect(p.locator('[data-rp-status]')).to_contain_text('Relationships saved')
        def links(table='health_records',record='rp-health'):
            return p.evaluate('([t,id])=>PawDaysRecordPhotos.forRecord(currentPet().profile_details.record_photos,t,id)',[table,record])
        open_record();assert p.locator('[data-rp-pick=rp-foreign]').count()==0
        pick('rp-a','rp-b');action('rpAttach').click();p.locator('[data-rp-caption=rp-a]').fill('數值 = ORIGINAL')
        p.locator('[data-action=rpCover][data-id=rp-b]').click();saved();assert [r['asset_id'] for r in links()]==['rp-b','rp-a'];assert links()[1]['caption']=='數值 = ORIGINAL'
        open_record();assert p.locator('[data-rp-photo]').count()==2
        p.locator('[data-action=rpReplace][data-id=rp-b]').click();p.locator('[data-rp-replacement]').select_option('rp-c');action('rpCancel').click();assert links()[0]['asset_id']=='rp-b'
        p.locator('[data-action=rpReplace][data-id=rp-b]').click();p.locator('[data-rp-replacement]').select_option('rp-c');action('rpReplaceNow').click();saved();assert links()[0]['asset_id']=='rp-c'
        p.locator('[data-action=rpView][data-id=rp-c]').click();expect(p.locator('[data-rp-extra] img')).to_be_visible()
        with p.expect_download() as task:p.locator('[data-rp-download]').click()
        assert Path(task.value.path()).read_bytes()==(site/'rp-new.png').read_bytes();action('rpCancel').click()
        p.locator('[data-action=rpTransform][data-id=rp-c]').click();p.locator('[data-rp-turn]').select_option('90');p.locator('[data-rp-square]').check();action('rpTransformNow').click()
        try:expect(p.locator('[data-rp-status]')).to_contain_text('Copy created')
        except Exception:
            print('TRANSFORM_DIAGNOSTIC',p.locator('[data-rp-error]').inner_text(),flush=True)
            raise
        saved()
        transformed=links()[0]['asset_id'];assert transformed!='rp-c';assert p.evaluate("meta.state.media_assets.some(a=>a.id==='rp-c')")
        p.locator('[data-action=rpUp][data-id=rp-a]').click();saved();assert links()[0]['asset_id']=='rp-a'
        # CC2-06: three real originals must reconcile with both portable JSON and
        # spreadsheet-safe CSV, without confusing original time with attachment time.
        import csv,hashlib,io,zipfile
        from os import environ
        p.evaluate("()=>{meta.state.media_assets.find(a=>a.id==='rp-d').created_at='2026-11-01T08:09:10.123Z';saveGuest()}")
        pick('rp-d');action('rpAttach').click()
        formula_caption='=SUM(1,2) "OWNER RAW"'
        p.locator('[data-rp-caption=rp-d]').fill(formula_caption);saved()
        expected_pack=p.evaluate("""async()=>{const photos=PawDaysRecordPhotos.forRecord(currentPet().profile_details.record_photos,'health_records','rp-health'),out=[];
          for(const photo of photos){const asset=meta.state.media_assets.find(a=>a.id===photo.asset_id),blob=await idbGet(photo.asset_id);
            out.push({...photo,original_created_at:asset.created_at,mime_type:blob.type,bytes:Array.from(new Uint8Array(await blob.arrayBuffer()))});}return out}""")
        assert len(expected_pack)==3
        action('rpPack').click()
        with p.expect_download() as task:p.locator('[data-rp-pack]').click()
        assert task.value.suggested_filename=='record-photos.zip'
        archive=Path(task.value.path()).read_bytes();assert archive[:2]==b'PK';assert b'relationships.json' in archive
        with zipfile.ZipFile(io.BytesIO(archive)) as packed:
            manifest_bytes=packed.read('relationships.json');manifest=json.loads(manifest_bytes)
            csv_bytes=packed.read('relationships.csv');assert csv_bytes.startswith(b'\xef\xbb\xbf')
            csv_text=csv_bytes.decode('utf-8-sig');assert csv_text.endswith('\r\n')
            assert '\n' not in csv_text.replace('\r\n','')
            assert all(line.startswith('"') and line.endswith('"') for line in csv_text.split('\r\n') if line)
            reader=csv.DictReader(io.StringIO(csv_text,newline=''));csv_rows=list(reader)
            assert reader.fieldnames==['pet_id','table','record_id','asset_id','position','path','caption','original_created_at','added_at']
            assert len(csv_rows)==len(manifest['photos'])==3
            assert manifest['pet_id']=='wb-a' and manifest['table']=='health_records' and manifest['record_id']=='rp-health'
            expected_paths=[]
            for i,(source,photo,row) in enumerate(zip(expected_pack,manifest['photos'],csv_rows)):
                suffix={'image/png':'png','image/jpeg':'jpg','image/webp':'webp'}[source['mime_type']]
                filename=source['asset_id']+'.'+suffix;expected_paths.append(filename)
                assert photo['path']==row['path']==filename
                assert packed.read(filename)==bytes(source['bytes'])
                assert photo['asset_id']==row['asset_id']==source['asset_id']
                assert photo['caption']==source['caption'], 'JSON must preserve the owner’s original caption'
                assert row['caption']==("'"+source['caption'] if source['caption']==formula_caption else source['caption'])
                assert photo['original_created_at']==row['original_created_at']==source['original_created_at']
                assert photo['added_at']==row['added_at']==source['added_at']
                assert row['pet_id']=='wb-a' and row['table']=='health_records' and row['record_id']=='rp-health' and row['position']==str(i+1)
            assert set(packed.namelist())==set(expected_paths)|{'relationships.json','relationships.csv'}
            formula_index=next(i for i,m in enumerate(manifest['photos']) if m['asset_id']=='rp-d')
            assert manifest['photos'][formula_index]['caption']==formula_caption
            assert csv_rows[formula_index]['caption']=="'"+formula_caption
            assert manifest['photos'][formula_index]['original_created_at']!=manifest['photos'][formula_index]['added_at']
            assert '""OWNER RAW""' in csv_text and '"\'=SUM(1,2)' in csv_text
        evidence=environ.get('PAWDAYS_EVIDENCE_DIR')
        if evidence:
            folder=Path(evidence);folder.mkdir(parents=True,exist_ok=True)
            (folder/'record-photos.zip').write_bytes(archive);(folder/'relationships.csv').write_bytes(csv_bytes);(folder/'relationships.json').write_bytes(manifest_bytes)
            (folder/'app.sha256').write_text(hashlib.sha256((site/'app.js').read_bytes()).hexdigest()+'\n')
        print('PASS CC2-06 actual three-original ZIP: BOM/CRLF/quoted CSV, spreadsheet formula guard, raw JSON captions, original/attachment timestamps, stable filenames and identical original bytes. app='+hashlib.sha256((site/'app.js').read_bytes()).hexdigest(),flush=True)
        action('rpCancel').click()
        # Restore the prior two-attachment state before the unchanged compare,
        # detach, full backup/restore, quota and source-race assertions below.
        p.locator('[data-action=rpDetachAsk][data-id=rp-d]').click();action('rpDetachNow').click();saved();assert len(links())==2
        pick('rp-b','rp-d');action('rpCompare').click();expect(p.locator('.rp-compare img')).to_have_count(2);action('rpCancel').click()
        p.locator(f'[data-action=rpDetachAsk][data-id="{transformed}"]').click();action('rpCancel').click();assert len(links())==2
        p.locator(f'[data-action=rpDetachAsk][data-id="{transformed}"]').click();action('rpDetachNow').click();saved();assert len(links())==1
        assert p.evaluate('(id)=>meta.state.media_assets.some(a=>a.id===id)',transformed)
        open_record('fund_transactions','rp-expense');p.locator('[data-rp-files]').set_input_files([str(site/'rp-new.png'),str(site/'rp-broken.png')]);action('rpUpload').click();expect(p.locator('[data-rp-status]')).to_contain_text('Added');count=p.evaluate('meta.state.media_assets.length');action('rpRetry').click();expect(p.locator('[data-rp-status]')).to_contain_text('Added');assert p.evaluate('meta.state.media_assets.length')==count;saved();assert len(links('fund_transactions','rp-expense'))==1
        open_record('custom_tracking','tr-zero');pick('rp-a');action('rpAttach').click();saved();assert len(links('custom_tracking','tr-zero'))==1
        action('rpSource').click();expect(p.locator('form[data-form=customRecord]')).to_be_visible();expect(p.locator('[data-action=rpFor]')).to_be_visible();p.locator('[name=custom_note]').fill('unsaved text');p.locator('[data-action=rpFor]').click();p.locator('[data-action=rpStay]').click();expect(p.locator('[name=custom_note]')).to_have_value('unsaved text');p.locator('[data-action=rpFor]').click();p.locator('[data-action=rpForConfirm]').click();expect(p.locator('[data-record-photo-editor]')).to_be_visible()
        pick('rp-b');action('rpAttach').click();p.locator('.modal [data-action=close]').click();expect(p.locator('[data-action=rpKeep]')).to_be_visible();action('rpKeep').click();assert len(links('custom_tracking','tr-zero'))==1
        p.locator('.modal [data-action=close]').click();action('rpDiscard').click();open_record('custom_tracking','tr-zero');assert len(links('custom_tracking','tr-zero'))==1
        pick('rp-b');action('rpAttach').click()
        p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text())
        themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        for mode,accent,surface in themes:
            p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(x));applyAppearance()}",{'mode':mode,'accent':accent,'surface':surface})
            p.wait_for_timeout(35)
            issues=p.evaluate("PawDaysControlAudit.inspect({scope:document.querySelector('.modal')}).issues.filter(i=>i.kind!=='possible-duplicate-action')")
            assert not issues,(mode,accent,surface,issues)
        for width in [320,390,430]:
            p.set_viewport_size({'width':width,'height':844});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        p.set_viewport_size({'width':390,'height':844})
        before=p.evaluate('JSON.stringify(meta.state.pets)');p.evaluate("()=>{meta.currentPet='wb-b';render()}");expect(p.locator('[data-record-photo-editor]')).to_have_count(0);p.evaluate("async()=>{try{await handleAction('rpSave')}catch(e){window.__rpStaleError=e.message}}");assert p.evaluate('JSON.stringify(meta.state.pets)')==before
        assert p.evaluate('JSON.stringify([meta.state.health_records,meta.state.fund_transactions])===__rpBusiness');assert p.evaluate('customStoredRaw()')==p.evaluate('__rpCT')
        p.evaluate("()=>{meta.currentPet='wb-a';close();render()}")
        pd_nav(p,'diary');p.locator('#screen .memory-nav [data-tab=gallery]').click();p.wait_for_function("!!meta.photoUrls['rp-a']");p.locator('[data-action=viewPhoto][data-id=rp-a]').click()
        expect(p.locator('[data-action=rpOpenReference]')).to_have_count(2);p.locator('[data-action=rpOpenReference]').first.click();expect(p.locator('[data-rp-field=record]')).to_have_value('rp-health')
        p.evaluate("async()=>{close();await write('health_records',{},'delete','rp-health')}")
        assert links()==[];assert p.evaluate("meta.state.media_assets.some(a=>a.id==='rp-a')")
        p.locator('#account-btn').click();p.locator('[data-action=exportFull]').click();expect(p.locator('.backup-save-link')).to_be_visible()
        with p.expect_download() as task:p.locator('.backup-save-link').click()
        downloaded=Path(task.value.path());backup=site/'record-photo-full.zip';backup.write_bytes(downloaded.read_bytes());assert backup.stat().st_size>1000
        p.evaluate("close()")
        encoded=base64.b64encode(backup.read_bytes()).decode()
        assert p.evaluate("""raw=>{const bytes=Uint8Array.from(atob(raw),c=>c.charCodeAt(0)),files=PawDaysBackup.readZip(bytes);inspectGuestArchive(files);const manifest=JSON.parse(new TextDecoder().decode(files.get('records.json')));manifest.tables.pets.find(p=>p.id==='wb-a').profile_details.record_photos.links[0].photos[0].asset_id='rp-foreign';files.set('records.json',new TextEncoder().encode(JSON.stringify(manifest)));try{inspectGuestArchive(files);return false}catch{return true}}""",encoded)
        target_context=p.context.browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',service_workers='block')
        target=target_context.new_page();target.on('pageerror',lambda e:errors.append(str(e)));target.goto(p.url,wait_until='domcontentloaded');target.wait_for_selector('[data-action=addPet]')
        target.evaluate("openModal('restoreGuest')");form=target.locator('form[data-form=restoreGuest]');form.locator('[name=archive]').set_input_files(str(backup));form.locator('[name=accept]').check();form.locator('button[type=submit]').click();expect(form.locator('[data-restore-review]')).to_be_visible();form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert target.evaluate("currentPet().profile_details.record_photos.links.length")==2
        assert target.evaluate("async()=>{await refreshCustomTrackers();return !!CT.pet(readCustomTrackers(),'wb-a').records.find(r=>r.id==='tr-zero')}")
        assert target.evaluate("async()=>!!(await idbGet('rp-a'))")
        target.reload(wait_until='domcontentloaded');target.locator('.tabbar [data-tab=health]').click();target.wait_for_selector('[data-action=rpOpen]');assert target.evaluate("currentPet().profile_details.record_photos.links.length")==2
        target_context.close()
        # A delayed open cannot replace a newer account sheet.
        p.locator('.tabbar [data-tab=health]').click()
        p.evaluate("()=>{window.__rpRefresh=refreshCustomTrackers;refreshCustomTrackers=()=>new Promise(r=>window.__rpOpenRelease=async()=>{await __rpRefresh();r()});void handleAction('rpOpen');return true}")
        p.wait_for_function("typeof __rpOpenRelease==='function'");p.locator('#account-btn').click();new_sheet=p.locator('.modal').inner_text()
        p.evaluate("__rpOpenRelease()");p.evaluate("()=>{refreshCustomTrackers=__rpRefresh;return true}")
        assert p.locator('[data-record-photo-editor]').count()==0;assert p.locator('.modal').inner_text()==new_sheet
        open_record('fund_transactions','rp-expense')
        p.locator('[data-rp-files]').set_input_files(str(site/'rp-new.png'))
        p.evaluate("()=>{window.__rpSavePhoto=savePhoto;savePhoto=(...a)=>new Promise((resolve,reject)=>window.__rpUploadRelease=()=>__rpSavePhoto(...a).then(resolve,reject));return true}")
        action('rpUpload').click();p.wait_for_function("typeof __rpUploadRelease==='function'");expect(p.locator('[data-rp-field=record]')).to_be_disabled()
        p.locator('.modal [data-action=close]').click();p.locator('#account-btn').click();new_sheet=p.locator('.modal').inner_text()
        p.evaluate("__rpUploadRelease()");p.evaluate("()=>{savePhoto=__rpSavePhoto;return true}")
        assert p.locator('[data-record-photo-editor]').count()==0;assert p.locator('.modal').inner_text()==new_sheet
        open_record('fund_transactions','rp-expense');p.locator('[data-rp-caption]').first.fill('quota draft')
        before_profile=p.evaluate('JSON.stringify(currentPet().profile_details)')
        p.evaluate("()=>{window.__rpStorageSet=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===STORE_KEY)throw new DOMException('synthetic quota','QuotaExceededError');return __rpStorageSet.call(this,k,v)};return true}")
        action('rpSave').click();expect(p.locator('[data-rp-error]')).not_to_be_empty();assert p.evaluate('JSON.stringify(currentPet().profile_details)')==before_profile
        p.evaluate("()=>{Storage.prototype.setItem=__rpStorageSet;return true}");saved();assert links('fund_transactions','rp-expense')[0]['caption']=='quota draft'
        # Actual normal album deletion bypasses write(); its relationships still commit/roll back atomically.
        p.evaluate('close()');before_delete=p.evaluate('JSON.stringify([currentPet().profile_details,meta.state.media_assets])')
        p.evaluate("()=>{Storage.prototype.setItem=function(k,v){if(k===STORE_KEY)throw new DOMException('synthetic quota','QuotaExceededError');return __rpStorageSet.call(this,k,v)};return true}")
        assert p.evaluate("async()=>{try{await deleteGuestPhoto('rp-a');return false}catch{return true}}")
        assert p.evaluate('JSON.stringify([currentPet().profile_details,meta.state.media_assets])')==before_delete
        p.evaluate("()=>{Storage.prototype.setItem=__rpStorageSet;return true}");p.evaluate("deleteGuestPhoto('rp-a')")
        assert links('custom_tracking','tr-zero')==[];assert p.evaluate("async()=>await idbGet('rp-a')") is None
        assert not errors,errors
        print('PASS CC2 record photos: real PNG upload and partial retry, three record types, saved ordering/captions, copy crop/rotation, original/ZIP downloads, compare, two-step detach, no duplicate business writes and stale-pet refusal',flush=True)
