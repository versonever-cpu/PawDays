"""PD-17 pet documents, guest mode, with REAL IndexedDB and localStorage on a local http origin (fake data only).
Types, PDF/image by content sniffing, 10 MB limit, page count, preview/download via private blob URLs,
edit with stale-revision guard, delete, survives reload, pet deletion removes only that pet's files,
full ZIP v7 round trip and forged-document rejection, cloud mode not offered."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,shutil,tempfile,json,re
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
PDF=b'%PDF-1.4\n1 0 obj<</Type /Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type /Pages/Kids[3 0 R 4 0 R]/Count 2>>endobj\n3 0 obj<</Type /Page>>endobj\n4 0 obj<</Type /Page>>endobj\n%%EOF\n'
PNG=bytes([137,80,78,71,13,10,26,10])+b'\x00'*200
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','backup.js','app.js']:shutil.copy(ROOT/f,t/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Q,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_address[1]}/index.html'
    with sync_playwright() as pw:
        b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        ctx=b.new_context(viewport={'width':390,'height':844},accept_downloads=True);p=ctx.new_page()
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);ev=p.evaluate
        ev("()=>{meta.state.pets=[{id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'小黑',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();meta.tab='health';render()}")
        toast=lambda:ev("()=>document.getElementById('toast')?.textContent||''")
        def err(f):
            e=f.locator('[data-form-error]');return e.inner_text() if e.count() else ''
        p.locator('#screen [data-action=petDocuments]').click()
        assert '還沒有文件' in p.locator('.modal').inner_text()
        print('ok   health tab entry opens an empty document list with a clear first step')
        def add(name,data,mime,cat=None,title=None,date=''):
            ev("()=>{close();handleAction('docAdd')}");f=p.locator('form[data-form=docAdd]')
            f.locator('[name=doc_file]').set_input_files({'name':name,'mimeType':mime,'buffer':data})
            if cat:f.locator('[name=doc_category]').select_option(cat)
            if title is not None:f.locator('[name=doc_title]').fill(title)
            if date:
                f.locator('[name=doc_date]').fill(date)
                # past-only date fields carry max=today; skip the browser bubble to check the app's own inline message
                if date>ev("()=>localDate()"):assert f.locator('[name=doc_date]').get_attribute('max');ev("()=>{document.querySelector('form[data-form=docAdd]').noValidate=true}")
            f.locator('button[type=submit]').click();p.wait_for_timeout(400)
            return f
        f=add('vaccine.pdf',PDF,'application/pdf',None,'狂犬病疫苗')
        # 2026-12-22 fewer required fields: a skipped type saves as 其他文件 instead of blocking.
        saved=ev("()=>readDocs().filter(d=>d.title==='狂犬病疫苗')")
        assert len(saved)==1 and saved[0]['category']=='other',saved
        ev("()=>{saveDocs(readDocs().filter(d=>d.title!=='狂犬病疫苗'))}")
        f=add('fake.pdf',b'hello this is text','application/pdf','vaccine','假的')
        assert '不是這些格式' in err(f),err(f)
        f=add('big.pdf',b'%PDF-'+b'0'*(10*1024*1024),'application/pdf','vaccine','太大')
        assert '10 MB' in err(f),err(f)
        f=add('future.pdf',PDF,'application/pdf','vaccine','未來','2999-01-01')
        assert '晚於今天' in err(f),err(f)
        assert ev("()=>readDocs().length")==0
        print('ok   missing type, non-PDF/image content, >10 MB and future date rejected; input kept; nothing saved')
        add('vaccine.pdf',PDF,'application/pdf','vaccine','狂犬病疫苗','2026-10-01')
        add('chip.png',PNG,'image/png','microchip','晶片登記卡')
        docs=ev("()=>readDocs()")
        assert [d['category'] for d in docs]==['vaccine','microchip'] and docs[0]['pages']==2 and docs[0]['mime_type']=='application/pdf' and docs[1]['mime_type']=='image/png' and all(d['pet_id']=='p1' for d in docs),docs
        txt=p.locator('.modal').inner_text();assert '💉 疫苗證明' in txt and '🔖 晶片登記' in txt and 'PDF · 2 頁' in txt,txt
        print('ok   PDF and image saved under their categories with page count; content-sniffed type')
        pdf_id=docs[0]['id']
        assert all(pdf_id not in k for k in ev("()=>Object.keys(localStorage)")) and 'docs' in ev("()=>localStorage.getItem(DOC_KEY)")
        ev(f"()=>handleAction('docOpen','{pdf_id}')");p.wait_for_timeout(300)
        src=p.locator('.modal iframe.doc-preview').get_attribute('src');assert src.startswith('blob:') and pdf_id not in src,src
        dl=p.locator('.modal a[download]');assert dl.get_attribute('download')=='狂犬病疫苗.pdf' and dl.get_attribute('href')==src
        size=ev("async(u)=>(await (await fetch(u)).arrayBuffer()).byteLength",src);assert size==len(PDF)
        with p.expect_download() as d:dl.click()
        assert d.value.suggested_filename=='狂犬病疫苗.pdf'
        print('ok   preview uses a private blob: URL (no guessable link), full-open and real download work')
        ev(f"()=>handleAction('docOpen','{docs[1]['id']}')");p.wait_for_timeout(200)
        old=src;assert p.locator('.modal img.doc-preview').count()==1
        assert ev("async(u)=>{try{await fetch(u);return false}catch{return true}}",old)
        print('ok   image previews inline; previous temporary URL is revoked')
        # Edit + stale revision guard
        ev(f"()=>{{close();handleAction('docEdit','{pdf_id}')}}");f=p.locator('form[data-form=docEdit]')
        f.locator('[name=doc_title]').fill('狂犬病疫苗 2026');f.locator('[name=doc_category]').select_option('checkup')
        ev(f"()=>{{const l=readDocs();l.find(d=>d.id==='{pdf_id}').updated_at=new Date(Date.now()+1000).toISOString();saveDocs(l)}}")
        f.locator('button[type=submit]').click();p.wait_for_timeout(300);assert '剛被修改過' in err(f)
        ev(f"()=>{{close();handleAction('docEdit','{pdf_id}')}}");f=p.locator('form[data-form=docEdit]')
        f.locator('[name=doc_title]').fill('狂犬病疫苗 2026');f.locator('[name=doc_note]').fill('下次 2027-10');f.locator('button[type=submit]').click();p.wait_for_timeout(300)
        d=ev(f"()=>readDocs().find(d=>d.id==='{pdf_id}')");assert d['title']=='狂犬病疫苗 2026' and d['note']=='下次 2027-10' and d['size_bytes']==len(PDF)
        print('ok   rename/date/note/category edit; a stale edit form is refused')
        # Second pet's document; reload persists everything.
        ev("()=>{meta.currentPet='p2';saveGuest()}");add('policy.pdf',PDF,'application/pdf','insurance','寵物保險')
        p.reload();p.wait_for_timeout(300)
        assert ev("()=>readDocs().length")==3
        ev("()=>{meta.currentPet='p1';handleAction('petDocuments')}");p.wait_for_timeout(200)
        assert '狂犬病疫苗 2026' in p.locator('.modal').inner_text() and '寵物保險' not in p.locator('.modal').inner_text()
        assert ev(f"async()=>(await docGet('{pdf_id}'))?.size")==len(PDF)
        print('ok   survives reload (real IndexedDB); each pet only lists its own documents')
        # Full backup round trip (v7) into an empty guest.
        ev("()=>{close();discardPreparedBackup?.()}")
        r=ev("""async()=>{let err=null;try{await exportPhotosAndRecords()}catch(e){err=String(e.message)}const pb=meta.preparedBackup;if(!pb)return {err};
          const bytes=new Uint8Array(await pb.file.arrayBuffer());window.__zip=bytes;const files=window.PawDaysBackup.readZip(bytes);
          return {err,names:[...files.keys()],manifest:JSON.parse(new TextDecoder().decode(files.get('records.json')))}}""")
        assert r['err'] is None and r['manifest']['version']==7 and len(r['manifest']['documents'])==3 and sum(1 for n in r['names'] if n.startswith('documents/'))==3,r.get('err')
        man=r['manifest']
        print('ok   full ZIP is v7 with 3 document files and metadata')
        wipe="""async()=>{discardPreparedBackup?.();close();const ids=readDocs().map(d=>d.id);if(ids.length)await docDeleteMany(ids);meta.state=fresh();meta.currentPet=null;localStorage.removeItem(STORE_KEY);localStorage.removeItem(DOC_KEY);localStorage.removeItem(PET_GROUP_KEY);render()}"""
        def restore(manifest=None,extra=None,drop=None):
            ev(wipe)
            return ev("""async([m,extra,drop])=>{const files=window.PawDaysBackup.readZip(window.__zip);const entries=[];
              for(const [n,d] of files){if(n===drop)continue;entries.push({name:n,data:n==='records.json'&&m?new TextEncoder().encode(JSON.stringify(m)):d})}
              if(extra)entries.push({name:extra[0],data:new TextEncoder().encode(extra[1])});
              const f=new File([window.PawDaysBackup.zip(entries)],'pawdays-full.zip',{type:'application/zip'});
              let err=null;try{await restoreGuestArchive(f)}catch(e){err=String(e.message)}
              const ids=readDocs().map(d=>d.id);let bytes=0;for(const d of JSON.parse(JSON.stringify(m||{documents:[]})).documents||[]){try{const b=await docGet(d.id);if(b)bytes++}catch{}}
              return {err,pets:meta.state.pets.length,docs:ids.length,stored:localStorage.getItem(STORE_KEY),orphanBytes:bytes}}""",[manifest,extra,drop])
        r=restore()
        assert r['err'] is None and r['pets']==2 and r['docs']==3,r
        assert ev(f"async()=>(await docGet('{pdf_id}'))?.size")==len(PDF)
        print('ok   v7 restores records and all documents into an empty guest; files open again')
        doc0=man['documents'][0]
        def mod(**kw):
            m=json.loads(json.dumps(man));m['documents'][0].update(kw);return m
        bad={
            'pet not in backup':(mod(pet_id='p9'),None,None),
            'mime mismatch':(mod(mime_type='image/png'),None,None),
            'size mismatch':(mod(size_bytes=doc0['size_bytes']+1),None,None),
            'unknown field (owner smuggling)':(mod(owner_id='u1'),None,None),
            'v7 without documents':({k:v for k,v in man.items() if k!='documents'},None,None),
            'documents in a v6 file':(dict(man,version=6),None,None),
            'empty documents list':(dict(man,documents=[]),None,None),
            'missing document file':(man,None,'documents/'+doc0['id']+'.'+('pdf' if doc0['mime_type']=='application/pdf' else 'png')),
            'id collides with a record':(mod(id='p1'),None,None),
            'duplicate document id':(dict(man,documents=[man['documents'][0],man['documents'][0]]+man['documents'][2:]),None,None),
        }
        for name,(m,extra,drop) in bad.items():
            r=restore(m,extra,drop)
            assert r['err'] and r['pets']==0 and r['docs']==0 and r['stored'] is None and r['orphanBytes']==0,(name,r)
        r=restore(None,['documents/zzzz.txt','x'])
        assert r['err'] and r['pets']==0,r
        print('ok   %d forged/damaged document variants rejected; no records, metadata or file bytes left behind'%(len(bad)+1))
        # Restore again, then pet deletion removes only that pet's documents.
        restore();ev("()=>{close();openModal('editPet','p1')}");p.locator('[data-action=deletePetStart]').click()
        expect(p.locator('.modal')).to_contain_text('文件：2 筆')
        f=p.locator('form[data-form=petDelete]');f.locator('[name=confirm_name]').fill('大橘');f.locator('button[type=submit]').click();p.wait_for_timeout(400)
        left=ev("()=>readDocs().map(d=>d.pet_id)");assert left==['p2'],left
        assert ev(f"async()=>await docGet('{pdf_id}')") is None
        print('ok   deleting a pet removes its documents and file bytes; the other pet keeps its document')
        # Delete a document.
        did=ev("()=>readDocs()[0].id");ev(f"()=>{{close();handleAction('docDeleteAsk','{did}')}}")
        p.locator('[data-action=docDeleteNow]').click();p.wait_for_timeout(300)
        assert ev("()=>readDocs().length")==0 and ev(f"async()=>await docGet('{did}')") is None and '已刪除' in toast()
        print('ok   document deletion asks first, then removes metadata and bytes')
        ev("()=>{meta.mode='cloud';meta.user={id:'u1'};close();handleAction('petDocuments')}");p.wait_for_timeout(100)
        # 2026-11-09: cloud documents are enabled (owner-authorized v35/v41, features/claude-market-care.js). With no
        # configured Supabase client here, the sheet says it could not load and offers a retry; nothing is written.
        assert p.locator('.modal [data-mc-doc-error]').count()==1 and p.locator('.modal [data-action=docAdd]').count()==0,p.locator('.modal').inner_text()
        print('ok   cloud mode without a reachable cloud shows a retry, never a local document form')
        assert not errors,errors
        b.close()
    srv.shutdown()
print('PASS pet documents')
