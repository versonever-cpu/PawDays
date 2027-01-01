"""CC6 finite handover CRUD, actual snapshot writes / reports / reviewed file round trip."""
import hashlib,json,os,zipfile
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

def run_temporary_care_cases(pw,root):
    root=Path(root)
    with document_test_page(pw,root) as (p,site):
        assert b'PawDaysTemporaryCare' in (site/'app.js').read_bytes()
        app_hash=hashlib.sha256((site/'app.js').read_bytes()).hexdigest();print('START CC6 browser='+os.environ.get('PAWDAYS_BROWSER','chromium')+' served-app='+app_hash,flush=True)
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p)
        p.evaluate("""async()=>{
          for(const pet of meta.state.pets){pet.name='Mochi';pet.profile_details={...pet.profile_details,keep_domain:{zero:0,flag:false}}}
          meta.state.pets.find(p=>p.id==='wb-a').profile_details.care_profile={as_of:'2026-11-01',lifestyle:{food:['乾糧'],food_other:'OWNER FOOD ORIGINAL',meals:'2',walks:'0',activity:'低',personality_other:'OWNER HABIT ORIGINAL',_extra:[{l:'OWNER EXTRA',v:'ORIGINAL VALUE'}]},note:'PRIVATE CARE PROFILE NOTE'};
          meta.state.pets.find(p=>p.id==='wb-a').profile_details.emergency={contact_name:'PRIVATE OWNER',contact_phone:'PRIVATE PHONE',chip:'PRIVATE CHIP'};
          meta.state.medications=[{id:'tc-med',pet_id:'wb-a',name:'FAKE owner medicine',dose_note:'OWNER EXACT INSTRUCTIONS',active:true}];
          const canvas=document.createElement('canvas');canvas.width=3;canvas.height=4;const blob=await new Promise(r=>canvas.toBlob(r,'image/png'));await idbPut('tc-photo',blob);await idbPut('tc-foreign-photo',blob);
          meta.state.media_assets=[{id:'tc-photo',pet_id:'wb-a',mime_type:'image/png',size_bytes:blob.size,file_name:'owner-photo.png',created_at:'2026-11-01T00:00:00.000Z'},{id:'tc-foreign-photo',pet_id:'wb-b',mime_type:'image/png',size_bytes:blob.size,file_name:'other-pet.png',created_at:'2026-11-01T00:00:00.000Z'}];meta.state.pets.find(p=>p.id==='wb-a').avatar_media_id='tc-photo';
          const bytes=new TextEncoder().encode('%PDF-1.4\\nFAKE selected original\\n%%EOF');window.__tcPdf=Array.from(bytes);await docPutMany([{id:'tc-doc',mime:'application/pdf',bytes}]);
          saveDocs([{id:'tc-doc',pet_id:'wb-a',category:'vaccine',title:'FAKE selected PDF',doc_date:'2026-11-01',note:'PRIVATE PDF NOTE',mime_type:'application/pdf',size_bytes:bytes.length,file_name:'fake.pdf',created_at:'2026-11-01T00:00:00.000Z'},{id:'tc-missing-doc',pet_id:'wb-b',category:'checkup',title:'FAKE missing original',doc_date:'2026-11-01',note:'',mime_type:'application/pdf',size_bytes:bytes.length,file_name:'missing.pdf',created_at:'2026-11-01T00:00:00.000Z'}]);
          window.__tcBusiness=JSON.stringify([meta.state.health_records,meta.state.medication_logs,meta.state.care_routines,meta.state.medications]);meta.currentPet='wb-a';localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='health';saveGuest();render();
        }""")
        # Set document expiry through its real existing edit form (expiry lives in a separate local map).
        p.locator('[data-action=petDocuments]').first.click();p.locator('.modal [data-action=docEdit][data-id=tc-doc]').click();document_form=p.locator('form[data-form=docEdit]');document_form.locator('[name=doc_expires]').fill('2026-12-01');document_form.locator('button[type=submit]').click();expect(document_form).to_have_count(0);p.locator('.modal [data-action=close]').click()
        business=p.evaluate('__tcBusiness');pdf=bytes(p.evaluate('__tcPdf'));pane=p.locator('[data-temporary-care]')
        def action(a):return pane.locator(f'[data-tc-action="{a}"]')
        def field(k):return pane.locator(f'[data-tc-field="{k}"]')
        def click(a):action(a).click()
        def saved():expect(pane.locator('[data-tc-status]')).to_contain_text('Saved on this device')
        def plan():return p.evaluate('currentPet().profile_details.temporary_care.plans[0]')
        p.locator('.tabbar [data-tab=health]').click()  # owner 11/24: 暫時照護計畫 only on the health page
        p.locator('[data-action=temporaryCareOpen]').click();click('new');click('save');expect(pane.locator('[data-tc-error]')).to_contain_text('caregiver’s name');field('title').fill('FAKE finite overnight handover');p.locator('.modal [data-action=close]').click();click('keep-editing');expect(field('title')).to_have_value('FAKE finite overnight handover');field('start').fill('2026-11-06T23:00');field('end').fill('2026-11-08T12:00');field('caregiver-name').fill('FAKE caregiver');field('caregiver-phone').fill('PRIVATE CAREGIVER PHONE');field('responsibility').fill('Owner-entered handover responsibility')
        pane.locator('[data-tc-check="pet:wb-b"]').check();click('refresh-pets');expect(pane.locator('[data-tc-snapshot]')).to_have_count(2)
        assert 'OWNER FOOD ORIGINAL' in field('diet-wb-a').input_value();assert 'OWNER HABIT ORIGINAL' in field('habits-wb-a').input_value();assert 'ORIGINAL VALUE' in field('habits-wb-a').input_value();field('diet-wb-b').fill('Owner diet for second same-name pet');field('habits-wb-b').fill('Owner habits');field('notes-wb-b').fill('PRIVATE SECOND NOTE');field('contact-name-wb-b').fill('PRIVATE SECOND OWNER');field('contact-phone-wb-b').fill('PRIVATE SECOND PHONE');field('chip-wb-b').fill('PRIVATE SECOND CHIP')
        bag=pane.locator('[data-tc-pack]').first.get_attribute('data-tc-pack');field('pack-pet-'+bag).select_option('wb-a');field('pack-name-'+bag).fill('FAKE bowls');field('pack-quantity-'+bag).fill('0');field('pack-unit-'+bag).fill('pieces');pane.locator(f'[data-tc-check="pack-packed-{bag}"]').check();pane.locator(f'[data-tc-check="pack-packed-{bag}"]').uncheck();click('add-pack');bag2=pane.locator('[data-tc-pack]').last.get_attribute('data-tc-pack');field('pack-name-'+bag2).fill('Draft bag');pane.locator(f'[data-tc-action=remove-pack][data-tc-id="{bag2}"]').click();click('cancel');expect(field('pack-name-'+bag2)).to_have_value('Draft bag');pane.locator(f'[data-tc-action=remove-pack][data-tc-id="{bag2}"]').click();click('remove-pack-confirm')
        pane.locator('[data-tc-check="doc:tc-doc"]').check();pane.locator('[data-tc-check="doc:tc-missing-doc"]').check();click('add-arrangement');aid=pane.locator('[data-tc-arrangement]').first.get_attribute('data-tc-arrangement');field('pet-'+aid).select_option('wb-a');field('when-'+aid).fill('2026-11-07T00:15');field('kind-'+aid).select_option('medication');field('title-'+aid).fill('Owner medication arrangement');field('instructions-'+aid).fill('OWNER EXACT INSTRUCTIONS');field('medication-'+aid).select_option('tc-med');click('save');expect(pane.locator('[data-tc-error]')).to_contain_text('source date');field('source-date-'+aid).fill('2026-11-01');pane.locator(f'[data-tc-check="active-{aid}"]').uncheck();pane.locator(f'[data-tc-check="active-{aid}"]').check();click('add-arrangement');aid2=pane.locator('[data-tc-arrangement]').last.get_attribute('data-tc-arrangement');field('pet-'+aid2).select_option('wb-b');field('when-'+aid2).fill('2026-11-07T09:15');field('kind-'+aid2).select_option('custom');field('title-'+aid2).fill('Owner custom care');field('instructions-'+aid2).fill('Owner-entered custom instruction');field('source-date-'+aid2).fill('2026-11-01')
        p.evaluate("""()=>{window.__tcSet=Storage.prototype.setItem;window.__tcFail=true;Storage.prototype.setItem=function(k,v){if(k===STORE_KEY&&__tcFail)throw new DOMException('FAKE quota','QuotaExceededError');return __tcSet.call(this,k,v)}}""");click('save');expect(pane.locator('[data-tc-error]')).not_to_be_empty();assert p.evaluate('(currentPet().profile_details.temporary_care?.plans||[]).length')==0;expect(field('title')).to_have_value('FAKE finite overnight handover');p.evaluate('window.__tcFail=false');click('save');saved();p.evaluate('()=>{Storage.prototype.setItem=__tcSet;}');first=plan();assert first['pet_snapshots'][0]['source_as_of']=='2026-11-01';assert first['pet_snapshots'][0]['avatar_media_id']=='tc-photo';assert first['packing'][0]['quantity']=='0';assert first['packing'][0]['packed'] is False;expect(pane).to_contain_text('No local report (does not mean not done)')
        pane.locator(f'[data-tc-action=report-result][data-tc-id="{aid}"]').click();field('result-state').select_option('unknown');field('actual').fill('2026-11-07T00:20');field('actual').fill('');field('result-note').fill('PRIVATE LOCAL EXCEPTION');pane.locator('[data-tc-check="photo:tc-photo"]').check();assert pane.locator('[data-tc-check="photo:tc-foreign-photo"]').count()==0;click('result-save');saved();assert plan()['arrangements'][0]['result']['state']=='unknown';assert plan()['arrangements'][0]['result']['utc_offset_minutes'] is None
        click('preview')
        with p.expect_download() as task:pane.locator('[data-tc-download]').click()
        private_bytes=Path(task.value.path()).read_bytes();share=json.loads(private_bytes);serialized=json.dumps(share,ensure_ascii=False);assert len(share['arrangements'])==1
        for word in ['PRIVATE OWNER','PRIVATE CHIP','PRIVATE PHONE','PRIVATE CAREGIVER PHONE','PRIVATE CARE PROFILE NOTE','PRIVATE LOCAL EXCEPTION','OWNER EXACT INSTRUCTIONS']:assert word not in serialized,word
        with p.expect_download() as task:pane.locator('[data-tc-readable]').click()
        readable_private=Path(task.value.path()).read_text();assert 'Temporary care handover' in readable_private;assert 'PRIVATE PHONE' not in readable_private;assert 'OWNER EXACT INSTRUCTIONS' not in readable_private
        for key in ['contacts','chip','notes','medication']:pane.locator(f'[data-tc-check="share:{key}"]').check()
        click('deliver-ask');click('cancel');click('deliver-ask');click('deliver-confirm');saved();assert len(plan()['versions'])==1;delivered=plan()['versions'][0];click('version')
        with p.expect_download() as task:pane.locator('[data-tc-download]').click()
        version_bytes=Path(task.value.path()).read_bytes();version=json.loads(version_bytes);assert version['delivered_version_id']==delivered['id'];assert version['pets'][0]['chip']=='PRIVATE CHIP';assert len(version['arrangements'])==2
        field('when-'+aid).fill('2026-11-07T00:30');field('diet-wb-a').fill('Changed diet for NEXT version');click('save');saved();assert plan()['arrangements'][0]['result']['state']=='unknown';assert plan()['versions'][0]==delivered;assert p.evaluate('PawDaysTemporaryCare.differences(currentPet().profile_details.temporary_care,currentPet().profile_details.temporary_care.plans[0].id).changed')==[aid]
        click('pack-ask');click('cancel');click('pack-ask');click('pack-confirm')
        with p.expect_download() as task:pane.locator('[data-tc-documents]').click()
        archive_bytes=Path(task.value.path()).read_bytes();archive=zipfile.ZipFile(task.value.path());manifest=json.loads(archive.read('selected-documents.json'));assert archive.read('wb-a/tc-doc.pdf')==pdf;assert len(manifest['documents'])==2;assert manifest['documents'][1]['missing'] is True
        pane.locator('[data-tc-check="doc:tc-doc"]').uncheck();expect(pane.locator('[data-tc-documents]')).to_have_count(0);pane.locator('[data-tc-check="doc:tc-doc"]').check()
        click('result-template')
        with p.expect_download() as task:pane.locator('[data-tc-download]').click()
        report=json.loads(Path(task.value.path()).read_text());report['id']='tc-owner-return';report['reports']=[{'arrangement_id':aid2,'pet_id':'wb-b','result':{'state':'done','actual_at':'2026-11-07T09:20','utc_offset_minutes':480,'note':'Owner imported result','photo_ids':[],'source':'owner_local','recorded_at':'2026-11-07T01:20:00.000Z'}}];path=site/'returned-report.json';path.write_text(json.dumps(report));pane.locator('[data-tc-import]').set_input_files(str(path));click('import-preview');expect(pane.locator('[data-tc-extra]')).to_contain_text('Review the source');copy_path=site/'returned-report-copy.json';copy_path.write_text(json.dumps(report));pane.locator('[data-tc-import]').set_input_files(str(copy_path));expect(action('import-confirm')).to_have_count(0);click('import-preview');click('cancel');click('import-preview');click('import-confirm');saved();assert plan()['arrangements'][1]['result']['source']=='imported_local';assert len(plan()['imports'])==1
        pane.locator('[data-tc-import]').set_input_files(str(path));click('import-preview');expect(pane.locator('[data-tc-extra]')).to_contain_text('already applied');click('import-confirm');saved();assert len(plan()['imports'])==1
        bad={**report,'id':'tc-wrong-report','plan_id':'wrong-plan'};path.write_text(json.dumps(bad));pane.locator('[data-tc-import]').set_input_files(str(path));click('import-preview');expect(pane.locator('[data-tc-error]')).to_contain_text('different plan')
        p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text());themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        for mode,accent,surface in themes:
            p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(x));applyAppearance()}",{'mode':mode,'accent':accent,'surface':surface});issues=p.evaluate("PawDaysControlAudit.inspect({scope:document.querySelector('[data-temporary-care]')}).issues.filter(i=>i.kind!=='possible-duplicate-action')");assert not issues,(mode,accent,surface,issues,pane.locator('input').evaluate_all("ns=>ns.filter(n=>!n.getAttribute('aria-label')&&!(n.labels&&[...n.labels].some(l=>l.textContent.trim()))).map(n=>n.outerHTML)"))
        for width in [320,390,430]:
            p.set_viewport_size({'width':width,'height':844});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        p.set_viewport_size({'width':390,'height':844});p.add_style_tag(content='[data-temporary-care]{font-size:200%}');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');evidence=os.environ.get('PAWDAYS_EVIDENCE_DIR');browser=os.environ.get('PAWDAYS_BROWSER','chromium')
        if evidence:
            out=Path(evidence);out.mkdir(parents=True,exist_ok=True);p.screenshot(path=str(out/f'cc6-{browser}-390-dark.png'),full_page=True);(out/f'cc6-{browser}-app.sha256').write_text(app_hash+'\n');(out/f'cc6-{browser}-private.json').write_bytes(private_bytes);(out/f'cc6-{browser}-readable-private.txt').write_text(readable_private);(out/f'cc6-{browser}-delivered.json').write_bytes(version_bytes);(out/f'cc6-{browser}-documents.zip').write_bytes(archive_bytes)
        click('close-ask');field('closed-at').fill('2026-11-08T12:30');field('remaining').fill('Owner says two bowls remain');field('closure-notes').fill('Owner closed handover');click('cancel');click('close-ask');field('closed-at').fill('2026-11-08T12:30');field('remaining').fill('Owner says two bowls remain');field('closure-notes').fill('Owner closed handover');click('close-confirm');saved();assert plan()['status']=='archived';assert len(plan()['versions'])==1;assert plan()['arrangements'][1]['result']['state']=='done';expect(action('save')).to_have_count(0)
        assert p.evaluate('JSON.stringify([meta.state.health_records,meta.state.medication_logs,meta.state.care_routines,meta.state.medications])')==business;assert p.evaluate('currentPet().profile_details.keep_domain')=={'zero':0,'flag':False}
        p.evaluate('close()');p.reload(wait_until='domcontentloaded');p.locator('.tabbar [data-tab=health]').click();p.locator('[data-action=temporaryCareOpen]').click();click('edit');expect(pane).to_contain_text('Archived handover');assert plan()['closure']['remaining_supplies']=='Owner says two bowls remain'
        if evidence:
            for mode in ['light','dark']:
                p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:x,accent:'forest',surface:'soft'}));applyAppearance()}",mode);p.set_viewport_size({'width':390,'height':844});p.locator('.modal').evaluate('n=>n.scrollTop=0');p.screenshot(path=str(out/f'cc6-{browser}-390-{mode}-editor.png'),full_page=True);p.locator('.modal [data-action=close]').click()
                for tab in ['home','diary','health','walk','fund']:
                    pd_nav(p,tab);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.screenshot(path=str(out/f'cc6-{browser}-390-{mode}-{tab}.png'),full_page=True)
                p.locator('.tabbar [data-tab=health]').click();p.locator('[data-action=temporaryCareOpen]').click();click('edit')
        # Dirty draft exit uses explicit confirmation; the saved archive is kept.
        click('list');click('new');field('title').fill('Discarded test draft');p.locator('.modal [data-action=close]').click();click('discard-leave');expect(pane).to_have_count(0)
        # Missing referenced pets retain frozen history for reading; new writes remain unavailable.
        p.evaluate("()=>{close();meta.state.pets=meta.state.pets.filter(p=>p.id!=='wb-b');saveGuest();meta.tab='health';render()}");p.locator('[data-action=temporaryCareOpen]').click();click('edit');expect(pane).to_contain_text('A source pet was removed');expect(action('save')).to_have_count(0);click('version')
        with p.expect_download() as task:pane.locator('[data-tc-download]').click()
        assert len(json.loads(Path(task.value.path()).read_text())['pets'])==2
        assert not errors,errors
        print('PASS CC6 UI: finite same-name multi-pet plan, real care-profile/avatar snapshot, zero/false packing, selected real/missing document ZIP, owner medication arrangements, report photos/unknown time, immutable delivered versions, default privacy/true downloads, reviewed duplicate/wrong-plan import, quota retry, archive/reload/missing-member history, 20 themes/mobile. app='+app_hash,flush=True)
