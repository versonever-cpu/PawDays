"""R07: actual owner transcription controls, local writes, PDFs and genuine file downloads."""
import base64,csv,hashlib,io,json,os
from pathlib import Path
from playwright.sync_api import expect,sync_playwright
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

def run_lab_reports_cases(pw,root):
    root=Path(root)
    with document_test_page(pw,root) as (p,site):
        served_hash=hashlib.sha256((site/'app.js').read_bytes()).hexdigest()
        assert 'PawDaysLabReportsUI.install()' in (site/'app.js').read_text()
        print('START R07 '+os.environ.get('PAWDAYS_BROWSER','chromium')+' app='+served_hash,flush=True)
        origin=p.url.split('index.html')[0]
        p.context.unroute_all()
        p.context.route('**/*',lambda route:route.continue_() if route.request.url.startswith((origin,'blob:'+origin)) else route.abort())
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed_tracking(p)
        p.evaluate("""async()=>{
          meta.state.pets[0].profile_details={...meta.state.pets[0].profile_details,keep_r07:{zero:0,flag:false,note:'FAKE original profile'}};
          const pdf=new TextEncoder().encode('%PDF-1.4\\n1 0 obj<</Type/Catalog>>endobj\\n%%EOF');
          saveDocs([{id:'lr-pdf',pet_id:'wb-a',title:'FAKE original PDF',category:'checkup',doc_date:'2026-11-10',file_name:'fake.pdf',mime_type:'application/pdf',size_bytes:pdf.length,note:'PRIVATE PDF NOTE',created_at:'2026-11-10T00:00:00.000Z'}, {id:'lr-foreign',pet_id:'wb-b',title:'FOREIGN PRIVATE PDF',category:'checkup',doc_date:'2026-11-10',file_name:'foreign.pdf',mime_type:'application/pdf',size_bytes:pdf.length,note:'FOREIGN PRIVATE',created_at:'2026-11-10T00:00:00.000Z'}]);
          await docPutMany([{id:'lr-pdf',mime:'application/pdf',bytes:pdf},{id:'lr-foreign',mime:'application/pdf',bytes:pdf}]);
          meta.currentPet='wb-a';meta.tab='health';localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');saveGuest();render();
          window.__lrOps=[];for(const type of ['click','input','change'])document.addEventListener(type,e=>{const n=e.target.closest('[data-lr-field],[data-lr-action],[data-lr-check],[data-lr-download]');if(n)__lrOps.push({type,field:n.dataset.lrField||'',action:n.dataset.lrAction||'',check:n.dataset.lrCheck||'',download:n.hasAttribute('data-lr-download')});},true);
          window.__lrOriginal=JSON.stringify([meta.state.health_records,meta.state.health_observations,meta.state.medications,meta.state.fund_transactions]);
        }""")
        pane=p.locator('[data-lab-reports]')
        def action(key):return pane.locator(f'[data-lr-action="{key}"]')
        def f(key):return pane.locator(f'[data-lr-field="{key}"]')
        def click(key):
            details_for(action(key));action(key).click()
        def open_tool():
            p.evaluate('close()');p.locator('#screen [data-cl-tools=top] [data-action=labReportsOpen]').click();expect(pane).to_be_visible()
        def saved():expect(pane.locator('[data-lr-status]')).to_contain_text('Saved on this device')
        def current_doc():return p.evaluate('currentPet().profile_details.lab_reports')
        def rows():return pane.locator('[data-lr-row]').evaluate_all('ns=>ns.map(n=>n.dataset.lrRow)')
        def row_field(key,stem):return f(stem+'-'+key)
        def details_for(control):
            for detail in control.locator("xpath=ancestor::details").all():
                if detail.get_attribute("open") is None:detail.locator(":scope > summary").click()
        def view_report(report_id):
            click('list');pane.locator(f'[data-lr-action=view][data-lr-id="{report_id}"]').click()
        def check_english():
            bad=pane.evaluate("""n=>{const bad=[],w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT);while(w.nextNode()){const t=w.currentNode,e=t.parentElement;if(e&&!e.closest('[data-no-translate],script,style')&&e.getClientRects().length&&/[㐀-鿿]/.test(t.textContent))bad.push(t.textContent)}return bad}""")
            assert not bad,bad
        open_tool();assert p.locator('#screen [data-action=labReportsOpen]').count()==1
        assert p.locator('#screen [data-cl-tools=top] .cl-tools > [data-action=labReportsOpen].cl-tile[data-cl-tile]').count()==1
        click('new');assert len(rows())==1;click('add');expect(pane.locator('[data-lr-error]')).to_contain_text('parameter name')
        click('save');expect(pane.locator('[data-lr-error]')).not_to_be_empty()
        for key,value in [('title','=FAKE Alpha panel'),('lab','FAKE Alpha Lab'),('when','2026-11-10T09:30'),('private-note','PRIVATE REPORT NOTE')]:f(key).fill(value)
        source=f('source');details_for(source);assert source.locator('option[value=lr-foreign]').count()==0;source.select_option('lr-pdf')
        row_field(rows()[0],'custom').fill('Glucose');click('save');expect(pane.locator('[data-lr-error]')).to_contain_text('manually')
        pane.locator('[data-lr-check=manual]').check();click('original');expect(pane.locator('[data-lr-download]')).to_be_visible()
        pdf_bytes=pane.locator('[data-lr-download]').evaluate('async n=>Array.from(new Uint8Array(await(await fetch(n.href)).arrayBuffer()))');assert bytes(pdf_bytes).startswith(b'%PDF-1.4')
        with p.expect_popup() as opened:pane.locator('[data-lr-download]').click()
        opened.value.close();f('title').fill('=FAKE Alpha panel');expect(pane.locator('[data-lr-download]')).to_have_count(0)
        first=rows()[0];row_field(first,'custom').fill('Glucose');row_field(first,'status').select_option('numeric');row_field(first,'decimal').fill('1e3');click('add');expect(pane.locator('[data-lr-error]')).to_contain_text('decimal')
        row_field(first,'decimal').fill('0.00')
        for qualifier in ['<','≤','=','≥','>','=']:row_field(first,'qualifier').select_option(qualifier)
        for stem,text in [('unit','mmol/L'),('reference','Printed 0–10, transcribed only'),('note','PRIVATE ZERO NOTE')]:details_for(row_field(first,stem));row_field(first,stem).fill(text)
        fixture_rows=[('Creatinine','numeric','12.5000','≤','mg/dL'),('原文參數','qualitative','未檢出，原文 <keep>','',''),('Not tested item','not_tested','','',''),('Not provided item','not_provided','','',''),('No sample item','unable_to_sample','','','')]
        for name,status,text,qualifier,unit in fixture_rows:
            click('add');key=rows()[-1];row_field(key,'custom').fill(name);row_field(key,'status').select_option(status)
            if status=='numeric':row_field(key,'decimal').fill(text);row_field(key,'qualifier').select_option(qualifier)
            if status=='qualitative':row_field(key,'text').fill(text)
            details_for(row_field(key,'unit'));row_field(key,'unit').fill(unit)
        click('add');extra_row=rows()[-1];pane.locator(f'[data-lr-action=remove-ask][data-lr-id="{extra_row}"]').click();click('cancel');assert len(rows())==7
        pane.locator(f'[data-lr-action=remove-ask][data-lr-id="{extra_row}"]').click();click('remove-confirm');assert len(rows())==6
        # Real storage quota failure rolls the whole profile back; the retry keeps operation/report IDs.
        p.evaluate("""()=>{window.__lrWrite=write;window.__lrAttempts=[];write=function(...args){if(args[1]?.profile_details?.lab_reports)__lrAttempts.push(JSON.stringify(args[1].profile_details.lab_reports));return __lrWrite.apply(this,args)};window.__lrSet=Storage.prototype.setItem;window.__lrFail=true;Storage.prototype.setItem=function(k,v){if(k===STORE_KEY&&__lrFail)throw new DOMException('FAKE quota','QuotaExceededError');return __lrSet.call(this,k,v)}}""")
        click('save');expect(pane.locator('[data-lr-error]')).not_to_be_empty();assert p.evaluate("!Object.hasOwn(currentPet().profile_details,'lab_reports')")
        expect(f('title')).to_have_value('=FAKE Alpha panel');p.evaluate('__lrFail=false');click('save');saved()
        attempts=p.evaluate('__lrAttempts');a0=json.loads(attempts[-2]);a1=json.loads(attempts[-1]);assert a0['reports'][0]['id']==a1['reports'][0]['id'];assert [x['op_id'] for x in a0['receipts']]==[x['op_id'] for x in a1['receipts']]
        p.evaluate('()=>{Storage.prototype.setItem=__lrSet;write=__lrWrite}');doc=current_doc();report_a=doc['reports'][0]['id'];content_a=doc['reports'][0]['versions'][0]['content'];glucose=content_a['results'][0]['parameter_id'];assert content_a['utc_offset_minutes']==480
        assert content_a['results'][0]['decimal']=='0.00' and content_a['results'][1]['qualifier']=='≤';assert content_a['results'][2]['text']=='未檢出，原文 <keep>';assert [r['status'] for r in content_a['results'][3:]]==['not_tested','not_provided','unable_to_sample']
        assert p.evaluate('currentPet().profile_details.keep_r07')=={'zero':0,'flag':False,'note':'FAKE original profile'}
        # Genuine JSON/CSV downloads contain only explicitly selected rows and privacy sections.
        details_for(action('prepare'));click('prepare');expect(pane.locator('[data-lr-error]')).to_contain_text('explicit')
        zero_id=content_a['results'][0]['id'];pane.locator(f'[data-lr-check="share-{zero_id}"]').check();click('prepare')
        with p.expect_download() as task:pane.locator('[data-lr-download][download$=".json"]').click()
        selected=json.loads(Path(task.value.path()).read_bytes());assert len(selected['results'])==1 and selected['results'][0]['decimal']=='0.00';assert 'private_note' not in selected and 'source' not in selected and 'note' not in selected['results'][0]
        with p.expect_download() as task:pane.locator('[data-lr-download][download$=".csv"]').click()
        csv_text=Path(task.value.path()).read_text('utf-8-sig');parsed=list(csv.DictReader(io.StringIO(csv_text)));assert parsed[0]['qualifier']=='=' and parsed[0]['decimal_as_printed']=='0.00';assert parsed[0]['title'].startswith("'=FAKE")
        old_url=pane.locator('[data-lr-download]').first.get_attribute('href');pane.locator('[data-lr-check=notes]').check();expect(pane.locator('[data-lr-download]')).to_have_count(0)
        assert p.evaluate("async u=>{try{await fetch(u);return false}catch{return true}}",old_url)
        pane.locator('[data-lr-check=source-share]').check();click('prepare')
        with p.expect_download() as task:pane.locator('[data-lr-download][download$=".json"]').click()
        included=json.loads(Path(task.value.path()).read_bytes());assert included['private_note']=='PRIVATE REPORT NOTE';assert included['results'][0]['note']=='PRIVATE ZERO NOTE';assert included['source']['id']=='lr-pdf';assert 'PRIVATE PDF NOTE' not in json.dumps(included)
        # Rename/deactivate/reactivate a stable catalog entry; original report labels remain readable.
        click('list');click('catalog');pane.locator(f'[data-lr-action=parameter-edit][data-lr-id="{glucose}"]').click();f('catalog-name').fill('Glucose renamed');click('parameter-save');saved()
        pane.locator('[data-lr-check=catalog-active]').uncheck();click('parameter-save');saved();pane.locator('[data-lr-check=catalog-active]').check();click('parameter-save');saved()
        click('parameter-new');f('catalog-name').fill('Unused catalog entry');click('parameter-save');saved();click('list');pane.locator(f'[data-lr-action=view][data-lr-id="{report_a}"]').click();click('edit');first=rows()[0]
        assert row_field(first,'parameter').locator('option:checked').inner_text().startswith('Glucose (original'), row_field(first,'parameter').evaluate('n=>({selected:n.value,text:n.selectedOptions[0]?.textContent,html:n.outerHTML})')
        row_field(first,'decimal').fill('1e3');click('save');expect(pane.locator('[data-lr-error]')).to_contain_text('decimal');assert len(current_doc()['reports'][0]['versions'])==1
        row_field(first,'decimal').fill('-0.00');f('when').fill('2026-11-10T10:15');click('save');saved();assert current_doc()['reports'][0]['versions'][0]['content']==content_a
        f('revision').select_option('1');click('revision');expect(pane).to_contain_text('0.00');f('revision').select_option('2');click('revision')
        details_for(f('template-name'));f('template-name').fill('FAKE structure template')
        p.evaluate("""()=>{window.__lrWrite=write;window.__lrTemplateAttempts=[];write=function(...args){if(args[1]?.profile_details?.lab_reports)__lrTemplateAttempts.push(JSON.stringify(args[1].profile_details.lab_reports));return __lrWrite.apply(this,args)};window.__lrFail=true;Storage.prototype.setItem=function(k,v){if(k===STORE_KEY&&__lrFail)throw new DOMException('FAKE template quota','QuotaExceededError');return __lrSet.call(this,k,v)}}""")
        click('template-save');expect(pane.locator('[data-lr-error]')).not_to_be_empty();assert not current_doc()['templates'];p.evaluate('__lrFail=false');click('template-save');saved()
        ta=p.evaluate('__lrTemplateAttempts');ta0=json.loads(ta[-2]);ta1=json.loads(ta[-1]);assert ta0['templates'][0]['id']==ta1['templates'][0]['id'];assert ta0['receipts'][-1]['op_id']==ta1['receipts'][-1]['op_id'];p.evaluate('()=>{write=__lrWrite;Storage.prototype.setItem=__lrSet}')
        assert all(x['unit']=='' and x['reference']=='' for x in current_doc()['templates'][0]['fields'])
        click('list');f('template').select_option(index=1);click('template-use');assert len(rows())==6
        for key in ['title','lab','when','private-note']:expect(f(key)).to_have_value('')
        for key in rows():expect(row_field(key,'status')).to_have_value('not_provided');expect(row_field(key,'unit')).to_have_value('');expect(row_field(key,'reference')).to_have_value('')
        for key,value in [('title','FAKE Beta panel'),('lab','FAKE Beta Lab'),('when','2026-11-11T10:45')]:f(key).fill(value)
        second_zero=rows()[0];row_field(second_zero,'status').select_option('numeric');row_field(second_zero,'decimal').fill('0.00');details_for(row_field(second_zero,'unit'));row_field(second_zero,'unit').fill('mg/dL');click('save');saved();report_b=current_doc()['reports'][1]['id']
        # All comparison modes use the actual report selection controls, with no arithmetic.
        def compare(expected):
            click('list');details_for(f('left'));f('left').select_option(report_a);f('right').select_option(report_b);f('compare-parameter').select_option(glucose);click('compare');expect(pane.locator('[data-lr-extra]')).to_contain_text(expected)
        compare('Different units')
        for unit,qualifier,expected_text in [('mmol/L','<','Qualified results'),('','=','Units are missing'),('mmol/L','=','Same-unit exact')]:
            pane.locator(f'[data-lr-action=view][data-lr-id="{report_b}"]').last.click();click('edit');key=rows()[0];row_field(key,'qualifier').select_option(qualifier);details_for(row_field(key,'unit'));row_field(key,'unit').fill(unit);click('save');saved();compare(expected_text)
        # New replacement starts empty, requires explicit confirmation and preserves the original.
        pane.locator(f'[data-lr-action=view][data-lr-id="{report_a}"]').last.click();details_for(action('replace-ask'));click('replace-ask');click('cancel');click('replace-ask');click('replace-confirm');assert len(rows())==1
        for key in ['title','lab','when']:expect(f(key)).to_have_value('')
        for key,value in [('title','FAKE replacement panel'),('lab','FAKE Gamma Lab'),('when','2026-11-12T13:00')]:f(key).fill(value)
        replacement_row=rows()[0];row_field(replacement_row,'parameter').select_option(glucose);row_field(replacement_row,'status').select_option('numeric');row_field(replacement_row,'decimal').fill('1.000');row_field(replacement_row,'qualifier').select_option('>');click('save');saved();assert current_doc()['reports'][2]['versions'][0]['content']['replaces_id']==report_a
        pane.locator(f'[data-lr-action=view][data-lr-id="{report_a}"]').click();expect(pane).to_contain_text('=FAKE Alpha panel')
        # Combined date/laboratory/parameter/source/query filters and period history links.
        click('list');details_for(f('from'))
        for key,text in [('from','2026-11-11'),('to','2026-11-11'),('lab-filter','Beta'),('query','Beta panel')]:f(key).fill(text)
        f('parameter-filter').select_option(glucose);f('source-filter').select_option('none');click('filter');expect(pane.locator('[data-lr-count]')).to_have_text('Matching reports: 1');click('reset');expect(pane.locator('[data-lr-count]')).to_have_text('Matching reports: 3')
        details_for(f('source-filter'));f('source-filter').select_option('lr-pdf');click('filter');expect(pane.locator('[data-lr-count]')).to_have_text('Matching reports: 1');click('reset')
        details_for(f('from'));f('from').fill('2026-11-12');f('to').fill('2026-11-10');click('filter');expect(pane.locator('[data-lr-error]')).to_contain_text('Start date');click('reset')
        details_for(f('history-parameter'));f('history-parameter').select_option(glucose);f('history-from').fill('2026-11-10');f('history-to').fill('2026-11-12');click('history');assert pane.locator('[data-lr-extra] [data-lr-action=view]').count()==3
        pane.locator(f'[data-lr-extra] [data-lr-action=view][data-lr-id="{report_a}"]').click();expect(pane).to_contain_text('=FAKE Alpha panel')
        # Original file loss is explicit while immutable transcriptions remain readable.
        p.evaluate("docDeleteMany(['lr-pdf'])");click('original');expect(pane.locator('[data-lr-error]')).to_contain_text('Original PDF missing');assert current_doc()['reports'][0]['versions'][0]['content']==content_a
        p.evaluate("async()=>{const b=new TextEncoder().encode('%PDF-1.4\\nFAKE\\n%%EOF');await docPutMany([{id:'lr-pdf',mime:'application/pdf',bytes:b}])}")
        # English, every theme and actual controls at three widths / 200%.
        click('edit');check_english();p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text())
        themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        for mode,accent,surface in themes:
            p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(x));applyAppearance()}",{'mode':mode,'accent':accent,'surface':surface})
            issues=pane.evaluate("n=>PawDaysControlAudit.inspect({scope:n}).issues.filter(i=>i.kind!=='possible-duplicate-action')");assert not issues,(mode,accent,surface,issues)
        for width in [320,390,430]:p.set_viewport_size({'width':width,'height':844});assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        p.set_viewport_size({'width':390,'height':844});p.add_style_tag(content='[data-lab-reports]{font-size:200%}');assert p.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        p.add_style_tag(content='[data-lab-reports]{font-size:100%}')
        evidence=os.environ.get('PAWDAYS_EVIDENCE_DIR');browser=os.environ.get('PAWDAYS_BROWSER','chromium')
        if evidence:
            out=Path(evidence);out.mkdir(parents=True,exist_ok=True);p.screenshot(path=str(out/f'r07-{browser}-editor-dark.png'),full_page=True)
        click('list');details_for(f('query'));f('query').fill('changed only a filter');click('new');f('title').fill('Unsaved FAKE draft');p.locator('.modal [data-action=close]').click();click('keep');expect(f('title')).to_have_value('Unsaved FAKE draft');p.locator('.modal [data-action=close]').click();click('discard');expect(pane).to_have_count(0)
        p.evaluate("()=>{meta.mode='guest';meta.user=null;meta.currentPet='wb-a';render()}");open_tool();p.evaluate("()=>{currentPet().profile_details.external_r07_change='FAKE retained'}");click('new');expect(pane.locator('[data-lr-error]')).to_contain_text('source changed');p.evaluate('close()');open_tool();click('new');f('title').fill('Temporary view');p.evaluate("modal('Other view','<p>FAKE new view</p>')");expect(pane).to_have_count(0)
        assert p.evaluate('JSON.stringify([meta.state.health_records,meta.state.health_observations,meta.state.medications,meta.state.fund_transactions])')==p.evaluate('__lrOriginal')
        if evidence:
            for mode in ['light','dark']:
                p.evaluate("x=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:x,accent:'forest',surface:'soft'}));applyAppearance();close()}",mode)
                for pet in ['wb-a','wb-b']:
                    p.evaluate('id=>{meta.currentPet=id;render()}',pet)
                    for tab in ['home','diary','health','walk','fund']:
                        pd_nav(p,tab);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.screenshot(path=str(out/f'r07-{browser}-{pet}-{mode}-{tab}.png'),full_page=True)
            (out/f'r07-{browser}-controls.json').write_text(json.dumps(p.evaluate('__lrOps'),ensure_ascii=False,indent=2));(out/f'r07-{browser}-app.sha256').write_text(served_hash+'\n')
        assert not errors,errors
        operations=p.evaluate('__lrOps');assert len([x for x in operations if x['type']=='click'])>65
        print('PASS R07 UI '+browser+': fifteen capabilities, exact qualifier/zero/missing results, source PDFs, local rollback/fixed retries, immutable revisions/replacements/templates, catalog, comparison/history/filters, genuine private CSV/JSON, isolation, English and 20 themes. actual control events='+str(len(operations))+' app='+served_hash,flush=True)

if __name__=='__main__':
    with sync_playwright() as pw:run_lab_reports_cases(pw,Path(__file__).resolve().parents[2])
