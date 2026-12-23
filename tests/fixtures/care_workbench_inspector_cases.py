from playwright.sync_api import expect
from fixtures.care_workbench_cases import seed,open_tool,download,check_workbench_ui
from fixtures.document_browser_cases import document_test_page
import csv,io,json


def run_inspector_cases(pw,root):
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        # Real output from another new tool is accepted, without editing source data.
        open_tool(p,'quality');p.locator('[data-wb-action=build]').click();quality=download(p,'json')
        open_tool(p,'inspector');box=lambda k:p.locator(f'[data-wb-input="{k}"]');action=lambda k:p.locator(f'[data-wb-action="{k}"]')
        def choose(key,raw,name='sample.csv'):
            box(key).set_input_files({'name':name,'mimeType':'application/json' if name.endswith('.json') else 'text/csv','buffer':raw.encode() if isinstance(raw,str) else raw})
        def build():
            action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated')
        choose('file-a',quality,'completeness.json');build();assert len(list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig')))))==4
        action('reset').click()
        primary='\ufeffid,pet,currency,note,value,secret\r\n1,Mochi,USD,"Line one\nLine two 🐾",01,HIDDEN\r\n2,Mochi,USD,"=SUM(1,2)",2,HIDDEN\r\n3,Mochi,USD,Same,3,HIDDEN\r\n'
        other='id,pet,currency,note,value,secret\n1,Mochi,USD,"Changed ""quote""",01,OTHER\n3,Mochi,USD,Same,3,OTHER\n4,Mochi,USD,New,4,OTHER\n'
        choose('file-a',primary);build();rows=list(csv.DictReader(io.StringIO(download(p,'csv').decode('utf-8-sig'))))
        assert len(rows)==3 and rows[0]['note']=='Line one\nLine two 🐾' and rows[0]['value']=='01'
        assert rows[1]['note']=="'=SUM(1,2)"
        expect(p.locator('[data-wb-output]')).to_contain_text('=SUM(1,2)')
        choose('file-b',other);box('columns').fill('id\npet\ncurrency\nnote\nvalue');box('keys').fill('id');build()
        result=json.loads(download(p,'json'));changes=result['changes']
        assert [c['kind'] for c in changes]==['changed','removed','added']
        assert changes[0]['cells']==[{'column':'note','before':'Line one\nLine two 🐾','after':'Changed "quote"'}]
        assert changes[1]['key']==['2'] and changes[2]['key']==['4']
        assert 'HIDDEN' not in json.dumps(result) and 'OTHER' not in json.dumps(result) and 'secret' not in result['columns']
        assert 'secret' not in download(p,'csv').decode()
        box('columns').fill('id\nnote');build();private=json.loads(download(p,'json'));assert 'Mochi' not in json.dumps(private) and 'USD' not in json.dumps(private)
        box('columns').fill('id\npet\ncurrency\nnote\nvalue')
        box('query').fill('mochi');box('case').check();build();assert json.loads(download(p,'json'))['primary_rows']==0
        box('case').uncheck();build();assert json.loads(download(p,'json'))['primary_rows']==3
        box('query').fill('');box('keys').fill('missing');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('comparison key headers');assert box('keys').input_value()=='missing'
        box('keys').fill('id');box('columns').fill('id\nwrong');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('Columns must be unique')
        box('columns').fill('id\npet\ncurrency\nnote\nvalue')
        choose('file-b',other.replace('4,Mochi','3,Mochi'));action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('not unique within a file')
        choose('file-b',other.replace('Mochi','Biscuit'));action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('different or mixed pet names or currencies')
        choose('file-b',other.replace('USD','TWD'));action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('different or mixed pet names or currencies')
        box('file-b').set_input_files([]);box('columns').fill('');box('keys').fill('')
        for raw,message,name in [('name\ntext','CSV or JSON filename','wrong.pdf'),('a,a\n1,2','Headers must be unique','x.csv'),('a,b\n1','same number of cells','x.csv'),('a\n"open','unclosed quote','x.csv'),('a\n"closed"x','closing CSV quote','x.csv'),(b'\xff\xfe','not valid UTF-8','x.csv'),('a\n\x00','NUL','x.csv'),('a'*(1024*1024+1),'1 byte to 1 MB','x.csv'),('a\n'+'x\n'*2001,'2,000','x.csv'),('{"schema":"unknown","version":1}','Unsupported JSON format','x.json')]:
            choose('file-a',raw,name);action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text(message)
            assert box('file-a').evaluate('n=>n.files.length')==1
            expect(p.locator('[data-wb-export=csv]')).to_be_disabled()
        # A CSV header beginning with a brace remains CSV; large JSON integers must never silently round.
        choose('file-a','{owner},note\nMochi,Literal','brace.csv');build();assert '{owner}' in download(p,'csv').decode()
        large={'schema':'pawdays-fund-scenario','version':1,'currency':'USD','projection':[{'month':1,'date':'2027-01-01','closing_minor':9007199254740993}],'shares':[]}
        choose('file-a',json.dumps(large),'large.json');action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('large whole numbers as text')
        large['projection'][0]['closing_minor']='9007199254740993'
        choose('file-a',json.dumps(large),'large-text.json');build();assert '9007199254740993' in download(p,'csv').decode()
        # Known JSON adapters preserve public fields and never expose arbitrary extra properties.
        adapters=[('pawdays-document-inventory',{'pet':'Mochi','documents':[{'title':'Example','filename':'one.pdf','note':'Owner text','token':'DO NOT EXPORT'}]},'title'),('pawdays-record-review',{'pet':'Mochi','records':[{'type':'Health','date':'2026-11-08','value':0}]},'type'),('pawdays-share-text',{'text':'First\nSecond 🐾'},'line')]
        for schema,data,header in adapters:
            choose('file-a','\ufeff'+json.dumps({'schema':schema,'version':1,**data}),'adapter.json');build();raw=download(p,'csv').decode('utf-8-sig');assert header in raw and 'DO NOT EXPORT' not in raw
        scenario={'schema':'pawdays-fund-scenario','version':1,'currency':'USD','projection':[{'month':1,'date':'2027-02-28','closing_minor':-10500,'available_minor':-11500,'gap_minor':11500}],'shares':[{'share':1,'weight':1,'amount_minor':123}]}
        choose('file-a',json.dumps(scenario),'fund.json');build();assert '-10500' in download(p,'csv').decode()
        box('dataset').select_option('shares');build();assert '123' in download(p,'csv').decode()
        action('reset').click();choose('file-a','id,note\n1,"<script>window.__wbXss=1</script>"\n2,\t=1+1\n3,\u200b@SUM(1)');build()
        assert p.evaluate('window.__wbXss||0')==0
        safe=download(p,'csv').decode('utf-8-sig');assert "'\t=1+1" in safe and "'\u200b@SUM(1)" in safe
        # An old failed read must not clear a newer successful result.
        p.evaluate("""()=>{const original=File.prototype.arrayBuffer;window.__wbFileRead=original;File.prototype.arrayBuffer=function(){if(this.name==='late.csv')return new Promise((resolve,reject)=>{window.__wbResolve=resolve;window.__wbReject=reject});return original.call(this)}}""")
        choose('file-a','id\n1','late.csv');action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preparing')
        box('query').fill('fresh');choose('file-a','id,note\n1,fresh','fresh.csv');build()
        p.evaluate("__wbReject(Error('synthetic old read failure'))")
        expect(p.locator('[data-wb-status]')).to_contain_text('Preview updated');expect(p.locator('[data-wb-error]')).to_be_hidden();assert 'fresh' in download(p,'csv').decode()
        # Pending success is also discarded after a pet change.
        choose('file-a','id\n1','late.csv');action('build').click();expect(p.locator('[data-wb-status]')).to_contain_text('Preparing')
        p.evaluate("meta.currentPet='wb-b';render();__wbResolve(new TextEncoder().encode('id\\n1').buffer)")
        expect(p.locator('[data-care-workbench]')).to_have_count(0)
        p.evaluate("File.prototype.arrayBuffer=__wbFileRead;meta.currentPet='wb-a';render()")
        open_tool(p,'inspector');choose('file-a',primary);build();check_workbench_ui(p,root)
        assert p.evaluate('JSON.stringify(meta.state)===__wbOriginal && localStorage.getItem(STORE_KEY)===__wbStored')
        action('launcher').click();p.evaluate("document.querySelector('[data-action=discardDraft]')?.click()")
        # The original five tools remain available alongside the ten added tools.
        # Check identities and uniqueness, rather than an obsolete count alone.
        expected_tools={'medication','care','fund','quality','inspector','tracking','statistics','doses','receipts','activity','ledger','calendarfile','mapping','profilepack','coverage'}
        expect(p.locator('[data-wb-tool]')).to_have_count(len(expected_tools))
        actual_tools=p.locator('[data-wb-tool]').evaluate_all("nodes=>nodes.map(n=>n.dataset.wbTool)")
        assert len(actual_tools)==len(set(actual_tools)) and set(actual_tools)==expected_tools,actual_tools
        p.locator('[data-wb-tool=inspector]').click();action('build').click();expect(p.locator('[data-wb-error]')).to_contain_text('1 byte to 1 MB');choose('file-a',primary);build();p.locator('.modal').evaluate('n=>n.scrollTop=0')

        assert not errors,errors
        print('PASS cycle 5: ten local inspector features, CSV/BOM/JSON, filters/columns, unique-key differences, literal formulas, bounds, async races, real downloads and no writes',flush=True)
