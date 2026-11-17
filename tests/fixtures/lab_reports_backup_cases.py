"""R07: genuine guest ZIP/file-picker recovery and preflight ownership rejection."""
import base64
from pathlib import Path
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def run_lab_reports_backup_cases(pw, root):
    with document_test_page(pw, root) as (page, site):
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.evaluate("""async()=>{
          const L=PawDaysLabReports,now='2026-11-05T04:00:00.000Z';
          meta.state=fresh();meta.state.pets=[{id:'labzip-a',name:'假檢驗毛孩 A',species:'cat',joined_on:'2024-01-01',profile_details:{memo:'KEEP RAW 中文'}},{id:'labzip-b',name:'FAKE dog B',species:'dog',joined_on:'2024-01-01'}];
          meta.currentPet='labzip-a';meta.tab='health';
          const bytes=new TextEncoder().encode('%PDF-1.4\\nFAKE owner-transcribed lab report\\n%%EOF');
          const docs=['a','b'].map(k=>({id:'labzip-pdf-'+k,pet_id:'labzip-'+k,category:'checkup',title:'FAKE original '+k,file_name:'original-'+k+'.pdf',mime_type:'application/pdf',size_bytes:bytes.length,doc_date:'2026-11-05',note:'PRIVATE SOURCE NOTE',created_at:now}));
          saveDocs(docs);await docPutMany(docs.map(d=>({id:d.id,mime:d.mime_type,bytes})));
          const ctx={mode:'guest',user_id:null,pet_id:'labzip-a',pets:meta.state.pets,documents:docs};
          let state=L.empty('labzip-a');
          state=L.apply(state,ctx,{op_id:'labzip-param-op',base:0,kind:'parameter',id:'labzip-param',values:{name:'原文 Glucose',active:true}},now);
          state=L.apply(state,ctx,{op_id:'labzip-report-op',base:1,kind:'report',id:'labzip-report',values:{title:'FAKE exact report',lab:'FAKE lab',when:'2026-11-05T12:00',utc_offset_minutes:480,source:L.captureDocument(ctx,'labzip-pdf-a',now),manual_confirmed:true,results:[{id:'labzip-row',parameter_id:'labzip-param',parameter_version:1,parameter_name:'原文 Glucose',status:'numeric',qualifier:'≤',decimal:'000.00',text:'',unit:'mmol/L',reference:'印刷原文 0–10',note:'PRIVATE RESULT NOTE'}],private_note:'PRIVATE REPORT NOTE',replaces_id:''}},now);
          currentPet().profile_details.lab_reports=state;saveGuest();render();
          window.__labzipExpected=JSON.stringify(state);window.__labzipPdf=Array.from(bytes);
        }""")
        page.locator('#account-btn').click()
        page.locator('[data-action=exportFull]').click()
        expect(page.locator('.backup-save-link')).to_be_visible()
        with page.expect_download() as pending:
            page.locator('.backup-save-link').click()
        archive = Path(site) / 'lab-reports-full.zip'
        archive.write_bytes(Path(pending.value.path()).read_bytes())
        raw = base64.b64encode(archive.read_bytes()).decode()
        checks = page.evaluate("""async raw=>{
          const files=PawDaysBackup.readZip(Uint8Array.from(atob(raw),c=>c.charCodeAt(0)));
          const original=JSON.parse(new TextDecoder().decode(files.get('records.json'))),before=JSON.stringify(meta.state),out={};
          inspectGuestArchive(files);out.valid=true;
          function test(name,mutate,accept=false){const m=structuredClone(original);mutate(m);const copy=new Map(files);copy.set('records.json',new TextEncoder().encode(JSON.stringify(m)));try{inspectGuestArchive(copy);out[name]=accept}catch(e){out[name]=!accept&&/lab reports|檢驗報告/.test(e.message)}}
          test('nullRejected',m=>m.tables.pets[0].profile_details.lab_reports=null);
          test('wrongProfileRejected',m=>m.tables.pets[0].profile_details.lab_reports.pet_id='labzip-b');
          test('foreignPdfRejected',m=>m.tables.pets[0].profile_details.lab_reports.reports[0].versions[0].content.source.id='labzip-pdf-b');
          test('zeroMalformedRejected',m=>m.tables.pets[0].profile_details.lab_reports.reports[0].versions[0].content.results[0].decimal=0);
          test('legacyAbsentAccepted',m=>delete m.tables.pets[0].profile_details.lab_reports,true);
          // A genuinely deleted PDF keeps the historical snapshot; it must not bind to another pet's file.
          const gone=structuredClone(original),f=new Map(files);gone.documents=gone.documents.filter(d=>d.id!=='labzip-pdf-a');f.delete('documents/labzip-pdf-a.pdf');f.set('records.json',new TextEncoder().encode(JSON.stringify(gone)));try{inspectGuestArchive(f);out.missingHistoricalAccepted=true}catch{out.missingHistoricalAccepted=false}
          out.noWrites=JSON.stringify(meta.state)===before;return out;
        }""", raw)
        assert all(checks.values()), checks
        context = page.context.browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei', service_workers='block')
        try:
            target = context.new_page()
            target.on('pageerror', lambda e: errors.append(str(e)))
            target.goto(page.url, wait_until='domcontentloaded')
            target.wait_for_selector('[data-action=addPet]')
            target.evaluate("openModal('restoreGuest')")
            form = target.locator('form[data-form=restoreGuest]')
            form.locator('[name=archive]').set_input_files(str(archive))
            form.locator('[name=accept]').check()
            form.locator('button[type=submit]').click()
            expect(form.locator('[data-restore-review]')).to_be_visible()
            form.locator('button[type=submit]').click()
            form.wait_for(state='detached')
            actual = target.evaluate("JSON.stringify(meta.state.pets.find(p=>p.id==='labzip-a').profile_details.lab_reports)")
            assert actual == page.evaluate('__labzipExpected')
            assert target.evaluate("meta.state.pets.find(p=>p.id==='labzip-a').profile_details.memo") == 'KEEP RAW 中文'
            assert target.evaluate("async()=>Array.from((await docGet('labzip-pdf-a')).bytes)") == page.evaluate('__labzipPdf')
            target.reload(wait_until='domcontentloaded')
            assert target.evaluate("JSON.stringify(meta.state.pets.find(p=>p.id==='labzip-a').profile_details.lab_reports)") == actual
            assert target.evaluate("!meta.state.pets.find(p=>p.id==='labzip-b').profile_details?.lab_reports")
        finally:
            context.close()
        assert not errors, errors
        print('PASS R07 real full ZIP download/file-picker restore/reload, exact qualifier/decimal/raw text/PDF bytes, six ownership/schema/legacy cases and no preflight writes', flush=True)
