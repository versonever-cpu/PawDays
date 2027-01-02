"""R07: genuine guest ZIP/file-picker recovery and preflight ownership rejection."""
import base64
from pathlib import Path
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()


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
          currentPet().profile_details.lab_reports=state;localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');saveGuest();render();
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
            assert target.evaluate("async()=>Array.from(new Uint8Array(await (await docGet('labzip-pdf-a')).arrayBuffer()))") == page.evaluate('__labzipPdf')
            target.reload(wait_until='domcontentloaded')
            assert target.evaluate("JSON.stringify(meta.state.pets.find(p=>p.id==='labzip-a').profile_details.lab_reports)") == actual
            assert target.evaluate("!meta.state.pets.find(p=>p.id==='labzip-b').profile_details?.lab_reports")
        finally:
            context.close()
        assert not errors, errors
        print('PASS R07 real full ZIP download/file-picker restore/reload, exact qualifier/decimal/raw text/PDF bytes, six ownership/schema/legacy cases and no preflight writes', flush=True)


def run_lab_reports_module_cases(pw, root):
    """Use the actual module entry; never expose app lexical bindings on window."""
    with document_test_page(pw, root) as (page, site):
        store_key = page.evaluate('STORE_KEY')
        (Path(site) / 'index.html').write_text((Path(root) / 'index.html').read_text())
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.reload(wait_until='domcontentloaded')
        page.wait_for_selector('[data-action=addPet]')
        assert page.evaluate('typeof meta') == 'undefined'
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('FAKE module 毛孩')
        page.locator('form[data-form=pet] button[type=submit]').click()
        page.locator('.tabbar [data-tab=health]').click()
        page.locator('[data-cl-tools=top] [data-action=labReportsOpen]').click()
        pane = page.locator('[data-lab-reports]')
        expect(pane).to_be_visible()
        pane.locator('[data-lr-action=new]').click()
        pane.locator('[data-lr-field=title]').fill('FAKE module report 原文')
        pane.locator('[data-lr-field=lab]').fill('FAKE module lab')
        pane.locator('[data-lr-field=when]').fill('2026-11-05T12:00')
        row = pane.locator('[data-lr-row]').first.get_attribute('data-lr-row')
        pane.locator(f'[data-lr-field="custom-{row}"]').fill('FAKE glucose 原文')
        pane.locator(f'[data-lr-field="status-{row}"]').select_option('numeric')
        pane.locator(f'[data-lr-field="decimal-{row}"]').fill('0.00')
        pane.locator('[data-lr-action=save]').click()
        expect(pane.locator('[data-lr-status]')).not_to_be_empty()
        page.reload(wait_until='domcontentloaded')
        page.locator('.tabbar [data-tab=health]').click()
        page.locator('[data-cl-tools=top] [data-action=labReportsOpen]').click()
        expect(pane).to_contain_text('FAKE module report 原文')
        page.locator('.modal [data-action=close]').click()
        page.locator('.tabbar [data-tab=home]').click()
        page.locator('[data-action=pets]').first.click()
        page.locator('[data-action=addPet]').click()
        page.locator('form[data-form=pet] [name=name]').fill('FAKE second module pet')
        page.locator('form[data-form=pet] button[type=submit]').click()
        state = page.evaluate('key=>JSON.parse(localStorage.getItem(key)).state', store_key)
        pet_a = next(p for p in state['pets'] if p['name'] == 'FAKE module 毛孩')
        pet_b = next(p for p in state['pets'] if p['name'] == 'FAKE second module pet')
        for pet, expected_reports in [(pet_a, 1), (pet_b, 0), (pet_a, 1)]:
            page.locator('.tabbar [data-tab=home]').click()
            page.locator('[data-action=pets]').first.click()
            page.locator(f'[data-action=choosePet][data-id="{pet["id"]}"]').click()
            for tab in ['home', 'diary', 'health', 'walk', 'fund']:
                pd_nav(page,tab)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            page.locator('.tabbar [data-tab=health]').click()
            page.locator('[data-cl-tools=top] [data-action=labReportsOpen]').click()
            expect(pane.locator('[data-lr-count]')).to_contain_text(str(expected_reports))
            if expected_reports:
                expect(pane).to_contain_text('FAKE module report 原文')
            else:
                expect(pane).not_to_contain_text('FAKE module report 原文')
            page.locator('.modal [data-action=close]').click()
        after = page.evaluate('key=>JSON.parse(localStorage.getItem(key)).state', store_key)
        assert next(p for p in after['pets'] if p['id'] == pet_a['id'])['profile_details']['lab_reports'] == pet_a['profile_details']['lab_reports']
        assert not next(p for p in after['pets'] if p['id'] == pet_b['id']).get('profile_details', {}).get('lab_reports')
        assert page.evaluate('typeof meta') == 'undefined'
        assert not errors, errors
        print('PASS R07 actual module: health entry, fake pet/report fields, save/reload/read and genuine two-pet switching across five tabs without global app bindings', flush=True)
