"""Local document inventory: synthetic metadata/files, real IndexedDB and downloads."""
from contextlib import contextmanager
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import csv
import io
import json
import os
import shutil
import tempfile
from playwright.sync_api import expect
from fixtures.voice_studio_cases import Quiet


@contextmanager
def document_test_page(pw, root, zone='Asia/Taipei'):
    root=Path(root)
    with tempfile.TemporaryDirectory() as td:
        site=Path(td)
        for name in ['app.js','backup.js','style.css','sw.js','offline-queue.js','manifest.webmanifest']:
            shutil.copy(root/name,site/name)
        shutil.copytree(root/'icons',site/'icons')
        (site/'index.html').write_text((root/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=td))
        Thread(target=server.serve_forever,daemon=True).start()
        origin=f'http://127.0.0.1:{server.server_port}/'
        browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
        context=browser.new_context(viewport={'width':390,'height':844},timezone_id=zone,service_workers='block',accept_downloads=True)
        context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
        page=context.new_page()
        page.clock.set_fixed_time('2026-11-06T12:00:00+08:00')
        try:
            page.goto(origin,wait_until='domcontentloaded')
            page.wait_for_selector('[data-action=addPet]')
            yield page,site
        finally:
            context.close();browser.close();server.shutdown();server.server_close()


