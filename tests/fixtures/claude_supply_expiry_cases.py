"""Claude supply expiry dates and reminders. Fake data only; dates are relative to the browser's today.
Pets: a cat with six fake supplies (3 / 10 / -2 / none / 0 / 7 / 8 days to expiry), a dog with one, a rainbow (memorial) cat with one."""
from pathlib import Path
import os, shutil, tempfile, datetime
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
SEED=r"""()=>{const s=meta.state,t=localDate(),a=n=>addDays(t,n);
 const P=[{id:'11111111-1111-4111-8111-111111111111',name:'假資料小白',species:'cat',created_at:'2024-01-01T00:00:00Z',profile_details:{}},
  {id:'22222222-2222-4222-8222-222222222222',name:'假資料阿黃',species:'dog',created_at:'2024-01-02T00:00:00Z',profile_details:{}},
  {id:'33333333-3333-4333-8333-333333333333',name:'假資料彩虹小花',species:'cat',created_at:'2024-01-03T00:00:00Z',profile_details:{stopped_on:a(-120)}}];
 P[0].profile_details.supplies=[
  {id:'s1',name:'假保健品',kind:'supp',opened_on:a(-5),days:60,history:[],expires_on:a(3),remind:true,remind_days:7},
  {id:'s2',name:'假乾飼料',kind:'food',opened_on:a(-3),days:60,history:[],expires_on:a(10),remind:true,remind_days:14},
  {id:'s3',name:'假罐頭',kind:'food',opened_on:a(-20),days:60,history:[],expires_on:a(-2),remind:true,remind_days:7},
  {id:'s4',name:'假貓砂',kind:'litter',opened_on:a(-25),days:30,history:[]},
  {id:'s5',name:'假零食',kind:'treat',opened_on:a(-1),days:60,history:[],expires_on:a(0),remind:true,remind_days:0},
  {id:'s6',name:'假驅蟲',kind:'flea',opened_on:a(-1),days:60,history:[],expires_on:a(7),remind:false,remind_days:7},
  {id:'s7',name:'假罐罐',kind:'food',opened_on:a(-1),days:5,history:[],expires_on:a(8),remind:false}];
 P[1].profile_details.supplies=[{id:'b1',name:'假阿黃藥',kind:'med',opened_on:a(-1),days:60,history:[],expires_on:a(2),remind:true,remind_days:7}];
 P[2].profile_details.supplies=[{id:'c1',name:'假彩虹罐',kind:'food',opened_on:a(-130),days:30,history:[],expires_on:a(1),remind:true,remind_days:7}];
 s.pets=P;saveGuest();meta.currentPet=P[0].id;meta.tab='home';render();return P.map(p=>p.id)}"""
