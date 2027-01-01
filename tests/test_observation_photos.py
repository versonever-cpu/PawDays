"""Health observation photos (guest): up to 3 per observation, real IndexedDB on a local origin.
Attach on create, show count in history, detach on edit (stays in album), limit enforced before saving,
fake image rejected without losing the observation, withdrawal/restoration preserves links and new-entry undo keeps album photos, backup validates links,
cloud mode never shows the photo picker."""
from pathlib import Path
import base64, os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII=')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    for n in 'abcd': (t/f'{n}.png').write_bytes(PNG)
    (t/'fake.png').write_bytes(b'<html>not an image</html>')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('麻糬');page.locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            F='form[data-form=observation]'
            # 1. create a stool observation with two photos
            page.evaluate("handleAction('observation','stool')")
            assert page.locator(F+' input[name=obs_photos]').count()==1
            page.locator(F+' input[name=status][value=soft]').check()
            page.locator(F+' input[name=obs_photos]').set_input_files([str(t/'a.png'),str(t/'b.png')])
            page.locator(F+' button[type=submit]').click()
            page.wait_for_function("meta.state.health_observations.length===1&&meta.state.media_assets.length===2")
            oid=page.evaluate('meta.state.health_observations[0].id')
            assert page.evaluate(f"meta.state.media_assets.every(m=>m.observation_id==='{oid}'&&m.diary_id===null)")
            assert page.evaluate("Promise.all(meta.state.media_assets.map(m=>idbGet(m.id))).then(b=>b.every(Boolean))"),'bytes stored'
            print('ok   two photos attached on create, bytes in IndexedDB')
            # 2. history shows the count
            page.evaluate("meta.tab='health';render()")
            html=page.evaluate("observationHistory()")
            assert '📷 2 張' in html,html[:400]
            # 3. limit: 2 existing + 2 new = 4 is refused before anything is written
            page.evaluate(f"handleAction('editObservation','{oid}')")
            page.wait_for_function("document.querySelectorAll('[data-obs-thumb]').length===2")
            page.wait_for_function("[...document.querySelectorAll('[data-obs-thumb]')].every(i=>i.src.startsWith('blob:'))")
            th=page.locator('[data-obs-thumb]').first;th.click();assert 'obs-thumb-big' in th.get_attribute('class') and th.get_attribute('aria-pressed')=='true'
            th.press('Enter');assert 'obs-thumb-big' not in (th.get_attribute('class') or '')
            assert page.locator(F).count()==1,'form stays open'
            page.locator(F+' input[name=obs_photos]').set_input_files([str(t/'c.png'),str(t/'d.png')])
            page.locator(F+' button[type=submit]').click()
            page.wait_for_function("document.querySelector('[data-observation-feedback]')?.textContent.includes('最多 3 張')")
            assert page.evaluate('meta.state.media_assets.length')==2 and page.evaluate('meta.state.health_observations[0].revision')==1
            print('ok   4th photo refused before saving; observation unchanged')
            # 4. detach one, add one -> 2 linked, detached photo stays in album
            first=page.evaluate('meta.state.media_assets[0].id')
            page.locator(f'[data-action=observationPhotoDetach][data-id="{first}"]').click()
            assert page.locator(f'[data-obs-photo="{first}"]').count()==0
            page.locator(F+' input[name=obs_photos]').set_input_files([str(t/'c.png')])
            page.locator(F+' button[type=submit]').click()
            page.wait_for_function("meta.state.media_assets.length===3")
            assert page.evaluate(f"meta.state.media_assets.find(m=>m.id==='{first}').observation_id")is None
            assert page.evaluate(f"meta.state.media_assets.filter(m=>m.observation_id==='{oid}').length")==2
            assert page.evaluate("galleryAssets().length")==3
            print('ok   detach keeps the photo in the album; new photo linked')
            # 5. fake image: observation update still saves, photo rejected with a clear warning
            page.evaluate(f"handleAction('editObservation','{oid}')")
            page.locator(F+' textarea[name=note]').fill('顏色偏深')
            page.locator(F+' input[name=obs_photos]').set_input_files([str(t/'fake.png')])
            page.locator(F+' button[type=submit]').click()
            page.wait_for_function("meta.state.health_observations[0].note.includes('顏色偏深')")
            page.wait_for_function("document.querySelector('#toast')?.textContent.includes('1 張照片未存入')")
            assert page.evaluate('meta.state.media_assets.length')==3
            print('ok   invalid image rejected after the text was saved, with a warning')
            # 5b. vet pack lists and shows the linked photos; album labels them
            page.evaluate("close()")
            page.evaluate("handleAction('vetSummary')")
            txt=page.locator('#care-handoff-text').input_value()
            assert '觀察照片 2 張' in txt,txt
            page.locator('.vet-photos summary').click()
            page.wait_for_function("document.querySelectorAll('[data-vet-photo]').length===2&&[...document.querySelectorAll('[data-vet-photo]')].every(i=>i.src.startsWith('blob:'))")
            assert '偏軟' in page.locator('.vet-photos').inner_text()
            page.evaluate("close();meta.tab='gallery';render()")
            assert page.locator('.gallery-item', has_text='🩺 觀察').count()==2
            linked=page.evaluate(f"meta.state.media_assets.find(m=>m.observation_id==='{oid}').id")
            page.wait_for_function(f"!!meta.photoUrls['{linked}']")
            page.evaluate(f"handleAction('viewPhoto','{linked}')")
            assert '附在健康觀察' in page.locator('.modal').inner_text()
            page.evaluate("close();meta.tab='health';render()")
            print('ok   vet pack shows observation photos; album labels them')
            # 6. H25: withdraw, reload the page, then restore the same observation and photos.
            page.evaluate(f"handleAction('editObservation','{oid}')")
            page.locator('[data-action=observationDelete]').click()
            page.locator('form[data-form=observationDelete] button[type=submit]').click()
            page.wait_for_function("observationRows().length===0")
            assert page.evaluate(f"meta.state.media_assets.filter(m=>m.observation_id==='{oid}').length")==2
            assert page.evaluate('galleryAssets().length')==3
            page.reload()
            page.locator('.tabbar [data-tab=health]').click()
            page.get_by_text('已撤回的觀察（1 筆）', exact=True).click()
            page.locator(f'[data-action=observationRestore][data-id="{oid}"]').click()
            page.wait_for_function(f"observationRows().some(r=>r.id==='{oid}')")
            assert page.evaluate(f"observationPhotos(observationRows()[0]).filter(m=>m.observation_id==='{oid}').length")==2
            assert page.evaluate("Promise.all(observationPhotos(observationRows()[0]).map(m=>idbGet(m.id))).then(b=>b.every(Boolean))")
            print('ok   H25 withdrawal and restore survive reload; original observation and photo bytes are preserved')
            # 6b. undo a new observation with a photo: the photo stays in the album and the toast says so
            page.evaluate("handleAction('observation','stool')")
            page.locator(F+' input[name=status][value=formed]').check()
            page.locator(F+' input[name=obs_photos]').set_input_files([str(t/'d.png')])
            page.locator(F+' button[type=submit]').click()
            page.wait_for_function("meta.state.health_observations.length===2&&meta.state.media_assets.length===4")
            page.evaluate("handleAction('observationUndo')")
            page.wait_for_function("meta.state.health_observations.length===1")
            page.wait_for_function("document.querySelector('#toast')?.textContent.includes('1 張照片仍保留在相簿')")
            assert page.evaluate("meta.state.media_assets.length===4&&meta.state.media_assets.filter(m=>m.observation_id).length===2")
            print('ok   undo keeps the photo in the album and says so')
            # 7. backup validation: a photo linked to another pet's observation is refused
            res=page.evaluate("""async()=>{const enc=new TextEncoder();
              const tables={pets:[{id:'p1',name:'狗',species:'dog',joined_on:'2025-01-01'},{id:'p2',name:'貓',species:'cat',joined_on:'2025-01-01'}],diary_entries:[],health_records:[],medications:[],medication_logs:[],fund_transactions:[],walk_sessions:[],care_routines:[],
               health_observations:[{id:'o1',pet_id:'p2',kind:'stool',status:'soft',occurred_at:'2026-10-01T01:00:00.000Z',occurred_on:'2026-10-01',utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:'',note:'',revision:1}],
               media_assets:[{id:'m1',pet_id:'p1',diary_id:null,observation_id:'o1',object_path:'local:m1',mime_type:'image/png',size_bytes:10,created_at:'2026-10-01T00:00:00Z'}]};
              const m={schema:'pawdays-v2-full-backup',version:4,created_at:'2026-10-29T00:00:00Z',mode:'guest',tables,photos:[{id:'m1',path:'photos/m1.png',mime_type:'image/png',size_bytes:10}]};
              const blob=window.PawDaysBackup.zip([{name:'records.json',data:enc.encode(JSON.stringify(m))}]);
              try{inspectGuestArchive(window.PawDaysBackup.readZip(new Uint8Array(await blob.arrayBuffer())));return 'accepted'}catch(e){return String(e.message)}}""")
            assert '所屬觀察' in res,res
            print('ok   backup with a cross-pet observation photo link is refused')
            # 8. cloud mode: no picker, savePhoto with a link refuses
            page.evaluate("meta.mode='cloud';meta.user={id:'u1'};meta.observationSchema=true")
            assert page.evaluate("observationPhotoFields(null)")==''
            meta_ok=page.evaluate("savePhoto(new File([new Uint8Array([137,80,78,71,13,10,26,10])],'a.png',{type:'image/png'}),null,'x',{observation_id:'o'}).then(()=>'saved',e=>e.message)")
            assert meta_ok!='saved',meta_ok
            print('ok   cloud mode hides the picker')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
print('PASS observation photos: attach/limit/detach/withdraw/restore keep album photos, backup links validated, cloud hidden')

# CC2 record relationships use existing private local photo storage.
from fixtures.record_photo_cases import run_record_photo_cases
with sync_playwright() as pw:
    run_record_photo_cases(pw, ROOT)

# R07 owner-transcribed laboratory reports remain in the health flow.
from fixtures.lab_reports_cases import run_lab_reports_cases
from fixtures.lab_reports_backup_cases import run_lab_reports_backup_cases, run_lab_reports_module_cases
with sync_playwright() as pw:
    run_lab_reports_cases(pw, ROOT)
    run_lab_reports_backup_cases(pw, ROOT)
    run_lab_reports_module_cases(pw, ROOT)
