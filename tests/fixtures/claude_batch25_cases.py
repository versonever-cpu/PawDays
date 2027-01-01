"""Claude batch 25: C07 share closing line, then fifteen additions. Fake data only, through the real forms."""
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
            # ---- C07: the closing line stays last whatever is ticked
            ev("handleAction('careProfile')");f=page.locator('.modal form[data-form=careProfile]');f.wait_for()
            f.locator('fieldset.cp-q',has=page.locator('legend',has_text='體態')).locator('label.cp-opt',has_text='標準').click();f.evaluate('f=>f.requestSubmit()');page.wait_for_function("cpGet().baseline?.body==='標準'");ev("close()")
            ta=lambda:page.locator('.modal #care-handoff-text').input_value()
            last=lambda:ta().rstrip().split('\n')[-1]
            box=lambda t:page.locator('.modal label',has_text=t).locator('[data-share-part]')
            for act,closing,tail in [('vetSummary','此摘要由飼主自行紀錄，請與獸醫確認。','想問獸醫的問題'),('careHandoff','請依獸醫指示照護；本卡不會自動提醒或同步更新。','緊急聯絡人')]:
                ev(f"handleAction('{act}')");page.wait_for_selector('.modal #care-handoff-text');page.wait_for_timeout(200)
                t=ta();assert last()==closing and t.count(closing)==1 and t.index('【照護檔案】')<t.index(closing),t[-200:]
                page.locator('.modal details.share-options>summary').click()
                box('照護檔案').uncheck();page.wait_for_function("!document.querySelector('.modal #care-handoff-text').value.includes('照護檔案')");assert last()==closing and ta().count(closing)==1
                box(tail).uncheck();page.wait_for_function("t=>!document.querySelector('.modal #care-handoff-text').value.includes('【'+t)",arg=tail);assert last()==closing and ta().count(closing)==1   # even without the section that used to carry it
                box('照護檔案').check();box(tail).check();page.wait_for_function("document.querySelector('.modal #care-handoff-text').value.includes('【照護檔案】')");t=ta();assert last()==closing and t.count(closing)==1 and t.index('【'+tail)<t.index('【照護檔案】')
                # the generated file ends with the same closing line
                page.locator('.modal [data-action=prepareCareDocument]').click();page.wait_for_selector('.modal [data-care-document] a[download]')
                doc=ev("u=>fetch(u).then(r=>r.text())",page.locator('.modal [data-care-document] a[download]').get_attribute('href'));assert doc.count(closing)==1 and doc.index('【照護檔案】')<doc.index(closing)
                # a closing line the owner rewrote: changing the ticks asks first; keep = their words stay, regenerate = the standard line returns once
                mine='假資料：我自己寫的結語'
                ev("([a,b])=>{const t=document.querySelector('.modal #care-handoff-text');t.value=t.value.replace(a,b);t.dispatchEvent(new Event('input',{bubbles:true}))}",[closing,mine])
                box('照護檔案').uncheck();page.wait_for_selector('.modal [data-share-warning]');assert last()==mine and '【照護檔案】' in ta()
                page.locator('.modal [data-action=keepShareEdits]').click();page.wait_for_function("!document.querySelector('.modal [data-share-warning]')");assert last()==mine and closing not in ta() and box('照護檔案').is_checked()
                box('照護檔案').uncheck();page.wait_for_selector('.modal [data-share-warning]');page.locator('.modal [data-action=applyShareFilter]').click()
                page.wait_for_function("!document.querySelector('.modal [data-share-warning]')");t=ta();assert last()==closing and t.count(closing)==1 and mine not in t and '照護檔案' not in t
                # nothing ticked: no text, no stray closing line, share buttons locked
                for c in page.locator('.modal [data-share-part]').all():
                    if c.is_checked():c.uncheck()
                page.wait_for_function("document.querySelector('.modal #care-handoff-text').value.trim()===''");assert page.locator('.modal [data-action=shareCareText]').is_disabled();ev("close()")
            # pet without a care profile and the health check sheet are unaffected in shape
            ev(f"changePet('{B}')");page.wait_for_function(f"currentPet().id==='{B}'");ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');assert last()=='此摘要由飼主自行紀錄，請與獸醫確認。' and '照護檔案' not in ta();ev("close()")
            ev("handleAction('healthAssessment')");page.wait_for_selector('.modal #care-handoff-text',state='attached');assert ev("document.querySelector('.modal')._c07")is None;ev("close()")
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');0");ev(f"changePet('{A}')");page.wait_for_function(f"currentPet().id==='{A}'")
            ev("handleAction('vetSummary')");page.wait_for_selector('.modal #care-handoff-text');page.wait_for_timeout(200);t=ta();en_close=last();assert '【Care profile】' in t and t.index('【Care profile】')<t.rindex(en_close) and not en_close.startswith('•') and t.count(en_close)==1,t[-200:];ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS C07: closing line stays last (vet pack, handoff card, download file, custom closing keep/regenerate, nothing ticked, English)')
            # ================= batch 25: fifteen additions =================
            ev("Object.defineProperty(navigator,'share',{value:undefined,configurable:true});Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__clip=t}},configurable:true});0")
            Y=ev("Number(localDate().slice(0,4))")
            ev("""(()=>{const id=currentPet().id,t=localDate(),y=t.slice(0,4),ly=String(Number(y)-1),d=n=>addDays(t,-n),iso=(n,h)=>{const x=new Date();x.setDate(x.getDate()-n);x.setHours(h,0,0,0);return x.toISOString()};
              meta.state.health_records.push({id:'h1',pet_id:id,kind:'visit',occurred_on:y+'-01-05',note:'假資料看診',weight_kg:4.0},{id:'h2',pet_id:id,kind:'visit',occurred_on:t,note:'假資料回診',weight_kg:4.4},{id:'h3',pet_id:id,kind:'vaccine',occurred_on:y+'-01-06',note:'假資料疫苗'},{id:'h4',pet_id:id,kind:'visit',occurred_on:ly+'-03-03',note:'假資料去年'},{id:'hb',pet_id:'"""+B+"""',kind:'test',occurred_on:t,note:'別隻'});
              meta.state.fund_transactions.push({id:'f1',pet_id:id,kind:'expense',amount_minor:150000,occurred_on:t<y+'-01-05'?t:y+'-01-05',note:fundNote('expense','醫療','假資料看診')},{id:'f2',pet_id:id,kind:'expense',amount_minor:30000,occurred_on:t,note:fundNote('expense','飼料','假資料飼料')},
               {id:'f3',pet_id:id,kind:'expense',amount_minor:500000,occurred_on:ly+'-01-01',note:fundNote('expense','醫療','假資料去年手術')},{id:'f4',pet_id:id,kind:'deposit',amount_minor:900000,occurred_on:ly+'-12-30',note:'假資料存入'});
              meta.state.walk_sessions.push({id:'w1',pet_id:id,started_at:iso(0,0),duration_seconds:1800,activity_type:'walk'},{id:'w2',pet_id:id,started_at:iso(0,0),duration_seconds:900,activity_type:'play'},{id:'w3',pet_id:id,started_at:iso(9,9),duration_seconds:3600,activity_type:'walk'});
              meta.state.diary_entries.push({id:'d0',pet_id:id,occurred_on:t,mood:'happy',note:'假資料今天'},{id:'d1',pet_id:id,occurred_on:d(1),mood:'calm',note:'假資料昨天'},{id:'d2',pet_id:id,occurred_on:d(2),mood:'happy',note:'假資料前天'},{id:'d5',pet_id:id,occurred_on:d(5),mood:'tired',note:'假資料五天前'},{id:'d9',pet_id:id,occurred_on:ly+t.slice(4),mood:'happy',note:'假資料去年今天'});
            })();0""")
            # P1 health year summary (tile, counts, weight, medical spending, year navigation, other pet excluded)
            ev("meta.tab='health';render()");page.wait_for_selector('#screen [data-cl-tools=health] [data-action=healthYear]');assert page.locator('#screen [data-cl-tools=health] .cl-tile').count()==3
            page.locator('#screen [data-action=healthYear]').click();page.wait_for_selector(f'.modal [data-health-year="{Y}"]');t=modal().inner_text()
            assert ev("(()=>{const b=[...document.querySelectorAll('.modal [data-action=healthYear]')];return b.length===1&&!b[0].closest('.two-buttons')&&b[0].getBoundingClientRect().width>=document.querySelector('.modal .entry').getBoundingClientRect().width-2})()"),'a lone year button must fill the row'
            assert '就醫 2 次' in t and '疫苗 1 次' in t and '4 kg' in t.replace('4.0','4') and '4.4' in t and 'NT$1,500' in t and '檢查' not in t and '別隻' not in t,t
            modal().locator(f'[data-action=healthYear][data-id="{Y-1}"]').click();page.wait_for_selector(f'.modal [data-health-year="{Y-1}"]');t=modal().inner_text();assert '就醫 1 次' in t and 'NT$5,000' in t and '疫苗' not in t,t
            modal().locator(f'[data-action=healthYear][data-id="{Y}"]').click();page.wait_for_selector(f'.modal [data-health-year="{Y}"]');assert fits();ev("close()")
            # P2 care profile tile says how long since it was updated (only when 6+ months)
            assert page.locator('#screen [data-cp-age]').count()==0
            ev("(()=>{const p=currentPet();p.profile_details.care_profile.as_of=addDays(localDate(),-200);render()})()");page.wait_for_selector('#screen [data-cp-age]');assert '6 個月沒更新' in page.locator('#screen [data-action=careProfile]').inner_text() and page.locator('#screen [data-cp-age]').count()==1
            # P3 P4 vet questions: suggestions fill the empty row / add a row, no duplicates; clear needs two taps
            ev("handleAction('vetQuestions')");f=page.locator('.modal form[data-form=vetQuestions]');f.wait_for();sug=f.locator('[data-vq-suggest] [data-action=vqSuggest]');assert sug.count()>=4 and min(sug.nth(i).bounding_box()['height'] for i in range(sug.count()))>=44
            assert f.locator('[data-action=vqClear]').count()==0   # nothing saved yet
            sug.nth(0).click();rows=f.locator('[data-vq-rows] input');assert rows.count()==1 and rows.nth(0).input_value() and not rows.nth(0).input_value().startswith('•')
            sug.nth(0).click();wait_toast('已經在清單');assert rows.count()==1
            sug.nth(1).click();assert rows.count()==2 and rows.nth(1).input_value()
            f.evaluate('f=>f.requestSubmit()');page.wait_for_function("vqList().length===2")
            ev("handleAction('vetQuestions')");f=page.locator('.modal form[data-form=vetQuestions]');f.wait_for();cl=f.locator('[data-action=vqClear]');cl.wait_for();cl.click();assert ev("vqList().length")==2 and '再按一次' in cl.inner_text()
            cl.click();page.wait_for_function("vqList().length===0&&!document.querySelector('.modal')")
            # P8 human-years line on home (needs a birthday; none for a memorial pet)
            ev("meta.tab='home';render()");page.wait_for_selector('#screen .pet-date-grid');page.wait_for_timeout(200);assert page.locator('#screen [data-human-age]').count()==0
            ev("currentPet().birthday=addDays(localDate(),-Math.round(365.25*3));render()");page.wait_for_selector('#screen [data-human-age]');ha=page.locator('#screen [data-human-age]').inner_text();assert ('29 歲' in ha or '28 歲' in ha) and '僅供參考' in ha and page.locator('#screen [data-human-age]').count()==1,ha
            ev("currentPet().species='cat';render()");page.wait_for_function("document.querySelector('#screen [data-human-age]')?.textContent.includes('28 歲')");ev("currentPet().species='dog';0")
            # P9 P10 activity: today's total; weeks that reached the goal
            ev("meta.tab='walk';render()");page.wait_for_selector('#screen [data-act-today]');assert '今天 2 次・45 分' in page.locator('#screen [data-act-today]').inner_text() and page.locator('#screen [data-goal-weeks]').count()==0
            ev("(()=>{const k=Object.keys(localStorage).find(k=>k.startsWith('pawdays-insights:')&&k.includes(currentPet().id));const v=k?JSON.parse(localStorage.getItem(k)):{};v.weekly_goal_min=40;localStorage.setItem(k||('pawdays-insights:'+JSON.stringify([meta.mode,meta.user?.id||'guest',currentPet().id])),JSON.stringify(v));render()})()")
            page.wait_for_selector('#screen [data-goal-weeks]');gw=page.locator('#screen [data-goal-weeks]').inner_text();assert '過去 8 週有 2 週達標' in gw and page.locator('#screen [data-goal-weeks]').count()==1 and page.locator('#screen [data-act-today]').count()==1,gw
            # P11 weekday spread in the time-of-day sheet
            page.locator('#screen [data-action=insightActivityHours]').click();page.wait_for_selector('.modal [data-insight-weekdays]');wk=modal().locator('[data-insight-weekdays] li');assert wk.count()==7 and modal().locator('[data-insight-weekdays]').count()==1
            assert sum(int(x) for x in ev("[...document.querySelectorAll('.modal [data-insight-weekdays] .insight-bar-value')].map(e=>parseInt(e.textContent))"))==105;ev("close()")
            # P5 P6 P7 diary: streak and totals, random older entry, on-this-day rows open the entry
            ev("meta.tab='diary';render()");page.wait_for_selector('#screen [data-diary-streak]');ds=page.locator('#screen [data-diary-streak]').inner_text();assert '已連續寫 3 天' in ds and '總共 5 篇' in ds and '寫了 5 天' in ds and page.locator('#screen [data-diary-streak]').count()==1,ds
            rb=page.locator('#screen [data-action=diaryRandom]');assert rb.count()==1;rb.click();page.wait_for_selector('.modal [data-diary-random]');first=modal().locator('[data-diary-random]').get_attribute('data-diary-random');assert first!='d0' and '假資料' in modal().inner_text()
            modal().locator('[data-action=diaryRandom]').click();page.wait_for_function("id=>document.querySelector('.modal [data-diary-random]')?.dataset.diaryRandom!==id",arg=first)
            modal().locator('[data-action=editDiary]').click();page.wait_for_selector('.modal form[data-form=diary],.modal form[data-form=diaryEdit]');ev("close()")
            if ev("validDate(String(Number(localDate().slice(0,4))-1)+localDate().slice(4))"):
                ob=page.locator('#screen [data-on-this-day] [data-action=editDiary]');assert ob.count()==1 and ob.get_attribute('data-id')=='d9';ob.click();page.wait_for_selector('.modal form');ev("close()")
            # P12 P13 fund search: period filter and copy
            ev("meta.tab='fund';render()");page.wait_for_selector('#screen [data-action=fundSearch]');page.locator('#screen [data-action=fundSearch]').click();page.wait_for_selector('.modal .fq-range');cnt=lambda:page.locator('.modal [data-fq-count]').inner_text()
            assert '符合 4 筆' in cnt() and page.locator('.modal .fq-range').count()==1 and min(b.bounding_box()['height'] for b in page.locator('.modal .fq-range button').all())>=44
            page.locator('.modal [data-action=fundSearchRange][data-id=year]').click();page.wait_for_function("document.querySelector('.modal [data-fq-count]').textContent.includes('符合 2 筆')");assert '−NT$1,800' in cnt()
            page.locator('.modal [data-action=fundSearchRange][data-id=month]').click();page.wait_for_function("document.querySelector('.modal [data-fq-count]').textContent.includes('筆')");assert ('−NT$1,800' if ev("localDate().slice(5,7)")=='01' else '−NT$300') in cnt()   # in January the first expense of the year is this month's too
            page.locator('.modal [data-action=fundSearchCopy]').click();page.wait_for_function("window.__clip");clip=ev("window.__clip");assert '假資料飼料' in clip and '−NT$300' in clip and '假資料小麥' in clip and '手術' not in clip,clip
            page.locator('#fq-text').fill('找不到的字');page.wait_for_function("document.querySelector('.modal [data-fq-count]').textContent.includes('沒有符合')");assert page.locator('.modal [data-action=fundSearchCopy]').is_hidden() and fits();ev("close()")
            # P14 this year vs the same months last year (colour by sign); P15 largest expenses this year / all time
            page.locator('#screen [data-action=insightFundYear]').click();page.wait_for_selector('.modal [data-year-vs]');yv=page.locator('.modal [data-year-vs]');assert yv.count()==1 and 'NT$5,000' in yv.inner_text() and '−NT$3,200' in yv.inner_text() and yv.locator('small').get_attribute('data-fs-vs')=='down',yv.inner_text();ev("close()")
            page.locator('#screen [data-action=insightFundTop]').click();page.wait_for_selector('.modal .p25-top');assert modal().locator('.entry').count()==2 and '手術' not in modal().inner_text()
            modal().locator('[data-action=insightFundTop][data-id=all]').click();page.wait_for_function("document.querySelector('.modal')?.innerText.includes('手術')");assert modal().locator('.entry').count()==3 and modal().locator('.entry').first.inner_text().count('手術')==1 and modal().locator('[data-action=insightFundTop][data-id=all]').get_attribute('aria-pressed')=='true'
            modal().locator('[data-action=insightFundTop][data-id=year]').click();page.wait_for_function("!document.querySelector('.modal')?.innerText.includes('手術')");ev("close()")
            # narrow screen, repaint stability and English
            page.set_viewport_size({'width':320,'height':700})
            for tab in ['home','fund','walk','health','diary']:
                ev(f"meta.tab='{tab}';render()");page.wait_for_timeout(300);n1=ev("document.getElementById('screen').querySelectorAll('*').length");page.wait_for_timeout(400);assert fits() and ev("document.getElementById('screen').querySelectorAll('*').length")==n1,tab
            page.set_viewport_size({'width':390,'height':844})
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');meta.tab='home';render();0");page.wait_for_selector('#screen [data-human-age]');assert 'human years' in page.locator('#screen [data-human-age]').inner_text()
            ev("meta.tab='walk';render()");page.wait_for_selector('#screen [data-goal-weeks]');assert 'of the last 8 weeks' in page.locator('#screen [data-goal-weeks]').inner_text() and 'Today:' in page.locator('#screen [data-act-today]').inner_text()
            ev("meta.tab='diary';render()");page.wait_for_selector('#screen [data-diary-streak]');assert 'Total 5 entries' in page.locator('#screen [data-diary-streak]').inner_text() and 'Random memory' in page.locator('#screen [data-action=diaryRandom]').inner_text()
            ev("handleAction('healthYear')");page.wait_for_selector('.modal [data-health-year]');assert 'Vet visits: 2' in modal().inner_text();ev("close()")
            ev("handleAction('fundSearch')");page.wait_for_selector('.modal .fq-range');assert 'This month' in modal().inner_text() and 'Copy these results' in modal().inner_text();ev("close()")
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS batch 25: health year summary, care-profile age, vet question suggestions and clear, human years, today total, goal weeks, weekday spread, diary streak, random memory, open on-this-day, search period and copy, year vs last year, largest expenses scope, 320px, repaint stable, English')
            print('NOT TESTED: real iPhone, cloud accounts (all device-side reads of loaded records), WebKit locally (CI)')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