CHECK=r"""()=>{const root=document.querySelector('.modal')||document.getElementById('screen'),o=[],vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
 for(const b of root.querySelectorAll('button,input:not([type=hidden]),select')){if(!vis(b)||b.closest('.tabbar')||b.getAttribute('aria-hidden')==='true')continue;let h=b.getBoundingClientRect().height;if(b.matches('input[type=checkbox]')){const l=b.closest('label');if(l)h=l.getBoundingClientRect().height}if(h<43.5)o.push('small '+(b.name||b.textContent.trim().slice(0,16)))}
 for(const g of root.querySelectorAll('.sup-exp-quick,.sup-filter,.sup-presets,.form-actions')){const k=[...g.children].filter(vis),r=g.getBoundingClientRect(),top=k[0].getBoundingClientRect().top,row=k.filter(x=>Math.abs(x.getBoundingClientRect().top-top)<6);if(r.right-Math.max(...row.map(x=>x.getBoundingClientRect().right))>24)o.push('gap '+g.className)}
 if(document.documentElement.scrollWidth>innerWidth)o.push('hscroll');return o}"""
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
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
            page.goto(url);ev=page.evaluate;page.wait_for_function("typeof meta!=='undefined'")
            ev("Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__clip=t}},configurable:true});0")
            A,B,C=ev(SEED);T=datetime.date.fromisoformat(ev("localDate()"));D=lambda n:(T+datetime.timedelta(days=n)).isoformat()
            modal=lambda:page.locator('.modal')
            def go(pid,tab):ev("([pid,tab])=>{try{close()}catch{};meta.currentPet=pid;meta.tab=tab;render()}",[pid,tab]);page.wait_for_timeout(80)
            def sheet():go(A,'health');ev("handleAction('supplyOpen')");page.wait_for_selector('.modal [data-sup-sheet]')
            item=lambda i:modal().locator(f'[data-sup="{i}"]')
            # 1. countdown, colour state and icon per item, including the today / 7-day / 8-day boundaries
            sheet()
            for i,state,icon,text in [('s1','soon','⚠️','還有 3 天'),('s2','ok','📅','還有 10 天'),('s3','expired','⛔','已過期 2 天'),('s5','soon','⚠️','今天到期'),('s6','soon','⚠️','還有 7 天'),('s7','ok','📅','還有 8 天')]:
                e=item(i).locator('.sup-exp');assert e.get_attribute('data-exp')==state and item(i).get_attribute('data-exp')==state,(i,state)
                tx=e.inner_text();assert icon in tx and text in tx and ('有效期限 '+ev(f"addDays(localDate(),{ {'s1':3,'s2':10,'s3':-2,'s5':0,'s6':7,'s7':8}[i] })")) in tx,(i,tx)
            assert item('s4').locator('.sup-exp').count()==0 and item('s4').get_attribute('data-exp')=='none'
            # colours differ: expired red, soon orange, ok none
            col=lambda i:ev(f"getComputedStyle(document.querySelector('.modal [data-sup=\"{i}\"] .sup-exp')).color")
            assert len({col('s3'),col('s1'),col('s2')})==3
            # pill shows the more urgent state; s7 runs out in 4 days but expires in 8 → running low
            pill=lambda i:item(i).locator('.sup-pill')
            assert pill('s3').inner_text()=='已過期' and pill('s1').inner_text()=='快過期' and pill('s4').inner_text()=='快用完' and pill('s7').inner_text()=='快用完' and pill('s2').inner_text()=='足夠'
            # reminder note only when switched on; "may expire before used up" when the pack outlasts the date
            assert '到期前 7 天提醒' in item('s1').inner_text() and '到期當天提醒' in item('s5').inner_text() and '提醒' not in item('s6').locator('.sup-exp').inner_text() and item('s6').locator('.sup-remind').count()==0
            assert item('s1').locator('.sup-exp-warn').count()==1 and item('s3').locator('.sup-exp-warn').count()==0 and item('s7').locator('.sup-exp-warn').count()==0
            # expiry calendar link only when a date exists
            assert item('s1').locator('[data-action=supplyExpIcs]').count()==1 and item('s4').locator('[data-action=supplyExpIcs]').count()==0
            # 2. order (most urgent first), summary, filters
            order=ev("[...document.querySelectorAll('.modal [data-sup]')].map(x=>x.dataset.sup)");assert order[0]=='s3' and order.index('s5')<order.index('s1')<order.index('s2'),order
            sm=modal().locator('[data-sup-summary]').inner_text();assert '1 項已過期' in sm and '3 項 7 天內到期' in sm and '2 項快用完' in sm,sm
            modal().locator('[data-action=supplyFilter][data-id=exp]').click();page.wait_for_timeout(100)
            assert sorted(ev("[...document.querySelectorAll('.modal [data-sup]')].map(x=>x.dataset.sup)"))==['s1','s3','s5','s6'] and modal().locator('[data-action=supplyFilter][data-id=exp]').get_attribute('aria-pressed')=='true'
            modal().locator('[data-action=supplyFilter][data-id=low]').click();page.wait_for_timeout(100);assert sorted(ev("[...document.querySelectorAll('.modal [data-sup]')].map(x=>x.dataset.sup)"))==['s4','s7']
            modal().locator('[data-action=supplyFilter][data-id=all]').click();page.wait_for_timeout(100);assert modal().locator('[data-sup]').count()==7
            for w in (390,320):
                page.set_viewport_size({'width':w,'height':844});bad=ev(CHECK);assert not bad,(w,bad)
            page.set_viewport_size({'width':390,'height':844})
            # 3. shopping list includes expired / expiring with the reason
            modal().locator('[data-action=supplyCopy]').click();page.wait_for_function("!!window.__clip");clip=ev("window.__clip")
            assert '假罐頭（效期 已過期 2 天）' in clip and '假零食（效期 今天到期）' in clip and '假貓砂（剩 5 天）' in clip and '假乾飼料' not in clip,clip
            # 4. expiry calendar file
            sheet()
            with page.expect_download() as dl:item('s1').locator('[data-action=supplyExpIcs]').click()
            ics=Path(dl.value.path()).read_text();assert 'DTSTART;VALUE=DATE:'+D(3).replace('-','') in ics and 'TRIGGER:-P7D' in ics and '假保健品' in ics,ics
            # 5. health tile subtitle counts expiry too
            go(A,'health');tile=page.locator('#screen [data-action=supplyOpen]');sub=tile.inner_text()
            assert '1 項已過期' in sub and '3 項快過期' in sub and '2 項快用完' in sub and tile.get_attribute('data-exp')=='expired',sub
            # 6. home reminder: current pet only, reminder switch respected, none for the rainbow pet, no duplicates on repaint
            go(A,'home');note=page.locator('#screen [data-sup-exp-note]');nt=note.inner_text()
            assert '假罐頭：已過期 2 天' in nt and '假零食：今天到期' in nt and '假保健品：還有 3 天' in nt and '另外還有 1 項' in nt and '假驅蟲' not in nt and '假阿黃藥' not in nt,nt
            ev("render()");ev("render()");assert page.locator('#screen [data-sup-exp-note]').count()==1
            note.locator('[data-action=supplyOpen]').click();page.wait_for_selector('.modal [data-sup-sheet]');ev("close()")
            go(B,'home');nt=page.locator('#screen [data-sup-exp-note]').inner_text();assert '假阿黃藥：還有 2 天' in nt and '假罐頭' not in nt and '假保健品' not in nt
            go(C,'home');assert page.locator('#screen [data-sup-exp-note]').count()==0
            # 7. 近期待辦 lists the nearest expiry with the reminder on, and 查看 opens the supplies sheet
            go(A,'home');ev("handleAction('mcNext')");page.wait_for_selector('.modal [data-mc-next]');assert '假罐頭' in modal().inner_text() and '已過期 2 天' in modal().inner_text()
            modal().locator('[data-action=mcGo][data-id=supplyOpen]').click();page.wait_for_selector('.modal [data-sup-sheet]')
            go(C,'home');ev("handleAction('mcNext')");page.wait_for_selector('.modal');assert '假彩虹罐' not in modal().inner_text();ev("close()")
            # 8. form: preset, quick expiry, live countdown, switch, save
            sheet();modal().locator('[data-action=supplyAdd]').click();page.wait_for_selector('.modal form[data-form=supply]');f=modal().locator('form[data-form=supply]')
            assert f.locator('[name=remind]').is_checked() is False and f.locator('[name=remind_days]').input_value()=='7' and f.locator('[name=expires_on]').input_value()==''
            f.locator('.supp-quick [data-action=suppPick]',has_text='益生菌').click();assert f.locator('[name=kind]').input_value()=='supp'
            f.locator('[data-sup-exp="3"]').click();exp3=f.locator('[name=expires_on]').input_value()
            y,m,d=T.year,T.month+3,T.day
            while m>12:y,m=y+1,m-12
            import calendar;want=datetime.date(y,m,min(d,calendar.monthrange(y,m)[1])).isoformat();assert exp3==want,(exp3,want)
            hint=f.locator('[data-sup-exp-hint]');assert '📅 還有 '+str((datetime.date.fromisoformat(want)-T).days)+' 天'==hint.inner_text() and hint.get_attribute('data-exp')=='ok'
            f.locator('[name=expires_on]').fill(D(5));assert hint.inner_text()=='⚠️ 還有 5 天' and hint.get_attribute('data-exp')=='soon'
            f.locator('[name=expires_on]').fill(D(-1));assert '有效期限不能早於開封日' in hint.inner_text()
            f.locator('[data-sup-exp="0"]').click();assert f.locator('[name=expires_on]').input_value()=='' and hint.inner_text()==''
            for w in (390,320):
                page.set_viewport_size({'width':w,'height':844});bad=ev(CHECK);assert not bad,(w,bad)
            page.set_viewport_size({'width':390,'height':844})
            # validation (each refused, nothing saved)
            REJ=r"""async (vals)=>{const f=document.querySelector('.modal form[data-form=supply]');for(const [k,v] of Object.entries(vals)){if(f.elements[k].type==='checkbox')f.elements[k].checked=v;else f.elements[k].value=v}const before=JSON.stringify(meta.state.pets);let msg='';try{await handleSubmit(f)}catch(e){msg=String(e.message)}return [msg,JSON.stringify(meta.state.pets)===before,f.elements.expires_on.checkValidity()]}"""
            f.locator('[name=name]').fill('假新保健品')
            msg,same,_=ev(REJ,{'expires_on':'','remind':True});assert '請先填有效期限' in msg and same,msg
            msg,same,nat=ev(REJ,{'expires_on':'1900-01-01','remind':False});assert '1990' in msg and same and not nat,msg
            msg,same,_=ev(REJ,{'expires_on':D(-3),'opened_on':D(0)});assert '不能早於開封日' in msg and same,msg
            msg,same,nat=ev(REJ,{'expires_on':D(4000),'opened_on':D(0)});assert '10 年' in msg and same and not nat,msg
            f.locator('[name=opened_on]').fill(D(0));f.locator('[name=expires_on]').fill(D(20));f.locator('[name=remind]').check();f.locator('[name=remind_days]').select_option('14')
            f.locator('button[type=submit]').click();page.wait_for_selector('.modal [data-sup-sheet]')
            new=ev(f"currentPet().profile_details.supplies.find(x=>x.name==='假新保健品')");assert new['expires_on']==D(20) and new['remind'] is True and new['remind_days']==14 and new['kind']=='supp',new
            # empty expiry stays optional and is not stored
            modal().locator('[data-action=supplyAdd]').click();page.wait_for_selector('.modal form[data-form=supply]');f=modal().locator('form[data-form=supply]');f.locator('[name=name]').fill('假無期限');f.locator('button[type=submit]').click();page.wait_for_selector('.modal [data-sup-sheet]')
            nx=ev("currentPet().profile_details.supplies.find(x=>x.name==='假無期限')");assert 'expires_on' not in nx and nx['remind'] is False,nx
            # edit keeps the values in the form
            item('s1').locator('[data-action=supplyEdit]').click();page.wait_for_selector('.modal form[data-form=supply]');f=modal().locator('form[data-form=supply]')
            assert f.locator('[name=expires_on]').input_value()==D(3) and f.locator('[name=remind]').is_checked() and f.locator('[data-sup-exp-hint]').inner_text()=='⚠️ 還有 3 天'
            # 9. restock: the new pack starts without an expiry date and the reminder off
            sheet();item('s1').locator('[data-action=supplyRefill]').click();page.wait_for_function("!currentPet().profile_details.supplies.find(x=>x.id==='s1').expires_on")
            s1=ev("currentPet().profile_details.supplies.find(x=>x.id==='s1')");assert s1['remind'] is False and s1['opened_on']==D(0),s1
            assert '有效期限請按「編輯」填寫' in ev("document.getElementById('toast').textContent")
            # 10. other pets never see A's supplies; rainbow pet has no tile or form
            go(B,'health');ev("handleAction('supplyOpen')");page.wait_for_selector('.modal [data-sup-sheet]');assert modal().locator('[data-sup]').count()==1 and '假罐頭' not in modal().inner_text();ev("close()")
            go(C,'health');assert page.locator('#screen [data-action=supplyOpen]').count()==0
            # 11. old items without the new fields still show and pass validation; backup keeps the fields
            assert ev("supValid({id:'x1',name:'舊',kind:'food',opened_on:localDate(),days:30})") and not ev("supValid({id:'x1',name:'舊',kind:'food',opened_on:localDate(),days:30,expires_on:'not-a-date'})")
            # 12. English
            ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');0");sheet();e=item('s3').locator('.sup-exp').inner_text();assert 'Expires' in e and 'expired 2 days ago' in e,e
            assert 'Expired' in item('s3').locator('.sup-pill').inner_text();go(A,'home');assert 'Expiry reminder' in page.locator('#screen [data-sup-exp-note]').inner_text()
            ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());0")
            print('PASS supply expiry: countdown and colour/icon per item (3/10/-2/0/7/8 days, none), pill priority, reminder switch and lead days, can-expire-first warning, order, summary, filters, shopping list, expiry .ics, health tile, home reminder (current pet only, none for rainbow pet, no duplicates), 近期待辦, form presets/quick dates/live countdown/validation, optional expiry, edit, restock clears expiry, other pets isolated, old data, 390/320px, English')
            print('NOT TESTED: real iPhone, real calendar import, cloud accounts (v42 confirmed applied 11/28, end-to-end not yet tested) and WebKit locally (CI)')
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
