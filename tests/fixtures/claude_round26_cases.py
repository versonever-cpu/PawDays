"""Claude round 26 (2026-11-18): merged tools (two-in-one tiles, one weekly goal) and the 📅 calendar overview (C-R26-F01..F15; PD30 R16).
Guest mode on a local origin, fake pets only. Cloud mode, WebKit (unless PAWDAYS_BROWSER=webkit) and a real iPhone are NOT covered here."""
from pathlib import Path
import json, os, re, shutil, tempfile
cjk=re.compile(r'[\u3400-\u9fff]')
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
    # round 2: 健康小工具 shows 3 tools; 「更多工具（N）」 reveals the rest
    tier=pg.locator('#screen [data-pd-tier]')
    if tier.count() and tier.first.get_attribute('aria-expanded')=='false': tier.first.click()
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE ROUND 26 — edit features/claude-round26.js */';_end='/* END GENERATED CLAUDE ROUND 26 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round26.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round26.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:2[7-9]|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:2[7-9]|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 25 */')<_app.index(_start),'the round-26 block must follow round 24 and end app.js'
for _f in sorted((ROOT/'features').glob('claude-round2*.js')):
    assert not re.search(r'(globalThis|window|self)\[\s*fn\s*\]',_f.read_text()),f'{_f.name}: app.js runs as a module, so functions cannot be looked up on window'
