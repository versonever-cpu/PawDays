"""Claude round 24 (2026-11-18): owner 22:3x requests (pin reminders, 45 daily greetings, fund keyboard/confirm) and walking routes (C-R24-F01..F15).
Guest mode on a local origin, fake pets only; routes are operated from 活動頁 → 🗺️ 散步路線.
Cloud mode, WebKit (unless PAWDAYS_BROWSER=webkit) and a real iPhone are NOT covered here."""
from pathlib import Path
import json, os, re, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE ROUND 24 — edit features/claude-round24.js */';_end='/* END GENERATED CLAUDE ROUND 24 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round24.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round24.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:2[5-9]|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:2[5-9]|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 23 */')<_app.index(_start),'the round-24 block must follow round 23 and come before any later Claude round only'
print('PASS claude round-24 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R24_SHOTS')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(cond,label):
    global passed
    assert cond,'FAIL '+label
    passed+=1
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
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('dialog',lambda d:(errors.append('unexpected dialog: '+d.message),d.dismiss()))
            page.add_init_script("try{localStorage.setItem('pawdays-home-show:'+JSON.stringify(['guest','guest']),JSON.stringify({show:{pins:true,tasks:true,quick:true,feed:true,summary:true,shortcuts:true}}))}catch(e){}");page.goto(url)  # 11/24 20:10: home shows three sections by default; switch every block on for these tool flows
            page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}")
            M=page.locator('.modal');state=lambda e,*a: page.evaluate(e,*a)
            plus=lambda n: state(f"addDays(localDate(),{n})");today=state('localDate()')
            fits=lambda: state("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=390})()")
            def clip():
                page.wait_for_function("window.__clip.length>0");return state("window.__clip.splice(0).at(-1)")
            def toast(part):
                try: page.wait_for_function("t=>(document.getElementById('toast')?.textContent||'').includes(t)||[...document.querySelectorAll('.modal [data-form-error]')].some(n=>n.textContent.includes(t))",arg=part,timeout=8000)
                except Exception: ok(False,f'expected message {part!r}; saw '+state("(document.getElementById('toast')?.textContent||'')+' | '+[...document.querySelectorAll('.modal [data-form-error]')].map(n=>n.textContent).join(' / ')"))
                ok(True,'message: '+part)
                state("(()=>{const t=document.getElementById('toast');if(t)t.textContent='';document.querySelectorAll('.modal [data-form-error]').forEach(n=>n.remove())})()")
            submit=lambda form: page.locator(f'.modal form[data-form={form}] button[type=submit], .modal form[data-form={form}] button:not([type])').last.click()
            def act(a,i=None): M.locator(f'[data-action={a}]'+(f'[data-id="{i}"]' if i is not None else '')).first.click()
            def add_pet(name,first=False):
                if first: page.locator('[data-action=addPet]').click()
                else: state("handleAction('pets')");act('addPet')
                M.locator('[name=name]').fill(name);submit('pet')
                page.wait_for_function(f"meta.state.pets.some(p=>p.name==={json.dumps(name)})");return state(f"meta.state.pets.find(p=>p.name==={json.dumps(name)}).id")
            def switch(pid):
                state("close()");state("handleAction('pets')");act('choosePet',pid);page.wait_for_function(f"meta.currentPet==={json.dumps(pid)}");state("close()")
            def sheet():
                state("close()");page.locator('[data-tab=health]').first.click();page.locator('#screen [data-cl-tools=top] [data-action=supplyOpen].cl-tile').click();page.wait_for_selector('.modal [data-sup-sheet]')
            sup=lambda: state("(currentPet().profile_details?.supplies)||[]")
            one=lambda name: [x for x in sup() if x['name']==name][0]
            row=lambda sid: M.locator(f'.sup-item[data-sup="{sid}"]')
            line=lambda sid,attr: row(sid).locator(f'[{attr}]').inner_text() if row(sid).locator(f'[{attr}]').count() else ''
            sf=lambda n: M.locator(f'form[data-form=supply] [name={n}]')
            bf=lambda n: M.locator(f'form[data-form=r21Buy] [name={n}]')
            def save_supply(): submit('supply')
            def save_buy(): submit('r21Buy')
            def shop_chip(v): M.locator(f'.r17-chip:has(input[name=r21_shop][value="{v}"]) span').first.click()

            A=add_pet('假資料麻糬',True);B=add_pet('假資料可樂')
            switch(B);page.locator('[data-tab=fund]').first.click()
            page.locator('#screen [data-action=fcOpen]').click();page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click()
            page.locator('form[data-form=fcDefault] [name=currency]').select_option('USD');page.locator('form[data-form=fcDefault] button[type=submit]').click()
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");state("close()");switch(A)
            state("""async([A,B])=>{const t=localDate();await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料麻糬存入',occurred_on:t});await write('fund_transactions',{pet_id:B,kind:'deposit',amount_minor:2550,note:'fake kola deposit',occurred_on:t});
              await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬去河堤'});render()}""",[A,B])
            def order_ok():
                return state("""(()=>{const bad=[];document.querySelectorAll('.modal button[type=submit]').forEach(s=>{[...s.parentElement.children].filter(b=>b.tagName==='BUTTON'&&b.type!=='submit'&&r21IsBack(b)).forEach(b=>{if(s.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)bad.push(s.textContent)})});return bad})()""")
            # A1 pinned note reminder (off by default)
            state("close()");page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator('.modal .r17-tile[data-action=r17Pins]').click()
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料記得換水');submit('r17Add');page.wait_for_function("r17Read().pets[meta.currentPet]?.pins.length===1")
            state("close()");page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17PinHome]').first.click();page.wait_for_selector('.modal form[data-form=r17Item]')
            rf=lambda n: M.locator(f'form[data-form=r17Item] [name={n}]')
            ok(not rf('rem_on').is_checked() and M.locator('[data-r24-rem-fields]').is_hidden(),'A1 reminder off by default, fields hidden')
            ok(rf('rem_times').get_attribute('data-no-quick') is not None,'A1 times field has no ±1 keys')
            rf('rem_on').check();ok(M.locator('[data-r24-rem-fields]').is_visible(),'A1 switch shows date, time, how often, how many times')
            rf('rem_at').fill('00:00');M.locator('.r24-every .r17-chip:has(input[value=none]) span').click();rf('rem_times').fill('3');submit('r17Item');toast('只會提醒一次')
            M.locator('.r24-every .r17-chip:has(input[value=week]) span').click();rf('rem_times').fill('999');submit('r17Item');toast('1～365')
            rf('rem_times').fill('3');submit('r17Item');page.wait_for_function("!document.querySelector('.modal')")
            pin=state("r17Read().pets[meta.currentPet].pins[0]");ok(pin['rem']=={'on':today,'at':'00:00','every':'week','times':3},'A1 reminder saved: '+json.dumps(pin.get('rem')))
            ok('🔔 00:00 到了' in page.locator('#screen [data-r24-when]').inner_text(),'A1 Home pin shows the reminder is due: '+page.locator('#screen [data-r24-when]').inner_text())
            ok(state("r24Next({on:addDays(localDate(),-14),at:'09:00',every:'week',times:3})")==today and state("r24Next({on:addDays(localDate(),-21),at:'09:00',every:'week',times:3})") is None,'A1 weekly ×3 ends after the third time')
            ok(state("r24Next({on:'2026-01-31',at:'09:00',every:'month',times:null},'2026-02-10')")=='2026-02-28','A1 monthly on the 31st falls back to the month end')
            page.locator('#screen [data-action=r17PinHome]').first.click();page.wait_for_selector('.modal [data-action=r24PinIcs]')
            with page.expect_download() as dl: act('r24PinIcs',pin['id'])
            ics=Path(dl.value.path()).read_text();ok('RRULE:FREQ=WEEKLY;COUNT=3' in ics and 'DTSTART:'+today.replace('-','')+'T000000' in ics and '假資料記得換水' in ics,'A1 calendar file: weekly ×3 from today 00:00')
            rf('rem_on').uncheck();submit('r17Item');page.wait_for_function("!document.querySelector('.modal')");ok('rem' not in state("r17Read().pets[meta.currentPet].pins[0]") and page.locator('#screen [data-r24-when]').count()==0,'A1 switching it off removes the reminder')
            # A2 greetings
            ok(state("R24_GREET.length")==45 and all(len(x)==2 and x[0] and x[1] for x in state("R24_GREET")),'A2 45 phrases, each with English')
            seq=state("Array.from({length:90},(_,n)=>r23Greeting(addDays(localDate(),n)))");ok(all(seq[n]!=seq[n+1] for n in range(89)) and len(set(seq))>=30,f'A2 random daily pick, never twice in a row ({len(set(seq))} different in 90 days)')
            ok(page.locator('#screen .heading h2').inner_text().strip()==state("r23Greeting()"),'A2 Home shows today’s pick')
            # A3 fund keyboards in the original-currency goal sheet (TWD numeric, USD decimal)
            page.locator('[data-tab=fund]').first.click();page.locator('#screen [data-action=fundGoal]').click();page.wait_for_selector('form[data-form=fcGoal]')
            am=page.locator('form[data-form=fcGoal] [name=amount]');ok(am.get_attribute('inputmode')=='numeric' and am.get_attribute('enterkeyhint')=='done' and am.get_attribute('data-native-keypad')=='1','A3 NT$ goal amount uses the number keyboard')
            page.locator('form[data-form=fcGoal] select[name=currency]').select_option('USD');page.wait_for_timeout(100);ok(am.get_attribute('inputmode')=='decimal' and am.get_attribute('step')=='0.01','A3 US$ goal amount switches to the decimal keyboard')
            state("close()")
            # B. Walking routes
            def routes():
                state("close()");pd_nav(page,'walk');page.locator('#screen [data-r18-panel=walk] [data-action=r17Trip]').click();page.locator('.modal [data-r26-switch] [data-action=r24Routes]').click();page.wait_for_selector('.modal [data-r24-sheet]')
            rt=lambda n: M.locator(f'form[data-form=r24Route] [name={n}]')
            pd_nav(page,'walk');ok(page.locator('#screen [data-r18-panel=walk] [data-action=r17Trip][data-r26-group]').count()==1,'F01 routes live in the Activity tools panel (inside 出門與路線 since ROUND 26)')
            routes();ok(M.locator('[data-r24-empty]').count()==1 and '本週照路線走了 0 次' in M.locator('[data-r24-week]').inner_text(),'empty list and week line')
            act('r24New');ok(order_ok()==[],'route form: back left, save right')
            for n in ['km','min']: ok(rt(n).get_attribute('data-no-quick') is not None,f'{n} has no ±1 keys')
            rt('name').fill('假資料河堤一圈')
            for f,v,msg in [('km','0','0.01～100'),('km','1.234','0.01～100'),('km','101','0.01～100'),('min','0','1～600'),('url','http://x.example','https://')]:
                state(f"document.querySelector('form[data-form=r24Route] [name={f}]').removeAttribute('maxlength')");rt(f).fill(v);submit('r24Route');toast(msg);rt(f).fill('');ok(state("r24Routes(currentPet()).length")==0,f'{f}={v} refused')
            M.locator('.r17-chip:has(input[name=kind][value="河堤"]) span').click();rt('km').fill('2.5');rt('min').fill('35')
            for t in ['遮蔭','飲水點']: M.locator(f'.r24-tags .r17-chip:has(input[value="{t}"]) span').click()
            rt('tag_custom').fill('假資料有涼亭');rt('note').fill('假資料：早上比較涼');rt('url').fill('https://maps.example/route1');rt('fav').check();submit('r24Route');toast('已儲存路線')
            r=state("r24Routes(currentPet())[0]");rid=r['id']
            ok(r['name']=='假資料河堤一圈' and r['kind']=='河堤' and r['km']==2.5 and r['min']==35 and r['tags']==['遮蔭','飲水點','假資料有涼亭'] and r['fav'] and r['url']=='https://maps.example/route1','F01/F02/F05/F06/F15 saved: '+json.dumps(r,ensure_ascii=False)[:200])
            act('r24New');rt('name').fill('假資料河堤一圈');submit('r24Route');toast('已經有');rt('name').fill('假資料公園小圈');M.locator('.r17-chip:has(input[name=kind][value="__custom"]) span').click();rt('kind_custom').fill('假資料社區');rt('min').fill('15');submit('r24Route');toast('已儲存路線')
            r2=state("r24Routes(currentPet()).find(x=>x.name==='假資料公園小圈').id")
            card=M.locator(f'[data-r24-route="{rid}"]');ok(card.locator('strong').inner_text().startswith('⭐') and '2.5 km · 約 35 分鐘' in card.inner_text(),'F02 favourite star and summary')
            ok(card.locator('[data-r24-icon], [data-r23-icon]').count()==1,'A1-style ✏️ icon on the route card')
            # F03 walk it today: first tap asks, second logs a 35-minute walk
            n0=state("meta.state.walk_sessions.length");act('r24Walk',rid);ok(state("meta.state.walk_sessions.length")==n0 and '再按一次' in M.locator(f'[data-action=r24Walk][data-id="{rid}"]').inner_text(),'F03 first tap only asks')
            act('r24Walk',rid);page.wait_for_function(f"meta.state.walk_sessions.length==={n0+1}");w=state("meta.state.walk_sessions.at(-1)")
            ok(w['duration_seconds']==2100 and w['pet_id']==A,'F03 logged a 35-minute walk for this pet')
            ok('走過 1 次 · 上次 今天' in M.locator(f'[data-r24-route="{rid}"] [data-r24-used]').inner_text(),'F04 times walked and last walked')
            ok(M.locator('[data-r24-week]').inner_text()=='本週照路線走了 1 次，約 2.5 km','F09 week total')
            state(f"(()=>{{const d=r24Read(),x=d.pets[meta.currentPet].find(r=>r.id==='{r2}');x.uses=[addDays(localDate(),-3),addDays(localDate(),-2),addDays(localDate(),-1)];r24Save(d)}})()");routes()
            act('r24Sort','recent');ok(state("[...document.querySelectorAll('.modal [data-r24-route]')].map(r=>r.dataset.r24Route)")==[rid,r2],'F13 most recent first')
            act('r24Sort','most');ok(state("[...document.querySelectorAll('.modal [data-r24-route]')].map(r=>r.dataset.r24Route)")==[r2,rid],'F13 most walked first')
            act('r24Pick');ok('假資料河堤一圈' in M.locator('[data-r24-picked]').inner_text(),'F10 picks the favourite: '+M.locator('[data-r24-picked]').inner_text())
            # F11 copy, F15 map link, F12 pause, F14 delete
            act('r24Edit',rid);ok(M.locator('[data-r24-map]').get_attribute('href')=='https://maps.example/route1' and M.locator('[data-r24-map]').get_attribute('rel')=='noopener noreferrer','F15 map link opens safely')
            act('r24Copy',rid);c=clip();ok(c.startswith('假資料麻糬 的散步路線：假資料河堤一圈') and '距離：約 2.5 km' in c and '地圖：https://maps.example/route1' in c,'F11 copied: '+c)
            act('r24Edit',r2) if M.locator('[data-action=r24Edit]').count() else None
            routes();act('r24Edit',r2);rt('hidden').check();submit('r24Route');toast('已儲存路線')
            ok(M.locator(f'[data-r24-route="{r2}"]').count()==0 and '1 條暫停中' in M.locator('[data-r24-hidden]').inner_text(),'F12 paused route hidden from the list')
            act('r24Edit',r2);act('r24Del',r2);ok(len(state("r24Routes(currentPet())"))==2,'F14 first delete tap only asks');act('r24Del',r2);ok(len(state("r24Routes(currentPet())"))==1,'F14 second tap deletes')
            # reload, other pet, five pages
            page.reload();page.wait_for_function("meta.state.pets.length===2");ok(len(state("r24Routes(currentPet())"))==1,'routes survive reload')
            switch(B);routes();ok(M.locator('[data-r24-route]').count()==0,'pet B has none of pet A’s routes')
            for tab in ['home','diary','health','walk','fund']:
                state("close()");pd_nav(page,tab);sc=page.locator('#screen').inner_text()
                ok(not any(m in sc for m in ['假資料麻糬存入','假資料：麻糬去河堤','假資料記得換水','假資料河堤一圈']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in sc and 'NT$' not in sc,'pet B Fund page only US$');switch(A)
            # English
            cjk=re.compile(r'[㐀-鿿]')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            page.locator('[data-tab=home]').first.click();g=page.locator('#screen .heading h2').inner_text().strip();ok(not cjk.search(g),'English greeting: '+g)
            routes();t=M.locator('[data-r24-sheet]').inner_text();bad=[x for x in t.split('\n') if cjk.search(x.replace('假資料河堤一圈','').replace('假資料麻糬','').replace('遮蔭、飲水點、假資料有涼亭','').replace('遮蔭, 飲水點, 假資料有涼亭','').replace('河堤',''))];ok(bad==[],f'English routes: {bad}')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # dark 390px
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action^=r24],.modal button[type=submit],.modal [data-r23-icon]')].filter(e=>e.offsetParent).map(e=>[e.dataset.action||'x',Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            for name,open in [('routes',lambda:None),('form',lambda:act('r24Edit',rid))]:
                routes();open();ok(fits(),f'dark {name} fits 390px');small=state(SMALL);ok(small==[],f'dark {name}: under 44px {small}')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'r24-dark-{name}.png'),full_page=True)
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-24 owner requests and walking routes: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
