"""P4-A choice history: real ZIP v9, portable v2 and atomic empty-guest recovery.

This fixture uses only synthetic records. It deliberately goes through the existing
download link and file picker; it does not introduce a second backup implementation.
"""
from pathlib import Path
import base64
import copy
import hashlib
import os
import json
import zipfile

from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')


def run_p4_choice_backup_cases(pw, root):
    root = Path(root)
    pdf = (root / 'tests/fixtures/pawdays-synthetic-acceptance.pdf').read_bytes()
    with document_test_page(pw, root) as (source, site):
        served_app_sha256=hashlib.sha256((site/'app.js').read_bytes()).hexdigest()
        served_backup_sha256=hashlib.sha256((site/'backup.js').read_bytes()).hexdigest()
        errors = []
        source.on('pageerror', lambda error: errors.append(str(error)))
        expected = source.evaluate("""async ([png,pdf]) => {
          if (!CT.TYPES.choice) throw Error('Choice contract is not installed');
          const now='2026-11-06T04:00:00.000Z', on='2026-11-06';
          meta.state.pets=[
            {id:'choice-p1',name:'選項備份假貓',species:'cat',joined_on:'2024-01-01'},
            {id:'choice-p2',name:'選項備份假狗',species:'dog',joined_on:'2024-01-01'}];
          meta.currentPet='choice-p1';saveGuest();
          let s=CT.empty(), n=0;
          const event=value=>({occurred_on:on,occurred_at:now,utc_offset_minutes:480,value,note:'合成備份原文'});
          const apply=(pet,kind,id,base,values)=>{s=CT.apply(s,pet,{op_id:'choice-backup-'+(++n),kind,id,base,values},now).snapshot};
          const options=[{id:'good',label:'好',active:true},{id:'normal',label:'普通',active:true},{id:'bad',label:'=1+1',active:true}];
          apply('choice-p1','define','choice-state',0,{name:'精神選項',kind:'choice',unit:'',min:null,max:null,options});
          apply('choice-p1','record','choice-old',1,{tracker_id:'choice-state',definition_version:1,event:event({option_id:'normal',label:'普通'})});
          apply('choice-p1','record','choice-withdrawn',1,{tracker_id:'choice-state',definition_version:1,event:event({option_id:'bad',label:'=1+1'})});
          apply('choice-p1','withdraw','choice-withdrawn',1,null);
          apply('choice-p1','revise','choice-state',1,{definition:{name:'精神選項',kind:'choice',unit:'',min:null,max:null,options:[options[0],{id:'normal',label:'還可以',active:true},{id:'bad',label:'=1+1',active:false}]},confirm_schema_change:false});
          apply('choice-p1','record','choice-new',2,{tracker_id:'choice-state',definition_version:2,event:event({option_id:'normal',label:'還可以'})});
          apply('choice-p2','define','choice-number',0,{name:'喝水',kind:'number',unit:'mL',min:null,max:null});
          apply('choice-p2','record','choice-zero',1,{tracker_id:'choice-number',definition_version:1,event:event(0)});
          apply('choice-p2','define','choice-check',0,{name:'有玩耍',kind:'check',unit:'',min:null,max:null});
          apply('choice-p2','record','choice-false',1,{tracker_id:'choice-check',definition_version:1,event:event(false)});
          await replaceCustomSnapshot(JSON.stringify(s),null);
          meta.state.media_assets=[{id:'choice-photo',pet_id:'choice-p1',object_path:'local:choice-photo',mime_type:'image/png',size_bytes:png.length,created_at:now}];
          await idbPut('choice-photo',new Blob([new Uint8Array(png)],{type:'image/png'}));
          const doc={id:'choice-doc',pet_id:'choice-p2',category:'vaccine',title:'合成選項備份證明',doc_date:on,note:'假文件',mime_type:'application/pdf',size_bytes:pdf.length,file_name:'synthetic.pdf',pages:1,created_at:now,updated_at:now};
          await docPutMany([{id:doc.id,mime:doc.mime_type,bytes:new Uint8Array(pdf)}]);saveDocs([doc]);
          localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'dark',accent:'forest',surface:'soft'}));
          saveGuest();render();return CT.toPortable(s,['choice-p1','choice-p2']);
        }""", [list(PNG), list(pdf)])
        assert expected['version'] == 2
        assert 'operations' not in json.dumps(expected)
        original = source.evaluate('JSON.stringify(meta.state)')
        original_custom = source.evaluate('customStoredRaw()')

        source.locator('#account-btn').click()
        source.locator('[data-action=exportFull]').click()
        expect(source.locator('.backup-save-link')).to_be_visible()
        with source.expect_download() as download:
            source.locator('.backup-save-link').click()
        path = site / 'choice-full-v9.zip'
        download.value.save_as(str(path))
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
            manifest = json.loads(archive.read('records.json'))
            assert manifest['version'] == 9 and manifest['custom_trackers'] == expected
            assert archive.read('photos/choice-photo.png') == PNG
            assert archive.read('documents/choice-doc.pdf') == pdf
        assert source.evaluate('JSON.stringify(meta.state)') == original
        assert source.evaluate('customStoredRaw()') == original_custom
        print('PASS P4 choice backup: real ZIP9 user-tap download preserves inner v2, original choice labels, deactivation, zero/false, withdrawn rows and original files; no retry receipts', flush=True)

        browser = source.context.browser
        origin = source.url

        def target():
            context = browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',service_workers='block',accept_downloads=True)
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(origin,wait_until='domcontentloaded')
            page.wait_for_selector('[data-action=addPet]')
            page.evaluate("()=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'light',accent:'clay',surface:'soft'}));localStorage.setItem('another-app','preserve');render()}")
            return context, page

        def review(page, selected=path):
            page.evaluate("()=>{close();openModal('restoreGuest')}")
            form = page.locator('form[data-form=restoreGuest]')
            form.locator('[name=archive]').set_input_files(str(selected))
            form.locator('[name=accept]').check()
            form.locator('button[type=submit]').click()
            expect(form.locator('[data-restore-review]')).to_be_visible()
            assert page.evaluate('meta.state.pets.length') == 0
            assert page.evaluate('customStoredRaw()') is None
            return form

        def file_bytes(page):
            return page.evaluate("async()=>{const photo=await idbGet('choice-photo'),doc=await docGet('choice-doc');return [photo?Array.from(new Uint8Array(await photo.arrayBuffer())):null,doc?Array.from(new Uint8Array(await doc.arrayBuffer())):null]}")

        def unchanged_empty(page):
            assert page.evaluate('TABLES.every(t=>!meta.state[t].length)')
            assert page.evaluate('[STORE_KEY,PET_GROUP_KEY,DOC_KEY].every(k=>localStorage.getItem(k)===null)')
            assert page.evaluate('customStoredRaw()') is None
            assert file_bytes(page) == [None,None]
            assert page.evaluate("localStorage.getItem('another-app')") == 'preserve'

        for apply_preferences in [False, True]:
            context, page = target()
            form = review(page)
            expect(form.locator('[data-backup-custom-trackers]')).to_contain_text('3 個項目、5 筆紀錄')
            assert file_bytes(page) == [None,None]
            assert not form.locator('[name=restore_preferences]').is_checked()
            if apply_preferences:
                form.locator('[name=restore_preferences]').check()
            form.locator('button[type=submit]').click()
            form.wait_for(state='detached')
            assert page.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}') == expected
            assert page.evaluate('readCustomTrackers().pets.every(p=>p.operations.length===0)')
            assert page.evaluate('appearancePrefs().mode') == ('dark' if apply_preferences else 'light')
            assert file_bytes(page) == [list(PNG),list(pdf)]
            page.reload(wait_until='domcontentloaded')
            assert page.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}') == expected
            assert file_bytes(page) == [list(PNG),list(pdf)]
            context.close()
        print('PASS P4 choice backup: read-only review and both preference choices restore exact v2 history and bytes across reload', flush=True)

        # The old v1 contract remains byte-identical when no choice is present.
        assert source.evaluate("""()=>{
          let s=CT.empty();const now='2026-11-06T04:00:00.000Z';
          s=CT.apply(s,'legacy-pet',{op_id:'legacy-define',kind:'define',id:'legacy-number',base:0,values:{name:'原數字',kind:'number',unit:'mL',min:null,max:null}},now).snapshot;
          const original=CT.toPortable(s,['legacy-pet']),raw=JSON.stringify(original);
          return original.version===1&&raw===JSON.stringify(CT.toPortable(CT.fromPortable(original,['legacy-pet']),['legacy-pet']))&&!raw.includes('options');
        }""")
        print('PASS P4 choice backup: non-choice portable v1 round trip stays byte-identical and does not gain options fields', flush=True)

        def changed_archive(value, name):
            destination = site / name
            with zipfile.ZipFile(destination,'w',compression=zipfile.ZIP_STORED) as archive:
                archive.writestr('records.json',json.dumps(value,ensure_ascii=False,separators=(',',':')))
                archive.writestr('photos/choice-photo.png',PNG)
                archive.writestr('documents/choice-doc.pdf',pdf)
            return destination

        attacks = []
        def attack(change):
            value=copy.deepcopy(manifest)
            change(value['custom_trackers'])
            attacks.append(value)
        attack(lambda block:block.update(version=1))
        attack(lambda block:block.update(version=3))
        attack(lambda block:block['pets'][0]['records'][0]['value'].update(option_id='forged'))
        attack(lambda block:block['pets'][0]['records'][0]['value'].update(label='伪造的新文字'))
        attack(lambda block:block['pets'][0]['records'][0].update(definition_version=99))
        attack(lambda block:block['pets'][0]['definitions'][0]['versions'][0]['options'][1].update(id='good'))
        attack(lambda block:block['pets'][0]['definitions'][0]['versions'][0]['options'][1].update(label='好'))
        attack(lambda block:block['pets'][0].update(pet_id='foreign-pet'))
        attack(lambda block:block['pets'][0].update(owner_id='foreign-owner'))
        attack(lambda block:block['pets'][0].update(operations=[]))
        context, page = target()
        baseline = page.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))')
        for index, value in enumerate(attacks):
            selected=changed_archive(value,f'choice-forged-{index}.zip')
            page.evaluate("()=>{close();openModal('restoreGuest')}")
            form=page.locator('form[data-form=restoreGuest]')
            form.locator('[name=archive]').set_input_files(str(selected))
            form.locator('[name=accept]').check()
            form.locator('button[type=submit]').click()
            expect(form.locator('[data-form-error]')).to_be_visible()
            unchanged_empty(page)
        assert page.evaluate('JSON.stringify(Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])))') == baseline
        context.close()
        print('PASS P4 choice backup: 10 forged/version/foreign-scope payloads refuse the whole ZIP before any record or file write', flush=True)

        # A preference failure happens after the v2 custom snapshot was committed.
        # Compensation must remove that snapshot and both binary stores together.
        context,page=target()
        form=review(page)
        form.locator('[name=restore_preferences]').check()
        page.evaluate("""()=>{
          window.__choicePut=IDBObjectStore.prototype.put;window.__choiceCommitted=false;
          IDBObjectStore.prototype.put=function(value,key){if(this.name==='scopes'&&key===CUSTOM_GUEST_KEY&&typeof value==='string'&&JSON.parse(value).version===2)window.__choiceCommitted=true;return __choicePut.call(this,value,key)};
          window.__choiceSet=Storage.prototype.setItem;const appearance=backupPreferenceKeys('guest',null,[]).app.appearance;
          Storage.prototype.setItem=function(key,value){if(key===appearance)throw new DOMException('synthetic quota','QuotaExceededError');return __choiceSet.call(this,key,value)};
        }""")
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_contain_text('整份備份未還原')
        assert page.evaluate('__choiceCommitted')
        unchanged_empty(page)
        assert form.locator('[name=archive]').evaluate('node=>node.files.length') == 1
        page.evaluate('()=>{Storage.prototype.setItem=__choiceSet;IDBObjectStore.prototype.put=__choicePut}')
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-restore-review]')).to_be_visible()
        form.locator('button[type=submit]').click()
        form.wait_for(state='detached')
        assert page.evaluate('async()=>{await refreshCustomTrackers();return CT.toPortable(readCustomTrackers())}') == expected
        context.close()
        print('PASS P4 choice backup: a post-v2-commit failure rolls back records and files, retains the selected ZIP, and succeeds on retry', flush=True)

        context,page=target()
        form=review(page)
        page.evaluate("()=>{window.__choicePhotos=photosTransaction;photosTransaction=async(...args)=>{const result=await __choicePhotos(...args);if(args[1]==='add'){meta.mode='cloud';meta.user={id:'synthetic-other-owner'}}return result}}")
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_be_visible()
        assert page.evaluate('meta.mode') == 'cloud'
        unchanged_empty(page)
        context.close()
        print('PASS P4 choice backup: switching account during attachment staging aborts and removes staged files without importing guest history', flush=True)

        context,page=target()
        form=review(page)
        page.evaluate("()=>{meta.state.pets=[{id:'keep-existing',name:'既有假毛孩',species:'cat',joined_on:'2024-01-01'}];saveGuest()}")
        form.locator('button[type=submit]').click()
        expect(form.locator('[data-form-error]')).to_be_visible()
        assert page.evaluate('meta.state.pets.map(p=>p.id)') == ['keep-existing']
        assert page.evaluate('customStoredRaw()') is None and file_bytes(page) == [None,None]
        context.close()
        assert not errors,errors
        print('PASS P4 choice backup: nonempty local records remain intact; cloud and nonempty restore never become enabled', flush=True)
        print('P4_CHOICE_BACKUP_EVIDENCE '+json.dumps({'engine':os.environ.get('PAWDAYS_BROWSER','chromium'),'app_sha256':served_app_sha256,'backup_sha256':served_backup_sha256,'pets':2,'definitions':3,'records':5,'forged_payloads':len(attacks),'outer_zip_version':9,'portable_version':2,'page_errors':errors}),flush=True)
