"""Sixteen record-review features, actual files, isolation and failure recovery.
Local synthetic records only. Invoked by the existing dual-engine CI test.
"""
import csv
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import expect

SEED = r"""()=>{
 const p='review-pet-a',q='review-pet-b';
 meta.state.pets=[{id:p,name:'豆豆<&',species:'cat',joined_on:'2024-01-01'},{id:q,name:'另一隻不可串入',species:'dog',joined_on:'2024-01-01'}];
 for(const k of ['health_observations','health_records','medication_logs','walk_sessions','fund_transactions','diary_entries','media_assets','care_routines'])meta.state[k]=[];
 meta.state.medications=[{id:'review-med-a',pet_id:p,name:'藥名預設不分享',active:false,dose_times:['08:00'],repeat_kind:'daily'},{id:'review-med-b',pet_id:q,name:'別隻藥名不可串入',active:false}];
 const obs=(id,day,kind,status,extra={})=>({id,pet_id:p,occurred_on:day,occurred_at:day+'T04:00:00+08:00',utc_offset_minutes:480,kind,status,note:'',revision:1,...extra});
 meta.state.health_observations=[obs('obs-water','2026-11-05','water','usual',{amount:200,unit:'mL'}),obs('obs-unknown','2026-11-05','water','unknown',{amount:null,unit:'mL'}),obs('obs-zero','2026-11-04','stool','none',{event_count:0}),obs('obs-prior','2026-10-29','water','usual',{amount:100,unit:'mL'}),{...obs('obs-other','2026-11-05','water','usual',{amount:99999,unit:'mL'}),pet_id:q}];
 meta.state.health_records=[{id:'weight-first',pet_id:p,kind:'weight',occurred_on:'2026-11-01',weight_kg:4,note:'體重',created_at:'2026-11-01T00:00:00Z'},{id:'weight-last',pet_id:p,kind:'weight',occurred_on:'2026-11-05',weight_kg:4.5,note:'體重',clinic_name:'院所預設不分享',recorded_by_name:'照顧測試者',created_at:'2026-11-05T00:00:00Z'},{id:'weight-prior',pet_id:p,kind:'weight',occurred_on:'2026-10-29',weight_kg:3.8,note:'體重'},{id:'weight-other',pet_id:q,kind:'weight',occurred_on:'2026-11-05',weight_kg:99,note:'別隻不可串入'}];
 meta.state.medication_logs=[{id:'dose-given',pet_id:p,medication_id:'review-med-a',dose_on:'2026-11-04',dose_time:'08:00',status:'taken',given_at:'2026-11-04T08:05:00+08:00',created_at:'2026-11-04T03:00:00Z',note:'給藥備註'},{id:'dose-skipped',pet_id:p,medication_id:'review-med-a',dose_on:'2026-11-05',dose_time:'08:00',status:'skipped',created_at:'2026-11-05T01:00:00Z'},{id:'dose-unknown',pet_id:p,medication_id:'missing-med',dose_on:'2026-11-04',dose_time:'20:00',status:'unknown'},{id:'dose-prior',pet_id:p,medication_id:'review-med-a',dose_on:'2026-10-29',dose_time:'08:00',status:'taken',given_at:'2026-10-29T08:00:00+08:00'},{id:'dose-foreign-parent',medication_id:'review-med-b',dose_on:'2026-11-04',status:'taken'}];
 meta.state.walk_sessions=[{id:'walk-current',pet_id:p,started_at:'2026-11-04T09:00:00+08:00',duration_seconds:120,activity_type:'walk'},{id:'play-current',pet_id:p,started_at:'2026-11-05T09:00:00+08:00',duration_seconds:180,activity_type:'play'},{id:'walk-unknown',pet_id:p,started_at:'2026-11-02T09:00:00+08:00',duration_seconds:null,activity_type:'walk'},{id:'walk-prior',pet_id:p,started_at:'2026-10-29T09:00:00+08:00',duration_seconds:60,activity_type:'walk'}];
 meta.state.fund_transactions=[{id:'fund-deposit',pet_id:p,record_currency:'TWD',kind:'deposit',amount_minor:100000,occurred_on:'2026-11-01',note:'存入'},{id:'fund-expense',pet_id:p,record_currency:'TWD',kind:'expense',amount_minor:20000,occurred_on:'2026-11-02',note:'分類：醫療\n看診備註'},{id:'fund-uncategorised',pet_id:p,record_currency:'TWD',kind:'expense',amount_minor:5000,occurred_on:'2026-11-03',note:'未分類支出'},{id:'fund-usd',pet_id:p,kind:'expense',amount_minor:500,currency:'USD',occurred_on:'2026-11-03',note:'外幣原值'},{id:'fund-prior-in',pet_id:p,record_currency:'TWD',kind:'deposit',amount_minor:20000,occurred_on:'2026-10-29',note:'前期存入'},{id:'fund-prior-out',pet_id:p,record_currency:'TWD',kind:'expense',amount_minor:10000,occurred_on:'2026-10-29',note:'分類：醫療\n前期支出'},{id:'fund-foreign',pet_id:q,kind:'expense',amount_minor:999999,occurred_on:'2026-11-04',note:'別隻金額不可串入'}];
 for(let i=0;i<25;i++)meta.state.diary_entries.push({id:'review-diary-'+i,pet_id:p,occurred_on:'2026-11-05',note:i?'本機日記 '+i:'\u200b=SUM(A1:A2), "引號"\n<script>window.__reviewInjected=1</script>',created_at:'2026-11-05T00:00:00Z',private_marker:'PRIVATE_NOT_FOR_EXPORT',object_path:'DONT_EXPORT_PRIVATE_PATH',session_token:'DONT_EXPORT_LOGIN_DATA'});
 meta.state.diary_entries.push({id:'diary-prior',pet_id:p,occurred_on:'2026-10-29',note:'前期日記'},{id:'diary-foreign',pet_id:q,occurred_on:'2026-11-05',note:'別隻日記不可串入'});
 meta.mode='guest';meta.user=null;meta.currentPet=p;meta.tab='health';meta.guestError=null;meta.customTrackerCache=null;meta.quickWeightUndo=null;saveGuest();render();
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def run_record_review_cases(pw, root):
    root = Path(root)
    # The WebKit CI image has Python and Playwright, but no Node runtime.
    source = (root/'features/record-review.js').read_text().rstrip()
    begin, end = '/* RECORD_REVIEW_GENERATED_BEGIN */', '/* RECORD_REVIEW_GENERATED_END */'
    app = (root/'app.js').read_text()
    block = begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysRecordReview.install();\n"+end
    assert app.count(begin) == app.count(end) == 1
    assert app[app.index(begin):app.index(end)+len(end)] == block
    results = []

    def passed(name):
        results.append(name)
        print('ok record review:', name, flush=True)

    with tempfile.TemporaryDirectory() as td:
        site = Path(td)
        for name in ['app.js', 'backup.js', 'style.css', 'sw.js', 'offline-queue.js', 'manifest.webmanifest']:
            if (root/name).exists():
                shutil.copy(root/name, site/name)
        shutil.copytree(root/'icons', site/'icons')
        html = (root/'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>')
        (site/'index.html').write_text(html)
        (site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(site)))
        Thread(target=server.serve_forever, daemon=True).start()
        origin = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
            executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
        context = browser.new_context(viewport={'width':390,'height':844}, timezone_id='Asia/Taipei', is_mobile=True, has_touch=True, accept_downloads=True, service_workers='block')
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
        page = context.new_page()
        page.clock.set_fixed_time('2026-11-05T12:00:00+08:00')
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        try:
            page.goto(origin+'index.html', wait_until='domcontentloaded')
            page.wait_for_selector('[data-action=addPet]')
            page.evaluate(SEED)
            original = page.evaluate('JSON.stringify(meta.state)')
            page.locator('[data-record-review-entry]').click()
            pane = page.locator('[data-record-review-root]')
            expect(pane).to_be_visible()
            ev = page.evaluate

            def tab(name):
                pane.locator(f'[data-review-tab={name}]').click()

            def apply_range(start='2026-11-01', end='2026-11-05'):
                form = pane.locator('[data-record-review-filters]')
                form.locator('[name=review_from]').fill(start)
                form.locator('[name=review_to]').fill(end)
                form.locator('button[type=submit]').click()

            def analysis():
                return ev("PawDaysRecordReview.analyze(PawDaysRecordReview.snapshot(),{from:'2026-11-01',to:'2026-11-05',sources:['observations','health','medication','activity','fund','diary']})")

            def prepare(kind):
                pane.locator(f'[data-review-export={kind}]').click()
                link = pane.locator(f'[data-review-download][download$=".{kind}"]')
                link.wait_for(state='visible')
                return link

            def download(kind):
                link = prepare(kind)
                with page.expect_download() as event:
                    link.click()
                return Path(event.value.path()).read_bytes()

            # 01. Selected source/date scope, real controls, equal-length preceding dates.
            apply_range()
            expect(pane.locator('[data-review-selection]')).to_contain_text('篩選 40 筆；勾選 40 筆')
            a = analysis()
            assert a['previous'] == {'from':'2026-10-27','to':'2026-10-31'}
            assert len(a['rows']) == 40 and len(a['prior']) == 7
            assert '別隻日記不可串入' not in pane.inner_text()
            form = pane.locator('[data-record-review-filters]')
            form.evaluate('f=>f.noValidate=true')
            form.locator('[name=review_from]').fill('2026-11-06')
            form.locator('button[type=submit]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('起訖日期')
            assert form.locator('[name=review_from]').input_value() == '2026-11-06'
            assert form.locator('[name=review_from]').get_attribute('aria-invalid')=='true'
            assert form.locator('[name=review_from]').get_attribute('aria-describedby')=='record-review-error'
            assert len(analysis()['rows']) == 40
            form.locator('[name=review_from]').fill('')
            form.locator('button[type=submit]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('起訖日期')
            assert form.locator('[name=review_from]').input_value()==''
            apply_range()
            for checkbox in pane.locator('[name=review_source]').all():
                checkbox.uncheck()
            pane.locator('[data-record-review-filters] button[type=submit]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('至少選取一種')
            for checkbox in pane.locator('[name=review_source]').all():
                checkbox.check()
            apply_range()
            passed('01 date/source filters and guarded invalid ranges')

            # 02. Selection is stable across 20-row pages and controls actual file rows.
            pane.locator('[data-review-item]').nth(0).uncheck()
            pane.locator('[data-review-item]').nth(1).uncheck()
            pane.locator('[data-review-action=page][data-review-delta="1"]').click()
            pane.locator('[data-review-item]').first.uncheck()
            expect(pane.locator('[data-review-selection]')).to_contain_text('勾選 37 筆')
            pane.locator('[data-review-action=page][data-review-delta="-1"]').click()
            assert not pane.locator('[data-review-item]').nth(0).is_checked()
            assert not pane.locator('[data-review-item]').nth(1).is_checked()
            passed('02 cross-page individual and bulk record selection')

            # 03. Private fields omitted by default, not merely hidden in the visible preview.
            default = json.loads(download('json'))
            assert len(default['records']) == 37
            raw = json.dumps(default, ensure_ascii=False)
            for secret in ['藥名預設不分享','院所預設不分享','照顧測試者','給藥備註','PRIVATE_NOT_FOR_EXPORT','DONT_EXPORT_PRIVATE_PATH','DONT_EXPORT_LOGIN_DATA']:
                assert secret not in raw, secret
            assert all(not row['note'] and not row['clinic'] and not row['recorder'] for row in default['records'])
            for field in ['notes','names','clinic','recorder']:
                pane.locator(f'[data-review-privacy={field}]').check()
            pane.locator('[data-review-action=select-all]').click()
            assert ev('window.__reviewInjected||0') == 0
            passed('03 opt-in privacy fields and safe preview')

            # 04. Download a genuine CSV and inspect the actual bytes and formulas.
            data = download('csv')
            assert data.startswith(b'\xef\xbb\xbf')
            rows = list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
            assert len(rows) == 40
            formula = next(r['備註'] for r in rows if 'SUM(' in r['備註'])
            assert formula.startswith("'\u200b=SUM") and '"引號"\n<script>' in formula
            zero = next(r for r in rows if r['原始類型']=='stool')
            assert zero['數值']=='0' and zero['原始狀態']=='none'
            assert any(r['項目']=='藥名預設不分享' for r in rows)
            assert 'PRIVATE_NOT_FOR_EXPORT' not in data.decode()
            passed('04 combined CSV, BOM, original states, explicit zero and formula protection')

            # 05. Selected report JSON has its own schema and no private account/storage fields.
            data_json = json.loads(download('json'))
            assert data_json['schema']=='pawdays-record-review' and len(data_json['records'])==40
            assert data_json['period']=={'from':'2026-11-01','to':'2026-11-05'}
            assert next(r for r in data_json['records'] if r['original_status']=='taken')['actual_time']=='2026-11-04T08:05:00+08:00'
            assert all(not {'owner_id','pet_id','id','object_path','session_token'} & set(r) for r in data_json['records'])
            passed('05 selected-record JSON with explicit non-backup contract')

            # 06. Printable file is local, CSP-restricted and escapes the complete original text.
            html_data = download('html').decode()
            assert '&lt;script&gt;window.__reviewInjected=1&lt;/script&gt;' in html_data
            assert '<script>' not in html_data and 'default-src' in html_data
            assert 'text-overflow' not in html_data and 'white-space:pre-wrap' in html_data
            assert '豆豆&lt;&amp;' in html_data
            assert pane.locator('[data-review-download][target=_blank]').count()==1
            passed('06 safe, complete printable HTML and explicit tap-to-save link')

            # 07/08. Coverage distinguishes explicit none, uncertain and genuinely absent rows.
            tab('coverage')
            a = analysis()
            water = a['coverage'][-1]['kinds'][1]
            assert water['known']==1 and water['uncertain']==1
            assert a['coverage'][-2]['kinds'][2]['known']==1  # zero stool events was recorded
            assert 'water' not in a['coverage'][-1]['missing']
            assert len(a['coverage'][0]['missing'])==6
            expect(pane.locator('[data-review-panel]')).to_contain_text('未記錄')
            passed('07 daily six-kind coverage without treating unknown as normal')
            pane.locator('[data-review-day="2026-11-04"]').click()
            assert pane.locator('[name=review_from]').input_value()=='2026-11-04'
            assert pane.locator('[name=review_to]').input_value()=='2026-11-04'
            assert pane.locator('[data-review-tab=records]').get_attribute('aria-selected')=='true'
            apply_range()
            passed('08 gap dates open the correct day’s records')

            # 09. Units/brands stay distinct and missing observations are separate counts.
            tab('compare')
            a=analysis()
            assert a['observations'][0][1]['quantities'][0]['amount']==200
            assert a['observations'][1][1]['quantities'][0]['amount']==100
            assert a['observations'][0][1]['known']==1 and a['observations'][0][1]['uncertain']==1
            expect(pane.locator('[data-review-panel]')).to_contain_text('同單位')
            passed('09 equal-period observation and compatible-unit comparisons')
            # 10. Same-day records are retained; first/last/min/max are derived, never written.
            assert a['weights'][0]['count']==2 and a['weights'][0]['min']==4 and a['weights'][0]['max']==4.5
            assert a['weights'][0]['first']['day']=='2026-11-01' and a['weights'][1]['min']==3.8
            passed('10 period weight comparisons retain every original row')
            # 11. Activity types and unknown duration are not blended or rounded into false zero.
            assert a['activities'][0][0]=={'kind':'walk','count':2,'unknown':1,'seconds':'120'}
            assert a['activities'][0][1]['seconds']=='180' and a['activities'][1][0]['seconds']=='60'
            passed('11 walk/play period comparisons with unknown duration')
            # 12. Exact cents and foreign-currency exclusion, including sums beyond safe integer.
            assert a['funds'][0]=={'deposit':'100000','expense':'25000','net':'75000','unknown':0,'otherCurrency':1}
            assert a['funds'][1]['net']=='10000'
            huge=ev("PawDaysRecordReview.fundStats([{type:'fund',currency:'TWD',kind:'expense',minor:Number.MAX_SAFE_INTEGER},{type:'fund',currency:'TWD',kind:'expense',minor:Number.MAX_SAFE_INTEGER}])")
            assert huge['expense']=='18014398509481982'
            passed('12 exact cash-flow comparison and currency isolation')
            cats={r['category']:r['minor'] for r in a['categories'][0]}
            assert cats=={'醫療':'20000','未分類':'5000'}
            expect(pane.locator('[data-review-panel]')).to_contain_text('NT$100.00')
            passed('13 category changes retain historical and uncategorised expenses')
            # 14. No creation-time fallback or fabricated adherence record.
            tab('medication')
            body=pane.locator('[data-review-panel]').inner_text()
            assert '已給 1 / 略過 1 / 未確認 1' in body and '2026-11-04T08:05:00+08:00' in body
            assert '2026-11-05T01:00:00Z' not in body
            passed('14 actual-vs-scheduled medication list without inferring missing doses')

            # 15. Scope-specific presets; failed writes retain the name and do not claim success.
            tab('presets')
            pf=pane.locator('[data-record-review-preset]')
            pf.locator('[name=review_preset_name]').fill('自訂期間')
            ev("()=>{window.__reviewSet=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k.startsWith('pawdays-record-review-presets:'))throw Error('synthetic quota');return __reviewSet.call(this,k,v)}}")
            pf.locator('button[type=submit]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('未能保存')
            assert pf.locator('[name=review_preset_name]').input_value()=='自訂期間'
            ev('()=>{Storage.prototype.setItem=__reviewSet}')
            pf.locator('button[type=submit]').click()
            expect(pane.locator('[data-review-action=preset-load]')).to_have_count(1)
            stored=ev("Object.entries(localStorage).find(([k])=>k.startsWith('pawdays-record-review-presets:'))")
            assert stored and 'review-pet-a' in stored[0] and 'dose-given' not in stored[1]
            assert json.loads(stored[1])['items'][0]['range']=='custom'
            pane.locator('[data-review-action=preset-load]').click()
            assert pane.locator('[name=review_from]').input_value()=='2026-11-01'
            pane.locator('[data-review-action=preset-delete]').click()
            expect(pane.locator('[data-review-action=preset-load]')).to_have_count(0)
            # Relative ranges follow today instead of silently retaining an old end date.
            pane.locator('[data-review-range="30"]').click()
            pf=pane.locator('[data-record-review-preset]')
            pf.locator('[name=review_preset_name]').fill('最近三十天')
            pf.locator('button[type=submit]').click()
            expect(pane.locator('[data-review-action=preset-load]')).to_have_count(1)
            page.clock.set_fixed_time('2026-11-06T12:00:00+08:00')
            pane.locator('[data-review-action=preset-load]').click()
            assert pane.locator('[name=review_from]').input_value()=='2026-10-08'
            assert pane.locator('[name=review_to]').input_value()=='2026-11-06'
            page.clock.set_fixed_time('2026-11-05T12:00:00+08:00')
            apply_range()
            pane.locator('[data-review-action=preset-delete]').click()
            expect(pane.locator('[data-review-action=preset-load]')).to_have_count(0)
            # Corrupt/future preference fields cannot be copied into report metadata or overwritten.
            key=ev("Object.keys(localStorage).find(k=>k.startsWith('pawdays-record-review-presets:'))")
            valid_preset={'name':'malformed','range':'7','from':'2026-10-30','to':'2026-11-05','sources':['health'],'privacy':{'notes':False,'names':False,'clinic':False,'recorder':False}}
            for bad in [{'version':1,'items':[None]}, {'version':1,'items':[{**valid_preset,'privacy':{**valid_preset['privacy'],'private_data':'PRIVATE_FORGED_FIELD'}}]}, {'version':1,'items':[],'extra':'PRIVATE_FORGED_FIELD'}]:
                value=json.dumps(bad,ensure_ascii=False)
                ev('([key,value])=>localStorage.setItem(key,value)',[key,value])
                pane.locator('[data-review-action=presets-reload]').click()
                expect(pane.locator('[data-review-error]')).to_be_visible()
                assert ev('(key)=>localStorage.getItem(key)',key)==value
                assert 'PRIVATE_FORGED_FIELD' not in pane.inner_text()
            ev('(key)=>localStorage.setItem(key,JSON.stringify({version:1,items:[]}))',key)
            pane.locator('[data-review-action=presets-reload]').click()
            for i in range(8):
                pf=pane.locator('[data-record-review-preset]')
                pf.locator('[name=review_preset_name]').fill('範本 '+str(i))
                pf.locator('button[type=submit]').click()
                expect(pane.locator('[data-review-action=preset-load]')).to_have_count(i+1)
            pf=pane.locator('[data-record-review-preset]')
            pf.locator('[name=review_preset_name]').fill('第九個不應保存')
            pf.locator('button[type=submit]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('最多保存 8 個')
            assert pf.locator('[name=review_preset_name]').input_value()=='第九個不應保存'
            assert len(json.loads(ev('(key)=>localStorage.getItem(key)',key))['items'])==8
            ev('(key)=>localStorage.setItem(key,JSON.stringify({version:1,items:[]}))',key)
            pane.locator('[data-review-action=presets-reload]').click()
            assert ev('JSON.stringify(meta.state)')==original
            passed('15 scoped preset save/load/remove and quota recovery')

            # 16. Invalid dates, duplicate IDs and invalid values never leak raw JS values.
            ev("""()=>{const id=currentPet().id;meta.state.health_records.push({id:'bad-date',pet_id:id,kind:'weight',occurred_on:'2026-02-30',weight_kg:4},{id:'bad-weight',pet_id:id,kind:'weight',occurred_on:'2026-11-05',weight_kg:-1});meta.state.fund_transactions.push({...meta.state.fund_transactions[1]});meta.state.health_observations.push({id:'bad-status',pet_id:id,kind:'water',status:'made-up',occurred_on:'2026-11-05'})}""")
            changed=ev('JSON.stringify(meta.state)')
            apply_range()
            tab('quality')
            text=pane.locator('[data-review-panel]').inner_text()
            for label in ['日期無法辨識','重複的紀錄編號','體重數值無法統計','觀察狀態無法辨識','找不到目前毛孩的藥品']:
                assert label in text, label
            assert all(x not in text for x in ['[object Object]','NaN','Infinity','bad-weight'])
            assert ev('JSON.stringify(meta.state)')==changed
            assert analysis()['observations'][0][1]['known']==1
            ev('(raw)=>{meta.state=JSON.parse(raw)}',original)
            apply_range()
            passed('16 read-only integrity checks with no guessed values or mutations')

            # File invalidation is checked at the actual user tap, not just preparation time.
            tab('records')
            prepare('csv')
            ev("meta.state.diary_entries[0].note+=' changed elsewhere'")
            downloads=[];page.on('download',lambda d:downloads.append(d))
            pane.locator('[data-review-download]').first.click()
            expect(pane.locator('[data-review-error]')).to_contain_text('紀錄已變更')
            assert not downloads and pane.locator('[data-review-download]').count()==0
            ev('(raw)=>{meta.state=JSON.parse(raw)}',original)
            apply_range()

            # Changing privacy while a file is being prepared invalidates that pending job.
            ev("()=>{window.__reviewRAF=requestAnimationFrame;window.__reviewFrame=null;window.requestAnimationFrame=callback=>{window.__reviewFrame=callback;return 123}}")
            pane.locator('[data-review-export=json]').click()
            expect(pane.locator('[data-review-export=json]')).to_be_disabled()
            pane.locator('[data-review-privacy=notes]').uncheck()
            ev('()=>{window.requestAnimationFrame=__reviewRAF;__reviewFrame(performance.now())}')
            expect(pane.locator('[data-review-export=json]')).to_be_enabled()
            assert pane.locator('[data-review-download]').count()==0

            # Oversize output fails before creating a link; no truncation or original-record writes.
            ev("meta.state.diary_entries[0].note='Z'.repeat(2*1024*1024)")
            big_state=ev('JSON.stringify(meta.state)')
            apply_range()
            pane.locator('[data-review-privacy=notes]').check()
            pane.locator('[data-review-export=json]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('超過 2 MB')
            assert pane.locator('[data-review-download]').count()==0 and ev('JSON.stringify(meta.state)')==big_state
            ev('(raw)=>{meta.state=JSON.parse(raw)}',original)
            apply_range()

            # A stale pet/account view cannot export or retain the other pet’s presets.
            prepare('json')
            ev("meta.currentPet='review-pet-b'")
            pane.locator('[data-review-download]').first.click()
            expect(page.locator('[data-record-review-root]')).to_have_count(0)
            ev("meta.currentPet='review-pet-a';meta.mode='cloud';meta.user={id:'cloud-other'};meta.cloudStatus='ready';currentPet().owner_id='cloud-owner'")
            blocked=ev("(()=>{try{PawDaysRecordReview.open();return ''}catch(e){return e.message}})()")
            assert '主照顧者' in blocked
            ev("delete currentPet().owner_id;meta.mode='guest';meta.user=null;meta.tab='health';render()")
            page.locator('[data-record-review-entry]').click()
            apply_range()

            # A queued template save must recheck its original view after acquiring the lock.
            tab('presets')
            ev("""()=>{window.__reviewLocksDescriptor=Object.getOwnPropertyDescriptor(navigator,'locks');Object.defineProperty(navigator,'locks',{configurable:true,value:{request:(_name,callback)=>new Promise((resolve,reject)=>{window.__releaseReviewLock=()=>{try{resolve(callback())}catch(e){reject(e)}}})}})}""")
            pf=pane.locator('[data-record-review-preset]')
            pf.locator('[name=review_preset_name]').fill('不可串到另一隻')
            pf.locator('button[type=submit]').click()
            ev("meta.currentPet='review-pet-b';PawDaysRecordReview.open()")
            ev('()=>{__releaseReviewLock();if(__reviewLocksDescriptor)Object.defineProperty(navigator,"locks",__reviewLocksDescriptor);else delete navigator.locks}')
            tab('presets')
            assert pane.locator('[data-review-action=preset-load]').count()==0
            assert '不可串到另一隻' not in pane.inner_text()
            ev("meta.currentPet='review-pet-a';PawDaysRecordReview.open()")
            apply_range()

            # Unavailable cloud observations are not presented as a verified zero.
            ev("meta.mode='cloud';meta.user={id:'review-owner'};meta.cloudStatus='ready';currentPet().owner_id='review-owner';meta.observationSchema=false;PawDaysRecordReview.open()")
            expect(pane.locator('[name=review_source][value=observations]')).to_be_disabled()
            assert not pane.locator('[name=review_source][value=observations]').is_checked()
            tab('compare')
            expect(pane.locator('[data-review-panel]')).to_contain_text('沒有納入日常觀察來源')
            ev("close();delete currentPet().owner_id;meta.mode='guest';meta.user=null;PawDaysRecordReview.open()")
            apply_range()

            ev('meta.busy=true')
            pane.locator('[data-review-export=json]').click()
            expect(pane.locator('[data-review-error]')).to_contain_text('仍在儲存')
            assert pane.locator('[data-review-download]').count()==0
            assert pane.locator('[name=review_from]').input_value()=='2026-11-01'
            ev('meta.busy=false')
            apply_range()

            # Returning from a cached page keeps controls usable but revokes prepared files.
            prepare('csv')
            ev("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
            assert pane.locator('[data-review-download]').count()==0
            prepare('csv')
            assert pane.locator('[data-review-download]').count()==1

            # Buttons, fields, focus and all six tabs work at phone widths and enlarged text.
            for width in (320,390,430):
                page.set_viewport_size({'width':width,'height':844})
                for view in ('records','coverage','compare','medication','quality','presets'):
                    tab(view)
                    assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1'),(width,view)
                sizes=pane.locator('button:visible').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)')
                assert all(h>=43.9 for h in sizes),sizes
            pane.evaluate("n=>n.style.fontSize='200%'")
            assert page.locator('.modal').evaluate('n=>n.scrollWidth<=n.clientWidth+1')
            pane.locator('[data-review-tab=presets]').focus()
            pane.locator('[data-review-tab=presets]').press('ArrowLeft')
            assert pane.locator('[data-review-tab=quality]').get_attribute('aria-selected')=='true'
            assert pane.locator('[data-review-tab=quality]').evaluate('n=>n===document.activeElement')
            # New controls and CSV headers follow English without translating original pet records.
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');PawDaysRecordReview.open()")
            expect(page.locator('.modal-top h3')).to_have_text('Record review and comparison')
            assert pane.locator('[name=review_source][value=fund]').locator('..').inner_text()=='Fund transactions'
            english_csv=download('csv').decode('utf-8-sig')
            assert next(csv.reader(io.StringIO(english_csv)))[0:2]==['Type','Date']
            assert ev('JSON.stringify(meta.state)')==original
            assert len(results)==16,results
            assert not errors,errors
        finally:
            browser.close()
            server.shutdown()
            server.server_close()
    print('PASS record review: 16 features, real files, privacy/isolation, failure recovery, mobile controls and unchanged records',flush=True)
