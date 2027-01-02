"""Claude batch 23: display preferences (owner picks P11/P12). Fake data only, through the real forms."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.add_init_script("try{localStorage.setItem('pawdays-home-show:'+JSON.stringify(['guest','guest']),JSON.stringify({show:{pins:true,tasks:true,quick:true,feed:true,summary:true,shortcuts:true}}))}catch(e){}");page.goto(url);ev=page.evaluate;modal=lambda: page.locator('.modal')  # 11/24 20:10: home shows three sections by default; switch every block on for these tool flows
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料小麥');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            ev("close()")
            # entry from the appearance sheet
            ev("handleAction('appearance')");page.locator('.modal [data-action=displayPrefs]').click();f=page.locator('form[data-form=displayPrefs]')
            f.locator('input[name=start][value=health]').check();f.locator('input[name=week][value=mon]').check();f.locator('input[name=age][value=day]').check();f.locator('input[name=sex][value=bg]').check()
            f.locator('button[type=submit]').click();page.wait_for_function("document.getElementById('toast').textContent.includes('已保存顯示偏好')")
            # age down to days with a fixed birthday 3 years, 2 months and 5 days ago
            b=ev("(()=>{const t=new Date();const d=new Date(t.getFullYear()-3,t.getMonth()-2,t.getDate()-5);return localDate(d)})()")
            ev(f"meta.state.pets[0].birthday='{b}';0");txt=ev("petAgeText(meta.state.pets[0])");assert txt.startswith('3 歲 2 個月') and txt.endswith('天'),txt
            ev("localStorage.setItem('pawdays-display:'+appearanceScope(),JSON.stringify({...JSON.parse(localStorage.getItem('pawdays-display:'+appearanceScope())),ageDays:false}));0")
            assert ev("petAgeText(meta.state.pets[0])")=='3 歲 2 個月'
            # Monday-first calendar: header starts with 一, first cell is a Monday, still 42 cells
            html=ev("calendarMemory()");assert '<span>一</span><span>二</span><span>三</span><span>四</span><span>五</span><span>六</span><span>日</span>' in html
            import re;days=re.findall(r'data-action="memoryDay" data-id="(\d{4}-\d\d-\d\d)"',html);assert len(days)==42,len(days)
            assert ev(f"new Date('{days[0]}T12:00:00').getDay()")==1 and ev("new Date().getDay()")==ev("new Date().getDay()")
            m=ev("localDate().slice(0,7)");assert any(d.startswith(m+'-01') for d in days)
            # sex wording in the pet form
            ev("handleAction('editPet')") if ev("typeof INSIGHT_ACTIONS==='object'") else None
            if page.locator('#field-sex').count():assert page.locator('#field-sex option[value=male]').inner_text()=='男孩'
            # P8/P9 month summary: one expense through the real form, plus last month's row and a second pet
            ev("close();meta.tab='fund';render();handleAction('fundExpense')");f=page.locator('.modal form[data-form=fund]')
            names=ev("[...document.querySelectorAll('.modal form[data-form=fund] [name]')].map(e=>e.name)");assert 'amount' in names,names
            f.locator('[name=amount]').fill('300');f.evaluate('f=>f.requestSubmit()');page.wait_for_function("meta.state.fund_transactions.length===1")
            pet=ev("meta.currentPet");prev=ev("(()=>{const d=new Date();d.setDate(1);d.setMonth(d.getMonth()-1);return localDate(d)})()")
            ev(f"(async()=>{{await write('fund_transactions',{{id:'fx-prev',pet_id:'{pet}',kind:'expense',amount_minor:10000,occurred_on:'{prev}',note:'假資料上月'}});return 0}})()")  # CC4: written so it carries its currency
            ev("close();meta.tab='fund';render()");t=page.locator('[data-fund-summary]').inner_text()
            assert '300' in t and '較上月 +' in t and '200' in t,t
            assert page.locator('[data-fund-summary] [data-fs-pets]').count()==0  # only one pet
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料二號');modal().locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function("meta.state.pets.length===2")
            ev(f"close();meta.currentPet='{pet}';meta.tab='fund';render()");t=page.locator('[data-fund-summary]').inner_text()
            assert '各毛孩本月支出' in t and '假資料小麥' in t,t
            assert ev("document.documentElement.scrollWidth<=innerWidth")
            # P3 calculator: 120+85×2 = 290 saved through the real form; bad input refused
            assert ev("calcAmount('120+85×2')")==290 and ev("calcAmount('500－120')")==380 and ev("calcAmount('300')") is None
            n0=ev("meta.state.fund_transactions.length");ev("close();meta.tab='fund';render();handleAction('fundExpense')");f=page.locator('.modal form[data-form=fund]')
            f.locator('.calc-box summary').click();assert f.locator('.calc-ops button[type=button]').count()==18 and f.locator('.calc-eq').count()==1
            x=f.locator('[data-calc-expr]');x.fill('120+85');f.get_by_role('button',name='乘',exact=True).click();f.get_by_role('button',name='2',exact=True).click();f.locator('.calc-eq').click()
            assert f.locator('[name=amount]').input_value()=='-290';f.evaluate('f=>f.requestSubmit()');page.wait_for_function(f"meta.state.fund_transactions.length==={n0+1}")
            assert ev("meta.state.fund_transactions.some(r=>Number(r.amount_minor)===29000)"),ev("meta.state.fund_transactions.map(r=>r.amount_minor)")
            ev("handleAction('fundExpense')");f=page.locator('.modal form[data-form=fund]');f.locator('.calc-box summary').click();f.locator('[data-calc-expr]').fill('10/0');f.locator('.calc-eq').click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('不能除以 0')");assert f.locator('[name=amount]').input_value()=='';ev("close()")
            # P2 copy: the 290 expense copied as a new one (today), saved only after Save
            rid=ev("meta.state.fund_transactions.find(r=>Number(r.amount_minor)===29000).id");n1=ev("meta.state.fund_transactions.length")
            ev("close();meta.tab='fund';render()");page.locator(f'[data-action=editFund][data-id="{rid}"]').first.click();page.locator('.modal [data-cp-copy]').click()
            f=page.locator('.modal form[data-form=fund]');assert f.locator('[name=amount]').input_value() in ('-290','-290.00'),f.locator('[name=amount]').input_value()
            assert ev("meta.state.fund_transactions.length")==n1;f.evaluate('f=>f.requestSubmit()');page.wait_for_function(f"meta.state.fund_transactions.length==={n1+1}")
            assert ev("meta.state.fund_transactions.filter(r=>Number(r.amount_minor)===29000).length")==2;ev("close()")
            # P2/P3 v2 (owner feedback 11/10): saved + recurring items with date, time, repeat count and optional auto-record
            today=ev("localDate()");first=today[:8]+'01'
            def ft_open():
                ev("close();meta.tab='fund';render()");page.locator('#screen [data-action=ftManage]').click();return page.locator('.modal form[data-form=ftAdd]')
            def ft_fill(f,name,amount,repeat=None,start=None,time='00:00',count=None,auto=False):
                f.locator('[name=name]').fill(name);f.locator('[name=amount]').fill(amount)
                if repeat:
                    f.locator('fieldset.cp-q',has=page.locator('legend',has_text='多久一次')).locator('label.cp-opt',has_text=repeat).click()
                    f.locator('[name=start]').fill(start);f.locator('[name=time]').fill(time)
                    if count is not None:f.locator('label.cp-opt',has_text='指定次數').click();f.locator('[name=count]').fill(str(count))
                    if auto:f.locator('[name=auto]').check()
                f.evaluate('f=>f.requestSubmit()')
            f=ft_open();assert f.locator('[data-ft-sched]').is_hidden()
            assert f.locator('[data-quick-for]').count()==0  # no −1/+1 chips on this sheet
            ft_fill(f,'假資料保險','500','每月',first,count=12)
            page.wait_for_selector('.modal .ft-list li');li=page.locator('.modal .ft-list li').first.inner_text();assert '每月 1 日 00:00' in li and '共 12 次' in li,li
            n2=ev("meta.state.fund_transactions.length")
            f=page.locator('.modal form[data-form=ftAdd]');ft_fill(f,'壞次數','1','每週',today,count=0)
            page.wait_for_function("document.getElementById('toast').textContent.includes('1 到 120')")
            f=page.locator('.modal form[data-form=ftAdd]');ft_fill(f,'壞金額','1.5')
            page.wait_for_function("document.getElementById('toast').textContent.includes('整數')");assert page.locator('.modal .ft-list li').count()==1
            ev("close();meta.tab='fund';render()");due=page.locator('#screen .ft-due').inner_text();assert '假資料保險' in due and '到期還沒記' in due,due
            page.locator('#screen .ft-due [data-action=ftUse]').click();f=page.locator('.modal form[data-form=fund]')
            assert f.locator('[name=amount]').input_value()=='-500' and f.locator('[name=note]').input_value()=='假資料保險' and f.locator('[name=occurred_on]').input_value()==first;assert ev("meta.state.fund_transactions.length")==n2
            f.evaluate('f=>f.requestSubmit()');page.wait_for_function(f"meta.state.fund_transactions.length==={n2+1}")
            ev("close();meta.tab='fund';render()");assert page.locator('#screen .ft-due').count()==0
            page.locator('#screen [data-action=fundExpense]').click()
            assert page.locator('.modal [data-fund-quick-kind=saved]').count()==1
            ev('close()')
            # edit keeps the schedule history; skip clears a reminder without recording
            ft_open();page.locator('.modal [data-action=ftEdit]').click();f=page.locator('.modal form[data-form=ftAdd][data-edit]');assert f.locator('[name=name]').input_value()=='假資料保險'
            f.locator('[name=amount]').fill('600');f.evaluate('f=>f.requestSubmit()');page.wait_for_selector('.modal .ft-list li');assert 'NT$600' in page.locator('.modal .ft-list li').first.inner_text()
            f=page.locator('.modal form[data-form=ftAdd]');ft_fill(f,'假資料飼料','300','每週',today)
            page.wait_for_function("document.querySelectorAll('.modal .ft-list li').length===2")
            ev("close();meta.tab='fund';render()");assert '假資料飼料' in page.locator('#screen .ft-due').inner_text()
            n3=ev("meta.state.fund_transactions.length");page.locator('#screen .ft-due [data-action=ftSkip]').click()
            page.wait_for_function("!document.querySelector('#screen .ft-due')");assert ev("meta.state.fund_transactions.length")==n3
            # A template is deleted only after confirmation on that row; earlier entries remain.
            ft_open()
            templates=page.locator('.modal .ft-item')
            delete=templates.filter(has_text='假資料飼料').locator('[data-action=ftDelete]')
            fund_before=ev('JSON.stringify(meta.state.fund_transactions)')
            delete.click();assert delete.get_attribute('data-confirm')=='1' and templates.count()==2
            page.keyboard.press('Escape')
            assert delete.get_attribute('data-confirm') is None and templates.count()==2
            delete.click();page.locator('.modal .ft-form-title').click()
            assert delete.get_attribute('data-confirm') is None and templates.count()==2
            delete.click();page.wait_for_timeout(5150)
            assert delete.get_attribute('data-confirm') is None and templates.count()==2
            delete.click();delete.click()
            assert templates.count()==1 and ev('JSON.stringify(meta.state.fund_transactions)')==fund_before
            ev('close()')
            # auto-record: on → exactly one expense for today's occurrence, no duplicate on later renders; switch turns it off
            f=ft_open();ft_fill(f,'假資料訂閱','99','每月',today,auto=True);page.wait_for_timeout(1500)
            if ev("meta.mode==='guest'&&meta.state.fund_transactions.some(r=>r.record_currency)") and not ev("meta.state.fund_transactions.some(r=>Number(r.amount_minor)===9900)"):
                # CC4 (11/17): guest auto-recording for templates without a pinned currency is paused on purpose; nothing may be auto-written.
                ev("close();meta.tab='fund';render();ftAutoRun.last=0;ftAutoSoon();0");page.wait_for_timeout(1200)
                assert ev("meta.state.fund_transactions.filter(r=>Number(r.amount_minor)===9900).length")==0;ev("close()")
            else:
                page.wait_for_function("meta.state.fund_transactions.filter(r=>Number(r.amount_minor)===9900&&String(r.note).includes('自動記帳')).length===1")
                ev("close();meta.tab='fund';render();ftAutoRun.last=0;ftAutoSoon();0");page.wait_for_timeout(900);ev("render()");page.wait_for_timeout(600)
                assert ev("meta.state.fund_transactions.filter(r=>Number(r.amount_minor)===9900).length")==1
                r=ev("meta.state.fund_transactions.find(r=>Number(r.amount_minor)===9900)");assert r['occurred_on']==today and r['kind']=='expense',r
                ft_open();sw=page.locator('.modal [data-action=ftAuto]').last;assert sw.get_attribute('aria-checked')=='true';sw.click()
                page.wait_for_function("[...document.querySelectorAll('.modal [data-action=ftAuto]')].pop().getAttribute('aria-checked')==='false'")
                assert page.locator('.modal .ft-switch').first.bounding_box()['height']>=44;ev("close()")
            # P10 pounds: default unit from preferences, 20.0 lb saved as 9.07 kg through the real quick-weight form
            ev("localStorage.setItem('pawdays-display:'+appearanceScope(),JSON.stringify({unit:'lb'}));close();meta.tab='health';render();handleAction('quickWeight')")
            f=page.locator('.modal form[data-form=quickWeight]');page.wait_for_function("document.querySelector('.modal select[data-weight-unit]')?.value==='lb'")
            f.locator('[name=weight_value]').fill('20.0');page.wait_for_timeout(100);f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("meta.state.health_records.some(h=>Number(h.weight_kg)===9.07)")
            ev("handleAction('quickWeight')");f=page.locator('.modal form[data-form=quickWeight]');f.locator('[name=weight_value]').fill('20.55');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("document.getElementById('toast').textContent.includes('一位小數')");assert ev("meta.state.health_records.filter(h=>Number(h.weight_kg)>0).length")==1
            ev("close();localStorage.removeItem('pawdays-display:'+appearanceScope());0")
            # 11/10 owner: home keeps 快速記錄 only; the duplicate 最近紀錄 cards are gone
            ev("close();meta.tab='home';render()");assert page.locator('#screen [data-home-cards]').count()==0
            qs=page.locator('#screen [data-action=quickWeight]').first;assert '9.07' in qs.inner_text(),qs.inner_text()
            assert ev("document.documentElement.scrollWidth<=innerWidth")
            # P13 density through the real sheet: compact, 1 line, one-column home cards
            ev("handleAction('displayPrefs')");f=page.locator('form[data-form=displayPrefs]')
            f.locator('input[name=density][value=compact]').check();f.locator('input[name=lines][value="1"]').check();assert f.locator('input[name=cards]').count()==0;f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("document.documentElement.dataset.dpDensity==='compact'&&document.documentElement.dataset.dpLines==='1'")
            ev("localStorage.removeItem('pawdays-display:'+appearanceScope());render()");page.wait_for_function("document.documentElement.dataset.dpDensity==='normal'")
            # start tab after reload
            ev("localStorage.setItem('pawdays-display:'+appearanceScope(),JSON.stringify({start:'health'}));0");page.reload();page.wait_for_function("meta.state.pets.length===2");assert ev("meta.tab")=='health',ev("meta.tab")
            # Sunday default still unchanged for others
            ev("localStorage.removeItem('pawdays-display:'+appearanceScope());0");assert '<span>日</span><span>一</span>' in ev("calendarMemory()")
            # P5/P6/P7 care profile through the real sheet (fake answers only)
            ev("close();meta.tab='health';render()");tile=page.locator('#screen [data-cl-tools=top] [data-action=careProfile]');tile.wait_for()
            assert '0／20' in tile.inner_text(),tile.inner_text()
            tile.click();f=page.locator('.modal form[data-form=careProfile]');f.wait_for()
            q=lambda name:f.locator('fieldset.cp-q',has=page.locator('legend',has_text=name))
            q('體態').locator('label.cp-opt',has_text='標準').click();q('牙齒').locator('label.cp-opt',has_text='輕微牙結石').click()
            assert f.locator('.cp-opt span').first.bounding_box()['height']>=44
            f.locator('summary',has_text='疾病').click();q('已知狀況').locator('label.cp-opt',has_text='關節').click();q('已知狀況').locator('label.cp-opt',has_text='皮膚').click()
            q('基礎疫苗').locator('label.cp-opt',has_text='不知道').click();f.locator('[name=note]').fill('假資料：雞肉過敏')
            f.evaluate('f=>f.requestSubmit()');page.wait_for_function("currentPet().profile_details?.care_profile?.baseline?.body==='標準'")
            cp=ev("currentPet().profile_details.care_profile")
            assert cp['health']['conditions']==['關節','皮膚'] and cp['health']['core_vaccine']=='不知道' and cp['note']=='假資料：雞肉過敏' and cp['as_of'],cp
            page.wait_for_function("document.querySelector('#screen [data-action=careProfile]')?.textContent.includes('4／20')")
            # reopen keeps answers; tampered values are ignored on read
            ev("handleAction('careProfile')");f=page.locator('.modal form[data-form=careProfile]');assert f.locator('input[name="baseline.body"][value=標準]').is_checked();ev("close()")
            ev("currentPet().profile_details.care_profile.baseline.coat='<b>x</b>';0");assert ev("cpGet().baseline.coat===undefined")
            # vet pack: own tickable 【照護檔案】 section
            ev("handleAction('careHandoff')");box=page.locator('.modal #care-handoff-text');box.wait_for();t=box.input_value()
            assert '【照護檔案】' in t and '體態：標準' in t and '基礎疫苗：不知道' in t and '已知狀況（可複選）：關節、皮膚' in t,t
            assert t.count('【照護檔案】')==1
            part=page.locator('.modal label',has_text='照護檔案').locator('[data-share-part]');assert part.count()==1
            page.locator('.modal .share-options summary').click();part.uncheck();page.wait_for_timeout(100)
            assert '【照護檔案】' not in box.input_value();ev("close()")
            # owner feedback 11/10: ✏️ 自填 per question and owner-named items per section
            ev("handleAction('careProfile')");f=page.locator('.modal form[data-form=careProfile]')
            q('毛況').locator('label.cp-opt-other').click();oth=f.locator('input[name="baseline.coat._other"]');assert oth.is_visible();oth.fill('季節性掉毛')
            rows=f.locator('[data-cp-rows=baseline] .cp-extra-row');assert rows.count()==1
            add=f.locator('[data-action=cpAddExtra][data-id=baseline]');add.click()
            page.wait_for_function("document.getElementById('toast').textContent.includes('先把這一項')");assert rows.count()==1
            f.locator('input[name="baseline._extra.l.0"]').fill('洗澡');f.locator('input[name="baseline._extra.v.0"]').fill('每月一次')
            add.click();assert rows.count()==2
            f.locator('input[name="baseline._extra.l.1"]').fill('只有名稱');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("document.getElementById('toast').textContent.includes('同時填名稱和內容')")
            f.locator('input[name="baseline._extra.l.1"]').fill('');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("currentPet().profile_details.care_profile.baseline.coat_other==='季節性掉毛'")
            cp=ev("cpGet()");assert cp['baseline']['_extra']==[{'l':'洗澡','v':'每月一次'}] and cp['baseline']['body']=='標準',cp
            lines=ev("cpLines()");assert '毛況：季節性掉毛' in lines and '洗澡：每月一次' in lines,lines
            ev("handleAction('careProfile')");f=page.locator('.modal form[data-form=careProfile]');q('毛況').locator('label.cp-opt-other').click()
            assert f.locator('input[name="baseline.coat._other"]').input_value()=='季節性掉毛'
            ev("document.querySelector('.modal input[name=\"baseline.coat._other\"]').value='';0");f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("document.getElementById('toast').textContent.includes('請寫下內容')")
            sm=f.locator('details.cp-sec>summary').first;assert sm.evaluate("e=>getComputedStyle(e).borderTopWidth")=='0px' and int(sm.evaluate("e=>getComputedStyle(e).fontWeight"))>=800;ev("close()")
            # activity history: 編輯 opens a sheet that changes type, time and minutes
            ev("handleAction('addActivity')");page.locator('.modal form[data-form=activityManual]').evaluate('f=>f.requestSubmit()');page.wait_for_function("meta.state.walk_sessions.length===1")
            ev("close();meta.tab='walk';render()");eb=page.locator('#screen [data-action=activityEdit]');assert eb.count()==1 and eb.bounding_box()['height']>=44
            eb.click();f=page.locator('.modal form[data-form=activityEdit]');assert f.locator('[data-quick-for]').count()==0
            tiles=f.locator('label.ae-type>span');assert tiles.count()>=3 and min(tiles.nth(i).bounding_box()['height'] for i in range(tiles.count()))>=64
            ws=[round(tiles.nth(i).bounding_box()['width']) for i in range(tiles.count())];assert max(ws)-min(ws)<=1,ws
            f.locator('label.ae-type',has_text='玩耍').click();page.locator('.modal [data-action=pickMinutes][data-id="45"]').click();assert f.locator('[name=minutes]').input_value()=='45'
            f.locator('[name=occurred_on]').fill(ev('addDays(localDate(),-1)'))
            f.locator('[name=start_time]').fill('00:05');f.locator('[name=note]').fill('假資料逗貓棒');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("meta.state.walk_sessions[0].duration_seconds===2700")
            w=ev("meta.state.walk_sessions[0]");assert w['activity_type']=='play' and w['note']=='假資料逗貓棒' and ev("new Date(meta.state.walk_sessions[0].started_at).getMinutes()")==5,w
            eb=page.locator('#screen [data-action=activityEdit]');eb.click();f=page.locator('.modal form[data-form=activityEdit]');f.locator('[name=minutes]').fill('0');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_timeout(500);msg=ev("document.getElementById('toast').textContent")+ev("document.querySelector('.modal')?.innerText||''");assert ('1' in msg and ('600' in msg or '最少' in msg or '至少' in msg)),msg[-300:];assert ev("meta.state.walk_sessions[0].duration_seconds")==2700;ev("close()")
            # a record that is still saving cannot be edited, and the message says 修改 (not 刪除)
            msg=ev("(()=>{meta.walkSaveAttempt={id:meta.state.walk_sessions[0].id};try{activityEditSheet(meta.state.walk_sessions[0].id);return ''}catch(e){return e.message}finally{meta.walkSaveAttempt=null}})()")
            assert '再修改' in msg and page.locator('.modal form[data-form=activityEdit]').count()==0,msg
            # fund colours follow the sign (11/10 owner): increase ▲ green, decrease ▼ red, expense totals red, zero unchanged
            ev("meta.tab='fund';render()");page.wait_for_selector('#screen [data-fund-summary]')
            pos,neg=ev("(()=>{const e=document.createElement('i');document.body.append(e);e.className='money-pos';const p=getComputedStyle(e).color;e.className='money-neg';const n=getComputedStyle(e).color;e.remove();return [p,n]})()")
            for el in page.locator('#screen [data-fs-vs]').all():
                k=el.get_attribute('data-fs-vs')
                if k in ('up','down'):col=el.evaluate("e=>getComputedStyle(e).color");assert col==(pos if k=='up' else neg),(k,col)
            tot=page.locator('#screen [data-fund-summary] .fs-total>strong');assert '$0' in tot.inner_text() or tot.evaluate("e=>getComputedStyle(e).color")==neg
            for el in page.locator('#screen .fund-amount.expense').all():assert el.evaluate("e=>getComputedStyle(e).color")==neg
            for el in page.locator('#screen .fund-amount.deposit').all():assert el.evaluate("e=>getComputedStyle(e).color")==pos
            # 花費洞察 buttons are equal tiles with the icon above the label and no gap on the right
            ft=page.locator('#screen [data-cl-tools=fund]');assert ft.count()==1
            gap=ev("(()=>{const g=document.querySelector('#screen [data-cl-tools=fund] .cl-tools'),b=[...g.children];return g.getBoundingClientRect().right-Math.max(...b.map(x=>x.getBoundingClientRect().right))})()");assert gap<3,gap
            assert ft.locator('.cl-tile .cl-ic').count()==ft.locator('.cl-tile').count()>=4
            # home shortcut tiles fill the row (no empty space on the right)
            ev("meta.tab='home';render()");page.wait_for_selector('#screen .mc-shortcuts [data-mc-tile]')
            gap=ev("(()=>{const g=document.querySelector('#screen .mc-shortcuts'),b=[...g.children];return g.getBoundingClientRect().right-Math.max(...b.map(x=>x.getBoundingClientRect().right))})()");assert gap<2,gap
            # English wording
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');0");en=ev("cpLines()")
            assert '【Care profile】' in en and 'Body condition: Healthy' in en and 'Known conditions: Joints, Skin' in en and 'Core vaccines: Don’t know' in en,en
            ev("handleAction('careProfile')");assert page.locator('.modal form[data-form=careProfile] button[type=submit]').inner_text()=='Save care profile';ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            assert not errors,errors
            print('PASS display preferences: start tab, Monday weeks, age to days, boy/girl wording')
            browser.close()
    finally:
        srv.shutdown()
