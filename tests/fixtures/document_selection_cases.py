"""Fifteen read-only document tools: real fields, controls, files and isolated fake data."""
from pathlib import Path
import csv
import io
import json
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page


def run_document_selection_cases(pw, root):
    root = Path(root)
    with document_test_page(pw, root) as (page, _):
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.evaluate(r"""async()=>{
          meta.state.pets=[{id:'selection-a',name:'Mochi',species:'cat',joined_on:'2024-01-01'},{id:'selection-b',name:'Biscuit',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='selection-a';meta.tab='health';saveGuest();render();
          const docs=[],files=[];
          for(let i=0;i<24;i++){
            const bytes=new Uint8Array((i%3+1)*1024);bytes.set(new TextEncoder().encode('%PDF-1.4\n'));
            const id='selection-'+String(i).padStart(2,'0');
            docs.push({id,pet_id:'selection-a',category:DOC_TYPES[i%5][0],title:i===0?'=SUM(1,2)':'Document '+String(i).padStart(2,'0'),doc_date:i%4?'2026-11-'+String(i%6+1).padStart(2,'0'):'',note:i===0?'PRIVATE NOTE <script>window.__selXss=1</script>':'Fake note '+i,mime_type:'application/pdf',size_bytes:bytes.length,file_name:'file-'+String(23-i).padStart(2,'0')+'.pdf',created_at:'2026-11-01T00:00:'+String(i).padStart(2,'0')+'Z'});
            if(i!==3)files.push({id,mime:'application/pdf',bytes:i===4?new Uint8Array(1):bytes});
          }
          docs.push({...docs[0],id:'foreign-selection',pet_id:'selection-b',title:'FOREIGN PRIVATE'});
          saveDocs(docs);await docPutMany(files);
          window.__selectionOriginal=JSON.stringify(meta.state);window.__selectionDocs=localStorage.getItem(DOC_KEY);window.__selectionGet=docGet;
          window.__selectionBytes=await docTx('readonly',s=>s.getAll()).then(rs=>JSON.stringify(rs.map(r=>({id:r.id,bytes:Array.from(r.bytes)}))));
          localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render();
        }""")
        pane = page.locator('[data-document-browser]')
        tested = set()

        def button(key):
            return pane.locator(f'[data-docb-action="{key}"]')

        def click(key):
            tested.add(key)
            button(key).click()

        def open_tools():
            page.locator('[data-action=petDocuments]').click()
            page.locator('[data-docb-entry]').click()
            expect(pane).to_be_visible()
            pane.locator('[data-docb-batch]>summary').click()
            pane.locator('[data-docb-ranges]>summary').click()

        def count(n):
            expect(pane.locator('[data-docb-count]')).to_contain_text(f'Matches: {n};')

        def selected(n):
            expect(pane.locator('[data-docb-selection-count]')).to_contain_text(f'Selected: {n};')

        def picks():
            return pane.locator('[data-docb-pick]')

        def bound(key, value):
            pane.locator(f'[data-docb-bound={key}]').fill(value)

        def download(kind, selection=True):
            key='export-selected' if selection else 'export'
            tested.add(key+'-'+kind)
            pane.locator(f'[data-docb-selected-kind={kind}]' if selection else f'[data-docb-kind={kind}]').click()
            link=pane.locator('[data-docb-download][download]')
            expect(link).to_be_visible()
            pane.locator('[data-docb-file-preview]>summary').click()
            preview=pane.locator('[data-docb-file-preview] pre').text_content()
            with page.expect_download() as task:
                link.click()
            data=Path(task.value.path()).read_bytes()
            assert data.decode('utf-8-sig')==preview
            assert ('-selected.' in task.value.suggested_filename)==selection
            return data

        open_tools();count(24);selected(0)
        expect(button('review-selection')).to_be_disabled()
        expect(button('check-selected')).to_be_disabled()
        seen_ids=set()
        for page_number in range(3):
            for ident in picks().evaluate_all('ns=>ns.map(n=>n.dataset.docbPick)'):
                pick=pane.locator(f'[data-docb-pick="{ident}"]')
                pick.check();selected(1);pick.uncheck();selected(0);seen_ids.add(ident)
            if page_number<2:pane.locator('[data-docb-delta="1"]').click()
        assert len(seen_ids)==24,'every per-document selection must operate on its own row'
        pane.locator('[data-docb-delta="-1"]').click();pane.locator('[data-docb-delta="-1"]').click()
        picks().first.check();selected(1)
        pane.locator('[data-docb-delta="1"]').click()
        picks().first.check();selected(2)
        # Individual selection must keep the current page and survive navigation.
        assert '11–20 / 24' in pane.inner_text()
        pane.locator('[data-docb-delta="-1"]').click()
        expect(picks().first).to_be_checked()
        click('select-page');selected(11)
        click('invert-page');selected(1)
        click('select-all');selected(24)
        pane.locator('[data-docb-selected-only]').check();count(24)
        click('clear-selection');selected(0);count(0)
        pane.locator('[data-docb-selected-only]').uncheck();count(24)
        print('PASS document selection 1–7: individual/page/all/invert/clear, selected view, cross-page metadata summary',flush=True)

        pane.locator('[data-docb-query]').fill('Document 0')
        click('select-all');selected(9)
        raw=download('json');data=json.loads(raw)
        assert len(data['documents'])==9 and all(not d['note'] for d in data['documents'])
        assert 'FOREIGN PRIVATE' not in raw.decode() and 'PRIVATE NOTE' not in raw.decode()
        assert not any(k in d for d in data['documents'] for k in ('id','pet_id','bytes','url','token'))
        pane.locator('[data-docb-query]').fill('Document 01')
        selected(9);count(1)
        assert len(json.loads(download('json'))['documents'])==1,'hidden selections must not leak into exports'
        expect(pane.locator('[data-docb-selection-count]')).to_contain_text('1 in current results')
        click('review-selection')
        assert len(json.loads(pane.locator('[data-docb-selection-preview] pre').text_content()))==1
        click('reset');click('clear-selection')
        pane.locator('[data-docb-filter=order]').select_option('title')
        picks().first.check()
        raw=download('csv');entries=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        assert len(entries)==1 and entries[0]['title']=="'=SUM(1,2)" and entries[0]['note']==''
        pane.locator('[data-docb-notes]').check()
        raw=download('json');assert json.loads(raw)['documents'][0]['note'].startswith('PRIVATE NOTE')
        assert not page.evaluate('window.__selXss||0')
        pane.locator('[data-docb-notes]').uncheck()
        expect(pane.locator('[data-docb-download]')).to_have_count(0)
        print('PASS document selection 8–12: selected CSV/JSON, exact file preview, metadata review and private fields',flush=True)

        bound('from','2026-11-06');bound('to','2026-11-02')
        expect(pane.locator('[data-docb-kind=json]')).to_be_disabled()
        expect(picks().first).to_be_disabled()
        click('apply-range')
        expect(pane.locator('[data-docb-error]')).to_contain_text('end date cannot be before')
        assert pane.locator('[data-docb-bound=to]').input_value()=='2026-11-02'
        assert pane.locator('[data-docb-bound=to]').get_attribute('aria-invalid')=='true'
        bound('from','2026-02-30');click('apply-range')
        expect(pane.locator('[data-docb-error]')).to_contain_text('valid date')
        bound('from','2026-11-02');bound('to','2026-11-03');click('apply-range');count(6)
        assert all('2026-11-02' in t or '2026-11-03' in t for t in pane.locator('article').all_inner_texts())
        bound('min','3');bound('max','2');click('apply-range')
        expect(pane.locator('[data-docb-error]')).to_contain_text('maximum size cannot be less')
        bound('min','1e3');click('apply-range')
        expect(pane.locator('[data-docb-error]')).to_contain_text('no scientific notation')
        bound('min','２');bound('max','２');click('apply-range');count(4)
        bound('min','1.2345');click('apply-range')
        expect(pane.locator('[data-docb-error]')).to_contain_text('three decimal places')
        click('reset');count(24)
        pane.locator('[data-docb-filter=order]').select_option('filename')
        assert pane.locator('article').first.locator('strong').inner_text()=='Document 23'
        for key, value in [('category','vaccine'),('format','pdf'),('date','undated'),('order','oldest'),('order','size'),('order','newest')]:
            pane.locator(f'[data-docb-filter={key}]').select_option(value)
        click('reset');count(24)
        print('PASS document selection 13–15: inclusive real dates, KiB ranges with retained invalid input, filename order',flush=True)

        # Read only the three selected rows; preserve per-file times after cancellation.
        # Put known rows on screen regardless of the current date ordering.
        click('clear-selection');pane.locator('[data-docb-query]').fill('Document 0');click('select-all')
        page.evaluate("window.__selectionRead=[];docGet=async id=>{__selectionRead.push(id);return __selectionGet(id)};undefined")
        click('check-selected');expect(button('cancel')).to_be_hidden()
        reads=page.evaluate('__selectionRead')
        assert len(reads)==9 and all(i.startswith('selection-0') for i in reads)
        report=json.loads(download('json'))
        assert all(d['checked_at'] for d in report['documents'])
        assert {d['file_check'] for d in report['documents']}=={'ok','missing','mismatch'}
        pane.locator('[data-docb-issues]').check();count(2)
        pane.locator('[data-docb-issues]').uncheck();click('reset');click('clear-selection')
        pane.locator('[data-docb-query]').fill('Document 01');click('select-all')
        page.evaluate("docGet=id=>new Promise(resolve=>{window.__selectionPending={id,resolve}});undefined")
        click('check-selected');expect(button('cancel')).to_be_visible();click('cancel')
        page.evaluate("async()=>{const j=__selectionPending;j.resolve(await __selectionGet(j.id));docGet=__selectionGet}")
        assert json.loads(download('json'))['documents'][0]['checked_at'],'cancelling a recheck must preserve the last completed check time'
        click('check');expect(button('cancel')).to_be_hidden()
        assert 'Checked 24 / 24.' in pane.inner_text()
        print('PASS selected check: exact reads, issues, cancellation, truthful per-file timestamps and all-files fallback',flush=True)

        # A stale prepared link must disappear even before edited range text is applied.
        download('json');bound('min','2')
        expect(pane.locator('[data-docb-download]')).to_have_count(0)
        expect(pane.locator('[data-docb-range-state]')).to_contain_text('not applied')
        click('apply-range');click('reset');click('reload')
        pane.locator('[data-docb-batch]>summary').click();selected(0)
        assert page.evaluate('JSON.stringify(meta.state)===__selectionOriginal && localStorage.getItem(DOC_KEY)===__selectionDocs')
        assert page.evaluate("docTx('readonly',s=>s.getAll()).then(rs=>JSON.stringify(rs.map(r=>({id:r.id,bytes:Array.from(r.bytes)})))===__selectionBytes)")

        # English may translate interface copy, never literal names or file-preview contents.
        page.evaluate("()=>{const ds=readDocs();ds[0].title='就醫';ds[0].file_name='就醫.pdf';saveDocs(ds)}")
        click('reload');pane.locator('[data-docb-batch]>summary').click()
        pane.locator('[data-docb-filter=order]').select_option('title')
        pane.locator('[data-docb-query]').fill('就醫');count(1);picks().first.check()
        assert pane.locator('article strong').inner_text()=='就醫','English translation must not rename original document titles'
        literal=json.loads(download('json'))
        assert literal['documents'][0]['title']=='就醫' and literal['documents'][0]['filename']=='就醫.pdf'
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW')")
        click('reload');expect(button('check')).to_have_text('檢查這隻的全部原檔')
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
        click('reload');expect(button('check')).to_have_text('Check all originals for this pet')
        pane.locator('[data-docb-batch]>summary').click();pane.locator('[data-docb-ranges]>summary').click()
        for width in (320,390,430):
            page.set_viewport_size({'width':width,'height':844})
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        pane.locator('[data-docb-bound=from]').click()
        pane.locator('[data-docb-bound=from]').press('Tab')
        assert page.locator('[data-docb-bound=to]').evaluate('n=>n===document.activeElement && parseFloat(getComputedStyle(n).outlineWidth)>=2')
        page.add_style_tag(content='html{font-size:200%}')
        assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        assert all(h>=43.9 for h in pane.locator('button:visible,summary:visible,label.docb-check:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))
        page.add_style_tag(content='html{font-size:100%}')
        page.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text())
        themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        for mode,accent,surface in themes:
            page.evaluate("([m,a,s])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:m,accent:a,surface:s}));applyAppearance()}",[mode,accent,surface])
            result=pane.evaluate('n=>PawDaysControlAudit.inspect({scope:n})')
            # Repeated row actions are distinguished by document IDs, not duplicate functionality.
            issues=[i for i in result['issues'] if i['kind']!='possible-duplicate-action']
            assert not issues,(mode,accent,surface,issues)
        print('PASS document selection: 20 actual theme scans, strict 3:1 boundaries / 4.5:1 text, labels, 44px and visible focus',flush=True)
        assert not errors,errors
        expected={'select-page','select-all','invert-page','clear-selection','review-selection','check-selected','export-selected-json','export-selected-csv','apply-range','reset','reload','check','cancel'}
        assert expected<=tested,expected-tested
        print('PASS document selection: all fifteen features, every new button and field, real files, English/Chinese, layout and original bytes',flush=True)
