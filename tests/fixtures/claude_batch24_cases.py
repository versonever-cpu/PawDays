"""Claude batch 24: fifteen additions (fund search/estimates, activity stats/filter/repeat, vet questions,
care-profile share and jump, milestones, on this day, month moods) plus home tiles. Fake data only."""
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
            toast=lambda:ev("document.getElementById('toast').textContent")
            def wait_toast(t):page.wait_for_function("t=>document.getElementById('toast').textContent.includes(t)",arg=t)
            fits=lambda:ev("document.documentElement.scrollWidth<=innerWidth")
            col=lambda sel:ev("s=>getComputedStyle(document.querySelector(s)).color",sel)
            page.on('dialog',lambda d:d.accept())
            for name in ['假資料小麥','假資料阿福']:
                ev("handleAction('addPet')");modal().locator('[name=name]').fill(name);modal().locator('form[data-form=pet] button[type=submit]').click()
                page.wait_for_function("n=>meta.state.pets.some(p=>p.name===n)",arg=name);ev("close()")
            A,B=ev("meta.state.pets.map(p=>p.id)");ev(f"changePet('{A}')");page.wait_for_function(f"currentPet().id==='{A}'")
            pos,neg=ev("(()=>{const e=document.createElement('i');document.body.append(e);e.className='money-pos';const p=getComputedStyle(e).color;e.className='money-neg';const n=getComputedStyle(e).color;e.remove();return [p,n]})()")
            def set_twd_goal(amount):
                page.locator('#screen [data-action=fundGoal]').click()
                form=modal().locator('form[data-form=fcGoal]')
                form.locator('[name=currency]').select_option('TWD')
                form.locator('[name=amount]').fill(amount)
                form.locator('button[type=submit]').click()
                form.wait_for(state='detached')
                page.wait_for_selector('.modal [data-fc-goal]')
                ev('close()')

            def add_twd_records(rows):
                ev("""rows => {
                  const now=new Date().toISOString();
                  meta.state.fund_transactions.push(...rows.map(row=>({...row,created_at:now,record_currency:'TWD',
                    record_currency_meta:{version:1,source:'entry',operation_id:'fixture-'+row.id,updated_at:now}})));
                  render();
                }""",rows)

            # ---- fund: nothing yet -> no estimate lines, no search tile
            ev("meta.tab='fund';render()");page.wait_for_selector('#screen [data-fund-summary]')
            assert page.locator('#screen [data-action=fundSearch]').count()==0 and page.locator('#screen [data-goal-eta],#screen [data-ft-year],#screen [data-fm-cat]').count()==0
            assert page.locator('#screen [data-fund-week]').count()==0   # nothing spent this month: no extra zero line next to 「本月還沒有支出」
            # today's expense through the real form
            ev("handleAction('fundExpense')");f=page.locator('.modal form[data-form=fund]');f.locator('[name=amount]').fill('736');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("meta.state.fund_transactions.length===1");ev("close();meta.tab='fund';render()");page.wait_for_selector('#screen [data-fund-week] .money-neg')
            assert 'NT$736' in page.locator('#screen [data-fund-week]').inner_text() and col('#screen [data-fund-week] .money-neg')==neg
            # N2: goal set, records younger than two weeks -> explains when the estimate starts
            set_twd_goal('10000');page.wait_for_selector('#screen [data-goal-eta]');assert '滿兩週' in page.locator('#screen [data-goal-eta]').inner_text()
            add_twd_records(ev("""other=>{const id=currentPet().id,t=localDate(),d=n=>addDays(t,-n),pm=(()=>{const x=new Date();x.setDate(1);x.setMonth(x.getMonth()-1);return localDate(x)})();
              return [{id:'f1',pet_id:id,kind:'deposit',amount_minor:600000,occurred_on:d(80),note:'假資料存入'},{id:'f2',pet_id:id,kind:'deposit',amount_minor:300000,occurred_on:d(20),note:'假資料存入二'},
               {id:'f3',pet_id:id,kind:'expense',amount_minor:120000,occurred_on:pm,note:fundNote('expense','飼料','假資料飼料')},{id:'f5',pet_id:id,kind:'expense',amount_minor:20000,occurred_on:t,note:fundNote('expense','飼料','<img src=x onerror=window.__xss=1>零食')},
               {id:'fb',pet_id:other,kind:'expense',amount_minor:99900,occurred_on:t,note:'假資料別隻'}];
            }""",B))
            eta=page.locator('#screen [data-goal-eta]').inner_text();assert '每月淨存入約' in eta and '年' in eta and '估算' in eta and '.' not in eta.split('約')[1].split('）')[0],eta
            assert ev("document.querySelector('#screen [data-goal-eta]').parentElement.querySelectorAll('[data-goal-eta]').length")==1
            # N5: category that changed most, coloured by sign
            fc=page.locator('#screen [data-fm-cat]');assert fc.count()==1 and '飼料' in fc.inner_text() and '−NT$1,000' in fc.inner_text() and fc.get_attribute('data-fs-vs')=='down' and col('#screen [data-fm-cat]')==neg,fc.inner_text()
            # N1: search across all records
            tiles=page.locator('#screen [data-cl-tools=fund] .cl-tile');assert tiles.count()==5 and page.locator('#screen [data-cl-tools=fund] [data-action=fundSearch] .cl-ic').count()==1
            page.locator('#screen [data-action=fundSearch]').click();page.wait_for_selector('.modal [data-fund-search]')
            cnt=lambda:page.locator('.modal [data-fq-count]').inner_text()
            assert '符合 5 筆' in cnt() and '−NT$2,136' in cnt() and '+NT$9,000' in cnt() and '999' not in modal().inner_text(),cnt()
            page.locator('#fq-text').fill('飼料');page.wait_for_function("document.querySelector('.modal [data-fq-count]').textContent.includes('符合 2 筆')");assert '−NT$1,400' in cnt() and '+' not in cnt()
            assert ev("window.__xss")is None and modal().locator('img').count()==0
            assert modal().locator('.fund-amount.expense').first.evaluate("e=>getComputedStyle(e).color")==neg
            page.locator('.modal [data-action=fundSearchKind][data-id=deposit]').click();assert '沒有符合' in cnt()
            page.locator('#fq-text').fill('');page.wait_for_function("document.querySelector('.modal [data-fq-count]').textContent.includes('符合 2 筆')");assert modal().locator('.fund-amount.deposit').first.evaluate("e=>getComputedStyle(e).color")==pos
            page.locator('#fq-text').fill('6000');page.wait_for_function("document.querySelector('.modal [data-fq-count]').textContent.includes('符合 1 筆')")
            seg=modal().locator('.fq-kind button');assert min(seg.nth(i).bounding_box()['height'] for i in range(3))>=44 and fits()
            modal().locator('[data-action=editFund]').first.click();page.wait_for_selector('.modal form[data-form=fundEdit],.modal form[data-form=fund]');ev("close()")
            # N4: yearly estimate of recurring expenses (weekly with 3 times left counts 3; saved-only items do not count)
            ev("""ftSave([{id:'ft-a',name:'假資料保險',amount:500,category:'保險',repeat:'month',start:localDate(),time:'09:00',count:null,auto:false,created:localDate(),done:[]},
              {id:'ft-b',name:'假資料美容',amount:300,category:'美容',repeat:'week',start:localDate(),time:'09:00',count:3,auto:false,created:localDate(),done:[]},
              {id:'ft-c',name:'假資料零食',amount:99,category:'飼料',repeat:'none',start:localDate(),time:'09:00',count:null,auto:false,created:localDate(),done:[]}]);render();0""")
            page.wait_for_selector('#screen [data-ft-year]');fy=page.locator('#screen [data-ft-year]').inner_text();assert 'NT$6,900' in fy and 'NT$575' in fy and col('#screen [data-ft-year] .money-neg')==neg,fy
            # goal reached -> no estimate; net spending -> says so
            set_twd_goal('1');page.wait_for_selector('#screen [data-fund-summary]');assert page.locator('#screen [data-goal-eta]').count()==0
            set_twd_goal('999999')
            add_twd_records(ev("()=>[{id:'f9',pet_id:currentPet().id,kind:'expense',amount_minor:880000,occurred_on:addDays(localDate(),-3),note:'假資料手術'}]"))
            page.wait_for_selector('#screen [data-goal-eta]');assert '沒有淨存入' in page.locator('#screen [data-goal-eta]').inner_text() and fits()
            # ---- activity
            ev("""(()=>{const id=currentPet().id,iso=(n,h)=>{const x=new Date();x.setDate(x.getDate()-n);x.setHours(h,0,0,0);return x.toISOString()};
              meta.state.walk_sessions.push({id:'w1',pet_id:id,started_at:iso(0,1),duration_seconds:1800,activity_type:'walk'},{id:'w2',pet_id:id,started_at:iso(0,0),duration_seconds:5400,activity_type:'play',note:'假資料逗貓棒'},{id:'w3',pet_id:id,started_at:iso(45,9),duration_seconds:1200,activity_type:'walk'},
               {id:'wb',pet_id:'"""+B+"""',started_at:iso(0,0),duration_seconds:600,activity_type:'walk'});meta.tab='walk';render()})();0""")
            page.wait_for_selector('#screen [data-act-total]');tt=page.locator('#screen [data-act-total]').inner_text();assert '累計 3 次' in tt and '2 小時 20 分' in tt and '最長一次 90 分' in tt,tt
            assert '本月' in page.locator('#screen [data-act-month]').inner_text() or page.locator('#screen [data-act-month]').count()==1
            fb=page.locator('#screen [data-act-filter] button');assert fb.count()==3 and min(fb.nth(i).bounding_box()['height'] for i in range(3))>=44
            vis=lambda:ev("[...document.querySelectorAll('#screen [data-action=activityEdit]')].filter(b=>b.closest('.entry').getClientRects().length).map(b=>b.dataset.id)")
            assert sorted(vis())==['w1','w2','w3']
            page.locator('#screen [data-action=actFilter][data-id=play]').click();page.wait_for_function("document.querySelector('[data-act-filter-count]').textContent.includes('1')");assert vis()==['w2']
            assert page.locator('#screen [data-action=actFilter][data-id=play]').get_attribute('aria-pressed')=='true'
            # N9: repeat as a new entry today; the old one is untouched
            old=ev("JSON.stringify(meta.state.walk_sessions.find(x=>x.id==='w2'))")
            page.locator('#screen [data-action=activityEdit][data-id=w2]').click();page.wait_for_selector('.modal [data-action=activityRepeat]');modal().locator('[data-action=activityRepeat]').click()
            f=page.locator('.modal form[data-form=activityManual]');f.wait_for();assert f.locator('[name=minutes]').input_value()=='90' and f.locator('[name=activity_type]').input_value()=='play' and f.locator('[name=note]').input_value()=='假資料逗貓棒' and f.locator('[name=occurred_on]').input_value()==ev("localDate(new Date(Date.now()-90*60000))") # just ended: after midnight it began the day before
            f.locator('[name=occurred_on]').fill(ev("addDays(localDate(),-1)"));f.locator('[name=start_time]').fill('00:01');f.evaluate('f=>f.requestSubmit()');page.wait_for_function("owned('walk_sessions').length===4")
            assert ev("JSON.stringify(meta.state.walk_sessions.find(x=>x.id==='w2'))")==old and ev("meta.state.walk_sessions.filter(x=>x.pet_id===currentPet().id&&x.activity_type==='play'&&x.duration_seconds===5400).length")==2
            ev("close();meta.tab='walk';render()");page.wait_for_selector('#screen [data-act-filter]')
            page.locator('#screen [data-action=actFilter][data-id=all]').click();assert len(vis())==4
            # other pet: one type only -> no filter bar; filter choice does not leak
            # regression: activity only from two or more months ago must not repaint forever (the lifetime line is added once)
            ev(f"meta.state.walk_sessions.push({{id:'wold',pet_id:'{B}',started_at:new Date(Date.now()-120*864e5).toISOString(),duration_seconds:900,activity_type:'walk'}});meta.state.walk_sessions=meta.state.walk_sessions.filter(x=>x.id!=='wb');0")
            ev(f"changePet('{B}')");page.wait_for_function(f"currentPet().id==='{B}'");ev("meta.tab='walk';render()");page.wait_for_selector('#screen [data-act-total]');page.wait_for_timeout(400)
            assert page.locator('#screen [data-act-total]').count()==1 and page.locator('#screen [data-act-month]').count()==0
            ev(f"meta.state.walk_sessions=meta.state.walk_sessions.filter(x=>x.id!=='wold');meta.state.walk_sessions.push({{id:'wb',pet_id:'{B}',started_at:new Date().toISOString(),duration_seconds:600,activity_type:'walk'}});changePet('{A}');0");page.wait_for_function(f"currentPet().id==='{A}'")
            ev(f"changePet('{B}')");page.wait_for_function(f"currentPet().id==='{B}'");ev("meta.tab='walk';render()");page.wait_for_selector('#screen [data-act-total]')
            assert page.locator('#screen [data-act-filter]').count()==0 and '累計 1 次' in page.locator('#screen [data-act-total]').inner_text()
            try:ev("activityRepeat('w2')");raise AssertionError('other pet record was repeated')
            except Exception as e:assert '不屬於' in str(e) or 'not found' in str(e),e
            ev(f"changePet('{A}')");page.wait_for_function(f"currentPet().id==='{A}'")
            # ---- health: questions for the vet
            ev("meta.tab='health';render()");page.wait_for_selector('#screen [data-action=vetQuestions]')
            assert '想到先記下來' in page.locator('#screen [data-action=vetQuestions]').inner_text()
            health_tools=page.locator('#screen [data-cl-tools=top] .cl-tile')
            assert health_tools.count()==9 and health_tools.filter(has_text='檢驗報告').count()==1,health_tools.all_inner_texts()
            gap=ev("(()=>{const g=document.querySelector('#screen [data-cl-tools=top] .cl-tools'),b=[...g.children];return g.getBoundingClientRect().right-Math.max(...b.map(x=>x.getBoundingClientRect().right))})()");assert gap<3,gap
            page.locator('#screen [data-action=vetQuestions]').click();f=page.locator('.modal form[data-form=vetQuestions]');f.wait_for();rows=f.locator('[data-vq-rows] input');assert rows.count()==1
            add=f.locator('[data-action=vqAdd]');add.click();wait_toast('先把這一題寫完');assert rows.count()==1
            rows.nth(0).fill('假資料：藥要吃多久？');add.click();assert rows.count()==2;rows.nth(1).fill('假資料：藥要吃多久？');add.click();rows.nth(2).fill('  假資料：要回診嗎？  ')
            f.evaluate('f=>f.requestSubmit()');page.wait_for_function("vqList().length===2");assert ev("vqList()")==['假資料：藥要吃多久？','假資料：要回診嗎？']   # duplicate dropped, trimmed
            page.wait_for_function("document.querySelector('#screen [data-action=vetQuestions]').textContent.includes('已記 2 題')")
            for _ in range(2):   # opening twice never duplicates
                ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');txt=page.locator('.modal #care-handoff-text').input_value()
                i=txt.index('【想問獸醫的問題】');assert txt[i:].startswith('【想問獸醫的問題】\n• 假資料：藥要吃多久？\n• 假資料：要回診嗎？\n') and txt.count('假資料：要回診嗎？')==1,txt[i:i+90];ev("close()")
            ev("handleAction('careHandoff')");page.wait_for_selector('.modal #care-handoff-text');assert '假資料：要回診嗎' not in page.locator('.modal #care-handoff-text').input_value();ev("close()")
            ev(f"changePet('{B}')");page.wait_for_function(f"currentPet().id==='{B}'");assert ev("vqList()")==[];ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');assert '假資料：要回診嗎' not in page.locator('.modal #care-handoff-text').input_value();ev("close()")
            ev(f"changePet('{A}')");page.wait_for_function(f"currentPet().id==='{A}'")
            # at most ten; pet switched while the sheet is open -> refused; clearing removes
            ev("localStorage.setItem(vqKey(),JSON.stringify(Array.from({length:14},(_,i)=>'假資料題目'+i)));handleAction('vetQuestions')");f=page.locator('.modal form[data-form=vetQuestions]');f.wait_for()
            assert f.locator('[data-vq-rows] input').count()==10 and f.locator('[data-action=vqAdd]').is_hidden()
            ev(f"meta.currentPet='{B}';0");f.evaluate('f=>f.requestSubmit()');wait_toast('已切換');ev(f"meta.currentPet='{A}';0");assert ev("vqList().length")==10
            ev("document.querySelectorAll('.modal [data-vq-rows] input').forEach(i=>i.value='');0");f.evaluate('f=>f.requestSubmit()');page.wait_for_function("vqList().length===0&&localStorage.getItem(vqKey())===null")
            ev(f"localStorage.setItem('pawdays-vet-questions:'+appearanceScope()+':gone-pet','[\"x\"]');b12PurgePetPrefs();0");assert ev("localStorage.getItem('pawdays-vet-questions:'+appearanceScope()+':gone-pet')")is None
            # ---- care profile: jump to the first unanswered question, share what is saved
            ev("Object.defineProperty(navigator,'share',{value:undefined,configurable:true});Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__clip=t}},configurable:true});0")
            ev("handleAction('careProfile')");f=page.locator('.modal form[data-form=careProfile]');f.wait_for();jb=f.locator('[data-action=cpJump]');assert '還有 20 題' in jb.inner_text() and jb.bounding_box()['height']>=44
            f.locator('[data-action=cpShare]').click();wait_toast('還沒有已保存的內容');assert ev("window.__clip")is None
            f.locator('fieldset.cp-q',has=page.locator('legend',has_text='體態')).locator('label.cp-opt',has_text='標準').click();jb.click()
            assert ev("document.activeElement.name")=='baseline.coat' and ev("document.activeElement.closest('details').open")
            f.locator('[name=note]').fill('假資料：雞肉過敏');f.evaluate('f=>f.requestSubmit()');page.wait_for_function("cpGet().baseline?.body==='標準'")
            ev("close();handleAction('careProfile')");f=page.locator('.modal form[data-form=careProfile]');f.wait_for();assert '還有 19 題' in f.locator('[data-action=cpJump]').inner_text()
            f.locator('[data-action=cpShare]').click();page.wait_for_function("window.__clip");clip=ev("window.__clip");assert '假資料小麥' in clip and '【照護檔案】' in clip and '體態：標準' in clip and '雞肉過敏' in clip,clip
            assert fits();ev("close()")
            # ---- share sheet (work order C06): the generated file holds exactly the previewed text; an old download link dies when the selection changes or the sheet closes
            grab="u=>fetch(u).then(r=>r.text()).catch(()=> 'REVOKED')"
            ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');page.locator('.modal [data-action=prepareCareDocument]').click()
            page.wait_for_selector('.modal [data-care-document] a[download]');u1=page.locator('.modal [data-care-document] a[download]').get_attribute('href');assert u1.startswith('blob:')
            doc=ev(grab,u1);assert 'lang="zh-Hant"' in doc and '【照護檔案】' in doc and '體態：標準' in doc and '雞肉過敏' in doc and '<script' not in doc.lower(),doc[:300]
            assert page.locator('.modal [data-care-document] a[download]').get_attribute('download').endswith('.html') and page.locator('.modal [data-care-document] a[target=_blank]').get_attribute('rel')=='noopener noreferrer'
            page.locator('.modal details.share-options>summary').click();page.locator('.modal label',has_text='照護檔案').locator('[data-share-part]').uncheck()
            page.wait_for_function("!document.querySelector('.modal [data-care-document] a')");assert ev(grab,u1)=='REVOKED'   # the old link no longer works
            page.locator('.modal [data-action=prepareCareDocument]').click();page.wait_for_selector('.modal [data-care-document] a[download]');u2=page.locator('.modal [data-care-document] a[download]').get_attribute('href')
            doc2=ev(grab,u2);assert u2!=u1 and '照護檔案' not in doc2 and '雞肉過敏' not in doc2 and '想問獸醫的問題' in doc2,doc2[-300:]
            ev("close()");assert ev(grab,u2)=='REVOKED'   # closing the sheet revokes the file too
            ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text')
            # switch and tap in one step: the app also closes this sheet by itself on the next screen change, so a separate tap could find it gone
            ev(f"meta.currentPet='{B}';document.querySelector('.modal [data-action=prepareCareDocument]').click()")
            wait_toast('已切換');assert page.locator('.modal [data-care-document] a').count()==0;ev(f"meta.currentPet='{A}';close();0")
            # and that self-closing: after a switch, any screen change removes the other pet's sheet without a tap
            ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text')
            ev(f"meta.currentPet='{B}';document.getElementById('screen').append(document.createElement('i'));0");page.wait_for_function("!document.querySelector('.modal')");ev(f"meta.currentPet='{A}';render();0")
            # the way a person does it: prepared file, then the pet switched from the pets sheet with real taps
            ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');nameA,nameB=ev(f"[meta.state.pets.find(p=>p.id==='{A}').name,meta.state.pets.find(p=>p.id==='{B}').name]");assert nameA in page.locator('#care-handoff-text').input_value()
            page.locator('.modal [data-action=prepareCareDocument]').click();page.wait_for_selector('.modal [data-care-document] a[download]');u3=page.locator('.modal [data-care-document] a[download]').get_attribute('href');assert nameA in ev(grab,u3)
            ev("handleAction('pets')");page.locator(f'.modal [data-action=choosePet][data-id="{B}"]').click();page.wait_for_function(f"currentPet().id==='{B}'&&!document.querySelector('#care-handoff-text')");assert ev(grab,u3)=='REVOKED'
            ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');page.locator('.modal [data-action=prepareCareDocument]').click();page.wait_for_selector('.modal [data-care-document] a[download]')
            docB=ev(grab,page.locator('.modal [data-care-document] a[download]').get_attribute('href'));assert nameB in docB and nameA not in docB,docB[-300:]
            ev(f"close();meta.currentPet='{A}';render();0")
            # ---- home: milestones and the tile panels
            ms=lambda:page.locator('#screen [data-milestone]')
            ev("meta.tab='home';render()");page.wait_for_selector('#screen [data-cl-tools=home]');assert ms().count()==0
            ev("currentPet().joined_on=addDays(localDate(),-96);render()");page.wait_for_selector('#screen [data-milestone]');assert '再 3 天' in ms().inner_text() and '100' in ms().inner_text() and ms().count()==1
            ev("currentPet().joined_on=addDays(localDate(),-99);render()");page.wait_for_function("document.querySelector('#screen [data-milestone]')?.textContent.includes('第 100 天')")
            ev("currentPet().joined_on=addDays(localDate(),-150);render()");page.wait_for_selector('#screen [data-cl-tools=home]');assert ms().count()==0
            ev("currentPet().joined_on=addDays(localDate(),-99);currentPet().profile_details={...(currentPet().profile_details||{}),stopped_on:localDate()};render()");page.wait_for_selector('#screen .pet-date-grid');page.wait_for_timeout(200);assert ms().count()==0   # memorial: no countdown
            ev("delete currentPet().profile_details.stopped_on;currentPet().joined_on=addDays(localDate(),-150);render()");page.wait_for_selector('#screen [data-cl-tools=home]')
            ev("meta.tab='health';render()");page.wait_for_selector('#screen [data-cl-tools=obs] .cl-tile')  # owner 11/24: observation tools live on the health page
            for key,n in [('obs',3)]:  # owner 11/24: the home tool row is merged into 今天的摘要 (claude_round30_cases checks it)
                g=ev("k=>{const g=document.querySelector('#screen [data-cl-tools='+k+'] .cl-tools'),b=[...g.children];return [b.length,g.getBoundingClientRect().right-Math.max(...b.map(x=>x.getBoundingClientRect().right)),Math.min(...b.map(x=>x.getBoundingClientRect().height))]}",key)
                assert g[0]==n and g[1]<3 and g[2]>=44,(key,g)
            # owner 11/24: 紀錄總覽 in 今天的摘要, 首頁排序 in settings, 毛孩的聲音 in the pet profile
            ev("meta.tab='home';render()");page.locator('#screen [data-pd-group=home-today] [data-action=insightOverview]').click();page.wait_for_selector('.modal');ev("close()")
            ev("handleAction('account')");page.locator('.modal [data-action=homeLayout]').click();page.wait_for_selector('.modal');ev("close()")
            ev("handleAction('editPet',currentPet().id)");page.locator('.modal [data-action=voiceManage]').click();page.wait_for_selector('.modal');ev("close()")
            assert fits()
            # owner iPhone feedback 11/10: after switching pets A -> B -> A the observation tools stay in the same tile panel on home and health
            def obs_state():
                page.wait_for_selector('#screen [data-cl-tools=obs] .cl-tile');page.wait_for_timeout(250)
                return ev("(()=>{const sec=document.querySelector('#screen section.daily-observations'),g=sec.querySelector('[data-cl-tools=obs] .cl-tools');return [[...g.children].map(b=>b.dataset.action).join(','),CL_TOOLS_OBS.filter(a=>sec.querySelector('[data-action=\"'+a+'\"]:not(.cl-tile)')).length,sec.querySelectorAll('[data-cl-tools=obs]').length]})()")
            seen=[]
            for pet in [A,B,A]:
                ev(f"changePet('{pet}')");page.wait_for_function(f"currentPet().id==='{pet}'")
                for tab in ['health']:  # owner 11/24: observation tools only on the health page
                    ev(f"meta.tab='{tab}';render()");st=obs_state();assert st[1]==0 and st[2]==1,(pet,tab,st);seen.append(st[0])
            assert seen==['trackerSettings,healthAssessment,observationTrends']*3,seen
            ev("meta.tab='health';render()");page.wait_for_selector('#screen [data-cl-tools=obs] [data-action=trackerSettings]');page.locator('#screen [data-cl-tools=obs] [data-action=observationTrends]').click();page.wait_for_selector('.modal');ev("close()")
            # same-kind sweep: fund tools and the grooming menu are tiles too (equal width, icon above, no gap), built once
            ev("meta.tab='fund';render()");page.wait_for_selector('#screen [data-cl-tools=fundtools] .cl-tile');page.wait_for_timeout(300)
            g=ev("(()=>{const g=document.querySelector('#screen [data-cl-tools=fundtools] .cl-tools'),b=[...g.children];return [b.map(x=>x.dataset.action).join(','),g.getBoundingClientRect().right-Math.max(...b.map(x=>x.getBoundingClientRect().right)),Math.abs(b[0].getBoundingClientRect().width-b[1].getBoundingClientRect().width),document.querySelectorAll('#screen [data-cl-tools=fundtools]').length,b.every(x=>x.querySelector('.cl-ic'))]})()")
            assert g[0]=='fundPeriod,fundCategoryManage' and g[1]<3 and g[2]<=1 and g[3]==1 and g[4],g
            page.locator('#screen [data-action=fundPeriod]').click();page.wait_for_selector('.modal form[data-form=fundPeriod]');ev("close()")
            page.locator('#screen [data-action=fundCategoryManage]').click();page.wait_for_selector('.modal');ev("close()")
            ev("handleAction('groomingMenu')");page.wait_for_selector('.modal [data-cl-tools=groom] .cl-tile');gt=page.locator('.modal [data-cl-tools=groom] .cl-tile');assert gt.count()==4
            bx=[gt.nth(i).bounding_box() for i in range(4)];assert abs(bx[0]['y']-bx[1]['y'])<2 and bx[2]['y']>bx[0]['y'] and abs(bx[0]['width']-bx[3]['width'])<=1 and min(b['height'] for b in bx)>=44,bx
            gt.nth(0).click();page.wait_for_function("!document.querySelector('.modal [data-cl-tools=groom]')");ev("close()")
            # menus inside sheets: stacked icon choices become tiles; submit and delete buttons are left alone; built once
            ev("meta.tab='home';render()");ev("handleAction('recordRecommendations')");page.wait_for_selector('.modal [data-cl-tools^=menu] .cl-tile');page.wait_for_timeout(300)
            mt=page.locator('.modal [data-cl-tools^=menu] .cl-tile');assert mt.count()==6 and page.locator('.modal [data-cl-tools^=menu]').count()==1
            assert page.locator('.modal [data-cl-tools^=menu] .cl-sub',has_text='用日記記錄').count()==2 and mt.nth(2).get_attribute('aria-label')=='美容／護理（用日記記錄）'
            g=ev("(()=>{const g=document.querySelector('.modal [data-cl-tools^=menu] .cl-tools'),b=[...g.children];return [g.getBoundingClientRect().right-Math.max(...b.map(x=>x.getBoundingClientRect().right)),Math.min(...b.map(x=>x.getBoundingClientRect().height))]})()");assert g[0]<3 and g[1]>=44,g
            mt.nth(1).click();page.wait_for_function("!document.querySelector('.modal [data-cl-tools^=menu] [data-action=recordRecommendations]')");ev("close()")
            ev("meta.state.health_records.push({id:'hmenu',pet_id:currentPet().id,occurred_on:localDate(),record_type:'visit',title:'假資料看診'});handleAction('editHealth','hmenu')");page.wait_for_selector('.modal [data-cl-tools^=menu] .cl-tile')
            f=page.locator('.modal form');assert page.locator('.modal [data-cl-tools^=menu] .cl-tile').count()==2 and page.locator('.modal button[type=submit].cl-tile,.modal .record-delete.cl-tile,.modal [data-action=recordDelete].cl-tile').count()==0
            page.locator('.modal [data-cl-tools^=menu] [data-cp-copy]').click();page.wait_for_function("document.querySelector('.modal [name=occurred_on]')?.value===localDate()");ev("close();meta.state.health_records=meta.state.health_records.filter(h=>h.id!=='hmenu');0")
            # 管理毛孩: export / backup buttons are one row of three tiles, the main add button stays full width; no frame inside a frame in edit health
            ev("handleAction('pets')");page.wait_for_selector('.modal [data-cl-tools=petsdata] .cl-tile');pt=page.locator('.modal [data-cl-tools=petsdata] .cl-tile');assert pt.count()==3 and page.locator('.modal [data-action=addPet].cl-tile').count()==0
            bx=[pt.nth(i).bounding_box() for i in range(3)];assert abs(bx[0]['y']-bx[2]['y'])<2 and abs(bx[0]['width']-bx[2]['width'])<=1 and min(b['height'] for b in bx)>=44,bx
            assert ev("document.querySelector('.modal [data-cl-tools=petsdata] [data-action=exportFull] .cl-sub').getClientRects().length")==1   # the sub-label stays on one line
            assert pt.nth(2).get_attribute('aria-label').startswith('備份全部資料') and '50 MB' in pt.nth(2).inner_text()
            pt.nth(1).click();page.wait_for_function("!document.querySelector('.modal [data-cl-tools=petsdata]')");ev("close()")
            ev("meta.state.health_records.push({id:'hbox',pet_id:currentPet().id,occurred_on:localDate(),record_type:'visit',title:'假資料看診'});handleAction('editHealth','hbox')");page.wait_for_selector('.modal details.visit-extra')
            assert ev("getComputedStyle(document.querySelector('.modal details.visit-extra')).borderTopWidth")=='0px';ev("close();meta.state.health_records=meta.state.health_records.filter(h=>h.id!=='hbox');0")
            # ---- diary: on this day and this month's moods
            ev("meta.tab='diary';render()");page.wait_for_selector('#screen [data-action=addDiary]');assert page.locator('#screen [data-on-this-day],#screen [data-mood-month]').count()==0
            ev("handleAction('addDiary')");f=page.locator('.modal form[data-form=diary]');f.wait_for();f.locator('[name=note]').fill('假資料今天');f.locator('[name=mood]').select_option('calm');f.evaluate('f=>f.requestSubmit()')
            page.wait_for_function("meta.state.diary_entries.length===1")
            ev("""(()=>{const id=currentPet().id,t=localDate(),y=String(Number(t.slice(0,4))-1)+t.slice(4),y3=String(Number(t.slice(0,4))-3)+t.slice(4);
              meta.state.diary_entries.push({id:'d1',pet_id:id,occurred_on:y,mood:'happy',note:'假資料：去年今天去公園'},{id:'d3',pet_id:id,occurred_on:y3,mood:'playful',note:'假資料三年前'},{id:'d4',pet_id:id,occurred_on:addDays(y,1),mood:'tired',note:'假資料不是今天'},
               {id:'db',pet_id:'"""+B+"""',occurred_on:y,mood:'happy',note:'假資料別隻去年'});close();meta.tab='diary';render()})();0""")
            page.wait_for_selector('#screen [data-on-this-day]');otd=page.locator('#screen [data-on-this-day]');t=otd.inner_text()
            valid_day=ev("validDate(String(Number(localDate().slice(0,4))-1)+localDate().slice(4))")
            if valid_day:assert '1 年前的今天' in t and '3 年前的今天' in t and '去年今天去公園' in t and '不是今天' not in t and '別隻' not in t,t
            assert otd.locator('.entry').count()==(2 if valid_day else 0) and ev("document.querySelector('#screen [data-on-this-day]').closest('.panel')")is None   # no frame inside a frame
            mm=page.locator('#screen [data-mood-month]').inner_text();assert '平靜 1' in mm and '共 1 篇' in mm,mm
            assert page.locator('#screen [data-on-this-day]').count()==1 and page.locator('#screen [data-mood-month]').count()==1 and fits()
            # ---- narrow screen and English
            page.set_viewport_size({'width':320,'height':700})
            for tab in ['home','fund','walk','health','diary']:
                ev(f"meta.tab='{tab}';render()");page.wait_for_timeout(250);assert fits(),tab
            page.set_viewport_size({'width':390,'height':844})
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='fund';render();0");page.wait_for_selector('#screen [data-fund-week]')
            assert 'This week' in page.locator('#screen [data-fund-week]').inner_text() and 'a year' in page.locator('#screen [data-ft-year]').inner_text() and 'Biggest change' in page.locator('#screen [data-fm-cat]').inner_text()
            assert 'Search records' in page.locator('#screen [data-action=fundSearch]').inner_text()
            ev("handleAction('fundSearch')");page.wait_for_selector('.modal [data-fq-count]');assert 'Found' in page.locator('.modal [data-fq-count]').inner_text();ev("close()")
            ev("meta.tab='walk';render()");page.wait_for_selector('#screen [data-act-total]');assert 'All time' in page.locator('#screen [data-act-total]').inner_text()
            ev("meta.tab='health';render()");page.wait_for_selector('#screen [data-action=vetQuestions]');assert 'Vet questions' in page.locator('#screen [data-action=vetQuestions]').inner_text()
            ev("handleAction('vetQuestions')");assert page.locator('.modal form[data-form=vetQuestions] button[type=submit]').inner_text()=='Save';ev("close()")
            ev("meta.tab='diary';render()");page.wait_for_selector('#screen [data-mood-month]');assert 'Moods this month' in page.locator('#screen [data-mood-month]').inner_text() and 'Calm 1' in page.locator('#screen [data-mood-month]').inner_text()
            # English: the two batch-21 owner-view labels in the observation form and the health check sheet (GPT 11/10 sweep)
            ev("meta.tab='home';render()");ev("handleAction('observationGroup','vomit')");page.wait_for_selector('.modal');ev("handleAction('observation','vomit')");page.wait_for_function("document.querySelector('.modal')?.innerText.includes('Timing relative to meals')")
            labs=modal().inner_text();assert 'Severity as you observed it' in labs and '主人感覺' not in labs and '和進食' not in labs,labs[-300:];ev("close()")
            ev("handleAction('healthAssessment')");page.wait_for_selector('.modal #care-handoff-text',state='attached');ha=page.locator('.modal #care-handoff-text').input_value();assert '主人感覺的程度' not in ha and '和進食的關係' not in ha and 'Severity as you observed it' in ha,ha[-400:]
            shown=modal().inner_text();assert '主人感覺的程度' not in shown and '和進食的關係' not in shown,shown[-300:];ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            assert not errors,errors
            print('PASS share file (C06): generated file equals the preview, stale links revoked on selection change and close, pet switch refused')
            print('PASS batch 24: fund search/goal estimate/week/recurring year/category change, activity month/total/filter/repeat, vet questions, care-profile jump+share, milestones, on this day, month moods, home tiles, 320px, English')
            print('NOT TESTED: iPhone share sheet (navigator.share), cloud accounts (vet questions are device-only), real iPhone layout')
            browser.close()
    finally:
        srv.shutdown()
