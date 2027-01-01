"""Claude batch 26: fifteen additions. Fake data only; past dates are placed in the fake store, copies go to a stubbed clipboard."""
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
            page.goto(url);ev=page.evaluate;modal=lambda: page.locator('.modal')
            toast=lambda:ev("document.getElementById('toast').textContent")
            def wait_toast(t):page.wait_for_function("t=>document.getElementById('toast').textContent.includes(t)",arg=t)
            fits=lambda:ev("document.documentElement.scrollWidth<=innerWidth")
            page.on('dialog',lambda d:d.accept())
            for name in ['假資料小麥','假資料阿福']:
                ev("handleAction('addPet')");modal().locator('[name=name]').fill(name);modal().locator('form[data-form=pet] button[type=submit]').click()
                page.wait_for_function("n=>meta.state.pets.some(p=>p.name===n)",arg=name);ev("close()")
            A,B=ev("meta.state.pets.map(p=>p.id)");ev(f"changePet('{A}')");page.wait_for_function(f"currentPet().id==='{A}'")
            import datetime
            ev("Object.defineProperty(navigator,'share',{value:undefined,configurable:true});Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__clip=t}},configurable:true});0")
            clip=lambda:ev("window.__clip||''")
            def copied(action):
                ev("window.__clip=''");modal().locator(f'[data-action={action}]').click();page.wait_for_function("!!window.__clip");return clip()
            T=datetime.date.fromisoformat(ev("localDate()"));Y=T.year;D=lambda n:(T-datetime.timedelta(days=n)).isoformat()
            ev("""(()=>{const id=currentPet().id,t=localDate(),ly=String(Number(t.slice(0,4))-1),d=n=>addDays(t,-n),iso=(n,h)=>{const x=new Date(d(n)+'T00:00:00');x.setHours(h,0,0,0);return x.toISOString()};
              meta.state.walk_sessions.push({id:'w1',pet_id:id,started_at:iso(0,7),duration_seconds:1800,activity_type:'walk'},{id:'w2',pet_id:id,started_at:iso(7,7),duration_seconds:3600,activity_type:'walk'},{id:'w3',pet_id:id,started_at:ly+'-03-03T10:00:00Z',duration_seconds:600,activity_type:'play'},{id:'wb',pet_id:'"""+B+"""',started_at:iso(0,20),duration_seconds:5400,activity_type:'walk'});
              meta.state.diary_entries.push(...[0,1,2,5,10,11,12,13].map(n=>({id:'d'+n,pet_id:id,occurred_on:d(n),mood:'happy',note:'假資料日記'+n})),{id:'d5b',pet_id:id,occurred_on:d(5),mood:'calm',note:'假資料同一天'},{id:'dly',pet_id:id,occurred_on:ly+'-06-01',mood:'happy',note:'假資料去年'},{id:'dB',pet_id:'"""+B+"""',occurred_on:d(5),mood:'happy',note:'別隻'});
              meta.state.health_records.push({id:'h1',pet_id:id,kind:'visit',occurred_on:t,note:'假資料看診'},{id:'h2',pet_id:id,kind:'vaccine',occurred_on:t,note:'假資料疫苗'},{id:'h5',pet_id:id,kind:'test',occurred_on:d(5),note:'假資料檢查'},
               {id:'h3',pet_id:id,kind:'visit',occurred_on:ly+'-03-03',note:'假資料去年'},{id:'h4',pet_id:id,kind:'visit',occurred_on:ly+'-05-05',note:'假資料去年'},{id:'h6',pet_id:id,kind:'vaccine',occurred_on:ly+'-04-04',note:'假資料去年'},{id:'hB',pet_id:'"""+B+"""',kind:'visit',occurred_on:ly+'-03-03',note:'別隻'});
              meta.state.fund_transactions.push({id:'e1',pet_id:id,kind:'expense',amount_minor:150000,occurred_on:d(40),note:fundNote('expense','醫療','假資料看診')},{id:'e2',pet_id:id,kind:'expense',amount_minor:30000,occurred_on:t,note:fundNote('expense','飼料','假資料飼料')},
               {id:'e3',pet_id:id,kind:'expense',amount_minor:50000,occurred_on:d(1),note:fundNote('expense','用品','假資料用品')},{id:'e4',pet_id:id,kind:'deposit',amount_minor:900000,occurred_on:d(2),note:'假資料存入'},{id:'e5',pet_id:id,kind:'expense',amount_minor:500000,occurred_on:ly+'-01-02',note:fundNote('expense','醫療','假資料去年手術')},
               {id:'eB',pet_id:'"""+B+"""',kind:'expense',amount_minor:990000,occurred_on:t,note:fundNote('expense','醫療','別隻')});
            })();0""")
            # A1 A2 A4 activity: this week vs last week, 30-day average, this year's total (older records exist)
            ev("meta.tab='walk';render()");page.wait_for_selector('#screen [data-act-week]');aw=page.locator('#screen [data-act-week]').inner_text()
            assert '本週 30 分（上週 60 分）' in aw and '近 30 天平均每次 45 分' in aw,aw
            ny=sum(1 for n in (0,7) if datetime.date.fromisoformat(D(n)).year==Y);ay=page.locator('#screen [data-act-year]').inner_text();assert f'今年 {ny} 次' in ay,ay
            # A3 busiest time and weekday (other pet's evening walk not counted)
            page.locator('#screen [data-action=insightActivityHours]').click();page.wait_for_selector('.modal [data-insight-peak]');pk=modal().locator('[data-insight-peak]').inner_text()
            wd='日一二三四五六'[(T.weekday()+1)%7];assert pk==f'最常：清晨 5–9 點（2 次）、週{wd}（2 次）',pk
            assert ev("(e=>e.getBoundingClientRect().height<parseFloat(getComputedStyle(e).fontSize)*2)(document.querySelector('.modal [data-insight-peak]'))"),'busiest-time line should fit on one line';assert modal().locator('[data-insight-peak]').count()==1;ev("close()")
            # D1 diary: this year's entries and the longest streak (4: 10–13 days ago)
            ev("meta.tab='diary';render()");page.wait_for_selector('#screen [data-diary-year]');dy=page.locator('#screen [data-diary-year]').inner_text()
            ny=sum(1 for n in (0,1,2,5,5,10,11,12,13) if datetime.date.fromisoformat(D(n)).year==Y);assert f'今年 {ny} 篇・最長連續 4 天' in dy,dy
            # D2 D3 random memory: what else was recorded that day; copy the entry
            ev("(()=>{const L=owned('diary_entries').filter(d=>validDate(String(d.occurred_on))&&d.occurred_on<localDate());window.__rnd=Math.random;Math.random=()=>(L.findIndex(x=>x.id==='d5')+0.5)/L.length})();0")
            page.locator('#screen [data-action=diaryRandom]').click();page.wait_for_selector('.modal [data-random-day]');ev("Math.random=window.__rnd;0")
            assert modal().locator('[data-diary-random]').get_attribute('data-diary-random')=='d5'
            rdy=modal().locator('[data-random-day]').inner_text();assert rdy=='那天還記了：健康紀錄 1 筆・其他日記 1 篇',rdy
            c=copied('diaryCopy');assert c.startswith(D(5)) and '假資料日記5' in c,c;ev("close()")
            # H1 H2 health summary: previous year's counts (other pet excluded); copy the summary
            ev("handleAction('healthYear')");page.wait_for_selector('.modal [data-hy-vs]');hv=modal().locator('[data-hy-vs]').inner_text();assert hv==f'{Y-1} 年：就醫 2 次・疫苗 1 次'+('・檢查 1 次' if D(5)<f'{Y}-01-01' else ''),hv   # 1–5 January: the check five days ago belongs to last year
            c=copied('healthYearCopy');assert f'{Y} 年健康小結' in c and '就醫 1 次' in c and '疫苗 1 次' in c and '只是紀錄的次數' in c and hv in c,c
            modal().locator(f'[data-action=healthYear][data-id="{Y-1}"]').click();page.wait_for_selector(f'.modal [data-health-year="{Y-1}"]');assert not modal().locator('[data-hy-vs]').is_visible() and modal().locator('[data-action=healthYearCopy]').count()==1;ev("close()")
            # H3 vet questions: copy the saved list (link only when something is saved)
            ev("localStorage.removeItem(vqKey());handleAction('vetQuestions')");page.wait_for_selector('.modal form[data-form=vetQuestions]');assert modal().locator('[data-action=vqCopy]').count()==0;ev("close()")
            ev("localStorage.setItem(vqKey(),JSON.stringify(['假資料題目一','假資料題目二']));handleAction('vetQuestions')");page.wait_for_selector('.modal [data-action=vqCopy]')
            c=copied('vqCopy');assert c.split('\n')[1:]==['1. 假資料題目一','2. 假資料題目二'],c;ev("localStorage.removeItem(vqKey());close()")
            # F3 F5 yearly spending: costliest month and copy
            ex=[(D(40),1500),(D(0),300),(D(1),500)];mon={}
            for d,v in ex:
                if d.startswith(str(Y)):mon[int(d[5:7])]=mon.get(int(d[5:7]),0)+v
            ev("meta.tab='fund';render()");page.wait_for_selector('#screen [data-action=insightFundYear]');page.locator('#screen [data-action=insightFundYear]').click();page.wait_for_selector('.modal [data-year-peak]');avg=modal().locator('.grid2 .panel').nth(1).locator('strong').inner_text();assert '.' not in avg,avg
            km=max(mon,key=mon.get);pv=modal().locator('[data-year-peak]').inner_text();assert pv==f'花最多的是 {km} 月：−NT${mon[km]:,}',pv
            c=copied('insightYearCopy');assert f'全年支出 −NT${sum(mon.values()):,}' in c and f'• {km} 月 −NT${mon[km]:,}' in c and '別隻' not in c,c;ev("close()")
            # F4 largest expenses: share of the total for the range
            ev("handleAction('insightFundTop','year')");page.wait_for_selector('.modal .p25-top');first=modal().locator('.entry').first.inner_text();pct=round(max(mon.values())/sum(mon.values())*100)
            top=max(v for d,v in ex if d.startswith(str(Y)));pct=int(top/sum(v for d,v in ex if d.startswith(str(Y)))*100+.5);assert f'佔 {pct}%' in first,first
            modal().locator('[data-action=insightFundTop][data-id=all]').click();page.wait_for_function("document.querySelector('.modal')?.innerText.includes('手術')");allp=round(5000/(5000+sum(v for d,v in ex))*100);assert f'佔 {allp}%' in modal().locator('.entry').first.inner_text();ev("close()")
            # F1 F2 search: sort by amount, tap a category
            ev("handleAction('fundSearch')");page.wait_for_selector('.modal .fq-sort');assert '假資料飼料' in modal().locator('.entry').first.inner_text()
            modal().locator('[data-action=fundSearchSort][data-id=amount]').click();page.wait_for_function("document.querySelector('.modal .entry')?.innerText.includes('9,000')");assert modal().locator('.fq-sort [aria-pressed=true]').get_attribute('data-id')=='amount'
            assert modal().locator('[data-fq-cats] button').count()==3;modal().locator('[data-fq-cats] [data-id="醫療"]').click();page.wait_for_function("document.querySelector('.modal [data-fq-count]')?.textContent.includes('符合 2 筆')")
            assert modal().locator('#fq-text').input_value()=='醫療' and modal().locator('[data-fq-cats] [aria-pressed=true]').count()==1 and '手術' in modal().locator('.entry').first.inner_text()
            modal().locator('[data-fq-cats] [data-id="醫療"]').click();page.wait_for_function("document.querySelector('.modal #fq-text')?.value===''");ev("close()")
            # repaint stability, 320px, no stacked full-width copy buttons
            for tab in ['walk','diary','fund','health','home']:
                ev(f"meta.tab='{tab}';render()");page.wait_for_timeout(300);n1=ev("document.getElementById('screen').querySelectorAll('*').length");page.wait_for_timeout(400);assert n1==ev("document.getElementById('screen').querySelectorAll('*').length"),tab
                assert ev("document.querySelectorAll('#screen [data-act-week],#screen [data-act-year],#screen [data-diary-year]').length")<=2
            page.set_viewport_size({'width':320,'height':700})
            for tab in ['walk','diary','fund']:
                ev(f"meta.tab='{tab}';render()");page.wait_for_timeout(250);assert fits(),tab
            ev("handleAction('fundSearch')");page.wait_for_selector('.modal .fq-sort');assert fits();ev("close()");page.set_viewport_size({'width':390,'height':844})
            # English
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='walk';render();0");page.wait_for_selector('#screen [data-act-week]');assert 'This week 30 min (last week 60)' in page.locator('#screen [data-act-week]').inner_text()
            ev("meta.tab='diary';render()");page.wait_for_selector('#screen [data-diary-year]');assert 'longest streak 4 days' in page.locator('#screen [data-diary-year]').inner_text()
            ev("handleAction('healthYear')");page.wait_for_selector('.modal [data-hy-vs]');assert 'Vet visits 2' in modal().locator('[data-hy-vs]').inner_text() and 'Copy this summary' in modal().inner_text();ev("close()")
            ev("handleAction('fundSearch')");page.wait_for_selector('.modal .fq-sort');assert 'Largest first' in modal().inner_text();ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS batch 26: week vs last week, 30-day average, busiest time and weekday, year total, diary year and longest streak, same-day records and copy in the random memory, previous-year health counts and copy, vet question copy, costliest month and yearly copy, share of total, search sort and category chips, other pet excluded, repaint stable, 320px, English')
            print('NOT TESTED: real iPhone, cloud accounts (device-side reads of loaded records), real clipboard and WebKit locally (CI)')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