def run_document_browser_cases(pw, root):
    root=Path(root)
    source=(root/'features/document-browser.js').read_text().rstrip()
    begin,end='/* DOCUMENT_BROWSER_GENERATED_BEGIN */','/* DOCUMENT_BROWSER_GENERATED_END */'
    app=(root/'app.js').read_text()
    assert app.count(begin)==app.count(end)==1
    assert app[app.index(begin):app.index(end)+len(end)]==begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysDocumentBrowser.install();\n"+end
    with document_test_page(pw,root) as (page,_):
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.evaluate(r"""async()=>{
          meta.state.pets=[{id:'docb-a',name:'假文件毛孩',species:'cat',joined_on:'2024-01-01'},{id:'docb-b',name:'另一隻假毛孩',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='docb-a';meta.tab='health';saveGuest();render();
          const pdf=new TextEncoder().encode('%PDF-1.4\nsynthetic metadata test\n%%EOF'),png=new Uint8Array([137,80,78,71,13,10,26,10,0,0,0,0,0,0,0,0]);const docs=[],files=[];
          for(let i=0;i<24;i++){const bytes=i%2?png:pdf,id='docb-'+String(i).padStart(2,'0'),mime=i%2?'image/png':'application/pdf';docs.push({id,pet_id:'docb-a',category:DOC_TYPES[i%5][0],title:i===0?'=SUM(1,2)':'文件 '+String(i).padStart(2,'0'),doc_date:i%4?'2026-11-0'+(1+i%6):'',note:i===0?'PRIVATE NOTE\n<script>window.__docbXss=1</script>':'備註 '+i,mime_type:mime,size_bytes:bytes.length,file_name:i===18?'Alpha-file.pdf':'file-'+i+(i%2?'.png':'.pdf'),created_at:'2026-11-01T00:00:'+String(i).padStart(2,'0')+'Z'});if(i!==3)files.push({id,mime,bytes:i===4?new Uint8Array([...bytes,0]):i===5?new Uint8Array(bytes.length):bytes});}
          docs.push({...docs[1],id:'foreign-docb',pet_id:'docb-b',title:'FOREIGN PRIVATE',file_name:'foreign-private.png'});files.push({id:'foreign-docb',mime:'image/png',bytes:png});saveDocs(docs);await docPutMany(files);
          window.__docbState=JSON.stringify(meta.state);window.__docbRaw=localStorage.getItem(DOC_KEY);window.__docbFiles=await docTx('readonly',s=>s.getAll()).then(rs=>JSON.stringify(rs.map(r=>({type:r.type,bytes:Array.from(r.bytes)}))));window.__docbGet=docGet;window.__docbRevoked=[];const revoke=URL.revokeObjectURL.bind(URL);URL.revokeObjectURL=url=>{__docbRevoked.push(url);revoke(url)};
        }""")
        page.locator('[data-action=petDocuments]').click()
        page.locator('[data-docb-entry]').click()
        pane=page.locator('[data-document-browser]')
        expect(pane).to_be_visible()

        def action(key):return pane.locator(f'[data-docb-action="{key}"]')
        def count(n):expect(pane.locator('[data-docb-count]')).to_contain_text(f'符合 {n} 份')
        def choose(key,value):pane.locator(f'[data-docb-filter={key}]').select_option(value)
        def query(value):pane.locator('[data-docb-query]').fill(value)
        def ids():return pane.locator('article[data-docb-id]').evaluate_all('ns=>ns.map(n=>n.dataset.docbId)')
        def download(kind):
            pane.locator(f'[data-docb-kind={kind}]').click()
            link=pane.locator('[data-docb-download][download]')
            expect(link).to_be_visible()
            with page.expect_download() as task:link.click()
            return Path(task.value.path()).read_bytes(),link.get_attribute('href')

        count(24);assert len(ids())==10
        expect(pane.locator('[data-docb-summary]')).to_contain_text('6 份未填日期')
        choose('category','vaccine');count(5)
        choose('format','image');count(2)
        choose('date','dated');count(2)
        action('reset').click();count(24)
        choose('date','undated');count(6)
        choose('format','pdf');count(6)
        action('reset').click()
        query('ＡＬＰＨＡ');count(1);assert ids()==['docb-18']
        query('PRIVATE NOTE');count(0)
        pane.locator('[data-docb-notes]').check();count(1)
        pane.locator('article details summary').click()
        assert '<script>' in pane.locator('article details').inner_text()
        assert page.evaluate('window.__docbXss||0')==0
        pane.locator('[data-docb-notes]').uncheck();count(0)
        action('reset').click()
        choose('order','oldest');assert ids()[0]=='docb-00'
        choose('order','newest');assert ids()[0]=='docb-23'
        choose('order','size');assert ids()[0]=='docb-00'
        choose('order','newest')
        first=set(ids());pane.locator('[data-docb-delta="1"]').click();second=set(ids())
        pane.locator('[data-docb-delta="1"]').click();third=set(ids())
        assert len(first)==len(second)==10 and len(third)==4 and len(first|second|third)==24
        expect(pane.locator('[data-docb-delta="1"]')).to_be_disabled()
        action('reset').click()
        print('ok document browser: search, notes privacy, category/format/date, stable order, summary and pagination',flush=True)

        raw,url=download('csv');items=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        assert len(items)==24 and all(d['pet']=='假文件毛孩' for d in items)
        assert any(d['title']=="'=SUM(1,2)" for d in items)
        assert all(d['note']=='' and 'FOREIGN' not in d['title'] for d in items)
        query('Alpha');expect(pane.locator('[data-docb-download]')).to_have_count(0)
        assert page.evaluate('(url)=>__docbRevoked.includes(url)',url)
        action('reset').click()
        query('PRIVATE NOTE');pane.locator('[data-docb-notes]').check()
        raw,_=download('json');private=json.loads(raw)
        assert private['includes_notes'] and len(private['documents'])==1 and '<script>' in private['documents'][0]['note']
        pane.locator('[data-docb-notes]').uncheck();action('reset').click()
        action('check').click()
        expect(pane.locator('[data-docb-status]')).to_contain_text('已檢查 24 / 24')
        pane.locator('[data-docb-issues]').check();count(3)
        assert set(ids())=={'docb-03','docb-04','docb-05'}
        raw,_=download('json');report=json.loads(raw)
        assert report['schema']=='pawdays-document-inventory' and len(report['documents'])==3
        assert {d['file_check'] for d in report['documents']}=={'missing','mismatch'}
        assert all(d['note']=='' and d['checked_at'] for d in report['documents'])
        assert 'bytes' not in report['documents'][0] and '不可還原' in report['notice']
        print('ok document browser: real CSV/JSON files include all matching pages; formula escaping and missing/size/signature checks',flush=True)

        action('reset').click()
        page.evaluate("docGet=id=>new Promise(resolve=>{window.__docbPending={id,resolve}});undefined")
        action('check').click();page.wait_for_function('!!window.__docbPending')
        action('cancel').click()
        page.evaluate("async()=>{const j=__docbPending;j.resolve(await __docbGet(j.id));docGet=__docbGet;__docbPending=null}")
        expect(pane.locator('[data-docb-status]')).to_contain_text('已檢查 0 / 24')
        expect(action('check')).to_be_enabled()
        page.evaluate("docGet=async id=>{if(id==='docb-07')throw Error('synthetic read failure');return __docbGet(id)};undefined")
        action('check').click();expect(pane.locator('[data-docb-status]')).to_contain_text('已檢查 24 / 24')
        pane.locator('[data-docb-issues]').check();count(4)
        page.evaluate('docGet=__docbGet;undefined')
        action('reset').click()
        query('Alpha');action('original').click()
        link=pane.locator('[data-docb-download][target="_blank"]');expect(link).to_be_visible()
        prepared=link.get_attribute('href')
        with page.expect_download() as original:
            pane.locator('[data-docb-download][download="pawdays-original.pdf"]').click()
        assert Path(original.value.path()).read_bytes().startswith(b'%PDF-')
        query('');expect(link).to_have_count(0)
        assert page.evaluate('(url)=>__docbRevoked.includes(url)',prepared)
        print('ok document browser: cancellation and read errors recover; original opens only from a guarded user-tap link',flush=True)

        action('reset').click()
        download('json')
        page.evaluate("saveDocs(readDocs().map(d=>d.id==='docb-00'?{...d,title:'changed in another view'}:d))")
        pane.locator('[data-docb-kind=json]').click()
        expect(pane.locator('[data-docb-error]')).to_contain_text('文件資訊已變更')
        expect(pane.locator('[data-docb-download]')).to_have_count(0)
        page.evaluate('localStorage.setItem(DOC_KEY,__docbRaw)')
        action('reload').click();count(24)
        page.evaluate("saveDocs(readDocs().filter(d=>d.pet_id!=='docb-a'))")
        action('reload').click();count(0)
        expect(pane.locator('[data-docb-summary]')).to_contain_text('0 B')
        expect(pane.locator('[data-action=docAdd]')).to_be_visible()
        expect(action('check')).to_be_disabled()
        page.evaluate('localStorage.setItem(DOC_KEY,__docbRaw)')
        action('reload').click();count(24)
        for width in (320,390,430):
            page.set_viewport_size({'width':width,'height':844})
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        page.add_style_tag(content='html{font-size:200%}')
        assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
        assert all(h>=43.9 for h in pane.locator('button:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))
        assert page.evaluate('JSON.stringify(meta.state)===__docbState && localStorage.getItem(DOC_KEY)===__docbRaw')
        assert page.evaluate("docTx('readonly',s=>s.getAll()).then(rs=>JSON.stringify(rs.map(r=>({type:r.type,bytes:Array.from(r.bytes)})))===__docbFiles)")
        page.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')")
        action('reload').click();expect(action('check')).to_have_text('Check all originals for this pet')
        page.evaluate("docGet=id=>new Promise(resolve=>{window.__docbPending={id,resolve}});undefined")
        action('original').first.click();page.wait_for_function('!!window.__docbPending')
        page.evaluate("meta.currentPet='docb-b';render()")
        expect(pane).to_have_count(0)
        page.evaluate("async()=>{const j=__docbPending;j.resolve(await __docbGet(j.id));docGet=__docbGet}")
        expect(page.locator('[data-docb-download]')).to_have_count(0)
        page.evaluate("meta.mode='cloud';meta.user={id:'synthetic-owner'};handleAction('petDocuments')")
        expect(page.locator('[data-docb-entry]')).to_have_count(0)
        assert not errors,errors
        print('PASS document browser: new inventory tools, real files, failure recovery, phone layout and unchanged originals',flush=True)

    from fixtures.document_selection_cases import run_document_selection_cases
    run_document_selection_cases(pw,root)