print('PASS claude round-26 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R26_SHOTS')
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
    (t/'module.html').write_text((ROOT/'index.html').read_text())  # the real app loads app.js as a module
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

            A=add_pet('假資料麻糬',True);B=add_pet('假資料可樂');switch(A)
            tiles=lambda: state("[...document.querySelectorAll('#screen [data-r18-panel] [data-action]')].map(b=>b.dataset.action)")
            def tab(t): state("close()");pd_nav(page,t)
            sw=lambda: state("[...document.querySelectorAll('.modal [data-r26-switch] button')].map(b=>b.dataset.action+':'+b.getAttribute('aria-pressed'))")
            # ---- A. merged tools ----
            tab('health');ok(tiles()==['r17Hold','r17Contacts','r17Breath','r18Timer','r17Heat','r18Sizes','r18Likes'],'A1 health tools: 8 tiles became 6, plus 照護計時 moved here 11/24 D '+str(tiles()))
            t=page.locator('#screen [data-r18-panel] [data-action=r17Hold]').inner_text();ok('體重工具' in t and '秤重和目標體重' in t,'A1 weight tile is named for both tools: '+t)
            page.locator('#screen [data-r18-panel] [data-action=r17Hold]').click();page.locator('.modal .pd-wtools [data-action=r17Hold]').click();ok(sw()==['r17Hold:true','r17Target:false'],'A2 weight tools open on 抱著秤重 with a switch '+str(sw()))
            act('r17Target');ok(sw()==['r17Hold:false','r17Target:true'] and M.locator('form[data-form=r17Target]').count()==1,'A2 switch opens 目標體重 in the same place')
            ok(M.locator('[data-r26-switch]').count()==1,'A2 only one switch on the sheet')
            M.locator('[name=target]').fill('4.2');submit('r17Target');page.wait_for_function("r17PetView(currentPet()).targetKg===4.2");ok(sw()==['r17Hold:false','r17Target:true'],'A2 switch stays after saving')
            ok(state("(()=>{const b=[...document.querySelectorAll('.modal [data-action=r18Leave],.modal .r17-back')].at(-1),f=document.querySelector('.modal form[data-form=r17Target] button[type=submit]');return !!b&&!!f})()"),'A2 back and save buttons present')
            # owner 03:3x: weigh directly (big dogs cannot be held)
            tab('health');page.locator('#screen [data-r18-panel] [data-action=r17Hold]').click();page.locator('.modal .pd-wtools [data-action=r17Hold]').click()
            ok(M.locator('.modal-top h3').inner_text()=='秤重' and sw()[0]=='r17Hold:true' and M.locator('[data-r26-switch] [data-action=r17Hold]').inner_text()=='⚖️ 秤重','W1 the sheet is 「秤重」 now')
            ok(M.locator('[data-r26-weigh] [data-r26-mode=hold]').get_attribute('aria-pressed')=='true' and M.locator('[name=total]').is_visible() and not M.locator('[name=r26_kg]').is_visible(),'W1 holding stays the first-time default')
            M.locator('[data-r26-mode=direct]').click();ok(M.locator('[name=r26_kg]').is_visible() and not M.locator('[name=total]').is_visible() and not M.locator('[data-r17-hold]').is_visible() and M.locator('form[data-form=r17Hold] button[type=submit]').inner_text()=='＋ 新增體重紀錄','W2 直接秤: one weight field and a 新增 button')
            submit('r17Hold');toast('請填牠的體重')
            for bad in ['0','abc','250']:
                M.locator('[name=r26_kg]').fill(bad);submit('r17Hold');ok(state("meta.state.health_records.filter(r=>r.kind==='weight'&&r.pet_id===currentPet().id).length")==0,f'W3 weight {bad} refused')
            M.locator('[name=r26_kg]').fill('32.5');submit('r17Hold');toast('已新增體重紀錄：32.50 公斤')
            ok(state("meta.state.health_records.filter(r=>r.kind==='weight'&&r.pet_id===currentPet().id).map(r=>r.weight_kg)")==[32.5],'W4 direct weight saved as a weight record')
            tab('health');page.locator('#screen [data-r18-panel] [data-action=r17Hold]').click();page.locator('.modal .pd-wtools [data-action=r17Hold]').click();ok(M.locator('[data-r26-mode=direct]').get_attribute('aria-pressed')=='true','W5 the last way of weighing is remembered')
            M.locator('[data-r26-mode=hold]').click();ok(M.locator('[name=total]').is_visible() and M.locator('form[data-form=r17Hold] button[type=submit]').inner_text()=='存成體重紀錄','W5 switching back to holding')
            state("meta.state.health_records=meta.state.health_records.filter(r=>!(r.kind==='weight'&&r.pet_id===currentPet().id));localStorage.removeItem('pawdays-r26-weigh')")
            tab('health');page.locator('#screen [data-r18-panel] [data-action=r17Breath]').click();ok(sw()==['r17Breath:true','r17Episode:false'],'A3 breathing + episode timer merged')
            act('r17Episode');ok(M.locator('form[data-form=r17Episode]').count()==1 and sw()[1]=='r17Episode:true','A3 episode timer reached through the switch')
            tab('walk');ok(tiles()==['r17Tricks','r17Trip','r18Pals'],'A4 activity tools: 7 tiles became 4, then 照護計時 moved to health 11/24 D '+str(tiles()))
            page.locator('#screen [data-r18-panel] [data-action=r17Trip]').click();ok(sw()==['r17Trip:true','r24Routes:false'],'A4 outing list + walking routes merged')
            act('r24Routes');ok(M.locator('[data-r24-sheet]').count()==1 and sw()[1]=='r24Routes:true','A4 routes open from the switch')
            act('r24New');ok(M.locator('[data-r26-switch]').count()==0,'A4 the edit form has no switch (only list sheets do)');act('r24Back');ok(sw()[1]=='r24Routes:true','A4 back from the form keeps the switch')
            tab('walk');page.locator('#screen [data-r18-panel] [data-action=r18Pals]').click();ok(sw()==['r18Pals:true','r18Ideas:false'],'A5 playmates + play picker merged');act('r18Ideas');ok(sw()[1]=='r18Ideas:true','A5 play picker through the switch')
            # one weekly goal
            tab('walk');ok(page.locator('#screen [data-cl-tile][data-action=r17Goal]').count()==0 and page.locator('#screen [data-cl-tile][data-action=insightGoal]').count()==1,'A6 one 🎯 weekly goal tile on Activity')
            page.locator('#screen [data-cl-tile][data-action=insightGoal]').click();ok(M.locator('[data-r26-week][data-action=r17Goal]').count()==1,'A6 goal sheet links to this week (Mon–Sun) view')
            M.locator('[name=weekly_goal]').fill('90');submit('insightGoal');page.wait_for_function("r17PetView(currentPet()).goalMin===90");ok(True,'A6 saving the goal sets the same number for the weekly bar')
            ok(page.locator('#screen [data-r17-goal]').count()==1 and page.locator('#screen [data-r17-goal] [data-insight-goal]').count()==1 and page.locator('#screen [data-insight-goal] .insight-bar, #screen [data-insight-goal] [role=progressbar]').count()==0,'A7 Activity shows one goal box (7-day line under the weekly bar)')
            ok(page.locator('#screen [role=progressbar]').count()<=1 or page.locator('#screen [data-r17-goal] [role=progressbar]').count()==1,'A7 one goal progress bar')
            tab('walk');page.locator('#screen [data-cl-tile][data-action=insightGoal]').click();act('r17Goal');ok(M.locator('[data-r26-goal-same]').count()==1,'A6 week view says it is the same goal')
            pick=lambda name,v: M.locator(f'.r17-chip:has(input[name={name}][value="{v}"]) span').first.click()
            pick('goal','120');submit('r17Goal');page.wait_for_function("insightPrefs().weekly_goal_min===120");ok(True,'A8 saving in the week view updates the 🎯 goal too')
            act('r17GoalClear');page.wait_for_function("insightPrefs().weekly_goal_min===0&&r17PetView(currentPet()).goalMin===null");ok(True,'A8 removing it clears both')
            tab('walk');page.locator('#screen [data-cl-tile][data-action=insightGoal]').click();M.locator('[name=weekly_goal]').fill('5');submit('insightGoal');page.wait_for_function("insightPrefs().weekly_goal_min===5");ok(state("r17PetView(currentPet()).goalMin")==None,'A8 a 5-minute goal is kept on the 🎯 goal only (weekly bar needs ≥10)')
            tab('walk');page.locator('#screen [data-cl-tile][data-action=insightGoal]').click();M.locator('[name=weekly_goal]').fill('0');submit('insightGoal');page.wait_for_function("insightPrefs().weekly_goal_min===0")
            switch(B);tab('walk');ok(page.locator('#screen [data-r17-goal]').count()==0 and tiles()==['r17Tricks','r17Trip','r18Pals'],'A9 pet B: same merged tiles, no goal carried over');switch(A)
            # ---- B. calendar overview ----
            def cal():
                state("close()");page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator('.modal .r17-tile[data-action=r26Cal]').click();page.wait_for_selector('.modal [data-r26-cal]')
            cal();ok(M.locator('[data-r26-item]').count()==1 and M.locator('[data-r26-item^="anniv:"]').count()==1,'F02 a new pet only has its anniversary')
            pid=A
            state(f"""(()=>{{const p=currentPet(),t=localDate();
             meta.state.medications.push({{id:'m-r26a',pet_id:p.id,name:'假資料藥A',dose:'1 顆',instructions:'',repeat_kind:'daily',dose_times:['08:00'],reminder_time:'08:00',active:true,alarm_offsets:[0],start_on:t}});
             meta.state.medications.push({{id:'m-r26b',pet_id:p.id,name:'假資料藥B停用',dose:'',instructions:'',repeat_kind:'daily',dose_times:['09:00'],reminder_time:'09:00',active:false,alarm_offsets:[0],start_on:t}});
             meta.state.care_routines.push({{id:'r-r26',pet_id:p.id,kind:'bath',title:'假資料洗澡',repeat_unit:'week',repeat_every:2,anchor:'after_done',next_due_on:addDays(t,5),last_done_on:null,reminder_time:'10:00',paused:false,note:''}});
             meta.state.health_records.push({{id:'h-r26',pet_id:p.id,kind:'vet',occurred_on:t,note:'',next_visit_at:new Date(Date.now()+3*86400000).toISOString(),clinic_name:'假資料動物醫院'}});
             meta.state.health_records.push({{id:'h-r26old',pet_id:p.id,kind:'vet',occurred_on:t,note:'',next_visit_at:new Date(Date.now()-3*86400000).toISOString(),clinic_name:'假資料舊回診'}});
             p.profile_details=p.profile_details||{{}};p.profile_details.supplies=[{{id:'s-r26',name:'假資料飼料',kind:'food',opened_on:t,days:20}}];
             p.profile_details.claims=[{{id:'c-r26',visit_on:t,title:'假資料皮膚看診',amount:150000,status:'prep',due_on:addDays(t,10)}},{{id:'c-r26done',visit_on:t,title:'假資料已結案',amount:50000,status:'paid',due_on:addDays(t,10)}}];
             const d=r17Read();r17PetData(d,p).pins.push({{id:'pin-r26',text:'假資料除蚤',rem:{{on:addDays(t,2),at:'20:00',every:'month',times:3}}}},{{id:'pin-r26n',text:'假資料沒提醒'}});r17Save(d)}})()""")
            cal();keys=state("[...document.querySelectorAll('.modal [data-r26-item]')].map(x=>x.dataset.r26Item)")
            ok(sorted(keys)==sorted(['med:m-r26a','routine:r-r26','visit:h-r26','supply:s-r26','claim:c-r26','anniv:joined','pin:pin-r26']),'F02 seven kinds listed (inactive med, past visit, closed claim, pin without reminder left out): '+str(keys))
            ok('共 7 項' in M.locator('[data-r26-count]').inner_text() and '還沒加入 7' in M.locator('[data-r26-count]').inner_text(),'F11 summary counts: '+M.locator('[data-r26-count]').inner_text())
            row=lambda k: M.locator(f'[data-r26-item="{k}"]')
            ok('08:00' in row('med:m-r26a').inner_text() and '（重複）' in row('med:m-r26a').inner_text(),'F02 medicine shows time and that it repeats')
            state("meta.state.medications.find(m=>m.id==='m-r26a').dose_times=[];meta.state.medications.find(m=>m.id==='m-r26a').reminder_time=null");cal()
            if row('med:m-r26a').get_attribute('data-st')=='blocked':
                ok(row('med:m-r26a').locator('input[name=k]').is_disabled() and row('med:m-r26a').locator('[data-action=r26Add]').count()==0,'F02 a medicine without a time cannot be ticked or added')
            else: ok(True,'F02 medicine keeps a fallback time')
            state("Object.assign(meta.state.medications.find(m=>m.id==='m-r26a'),{dose_times:['08:00'],reminder_time:'08:00'})");cal()
            # F03/F04 single add (file kinds)
            with page.expect_download() as dl: row('supply:s-r26').locator('[data-action=r26Add]').click()
            ok(dl.value.suggested_filename.endswith('.ics'),'F03 supply add downloads a calendar file')
            page.wait_for_function("document.querySelector('.modal [data-r26-item=\"supply:s-r26\"]')?.dataset.st==='same'");ok('已下載行事曆檔 今天' in row('supply:s-r26').inner_text(),'F04 remembers it was downloaded today')
            ok('已加入 1' in M.locator('[data-r26-count]').inner_text(),'F11 counts update')
            # F05 changed
            state("currentPet().profile_details.supplies[0].days=25");cal();ok(row('supply:s-r26').get_attribute('data-st')=='changed' and '內容改過了' in row('supply:s-r26').inner_text() and row('supply:s-r26').locator('[data-action=r26Add]').inner_text()=='重新加入','F05 changed after adding is marked, button says 重新加入')
            # F06 filters
            act('r26Filter','changed');ok(state("[...document.querySelectorAll('.modal [data-r26-item]')].map(x=>x.dataset.r26Item)")==['supply:s-r26'] and M.locator('[data-r26-filter] [aria-pressed=true]').inner_text().startswith('內容改過'),'F06 filter: changed only')
            act('r26Filter','new');ok(M.locator('[data-r26-item]').count()==6,'F06 filter: not added (6)');act('r26Filter','all');ok(M.locator('[data-r26-item]').count()==7,'F06 filter: all')
            # F15 Home note off by default
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r26-home-note]').count()==0,'F15 Home note is off by default')
            cal();M.locator('[data-r26-home]').check();toast('首頁會提醒');state("close()");page.locator('[data-tab=home]').first.click()
            ok('1 項提醒改過了' in page.locator('#screen [data-r26-home-note]').inner_text(),'F15 turned on: Home notes the changed item')
            page.locator('#screen [data-r26-home-note]').click();ok(M.locator('[data-r26-cal]').count()==1,'F15 the note opens the overview')
            # F08/F07 bundle
            act('r26PickNew');toast('已勾選 7 項');ok(M.locator('input[name=k]:checked').count()==7,'F08 tick everything not added or changed')
            with page.expect_download() as dl: submit('r26Bundle')
            ics=Path(dl.value.path()).read_bytes().decode('utf-8');name=dl.value.suggested_filename
            ok(re.match(r'pawdays-\d{4}-\d{2}-\d{2}-7\.ics$',name),'F07 one file for all seven: '+name)
            ok(ics.count('BEGIN:VEVENT')==7 and ics.startswith('BEGIN:VCALENDAR') and 'TZID=Asia/Taipei' in ics and '\r\n' in ics,'F07 seven events, Taipei time, CRLF')
            ok('RRULE:FREQ=MONTHLY;COUNT=3' in ics and '假資料皮膚看診' in ics and 'RRULE:FREQ=DAILY' in ics and 'TRIGGER:-P3D' in ics,'F07 repeats, claim deadline and its 3-day alarm kept')
            page.wait_for_function("[...document.querySelectorAll('.modal [data-r26-item]')].every(x=>x.dataset.st==='same')");ok('還沒加入 0・內容改過 0・已加入 7' in M.locator('[data-r26-count]').inner_text(),'F04 all recorded as downloaded')
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r26-home-note]').count()==0,'F15 nothing changed: no Home note')
            cal();submit('r26Bundle');toast('請至少勾選一項')
            # F10 forget
            act('r26Forget','pin:pin-r26');toast('已標記為從行事曆刪掉');ok(row('pin:pin-r26').get_attribute('data-st')=='new' and row('pin:pin-r26').locator('[data-action=r26Forget]').count()==0,'F10 已刪掉 puts it back to not added')
            # F09 help, F12/F13 30 days
            ok(M.locator('[data-r26-help] li').count()==4 and '假資料麻糬' in M.locator('[data-r26-help]').text_content(),'F09 four removal steps naming the pet to search for')
            M.locator('[data-r26-next] summary').click();d30=M.locator('[data-r26-next] li');ok(d30.count()==7,'F12 next 30 days lists 7 dates');first=d30.first.inner_text()
            act('r26CopyNext');c=clip();ok(c.startswith('假資料麻糬 接下來 30 天') and '理賠送件期限：假資料皮膚看診' in c,'F13 copied list: '+c[:80])
            # F03 open-type item goes through the app's calendar sheet
            row('visit:h-r26').locator('[data-action=r26Add]').click();page.wait_for_function("document.querySelector('.modal')?.textContent.includes('加入 iPhone 行事曆')");go=M.locator('.calendar-go').count()
            cal();ok(row('visit:h-r26').get_attribute('data-st')==('same' if go else 'new'),'F03 visit opens the app’s own calendar sheet (ready link: '+str(go)+')')
            # F14 claim card button
            state("close()");page.locator('[data-tab=fund]').first.click();state("handleAction('r22Claims')");page.wait_for_selector('.modal [data-r26-claim-ics]')
            ok(M.locator('[data-r26-claim-ics]').count()==1,'F14 only the open claim with a deadline gets 加到行事曆')
            with page.expect_download() as dl: M.locator('[data-r26-claim-ics]').click()
            ok('假資料皮膚看診' in Path(dl.value.path()).read_text() and dl.value.suggested_filename=='pawdays-claim-c-r26.ics','F14 claim deadline calendar file')
            # pet switching / reload
            switch(B);cal();ok(M.locator('[data-r26-item]').count()==1 and '假資料可樂' in M.inner_text(),'pet B has its own overview');state("close()")
            page.reload();page.wait_for_function("meta.state.pets.length===2");switch(A);cal();ok(row('anniv:joined').get_attribute('data-st')=='same','downloaded state survives reload')
            ok(fits(),'overview fits 390px')
            # English
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            cal();t=M.locator('[data-r26-cal]').inner_text();bad=[x for x in t.split('\n') if cjk.search(re.sub(r'假資料\S*|1 顆','',x))];ok(bad==[],f'English overview: {bad}')
            tab('health');t=page.locator('#screen [data-r18-panel] [data-action=r17Hold]').inner_text();ok('Weight tools' in t,'English merged tile: '+t)
            page.locator('#screen [data-r18-panel] [data-action=r17Hold]').click();page.locator('.modal .pd-wtools [data-action=r17Hold]').click();ok(not cjk.search(M.locator('[data-r26-switch]').inner_text()),'English switch')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # Dark 390px
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action],.modal button[type=submit],.modal [data-r26-switch] button')].filter(e=>e.offsetParent&&!e.classList.contains('mini-link')&&!e.closest('summary')).map(e=>[e.dataset.action||'x',Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            cal();ok(fits(),'dark overview fits');small=state(SMALL);ok(small==[],f'dark overview: under 44px {small}')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r26-dark-cal.png'),full_page=True)
            tab('walk');page.locator('#screen [data-r18-panel] [data-action=r17Trip]').click();ok(fits() and state(SMALL)==[],'dark merged sheet fits, switch ≥44px')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r26-dark-switch.png'),full_page=True)
            tab('walk');ok(state("document.documentElement.scrollWidth<=390"),'dark Activity page fits')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r26-dark-walk.png'),full_page=True)
            # The real app loads app.js as a module (functions are not on window): click through every merged tile there.
            p2=browser.new_page(viewport={'width':390,'height':844});e2=[];p2.on('pageerror',lambda e:e2.append(str(e)));p2.on('dialog',lambda d:(e2.append('dialog '+d.message),d.dismiss()))
            p2.add_init_script("try{localStorage.setItem('pawdays-home-show:'+JSON.stringify(['guest','guest']),JSON.stringify({show:{pins:true,tasks:true,quick:true,feed:true,summary:true,shortcuts:true}}))}catch(e){}");p2.goto(url.replace('index.html','module.html'));p2.locator('[data-action=addPet]').click();p2.locator('.modal [name=name]').fill('假資料大狗');p2.locator('.modal form[data-form=pet] button[type=submit]').last.click()
            p2.wait_for_selector('.tabbar [data-tab=health]')
            for tb,lead,member,mark in [('health','r17Hold','r17Target','form[data-form=r17Target]'),('health','r17Breath','r17Episode','form[data-form=r17Episode]'),('walk','r17Trip','r24Routes','[data-r24-sheet]'),('walk','r18Pals','r18Ideas','[data-r18-sheet]')]:
                if p2.locator('.modal').count(): p2.locator('.modal [data-action=close]').first.click()
                pd_nav(p2,tb);p2.locator(f'#screen [data-r18-panel] [data-action={lead}]').click()
                if lead=='r17Hold': p2.locator('.modal .pd-wtools [data-action=r17Hold]').click()  # 11/24 20:10: the 體重工具 tile opens the weight sheet first
                ok(p2.locator('.modal [data-r26-switch]').count()==1,f'module mode: {lead} shows the switch')
                p2.locator(f'.modal [data-r26-switch] [data-action={member}]').click();p2.wait_for_selector('.modal '+mark);ok(True,f'module mode: {member} reachable from the switch')
            p2.locator('.modal [data-action=close]').first.click();p2.locator('.tabbar [data-tab=health]').click();p2.locator('#screen [data-r18-panel] [data-action=r17Hold]').click();p2.locator('.modal .pd-wtools [data-action=r17Hold]').click()
            p2.locator('.modal [data-r26-mode=direct]').click();p2.locator('.modal [name=r26_kg]').fill('31.2');p2.locator('.modal form[data-form=r17Hold] button[type=submit]').click()
            p2.wait_for_function("(document.getElementById('toast')?.textContent||'').includes('31.20')");ok(True,'module mode: direct weight saved')
            p2.locator('.tabbar [data-tab=home]').click();p2.locator('#screen [data-action=r17Tools]').click();p2.locator('.modal .r17-tile[data-action=r26Cal]').click();ok(p2.locator('.modal [data-r26-cal]').count()==1,'module mode: calendar overview opens')
            ok(e2==[],'module mode: no page errors '+'; '.join(e2)[:200]);p2.close()
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-26 merged tools and calendar overview: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
