"""Real IndexedDB + user-tap download/file picker, preference choice and restore rollback.
Synthetic data on a temporary local origin; never contacts Supabase or uses real accounts.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import re
import os,shutil,json,zipfile,base64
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
        def new_device():
            ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,accept_downloads=True,timezone_id='Asia/Taipei')
            p=ctx.new_page();p.set_default_timeout(7000);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url)
            p.add_script_tag(content=(ROOT/'tests/fixtures/backup_preferences.js').read_text())
            return ctx,p
        def setup_target():
            ctx,p=new_device()
            p.evaluate("""()=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'light',accent:'clay',surface:'soft'}));localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');localStorage.setItem('preserve-other-app','keep');const keys=backupPreferenceKeys('guest',null,['prefs-p1','prefs-p2']);localStorage.setItem(keys.pets[0].fund_categories,JSON.stringify([{name:'裝置既有分類',active:true}]));localStorage.setItem(keys.pets[0].observation_templates,JSON.stringify([{...__preferencesFixture().pets[0].observation_templates[0],id:'target-only',label:'裝置既有範本'}]));localStorage.setItem(keys.pets[1].anniversaries.birthday,JSON.stringify({enabled:true,time:'01:01',ahead:7}));localStorage.setItem('pawdays-fund-cats:["cloud","another-account","prefs-p1"]','other-owner');render()}""")
            p.evaluate("()=>localStorage.setItem(pdHsKey(),JSON.stringify({...pdHsDefault(),order:['shortcuts','tasks','quick','feed','summary']}))")
            p.evaluate("()=>localStorage.setItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].insights,JSON.stringify({budget_by_currency:{TWD:88000},weekly_goal_min:20}))")
            return ctx,p
        def review(p,path):
            p.evaluate("()=>{close();openModal('restoreGuest')}");f=p.locator('form[data-form=restoreGuest]')
            f.locator('[name=archive]').set_input_files(path);f.locator('[name=accept]').check();f.locator('button[type=submit]').click()
            expect(f.locator('[data-restore-review]')).to_be_visible()
            assert p.evaluate('meta.state.pets.length')==0,'Preview must not restore records'
            assert not f.locator('[name=restore_preferences]').is_checked()
            return f
        def assert_files(p,photo=True,doc=True):
            sizes=p.evaluate("async()=>[(await idbGet('prefs-photo'))?.size||0,(await docGet('prefs-doc'))?.size||0]")
            assert sizes==[len(PNG) if photo else 0,len(PDF) if doc else 0],sizes
        def assert_empty(p):
            assert p.evaluate('TABLES.every(t=>meta.state[t].length===0)')
            assert p.evaluate('localStorage.getItem(STORE_KEY)') is None
            assert p.evaluate('localStorage.getItem(PET_GROUP_KEY)') is None
            assert p.evaluate('localStorage.getItem(DOC_KEY)') is None

        source_ctx,source=new_device();expected=source.evaluate('()=>__seedPreferenceData()')
        source.evaluate("""async([png,pdf])=>{
          const stamp=new Date().toISOString();await idbPut('prefs-photo',new Blob([new Uint8Array(png)],{type:'image/png'}));
          meta.state.media_assets=[{id:'prefs-photo',pet_id:'prefs-p1',object_path:'local:prefs-photo',mime_type:'image/png',size_bytes:png.length,created_at:stamp}];
          const d={id:'prefs-doc',pet_id:'prefs-p2',category:'vaccine',title:'合成疫苗證明',doc_date:'2026-10-01',note:'測試文件',mime_type:'application/pdf',size_bytes:pdf.length,file_name:'test.pdf',pages:1,created_at:stamp,updated_at:stamp};
          await docPutMany([{id:d.id,mime:d.mime_type,bytes:new Uint8Array(pdf)}]);saveDocs([d]);
          savePetGroups({version:1,groups:[{id:'prefs-group',name:'合成群組',members:['prefs-p1','prefs-p2']}],batches:['not-portable-batch']});saveGuest();render();
        }""",[list(PNG),list(PDF)])
        # Consumer functions independently check that the fixture uses the real settings keys.
        consumers=source.evaluate("()=>({cats:customFundCategories(),templates:observationTemplates(),cards:trackerPrefs(),axis:weightAxisPrefs(),daily:dailyReminderSettings(),birthday:anniversaryPrefs('birthday'),appearance:appearancePrefs(),locale:currentLocale()})")
        first=expected['pets'][0]
        assert consumers['cats']==first['fund_categories'] and consumers['templates']==first['observation_templates']
        assert consumers['cards']==first['trackers'] and consumers['axis']==first['weight_axis'] and consumers['daily']==first['daily_reminder']
        assert consumers['birthday']==first['anniversaries']['birthday'] and consumers['appearance']==expected['app']['appearance'] and consumers['locale']=='ja'
        source.evaluate('()=>exportPhotosAndRecords()')
        with source.expect_download() as download:source.locator('.backup-save-link').click()
        path=root/'full-v8.zip';download.value.save_as(str(path))
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
            manifest=json.loads(archive.read('records.json'));assert manifest['version']==8 and manifest['preferences']==expected
            assert archive.read('photos/prefs-photo.png')==PNG and archive.read('documents/prefs-doc.pdf')==PDF
            assert manifest['groups'][0]['members']==['prefs-p1','prefs-p2']
            assert 'batches' not in manifest['groups'][0]
            assert set(archive.namelist())=={'records.json','photos/prefs-photo.png','documents/prefs-doc.pdf'}
        print('PASS genuine user-tap download contains v8 preferences + original image/PDF + pet group',flush=True)

        # Optional preference apply, real files picker, reload and another device context.
        ctx,p=setup_target();form=review(p,path)
        text=form.locator('[data-restore-review]').inner_text()
        # The target device is set to English, so the review reads in English (Claude 11/07 English-native layer).
        if p.evaluate('currentLocale()')=='en':assert '3 custom categories' in text and '3 observation templates' in text and '1 document' in text and '2 pets, 1 record, 1 photo' in text,text
        else:assert '3 個自訂分類' in text and '3 個觀察範本' in text and '1 份文件' in text and '2 隻毛孩、1 筆紀錄、1 張照片' in text,text
        expect(form.locator('[data-backup-home-layout]')).to_be_visible()
        assert 'Monthly fund budget' in text or '基金月預算' in text
        assert p.evaluate('pdHomePrefs().order[0]')=='shortcuts'
        assert_files(p,False,False)
        for width in [320,390,430]:
            p.set_viewport_size({'width':width,'height':844})
            assert p.locator('.modal').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
        p.set_viewport_size({'width':390,'height':844});form.locator('[name=restore_preferences]').check();form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate("captureBackupPreferences('guest',null,meta.state.pets)")==expected
        assert p.evaluate('pdHomePrefs()')==expected['app']['home_layout']
        assert p.evaluate('readPetGroups().groups.length')==1 and p.evaluate('readDocs().length')==1
        assert p.evaluate('localStorage.getItem("preserve-other-app")')=='keep'
        assert p.evaluate('localStorage.getItem(\'pawdays-fund-cats:["cloud","another-account","prefs-p1"]\')')=='other-owner'
        assert p.evaluate('localStorage.getItem(\'sb-unit-test-auth-token\')') is None
        assert p.evaluate('localStorage.getItem(\'pawdays-retention-plan:\'+trackerKey())') is None
        assert_files(p);p.reload()
        assert p.evaluate("captureBackupPreferences('guest',null,meta.state.pets)")==expected
        expect(p.locator('#screen > .pd-feed')).to_be_visible()
        assert p.evaluate("Array.from(document.querySelectorAll('#screen > [data-pd-blk]')).map(e=>e.dataset.pdBlk).indexOf('feed') < Array.from(document.querySelectorAll('#screen > [data-pd-blk]')).map(e=>e.dataset.pdBlk).indexOf('tasks')")
        assert_files(p)
        restored=p.evaluate('insightPrefs(meta.state.pets[0])')
        assert restored['budget_by_currency']=={'TWD':150000,'USD':12005} and restored['weekly_goal_min']==75
        legacy=p.evaluate('insightPrefs(meta.state.pets[1])')
        assert legacy['legacy_budget_minor']==99899 and legacy['budget_minor']==0 and legacy['budget_by_currency']=={}
        p.evaluate("()=>{meta.currentPet='prefs-p2'}")
        assert p.evaluate('customFundCategories()')==expected['pets'][1]['fund_categories']
        assert p.evaluate('observationTemplates()')==expected['pets'][1]['observation_templates']
        ctx.close();print('PASS preview is read-only; explicit choice restores every preference family to correct pet and persists with real IndexedDB across reload',flush=True)

        ctx,p=setup_target();form=review(p,path);form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('currentLocale()')=='en' and p.evaluate('appearancePrefs().accent')=='clay'
        assert p.evaluate('pdHomePrefs().order[0]')=='shortcuts'
        assert p.evaluate('insightPrefs().budget_by_currency.TWD')==88000
        assert p.evaluate('customFundCategories()')==[{'name':'裝置既有分類','active':True}] and p.evaluate('observationTemplates()[0].id')=='target-only'
        assert p.evaluate('meta.state.pets.length')==2;assert_files(p);ctx.close()
        print('PASS declining preference apply keeps device settings while restoring all records, files and groups',flush=True)

        # v7 compatibility with documents and groups together, on the same new reader.
        legacy=root/'legacy-v7.zip'
        legacy.write_bytes(bytes(source.evaluate("""async()=>{const files=PawDaysBackup.readZip(new Uint8Array(await meta.preparedBackup.file.arrayBuffer()));
          const manifest=JSON.parse(new TextDecoder().decode(files.get('records.json')));manifest.version=7;delete manifest.preferences;
          const entries=[...files].map(([name,data])=>({name,data:name==='records.json'?new TextEncoder().encode(JSON.stringify(manifest)):data}));
          return Array.from(new Uint8Array(await PawDaysBackup.zip(entries).arrayBuffer()))}""")))
        ctx,p=setup_target();p.evaluate("openModal('restoreGuest')");form=p.locator('form[data-form=restoreGuest]')
        form.locator('[name=archive]').set_input_files(legacy);form.locator('[name=accept]').check();form.locator('button[type=submit]').click()
        try:form.wait_for(state='detached')
        except Exception as error:raise AssertionError('Legacy recovery: '+form.inner_text()) from error
        assert p.evaluate('currentLocale()')=='en';assert_files(p);ctx.close()
        print('PASS v7 document/group backup still restores through the existing single confirmation without changing device preferences',flush=True)

        old_preferences=root/'v8-before-home-and-budget-preferences.zip'
        old_preferences.write_bytes(bytes(source.evaluate("""async()=>{
          const files=PawDaysBackup.readZip(new Uint8Array(await meta.preparedBackup.file.arrayBuffer()));
          const manifest=JSON.parse(new TextDecoder().decode(files.get('records.json')));
          delete manifest.preferences.app.home_layout;
          for(const row of manifest.preferences.pets)delete row.insights;
          files.set('records.json',new TextEncoder().encode(JSON.stringify(manifest)));
          const zip=PawDaysBackup.zip([...files].map(([name,data])=>({name,data})));
          return Array.from(new Uint8Array(await zip.arrayBuffer()));
        }""")))
        ctx,p=setup_target();form=review(p,old_preferences)
        assert form.locator('[data-backup-home-layout]').count()==0
        form.locator('[name=restore_preferences]').check();form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('pdHomePrefs().order[0]')=='shortcuts'
        assert p.evaluate('insightPrefs().budget_by_currency.TWD')==88000
        assert p.evaluate('currentLocale()')=='ja';assert_files(p);ctx.close()
        print('PASS older v8 preserves on-device home order and budgets even with other preferences applied',flush=True)

        ctx,p=setup_target();form=review(p,path);form.locator('[name=restore_preferences]').check()
        form.locator('[name=archive]').set_input_files(legacy)
        assert form.locator('[data-restore-review]').count()==0 and form.locator('[name=restore_preferences]').count()==0
        form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('currentLocale()')=='en' and p.evaluate('customFundCategories()[0].name')=='裝置既有分類'
        ctx.close();print('PASS changing the selected file invalidates the old review and preference consent',flush=True)

        # Metadata quota failure after files and several preferences were written.
        ctx,p=setup_target();form=review(p,path);form.locator('[name=restore_preferences]').check()
        baseline=p.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')
        p.evaluate("""()=>{window.__originalSet=Storage.prototype.setItem;const fail=backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].daily_reminder;Storage.prototype.setItem=function(k,v){if(k===fail)throw Error('quota preference');return __originalSet.call(this,k,v)}}""")
        form.locator('button[type=submit]').click();expect(form.locator('[data-form-error]')).to_contain_text('quota preference')
        assert p.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')==baseline;assert_empty(p);assert_files(p,False,False)
        assert not p.evaluate('meta.restoring') and form.locator('[name=archive]').input_value()
        p.evaluate('()=>{Storage.prototype.setItem=__originalSet}')
        form.locator('button[type=submit]').click();expect(form.locator('[data-restore-review]')).to_be_visible();form.locator('[name=restore_preferences]').check();form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('meta.state.pets.length')==2;assert_files(p);ctx.close()
        print('PASS preference quota failure compensates records/groups/doc metadata/preferences and both IndexedDB stores; file remains selected and retry succeeds',flush=True)

        # Changed state after review cannot be overwritten by an old confirmation.
        ctx,p=setup_target();form=review(p,path);form.locator('[name=restore_preferences]').check()
        p.evaluate("()=>localStorage.setItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].fund_categories,JSON.stringify([{name:'預覽後新增',active:true}]))")
        form.locator('button[type=submit]').click();expect(form.locator('[data-form-error]')).to_contain_text(re.compile('預覽後|after the preview'))  # zh-TW or English UI
        assert_empty(p);assert_files(p,False,False)
        assert p.evaluate("JSON.parse(localStorage.getItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].fund_categories))[0].name")=='預覽後新增'
        assert form.locator('[data-restore-review]').count()==0
        ctx.close();print('PASS stale preference confirmation refuses to overwrite newer settings and asks for a fresh review',flush=True)

        # A setting changes after real attachment commits: remove only newly inserted files.
        ctx,p=setup_target();form=review(p,path);form.locator('[name=restore_preferences]').check()
        p.evaluate("""()=>{const original=restoreDocumentFiles;restoreDocumentFiles=async rows=>{await original(rows);localStorage.setItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].fund_categories,JSON.stringify([{name:'附件讀取期間新增',active:true}]))}}""")
        form.locator('button[type=submit]').click();expect(form.locator('[data-form-error]')).to_contain_text(re.compile('還原期間|during the restore'))  # zh-TW or English UI
        assert_empty(p);assert_files(p,False,False)
        assert p.evaluate("JSON.parse(localStorage.getItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].fund_categories))[0].name")=='附件讀取期間新增'
        ctx.close();print('PASS a preference change during real IndexedDB work stops restore, cleans staged files and preserves the newer value',flush=True)

        # Leftover document bytes with a colliding ID must never be overwritten/deleted.
        ctx,p=setup_target();orphan=b'%PDF-1.4\nprior orphan file, must survive\n%%EOF'
        p.evaluate("async bytes=>{await docPutMany([{id:'prefs-doc',mime:'application/pdf',bytes:new Uint8Array(bytes)}])}",list(orphan))
        form=review(p,path);form.locator('[name=restore_preferences]').check();form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_be_visible();assert_empty(p)
        assert p.evaluate("async()=>Array.from(new Uint8Array(await (await docGet('prefs-doc')).arrayBuffer()))")==list(orphan)
        assert p.evaluate("async()=>Boolean(await idbGet('prefs-photo'))") is False
        ctx.close();print('PASS colliding document ID refuses insert, retains pre-existing bytes and rolls back newly inserted photo',flush=True)

        # Auth switch during file work leaves the guest store untouched.
        ctx,p=setup_target();form=review(p,path);form.locator('[name=restore_preferences]').check();baseline=p.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')
        p.evaluate("""()=>{const original=restoreDocumentFiles;restoreDocumentFiles=async rows=>{await original(rows);meta.mode='cloud';meta.user={id:'synthetic-switched-user'}}}""")
        form.locator('button[type=submit]').click();expect(form.locator('[data-form-error]')).to_contain_text(re.compile('帳號|account'))  # zh-TW or English UI
        assert p.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')==baseline;assert_files(p,False,False)
        assert p.evaluate('meta.mode')=='cloud' and not p.evaluate('meta.restoring')
        ctx.close();print('PASS switching to another synthetic account during restore never writes guest records/preferences or leaves new attachment bytes',flush=True)

        source.evaluate("""async()=>{
          __seedBackupToolbox();
          const at=new Date(),stamp=at.toISOString(),pet='prefs-p2';
          const definition=CT.apply(CT.empty(),pet,{op_id:'integration-define',kind:'define',id:'check-1',base:0,
            values:{name:'今天玩過',kind:'check',unit:'',min:null,max:null}},stamp).snapshot;
          const record=CT.apply(definition,pet,{op_id:'integration-record',kind:'record',id:'check-row',base:1,
            values:{tracker_id:'check-1',definition_version:1,event:{occurred_on:localDate(at),occurred_at:stamp,
              utc_offset_minutes:-at.getTimezoneOffset(),value:false,note:'工具箱整合假資料'}}},stamp).snapshot;
          await replaceCustomSnapshot(JSON.stringify(record),null);
        }""")
        source.evaluate('()=>exportPhotosAndRecords()')
        with source.expect_download() as download:source.locator('.backup-save-link').click()
        toolbox_path=root/'full-v10.zip';download.value.save_as(str(toolbox_path))
        with zipfile.ZipFile(toolbox_path) as archive:
            v10=json.loads(archive.read('records.json'))
            assert v10['version']==10 and len(v10['toolbox']['pets'])==2 and len(v10['toolbox']['contacts'])==1
            assert v10['custom_trackers']['pets'][0]['pet_id']=='prefs-p2'
        tool_summary='[data-backup-toolbox]'
        ctx,p=setup_target();form=review(p,toolbox_path)
        expect(form.locator(tool_summary)).to_be_visible()
        assert form.locator(tool_summary+' li').count()==2
        assert '000-123-456' not in form.locator(tool_summary).inner_text()
        assert p.evaluate('()=>backupToolboxKeys().every(key=>localStorage.getItem(key)===null)')
        assert_files(p,False,False)
        form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('pdHomePrefs().order[0]')=='shortcuts'
        assert_files(p);p.reload()
        recovered=p.evaluate("""()=>meta.state.pets.map(pet=>[pet.name,r17PetView(pet).pins[0].text,r18PetView(pet).notes[0].title])""")
        assert recovered==[['同名的假毛孩','甲的備忘','甲的記事'],['同名的假毛孩','乙的備忘','乙的記事']]
        assert p.evaluate('r17Read().contacts[0].called') is None
        assert p.evaluate('r18Read().pets["prefs-p2"].timers[0].min')==10
        assert p.evaluate('r18Read().pets["prefs-p1"].recent')==[]
        assert p.evaluate('r18Read().pets["prefs-p1"].tdone.day') is None
        assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==v10['custom_trackers']
        ctx.close();print('PASS v10 preview and download, independent of preference opt-in; restores same-name pets by ID and never resumes runtime state',flush=True)

        ctx,p=setup_target();form=review(p,toolbox_path);form.locator('[name=restore_preferences]').check()
        p.evaluate("""()=>{window.__restoreSet=Storage.prototype.setItem;
         Storage.prototype.setItem=function(key,value){if(key===backupToolboxKeys()[1])throw new DOMException('Synthetic notebook quota','QuotaExceededError');return __restoreSet.call(this,key,value)}}""")
        form.locator('button[type=submit]').click();expect(form.locator('[data-form-error]')).to_be_visible()
        assert p.evaluate('()=>backupToolboxKeys().every(key=>localStorage.getItem(key)===null)')
        assert p.evaluate('pdHomePrefs().order[0]')=='shortcuts';assert_empty(p);assert_files(p,False,False)
        assert p.evaluate('customStoredRaw()') is None
        p.evaluate('()=>{Storage.prototype.setItem=__restoreSet}')
        form.locator('button[type=submit]').click();expect(form.locator(tool_summary)).to_be_visible()
        form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('r17Read().contacts.length')==1;assert_files(p);ctx.close()
        print('PASS failure of the second toolbox key rolls back the first, preferences, metadata and both real attachment stores; retry succeeds',flush=True)

        ctx,p=setup_target()
        existing=p.evaluate("""()=>{
          const raw=JSON.stringify({v:1,contacts:[{id:'different',name:'裝置已有聯絡人',phone:'000-111-222'}],pets:{}});
          localStorage.setItem(backupToolboxKeys()[0],raw);return raw;
        }""")
        p.evaluate("()=>openModal('restoreGuest')")
        form=p.locator('form[data-form=restoreGuest]')
        form.locator('[name=archive]').set_input_files(toolbox_path);form.locator('[name=accept]').check()
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_contain_text(re.compile('已有照護工具箱資料|already has care toolbox data'))
        expect(form.locator('[data-restore-review]')).to_have_count(0)
        assert form.locator('[name=archive]').evaluate('field=>field.files.length')==1
        assert p.evaluate('localStorage.getItem(backupToolboxKeys()[0])')==existing;assert_empty(p);assert_files(p,False,False)
        form.locator('[name=archive]').set_input_files(path)
        form.locator('button[type=submit]').click();expect(form.locator('[data-restore-review]')).to_be_visible()
        form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('localStorage.getItem(backupToolboxKeys()[0])')==existing;assert_files(p);ctx.close()
        print('PASS the first v10 check warns about preexisting toolbox data; the selected file stays available and an older ZIP leaves device tools intact',flush=True)

        ctx,p=setup_target()
        p.evaluate("""toolbox=>{
          for(const [key,raw] of backupToolboxWrites(toolbox)){
            const value=JSON.parse(raw);
            if(value.contacts)value.contacts[0].called='2026-11-22';
            localStorage.setItem(key,JSON.stringify(value));
          }
        }""",v10['toolbox'])
        form=review(p,toolbox_path)
        form.locator('button[type=submit]').click();form.wait_for(state='detached')
        assert p.evaluate('r17Read().contacts[0].called')=='2026-11-22'
        assert_files(p);ctx.close()
        print('PASS an identical toolbox is accepted without replacing existing device-only metadata',flush=True)

        ctx,p=setup_target()
        form=review(p,toolbox_path)
        p.evaluate("raw=>localStorage.setItem(backupToolboxKeys()[0],raw)",existing)
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_contain_text(re.compile('預覽後|after the preview'))
        assert p.evaluate('localStorage.getItem(backupToolboxKeys()[0])')==existing
        assert_empty(p);assert_files(p,False,False);ctx.close()
        print('PASS stale v10 confirmation preserves toolbox data added after preview',flush=True)

        password='PawDays synthetic v10'
        source.locator('details.backup-encrypt summary').click()
        encrypt=source.locator('form[data-form=encryptBackup]')
        expect(encrypt).to_be_visible()
        encrypt.locator('[name=password]').fill(password);encrypt.locator('[name=confirm]').fill(password)
        encrypt.locator('button[type=submit]').click()
        expect(source.locator('[data-backup-encrypted]')).to_be_visible(timeout=30000)
        with source.expect_download() as download:source.locator('.backup-save-link').click()
        encrypted_path=root/'full-v10-encrypted.zip';download.value.save_as(str(encrypted_path))
        assert b'000-123-456' not in encrypted_path.read_bytes()
        ctx,p=setup_target()
        p.evaluate("()=>openModal('verifyBackup')")
        verifier=p.locator('form[data-form=verifyBackup]')
        verifier.locator('[name=archive]').set_input_files(encrypted_path)
        verifier.locator('[name=archive_password]').fill(password)
        verifier.locator('button[type=submit]').click()
        expect(p.locator('.modal '+tool_summary)).to_be_visible(timeout=30000)
        assert_empty(p);assert_files(p,False,False)
        p.evaluate("()=>{close();openModal('restoreGuest')}")
        restore=p.locator('form[data-form=restoreGuest]')
        restore.locator('[name=archive]').set_input_files(encrypted_path)
        restore.locator('[name=archive_password]').fill(password)
        restore.locator('[name=accept]').check()
        restore.locator('button[type=submit]').click()
        expect(restore.locator(tool_summary)).to_be_visible(timeout=30000)
        restore.locator('[name=restore_preferences]').check()
        restore.locator('button[type=submit]').click();restore.wait_for(state='detached',timeout=30000)
        assert p.evaluate('r17Read().contacts[0].phone')=='000-123-456'
        assert p.evaluate('insightPrefs().budget_by_currency.USD')==12005
        assert p.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}')==v10['custom_trackers']
        assert_files(p);ctx.close()
        print('PASS password-encrypted v10 verifies and restores toolbox, original-currency budget, custom tracking and real attachments',flush=True)
        assert not errors,errors
        source_ctx.close();browser.close()
    server.shutdown()
print('PASS preference ZIP download, preview/opt-in, full recovery and real IndexedDB rollback/race isolation')
