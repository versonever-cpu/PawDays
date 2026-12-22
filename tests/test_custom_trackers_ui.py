"""Real-origin custom tracker UI, Web Locks, scoped storage and genuine downloads.
Only synthetic local pets; no Auth, Supabase, email or real personal records.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import os,shutil,json
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with TemporaryDirectory() as temp:
    root=Path(temp)
    for name in ['app.js','style.css','backup.js']:shutil.copy(ROOT/name,root/name)
    (root/'config.js').write_text('window.PAWDAYS_CONFIG={};')
    (root/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        browser=pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,accept_downloads=True,timezone_id='Asia/Taipei')
        p=ctx.new_page();p.set_default_timeout(8000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        url=f'http://127.0.0.1:{server.server_address[1]}/index.html';p.goto(url)
        assert p.evaluate('!!navigator.locks?.request'),'The real browser origin must support Web Locks'
        p.evaluate("""()=>{meta.state.pets=[{id:'ct-p1',name:'追蹤測試貓',species:'cat',joined_on:'2024-01-01'},{id:'ct-p2',name:'另一隻狗',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='ct-p1';saveGuest();render()}""")
        p.evaluate("meta.tab='health';render()")  # owner 11/24: observation tools are on the health page only
        p.locator('#screen [data-action=trackerSettings]').click()
        p.locator('.modal [data-action=customTrackers]').click()
        def data():return p.evaluate('async()=>{await refreshCustomTrackers();return readCustomTrackers()}')
        def rows():return data()['pets'][0]['records']
        def manager():p.evaluate('async()=>{close();await customManager()}')
        def define(name,kind='number',unit=''):
            manager();p.locator('[data-action=customDefine]').click();f=p.locator('form[data-form=customDefinition]')
            f.locator('[name=custom_name]').fill(name);f.locator('[name=custom_kind]').select_option(kind)
            if kind=='number':
                f.locator('[name=custom_unit]').fill(unit);f.locator('[name=custom_min]').fill('1');f.locator('[data-action=customSign][data-id=custom_min]').click();expect(f.locator('[name=custom_min]')).to_have_value('-1')

            f.locator('button[type=submit]').click();expect(p.locator('.custom-definition-list')).to_contain_text(name)
            return next(d['id'] for d in data()['pets'][0]['definitions'] if d['versions'][-1]['name']==name)
        def record(definition):
            manager();p.locator(f'[data-action=customRecord][data-id="{definition}"]').click();return p.locator('form[data-form=customRecord]')
        number=define('每日補水','number','ml')
        f=record(number);value=f.locator('[name=custom_value]');assert value.get_attribute('inputmode')=='decimal';value.click();assert value.evaluate('(e)=>document.activeElement===e')
        p.set_viewport_size({'width':320,'height':400});value.click();expect(f.locator('.custom-savebar button[type=submit]')).to_be_in_viewport(ratio=0.9);p.set_viewport_size({'width':390,'height':844})
        value.fill('0');f.locator('[name=event_time]').fill('00:00');f.locator('[name=custom_note]').fill('合成紀錄')
        f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_contain_text('0 ml');assert len(rows())==1 and rows()[0]['value']==0
        old_time=rows()[0]['occurred_at']
        f=record(number);before=f.locator('[name=event_time]').input_value();f.locator('[data-action=customSameLast]').click()
        expect(f.locator('[name=custom_value]')).to_have_value('0');assert f.locator('[name=event_time]').input_value()==before
        value=f.locator('[name=custom_value]');value.fill('0.2');f.locator('button[type=submit]').evaluate('(b)=>{b.click();b.click()}');expect(p.locator('#custom-history-results')).to_be_visible();assert len(rows())==2
        print('PASS native decimal entry preserves zero; same-last keeps new event time; duplicate submit creates one row',flush=True)

        check=define('有陪玩','check');f=record(check);f.locator('[name=custom_value]').select_option('no');f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_contain_text('沒有／未完成');assert rows()[-1]['value'] is False
        clock=define('睡覺時間','time');f=record(clock);f.locator('[name=custom_value]').fill('00:00');f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_contain_text('00:00')
        text_id=define('今天心情','text');f=record(text_id);f.locator('[name=custom_value]').fill('<img src=x onerror="window.__bad=1">精神很好');f.locator('[name=custom_note]').fill('=HYPERLINK("synthetic")');f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_contain_text('<img src=x');assert not p.evaluate('Boolean(window.__bad)')
        manager();expect(p.locator('.custom-day-summary')).to_contain_text('沒有／未完成 1 筆')
        for width in [320,390,430]:
            p.set_viewport_size({'width':width,'height':844});assert p.locator('.modal').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
        p.set_viewport_size({'width':390,'height':844})
        print('PASS check false, midnight and escaped text; daily completeness and 320/390/430 layouts',flush=True)

        # Quota failures keep the form and operation identity; the retry commits exactly once.
        f=record(number);f.locator('[name=custom_value]').fill('0.3');pending=f.evaluate('(e)=>e._customContext.id');op=f.evaluate('(e)=>e._customContext.opId');count=len(rows())
        p.evaluate("()=>{window.__put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){if(this.name==='scopes'&&k===CUSTOM_GUEST_KEY)throw new DOMException('full','QuotaExceededError');return __put.call(this,v,k)}}")
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('儲存空間');assert f.locator('[name=custom_value]').input_value()=='0.3' and len(rows())==count
        assert f.evaluate('(e)=>e._customContext.opId')==op
        p.evaluate('()=>{IDBObjectStore.prototype.put=__put}')
        f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_be_visible();assert len(rows())==count+1 and any(r['id']==pending for r in rows())
        f=record(number);f.locator('[name=custom_value]').fill('0.4');count=len(rows())
        p.evaluate("()=>{window.__write=writeCustomCommand;window.__lost=true;writeCustomCommand=async(...args)=>{const result=await __write(...args);if(__lost){__lost=false;throw Error('synthetic lost response after commit')}return result}}")
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('lost response');assert len(rows())==count+1
        p.evaluate('()=>{writeCustomCommand=__write}');f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_be_visible();assert len(rows())==count+1
        print('PASS quota retry keeps input/fixed operation ID; committed-but-thrown response is confirmed without a duplicate',flush=True)

        # Definition changes require acknowledgement; old rows are edited with the original schema/time.
        manager();p.locator(f'[data-action=customEditDefinition][data-id="{number}"]').click();f=p.locator('form[data-form=customDefinition]');f.locator('[name=custom_unit]').fill('L');f.locator('[name=custom_unit]').dispatch_event('change')
        expect(f.locator('[data-custom-version-confirm]')).to_be_visible();f.locator('[name=confirm_schema_change]').check();f.locator('button[type=submit]').click();expect(p.locator('.custom-definition-list')).to_contain_text('L')
        assert rows()[0]['occurred_at']==old_time
        p.evaluate('()=>customHistoryModal()');p.locator(f'[data-action=customEditRecord][data-id="{rows()[0]["id"]}"]').click();f=p.locator('form[data-form=customRecord]');expect(p.locator('.modal')).to_contain_text('ml');f.locator('[name=custom_value]').fill('0.1');f.locator('button[type=submit]').click();expect(p.locator('#custom-history-results')).to_be_visible()
        assert rows()[0]['definition_version']==1 and rows()[0]['occurred_at']==old_time
        manager();p.locator(f'[data-action=customEditDefinition][data-id="{number}"]').click();p.locator('[data-action=customDefinitionState]').click();p.locator('form[data-form=customState] button[type=submit]').click();expect(p.locator('.custom-definition-list')).to_contain_text('已停用');assert not p.locator(f'[data-action=customRecord][data-id="{number}"]').count()
        p.locator(f'[data-action=customEditDefinition][data-id="{number}"]').click();p.locator('[data-action=customDefinitionState]').click();p.locator('form[data-form=customState] button[type=submit]').click();expect(p.locator(f'[data-action=customRecord][data-id="{number}"]')).to_be_visible()
        print('PASS acknowledged unit version, old-schema edits with original event time and deactivate/reactivate without history loss',flush=True)

        # A real second tab edits between preview and withdrawal; the first tab's CAS must fail.
        other=ctx.new_page();other.goto(url);other.evaluate("()=>{meta.currentPet='ct-p1';render()}")
        target=rows()[0]['id'];p.evaluate('()=>customHistoryModal()');p.locator(f'[data-action=customWithdrawAsk][data-id="{target}"]').click();f=p.locator('form[data-form=customState]');expect(f).to_be_visible()
        other.evaluate("""async id=>{await refreshCustomTrackers();const r=CT.pet(readCustomTrackers(),'ct-p1').records.find(r=>r.id===id);await commitCustomTracker(customContext(),{kind:'edit',id,base:r.revision,values:{occurred_on:r.occurred_on,occurred_at:r.occurred_at,utc_offset_minutes:r.utc_offset_minutes,value:r.value,note:'另一分頁修改'}})}""",target)
        f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('其他操作');assert not rows()[0]['withdrawn']
        p.evaluate('async()=>{close();await customHistoryModal()}');p.locator(f'[data-action=customWithdrawAsk][data-id="{target}"]').click();p.locator('form[data-form=customState] button[type=submit]').click();expect(p.locator('#custom-history-results')).to_be_visible();assert rows()[0]['withdrawn']
        f=p.locator('form[data-form=customHistory]');f.locator('[name=custom_withdrawn]').check();f.locator('button[type=submit]').click();p.locator(f'[data-action=customRestoreAsk][data-id="{target}"]').click();p.locator('form[data-form=customState] button[type=submit]').click();expect(p.locator('#custom-history-results')).to_be_visible();assert not rows()[0]['withdrawn']
        # Hold the origin lock so both tabs actually queue against the same state.
        p.evaluate("()=>{window.__held=navigator.locks.request('pawdays-custom-trackers:'+CUSTOM_GUEST_KEY,()=>new Promise(r=>window.__releaseCustom=r));return true}");p.wait_for_function('typeof __releaseCustom==="function"')
        queued="""tag=>{window.__queued=(async()=>{await refreshCustomTrackers();const d=CT.pet(readCustomTrackers(),'ct-p1').definitions.find(d=>d.id===%s),at=new Date(),ctx=customContext();return commitCustomTracker(ctx,{kind:'record',id:ctx.opId,base:d.revision,values:{tracker_id:d.id,definition_version:d.versions.at(-1).version,event:{occurred_on:localDate(at),occurred_at:at.toISOString(),utc_offset_minutes:-at.getTimezoneOffset(),value:tag,note:''}}})})();return true}""" % json.dumps(text_id)

        count=len(rows());p.evaluate(queued,'第一分頁');other.evaluate(queued,'第二分頁');p.evaluate('()=>__releaseCustom()');p.evaluate('async()=>await __queued');other.evaluate('async()=>await __queued');assert len(rows())==count+2
        print('PASS real second-tab stale withdrawal refusal and queued Web Lock writes preserve both records',flush=True)

        f=record(number);f.locator('[name=custom_value]').fill('1');before=json.dumps(data(),sort_keys=True);p.evaluate("()=>{meta.currentPet='ct-p2';render()}");f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('切換');assert json.dumps(data(),sort_keys=True)==before
        p.evaluate("()=>{meta.mode='cloud';meta.user={id:'synthetic-other-account'};render()}");f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('切換');assert p.evaluate("localStorage.getItem(CT.scopeKey('cloud','synthetic-other-account'))") is None
        p.evaluate("()=>{meta.mode='guest';meta.user=null;meta.currentPet='ct-p1';render()}")
        manager();p.locator('[data-action=customExport][data-id=csv]').click()
        with p.expect_download() as download:p.locator('[data-custom-download]').click()
        dest=root/'custom.csv';download.value.save_as(str(dest));csv=dest.read_text();assert "'=HYPERLINK" in csv and '定義版本' in csv and '原事件時間 UTC' in csv
        manager();p.locator('[data-action=customExport][data-id=json]').click()
        with p.expect_download() as download:p.locator('[data-custom-download]').click()
        dest=root/'custom.json';download.value.save_as(str(dest));portable=json.loads(dest.read_text());assert portable['pets'][0]['records'] and all('operations' not in row for row in portable['pets'])
        p.reload();assert len(rows())==count+2
        print('PASS pet/account switch refuses stale forms, genuine safe CSV/JSON downloads and reload persistence',flush=True)
        # Real UI paging, then refresh when another tab changes the snapshot.
        p.evaluate("""async id=>{for(let i=0;i<24;i++){const at=new Date(),d=CT.pet(readCustomTrackers(),'ct-p1').definitions.find(d=>d.id===id),ctx=customContext();await commitCustomTracker(ctx,{kind:'record',id:ctx.opId,base:d.revision,values:{tracker_id:id,definition_version:d.versions.at(-1).version,event:{occurred_on:localDate(at),occurred_at:at.toISOString(),utc_offset_minutes:-at.getTimezoneOffset(),value:'分頁紀錄 '+i,note:''}}})}}""",text_id)
        p.evaluate('()=>customHistoryModal()');assert p.locator('#custom-history-results > .entry').count()==20
        other.evaluate(queued,'分頁期間新增');other.evaluate('async()=>await __queued');p.locator('[data-action=customHistoryMore]').click();expect(p.locator('#toast')).to_contain_text('更新篩選');assert p.locator('#custom-history-results > .entry').count()==20
        p.locator('form[data-form=customHistory] button[type=submit]').click();p.locator('[data-action=customHistoryMore]').click();expect(p.locator('#custom-history-results > .entry')).to_have_count(len(rows()))
        ids=p.locator('#custom-history-results [data-action=customEditRecord]').evaluate_all('(els)=>els.map(e=>e.dataset.id)');assert len(set(ids))==len(rows())
        print('PASS visible history paging has no duplicate; a changed snapshot requires an explicit filter refresh',flush=True)
        original=p.evaluate('customStoredRaw()');p.evaluate("async()=>{await customDataTx('readwrite',(s,done)=>{s.put('{broken',CUSTOM_GUEST_KEY);done()});close();await customManager()}");expect(p.locator('.modal')).to_contain_text('資料需要檢查');export_error=p.evaluate("async()=>{try{await exportPhotosAndRecords();return null}catch(e){return e.message}}");assert export_error and '救援' in export_error and p.evaluate('meta.preparedBackup') is None;p.locator('[data-action=customRawRescue]').click()
        with p.expect_download() as download:p.locator('[data-custom-download]').click()
        rescued=root/'raw.txt';download.value.save_as(str(rescued));assert rescued.read_text()=='{broken' and p.evaluate('customStoredRaw()')=='{broken'
        p.evaluate("async raw=>await replaceCustomSnapshot(raw,'{broken')",original)
        p.evaluate("async()=>{Object.defineProperty(navigator,'locks',{value:undefined,configurable:true});close();await customManager()}");expect(p.locator('[data-action=customDefine]')).to_be_disabled();expect(p.locator('.modal')).to_contain_text('僅供查看與匯出');p.evaluate("()=>{delete navigator.locks}")
        print('PASS corrupt data remains untouched with a genuine raw rescue download; unsupported browsers explain read-only mode',flush=True)
        assert not errors,errors
        browser.close()
    server.shutdown()
print('PASS custom tracker mobile UI, version/history recovery, real Web Locks and scoped persistence')

# Additive P4 acceptance runs in the same two existing CI engine entries.
from fixtures.p4_choice_ui_cases import run_p4_choice_ui_cases
with sync_playwright() as pw:
    run_p4_choice_ui_cases(pw, ROOT)

from fixtures.composite_tracker_ui_cases import run_composite_tracker_ui_cases
with sync_playwright() as pw:
    run_composite_tracker_ui_cases(pw, ROOT)
