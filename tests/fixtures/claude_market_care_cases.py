"""Claude market-care round (2026-11-09): 11 items from the competitor/community plan, verified with fake data only.
Guest mode uses real localStorage on a local origin; cloud mode uses a fake Supabase client (no network, no real account)."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE MARKET CARE — edit features/claude-market-care.js */';_end='/* END GENERATED CLAUDE MARKET CARE */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-market-care.js').read_text().rstrip()
assert _app.count(_start)==1 and _app.count(_end)==1,'generated market-care markers missing'
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_market_care.cjs before testing'
print('PASS claude market-care block in app.js matches features/claude-market-care.js')
PDF=(ROOT/'tests'/'fixtures'/'pawdays-synthetic-acceptance.pdf').read_bytes()
CLOUD="""()=>{
 window.__docs=[];window.__calls=[];window.__failInsert=false;window.__stale=false;window.__linked=['email'];window.__removeEmpty=false;window.__uploadHook=null;window.__signGate=null;
 const match=(row,f)=>f.every(([k,v])=>row[k]===v);
 const builder=table=>{const c={table,op:'select',filters:[],payload:null};const q={
  select(){if(c.op==='select')c.op='select';return q},insert(p){c.op='insert';c.payload=p;return q},update(p){c.op='update';c.payload=p;return q},delete(){c.op='delete';return q},
  eq(k,v){c.filters.push([k,v]);return q},order(){return q},single(){return q},maybeSingle(){return q},limit(){return q},is(){return q},
  then(res,rej){window.__calls.push(c);let out={data:[],error:null};
   if(table==='pet_documents'){
    if(c.op==='select')out={data:window.__docs.filter(r=>match(r,c.filters)),error:null};
    if(c.op==='insert'){if(window.__failInsert)out={data:null,error:{message:'fake insert failure'}};else{window.__docs.push({...c.payload,owner_id:meta.user.id,revision:1,created_at:new Date().toISOString()});out={data:null,error:null}}}
    if(c.op==='update'){const rows=window.__stale?[]:window.__docs.filter(r=>match(r,c.filters));rows.forEach(r=>{Object.assign(r,c.payload);r.revision++});out={data:rows,error:null}}
    if(c.op==='delete'){window.__docs=window.__docs.filter(r=>!match(r,c.filters));out={data:null,error:null}}}
   return Promise.resolve(out).then(res,rej)}};return q};
 const store={upload:async(path,blob,opt)=>{window.__calls.push({upload:path,type:opt.contentType});if(window.__uploadHook)await window.__uploadHook();return {error:null}},
  remove:async paths=>{window.__calls.push({remove:paths});return {data:window.__removeEmpty?[]:paths.map(name=>({name})),error:null}},
  createSignedUrl:async(path,sec)=>{if(window.__signGate)await window.__signGate;return {data:{signedUrl:'https://example.invalid/signed/'+path+'?ttl='+sec},error:null}}};
 const client={from:builder,rpc:async(fn,args)=>{window.__calls.push({rpc:fn,args});return {data:null,error:null}},storage:{from:b=>{window.__calls.push({bucket:b});return store}},
  auth:{getUserIdentities:async()=>({data:{identities:window.__linked.map(provider=>({provider}))},error:null}),linkIdentity:async o=>{window.__calls.push({link:o.provider,skipRedirect:o.options?.skipBrowserRedirect});return {data:{url:'https://accounts.google.com/o/oauth2/v2/auth?state=synthetic'},error:null}}}};
 window.__store=store;window.__client=client;getClient=async()=>client;loadCloud=async()=>{};mcNavigateGoogle=url=>{window.__calls.push({navigate:url})};
 const now=new Date().toISOString();meta.mode='cloud';meta.user={id:'u-owner',email:'owner@example.invalid'};meta.cloudStatus='ready';meta.cloudStale=false;meta.state=fresh();
 meta.state.pets.push({id:'p-own',owner_id:'u-owner',name:'雲端麻糬',species:'cat',joined_on:'2025-01-01',created_at:now,updated_at:now});
 meta.currentPet='p-own';meta.tab='home';render()}"""
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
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
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('dialog',lambda d:(errors.append('unexpected dialog: '+d.message),d.dismiss()))
            page.goto(url)
            modal=lambda: page.locator('.modal')
            toast=lambda: page.locator('#toast').inner_text()
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('假資料小豆');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            today=page.evaluate('localDate()');plus=lambda n: page.evaluate(f"addDays(localDate(),{n})")

            # 6. Same-name pet: first save warns and saves nothing; the second press saves.
            page.evaluate("handleAction('addPet')");modal().locator('[name=name]').fill(' 假資料小豆 ');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_selector('.modal [data-mc-same]');assert page.evaluate('meta.state.pets.length')==1,'same-name warning must not save'
            modal().locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===2")
            page.evaluate("meta.currentPet=meta.state.pets[0].id;saveGuest();close();meta.tab='home';pdHomeShowAll()")  # 11/24 20:10: these tiles are off on home by default; switch them on
            print('PASS 6 same-name pet warning, second press saves')

            # 4. A dose you recorded yourself keeps the one-tap green-button undo (owner spec); the family case is tested in cloud below.
            page.evaluate("""()=>{const now=new Date().toISOString(),p=currentPet();meta.state.medications.push({id:'m1',pet_id:p.id,name:'假保健品',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],reminder_time:'08:00',alarm_offsets:[0],created_at:now});saveGuest();render()}""")
            slot=page.evaluate("medSlots(meta.state.medications[0])[0]")
            page.evaluate(f"handleAction('dose','m1',{slot!r})");page.wait_for_function("meta.state.medication_logs.some(l=>l.status==='taken')")
            page.evaluate(f"handleAction('dose','m1',{slot!r})");page.wait_for_function("!meta.state.medication_logs.some(l=>l.status==='taken')")
            assert page.locator('.modal [data-mc-undo]').count()==0,'own dose must not ask'
            page.evaluate(f"handleAction('dose','m1',{slot!r})");page.wait_for_function("meta.state.medication_logs.some(l=>l.status==='taken')")
            print('PASS 4a own dose keeps one-tap undo')

            # 5. Today's log lists the dose with its recorded time.
            page.evaluate("close()");page.locator('[data-mc-home] [data-action=mcTodayLog]').click()
            log=modal().locator('[data-mc-log] li');assert log.count()>=1 and '假保健品' in log.first.inner_text(),modal().inner_text()
            assert ':' in log.first.locator('.mc-log-time').inner_text(),'log row needs a time'
            print('PASS 5 today log lists the dose with time')

            # 1+2. Guest document with expiry date; expiry before document date is refused and saves nothing.
            page.evaluate("close()");page.evaluate("handleAction('petDocuments')");modal().locator('[data-action=docAdd]').click()
            f=modal().locator('form[data-form=docAdd]');assert f.locator('[name=doc_expires]').count()==1,'expiry field missing'
            f.locator('[name=doc_file]').set_input_files({'name':'fake-vaccine.pdf','mimeType':'application/pdf','buffer':PDF})
            f.locator('[name=doc_category]').select_option('vaccine');f.locator('[name=doc_title]').fill('假疫苗證明')
            f.locator('[name=doc_date]').fill(today);f.locator('[name=doc_expires]').fill(plus(-1))
            f.locator('button[type=submit]').click();page.wait_for_timeout(200)
            assert page.evaluate("readDocs().length")==0,'invalid expiry must save nothing'
            f.locator('[name=doc_expires]').fill(plus(10));f.locator('button[type=submit]').click()
            page.wait_for_function("readDocs().length===1")
            assert page.evaluate("Object.values(mcGuestExpiry())")==[plus(10)],page.evaluate("mcGuestExpiry()")
            assert modal().locator('.mc-due[data-mc-due=soon]').count()==1,'list should show expiry badge'
            print('PASS 1-2 guest document expiry saved, invalid refused, list badge shown')

            # 3. Home banner for documents expiring within 30 days.
            page.evaluate("close();meta.tab='home';render()");page.wait_for_selector('[data-mc-expiring="1"]')
            assert '10' in page.locator('[data-mc-expiring]').inner_text()
            print('PASS 3 home expiry banner')

            # 8. What's next lists medicine and the document.
            page.locator('[data-mc-home] [data-action=mcNext]').click();nx=modal().locator('[data-mc-next]').inner_text()
            assert '假疫苗證明' in nx,nx
            print('PASS 8 what is next sheet')

            # 7. Tracker templates prefill the custom tracker form.
            page.evaluate("close()");page.evaluate("handleAction('customTrackers')");modal().locator('[data-action=mcTemplates]').click()
            modal().locator('[data-action=mcTemplate][data-id=water]').click()
            cf=modal().locator('form[data-form=customDefinition]');cf.wait_for()
            assert cf.locator('[name=custom_name]').input_value()=='每日喝水量' and cf.locator('[name=custom_kind]').input_value()=='number'
            assert cf.locator('[name=custom_unit]').input_value()=='ml',cf.locator('[name=custom_unit]').input_value()
            print('PASS 7 tracker template prefill')

            # 9 + 10. Pets sheet: data promise with export buttons; all pets overview with switch.
            page.evaluate("close()");page.evaluate("handleAction('pets')");modal().locator('[data-action=mcPromise]').click()
            assert modal().locator('[data-mc-promise] li').count()==4 and modal().locator('[data-action=exportFull]').count()==1
            page.evaluate("close()");page.evaluate("handleAction('mcAllPets')")
            rows=modal().locator('[data-mc-all] [data-mc-pet]');assert rows.count()==2,modal().inner_text()
            assert '1' in rows.first.inner_text()
            rows.nth(1).locator('[data-action=mcSwitch]').click();page.wait_for_function("meta.currentPet===meta.state.pets[1].id")
            print('PASS 9 data promise, 10 all pets overview and switch')

            # English copy for the new UI.
            page.evaluate("close();meta.currentPet=meta.state.pets[0].id;localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='home';render()")
            assert 'Coming up' in page.locator('[data-mc-home]').inner_text() and 'Expires in 10 days' in page.locator('[data-mc-expiring]').inner_text()
            page.evaluate("close();localStorage.removeItem('pawdays-locale:'+appearanceScope())")
            print('PASS English copy for new UI')

            # Cloud documents with a fake client: add, upload failure cleanup, open, stale edit, edit, delete.
            page.evaluate(CLOUD)
            page.evaluate("handleAction('petDocuments')");assert '尚未開通' not in modal().inner_text()
            modal().locator('[data-action=docAdd]').click();f=modal().locator('form[data-form=docAdd]')
            f.locator('[name=doc_file]').set_input_files({'name':'fake.pdf','mimeType':'application/pdf','buffer':PDF})
            f.locator('[name=doc_category]').select_option('insurance');f.locator('[name=doc_title]').fill('假保險單');f.locator('[name=doc_expires]').fill(plus(5))
            page.evaluate("__failInsert=true");f.locator('button[type=submit]').click();page.wait_for_function("__calls.some(c=>c.remove)")
            assert page.evaluate("__docs.length")==0 and page.evaluate("__calls.find(c=>c.remove).remove[0].startsWith('u-owner/p-own/')")
            page.evaluate("__failInsert=false;__calls.length=0");f.locator('button[type=submit]').click();page.wait_for_function("__docs.length===1")
            d=page.evaluate("__docs[0]");assert d['expires_on']==plus(5) and d['object_path'].endswith('.pdf') and d['mime_type']=='application/pdf',d
            assert page.evaluate("__calls.some(c=>c.bucket==='pawdays-documents')")
            assert modal().locator('[data-doc] .mc-due').count()==1
            modal().locator('[data-action=docOpen]').click();assert 'ttl=120' in modal().locator('[data-mc-open]').get_attribute('href')
            modal().locator('[data-action=petDocuments]').click();modal().locator('[data-action=docEdit]').click()
            e=modal().locator('form[data-form=docEdit]');assert e.locator('[name=doc_expires]').input_value()==plus(5)
            page.evaluate("__stale=true");e.locator('[name=doc_title]').fill('假保險單改');e.locator('button[type=submit]').click();page.wait_for_timeout(200)
            assert page.evaluate("__docs[0].title")=='假保險單','stale edit must not save'
            page.evaluate("__stale=false");e.locator('button[type=submit]').click();page.wait_for_function("__docs[0].title==='假保險單改'")
            # Launch scope id189: Home shows no cloud document banner by default; the flag brings it back.
            page.evaluate("close();meta.tab='home';render()");page.wait_for_timeout(400);assert page.locator('[data-mc-expiring]').count()==0
            page.evaluate("LAUNCH_HIDE.cloudDocuments=false;close();meta.tab='home';render()");page.wait_for_selector('[data-mc-expiring="1"]')
            page.evaluate("handleAction('petDocuments')");modal().locator('[data-action=docEdit]').click();modal().locator('[data-action=docDeleteAsk]').click()
            assert page.evaluate("__docs.length")==1,'ask must not delete';modal().locator('[data-action=docDeleteNow]').click()
            page.wait_for_function("__docs.length===0");assert page.evaluate("__calls.some(c=>c.rpc==='pawdays_storage_cleanup_confirm')")
            assert '稍後自動重試' not in page.evaluate("document.querySelector('.toast')?.textContent||''"),'a removed file is a clean delete'
            print('PASS cloud documents add/failed-upload cleanup/open/stale edit/edit/delete')

            # CQ01/02/05 (Claude as proxy for GPT): late signed link after a pet switch, account switch during upload, nothing removed.
            page.evaluate("""()=>{const now=new Date().toISOString();meta.state.pets.push({id:'p-two',owner_id:'u-owner',name:'雲端二號',species:'dog',joined_on:'2025-01-01',created_at:now,updated_at:now});
             __docs.push({id:'d-late',pet_id:'p-own',owner_id:'u-owner',category:'vaccine',title:'假疫苗證明',doc_date:null,note:'',mime_type:'application/pdf',size_bytes:9,pages:1,file_name:'a.pdf',object_path:'u-owner/p-own/d-late.pdf',expires_on:null,revision:1,created_at:now});
             meta.currentPet='p-own';mcState.docs.clear();close();render()}""")
            page.evaluate("handleAction('petDocuments')");modal().locator('[data-action=docOpen]').first.wait_for()
            page.evaluate("window.__signGate=new Promise(r=>window.__signOpen=r);0");modal().locator('[data-action=docOpen]').first.click()
            page.evaluate("close();meta.currentPet='p-two';render();__signOpen();__signGate=null");page.wait_for_timeout(150)
            assert page.locator('[data-mc-open]').count()==0,'a link that arrives after a pet switch is not shown'
            page.evaluate("meta.currentPet='p-own';render();handleAction('petDocuments')");modal().locator('[data-action=docAdd]').click();f=modal().locator('form[data-form=docAdd]')
            f.locator('[name=doc_file]').set_input_files({'name':'fake2.pdf','mimeType':'application/pdf','buffer':PDF})
            f.locator('[name=doc_category]').select_option('vaccine');f.locator('[name=doc_title]').fill('切帳號中的文件')
            page.evaluate("__calls.length=0;window.__uploadHook=async()=>{meta.user={id:'u-other',email:'other@example.invalid'}};0");f.locator('button[type=submit]').click()
            page.wait_for_function("__calls.some(c=>c.upload)");page.wait_for_timeout(100)
            assert page.evaluate("__docs.every(d=>d.title!=='切帳號中的文件')"),'no row is saved after the account changed'
            assert not page.evaluate("__calls.some(c=>(c.table==='pet_documents'&&c.op==='insert')||c.remove)"),'no new write or cleanup runs under the replacement account'
            page.evaluate("window.__uploadHook=null;meta.user={id:'u-owner',email:'owner@example.invalid'};close();mcState.docs.clear();__removeEmpty=true;handleAction('petDocuments')")
            modal().locator('[data-action=docEdit]').first.click();modal().locator('[data-action=docDeleteAsk]').click();modal().locator('[data-action=docDeleteNow]').click()
            page.wait_for_function("!__docs.some(d=>d.id==='d-late')");page.wait_for_function("(document.querySelector('.toast')?.textContent||'').includes('清理尚未確認')")
            page.evaluate("__removeEmpty=false;close();meta.state.pets=meta.state.pets.filter(p=>p.id!=='p-two');render()")
            print('PASS CQ01 late link dropped, CQ02 account switch during upload saves nothing, CQ05 empty remove warns')

            # 4. A dose a family member recorded asks before undoing, shows time and recorder; keep keeps it; confirm calls the normal undo.
            page.evaluate("""()=>{const now=new Date().toISOString(),today=localDate();meta.sharing={available:true,rows:[{pet_id:'p-own',owner_id:'u-owner',member_id:'u-member',display_name:'媽媽',can_dose:true,created_at:now}]};
             meta.state.medications.push({id:'cm1',pet_id:'p-own',owner_id:'u-owner',name:'假雲端保健品',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],reminder_time:'08:00',alarm_offsets:[0],created_at:now});
             const slot=medSlots(meta.state.medications.at(-1))[0];
             meta.state.medication_logs.push({id:'cl1',pet_id:'p-own',owner_id:'u-owner',recorded_by:'u-member',medication_id:'cm1',dose_on:today,dose_time:slot||null,status:'taken',given_at:new Date(Date.now()-3600e3).toISOString(),created_at:now});render()}""")
            cslot=page.evaluate("medSlots(meta.state.medications.find(m=>m.id==='cm1'))[0]")
            page.evaluate(f"handleAction('dose','cm1',{cslot!r})");page.wait_for_selector('.modal [data-mc-undo]')
            u=modal().locator('[data-mc-undo]').inner_text();assert '假雲端保健品' in u and '家人' in u and ':' in u,u
            modal().locator('[data-action=mcClose]').click();page.wait_for_timeout(100)
            assert page.evaluate("meta.state.medication_logs.find(l=>l.id==='cl1').status")=='taken'
            page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')");page.evaluate(f"handleAction('dose','cm1',{cslot!r})")
            assert 'A family member recorded' in modal().inner_text();page.evaluate("close();localStorage.removeItem('pawdays-locale:'+appearanceScope())")
            page.evaluate("__calls.length=0")
            page.evaluate(f"handleAction('dose','cm1',{cslot!r})");modal().locator('[data-action=mcDoseUndo]').click()
            page.wait_for_function("__calls.some(c=>c.table==='medication_logs')")  # the normal undo write was sent to the fake client
            print('PASS 4b family-recorded dose asks first (zh/en); keep keeps it; confirm calls the normal undo')

            # Cloud documents that cannot load show a retry sheet instead of an error, and nothing is written.
            page.evaluate("close();window.__realGet=getClient;getClient=async()=>{throw Error('offline')};0");page.evaluate("handleAction('petDocuments')")
            assert modal().locator('[data-mc-doc-error]').count()==1 and modal().locator('[data-action=petDocuments]').count()==1
            page.evaluate("getClient=__realGet;close()")
            print('PASS cloud documents load failure shows retry')

            # Shared pet: documents are owner-only.
            page.evaluate("close();meta.state.pets.push({id:'p-shared',owner_id:'u-other',name:'共享假狗',species:'dog',joined_on:'2025-01-01'});meta.currentPet='p-shared';render()")
            page.evaluate("handleAction('petDocuments')");assert '主照顧者' in modal().inner_text() and modal().locator('[data-action=docAdd]').count()==0
            print('PASS shared pet documents owner-only note')

            # 11. Link Google from the account sheet.
            page.evaluate("close();meta.currentPet='p-own';render()");page.evaluate("handleAction('account')")
            page.wait_for_selector('.modal [data-action=mcLinkGoogle]');modal().locator('[data-action=mcLinkGoogle]').click()
            page.wait_for_function("__calls.some(c=>c.link==='google'&&c.skipRedirect===true)&&__calls.some(c=>c.navigate)")
            page.evaluate("close();__linked=['email','google']");page.evaluate("handleAction('account')");page.wait_for_selector('.modal [data-mc-link]')
            assert modal().locator('[data-action=mcLinkGoogle]').count()==0 and 'Google' in modal().locator('[data-mc-link]').inner_text()
            print('PASS 11 link Google button and linked list')
            import importlib.util
            qa_spec=importlib.util.spec_from_file_location('claude_market_care_races',ROOT/'tests'/'fixtures'/'claude_market_care_races.py')
            qa=importlib.util.module_from_spec(qa_spec);qa_spec.loader.exec_module(qa)
            qa.run_market_care_races(page,CLOUD,PDF)
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS claude market-care cases')
