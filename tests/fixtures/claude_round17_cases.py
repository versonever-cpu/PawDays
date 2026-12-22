"""Claude round 17 (2026-11-17): the fifteen care-toolbox tools, exercised with fake pets only.
Guest mode on a local origin with real localStorage; every new button and field is operated through the page.
Cloud mode, WebKit and a real iPhone are NOT covered here."""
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
    # round 2: 健康小工具 shows 3 tools; 「更多工具（N）」 reveals the rest
    tier=pg.locator('#screen [data-pd-tier]')
    if tier.count() and tier.first.get_attribute('aria-expanded')=='false': tier.first.click()
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE ROUND 17 — edit features/claude-round17.js */';_end='/* END GENERATED CLAUDE ROUND 17 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round17.js').read_text().rstrip()
assert _app.count(_start)==1 and _app.count(_end)==1,'generated round-17 markers missing'
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round17.cjs before testing'
assert _app.rstrip().endswith(_end) or _app[_app.index(_end)+len(_end):].lstrip().startswith('/* BEGIN GENERATED CLAUDE ROUND 18 '),'the round-17 block must stay at the end of app.js (only the round-18 block may follow it)'
print('PASS claude round-17 block in app.js matches features/claude-round17.js')
SHOTS=os.environ.get('PAWDAYS_R17_SHOTS')
R26_VIA={'r17Target':('r17Hold','health'),'r17Episode':('r17Breath','health'),'r24Routes':('r17Trip','walk'),'r18Ideas':('r18Pals','walk'),'r17Goal':('insightGoal','walk')}  # ROUND 26 merged these into two-in-one tiles
R26_HIDDEN=['r17Target','r17Episode','r18Ideas','r17Goal']
TOOLS=['r17Breath','r17Episode','r17Heat','r17Miles','r17Hold','r17OnDay','r17Recap','r17Moods','r17Contacts','r17Trip','r17Tricks','r17Pins','r17Goal','r17Target']
# Owner 2026-11-17: tools live on the page they belong to; only the rest stays in the care toolbox.
# 11/24 D: 照護計時 moved to the health tools, 心情月曆 into 月曆, 記事本 to the home memo strip
PAGES=[('health',['r17Breath','r18Timer','r17Episode','r17Heat','r17Hold','r17Target','r17Contacts','r18Sizes','r18Likes']),('walk',['r17Goal','r17Tricks','r17Trip','r18Pals','r18Ideas']),('diary',['r17Miles','r17OnDay','r17Recap']),('fund',['r18Wish','r18Costs'])]
PLACE={a:tab for tab,tools in PAGES for a in tools};PLACE.update({'r17Moods':'calendar','r18Notes':'home'})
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
            ctx=browser.new_context(viewport={'width':390,'height':844})
            page=ctx.new_page();page.clock.install()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('dialog',lambda d:(errors.append('unexpected dialog: '+d.message),d.dismiss()))
            page.add_init_script("try{localStorage.setItem('pawdays-home-show:'+JSON.stringify(['guest','guest']),JSON.stringify({show:{pins:true,tasks:true,quick:true,feed:true,summary:true,shortcuts:true}}))}catch(e){}");page.goto(url)  # 11/24 20:10: home shows three sections by default; switch every block on for these tool flows
            page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}")
            M=page.locator('.modal')
            toast=lambda: page.locator('#toast').text_content()
            ferr=lambda: page.locator('.modal [data-form-error]').last.inner_text()
            submit=lambda form: page.locator(f'.modal form[data-form={form}] button[type=submit], .modal form[data-form={form}] button:not([type])').last.click()
            act=lambda a,i=None: page.locator(f'.modal [data-action={a}]'+(f'[data-id="{i}"]' if i is not None else '')).first.click()
            def tool(a):
                if a in R26_VIA:
                    lead,tab=R26_VIA[a];page.evaluate("close()");pd_nav(page,tab);page.locator(f'#screen [data-cl-tile][data-action={lead}]').first.click();page.locator(f'.modal [data-action={a}]').first.click();return
                page.evaluate("close()")
                if a in PLACE:
                    pd_nav(page,PLACE[a]);page.locator(f'#screen :is([data-r18-panel],[data-pd-cal-moods],[data-pd-notes]) [data-action={a}]').click()
                    if a=='r17Hold': page.locator('.modal .pd-wtools [data-action=r17Hold]').click()  # 11/24 20:10: the 體重工具 tile opens the weight sheet; 抱著秤量 sits in its tools row
                else: page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator(f'.modal .r17-tile[data-action={a}]').click()
            state=lambda expr: page.evaluate(expr)
            pick=lambda name,value=None: (M.locator(f'.r17-chip:has(input[name={name}]'+(f'[value="{value}"]' if value else '')+') span').first.click())
            def shot(name):
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/(name+'.png')))
            def add_pet(name,first=False):
                if first: page.locator('[data-action=addPet]').click()
                else:
                    page.evaluate("handleAction('pets')");act('addPet')
                page.locator('.modal [name=name]').fill(name);page.locator('.modal form[data-form=pet] button[type=submit]').click()
                page.wait_for_function(f"meta.state.pets.some(p=>p.name==={json.dumps(name)})")
                return page.evaluate(f"meta.state.pets.find(p=>p.name==={json.dumps(name)}).id")
            def switch(pid):
                page.evaluate("close()");page.evaluate("handleAction('pets')");act('choosePet',pid);page.wait_for_function(f"meta.currentPet==={json.dumps(pid)}");page.evaluate("close()")
            A=add_pet('假資料麻糬',True);B=add_pet('假資料可樂')
            today=state('localDate()');plus=lambda n: page.evaluate(f"addDays(localDate(),{n})")
            # Pet B uses USD (normal fund-goal form).
            switch(B);page.locator('[data-tab=fund]').first.click()
            if page.locator('#screen [data-action=fcOpen]').count():  # since GPT CC4 (11/17) the pet's default currency is set in the original-currency ledger
                page.locator('#screen [data-action=fcOpen]').click();page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click()
                page.locator('form[data-form=fcDefault] [name=currency]').select_option('USD');page.locator('form[data-form=fcDefault] button[type=submit]').click()
            else: page.evaluate("handleAction('fundGoal')");page.locator('.modal select[name=currency]').select_option('USD');submit('goal')
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");page.evaluate("close()")
            switch(A)
            # Fake history through the app's own write path.
            page.evaluate("""async([A,B])=>{const t=localDate();
              await write('diary_entries',{pet_id:A,occurred_on:r17ShiftMonths(t,-12),mood:'calm',note:'假資料：一年前今天的日記'});
              await write('diary_entries',{pet_id:A,occurred_on:r17ShiftMonths(t,-1),mood:'tired',note:'假資料：一個月前今天的日記'});
              await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：今天玩球'});
              await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料存入',occurred_on:t});
              await write('fund_transactions',{pet_id:A,kind:'expense',amount_minor:35000,note:'假資料飼料',occurred_on:t});
              await write('fund_transactions',{pet_id:B,kind:'deposit',amount_minor:2550,note:'fake deposit',occurred_on:t});
              const s=new Date(Math.max(Date.now()-3600000,new Date().setHours(0,1,0,0))),e=new Date(s.getTime()+2700000);
              await write('walk_sessions',{pet_id:A,started_at:s.toISOString(),ended_at:e.toISOString(),duration_seconds:2700});render()}""",[A,B])

            # 0. Toolbox: fifteen equal tiles, each opens and returns.
            page.locator('[data-tab=home]').first.click()
            ok(page.locator('#screen [data-r17-home] [data-action=r17Tools]').count()==1 and page.locator('#screen [data-r17-home] button').count()==1,'home shows exactly one toolbox button')
            for tab,want in PAGES:
                pd_nav(page,tab)
                additions=['r22Claims'] if tab=='fund' else []
                ok(page.eval_on_selector_all('#screen [data-r18-panel] [data-action]','e=>e.map(x=>x.dataset.action)')==(lambda v:[a for a in ['r17Hold','r17Contacts','r17Breath'] if a in v]+[a for a in v if a not in ['r17Hold','r17Contacts','r17Breath']] if tab=='health' else v)([a for a in want if a not in R26_HIDDEN])+additions,f'{tab} page offers its own tools')  # F1 S1 (PR #76): health puts the three shortcuts first
            for a in TOOLS:
                tool(a)
                ok(M.locator('.r17-back').count()==1 and M.locator('.r17-back').get_attribute('data-action')==('r18Leave' if a in PLACE else 'r17Tools'),f'{a} sheet has a way back to where it lives')
                ok(page.evaluate("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1})()"),f'{a} sheet has no sideways scroll')
            tool('r17Breath');M.locator('.r17-back').click();ok(page.locator('.modal').count()==0 and state('meta.tab')=='health','the back button of a page tool returns to its page')
            shot('toolbox')

            # 1. Breathing-rate counter.
            tool('r17Breath');act('r17BreathDur','15')
            ok(M.locator('[data-action=r17BreathDur][data-id="15"]').get_attribute('aria-pressed')=='true','15 s selected')
            for _ in range(7): act('r17BreathTap')
            act('r17BreathUndo');ok(M.locator('[data-r17-count]').inner_text()=='6','undo removes one tap')
            act('r17BreathDur','60');ok('正在計時' in toast(),'length cannot change mid-count')
            page.clock.fast_forward(15500);page.wait_for_function("document.querySelector('.modal [name=rate]').value==='24'")
            ok('約每分鐘 24 次' in M.locator('[data-r17-hint]').inner_text(),'6 breaths in 15 s shows 24 per minute')
            act('r17BreathTap');ok(M.locator('[data-r17-count]').inner_text()=='6' and '已經結束' in toast(),'taps after time-up are ignored')
            pick('state','__custom')
            ok(M.locator('[name=state_custom]').is_visible(),'custom state field appears')
            submit('r17Breath');ok('請填寫' in ferr(),'empty custom state rejected')
            M.locator('[name=state_custom]').fill('打呼中')
            for bad in ['0','301','abc','12.5']:
                M.locator('[name=rate]').fill(bad);submit('r17Breath');ok(re.search('數字|之間',ferr()),f'rate {bad} rejected')
            M.locator('[name=rate]').fill('24');M.locator('[name=occurred_on]').fill(plus(1));submit('r17Breath')
            ok(state("meta.state.health_records.filter(r=>r.note.startsWith('🫁')).length")==0,'future date saves nothing')
            M.locator('[name=occurred_on]').fill(today);M.locator('[name=note]').fill('假資料備註');submit('r17Breath')
            page.wait_for_function("meta.state.health_records.some(r=>r.note.startsWith('🫁'))")
            row=state("meta.state.health_records.find(r=>r.note.startsWith('🫁'))")
            ok(row['note']=='🫁 呼吸次數｜24 次／分鐘｜打呼中｜假資料備註' and row['kind']=='other' and row['pet_id']==A and row['occurred_on']==today,'breathing record saved as a health record')
            ok('24 次／分鐘' in M.locator('[data-r17-history]').inner_text(),'breathing history lists the record')
            act('r17BreathReset');ok(M.locator('[data-r17-count]').inner_text()=='0','start over resets the count')
            act('editHealth',row['id']);ok(M.locator('form[data-form=healthEdit]').count()==1,'history Edit opens the normal health edit form');page.evaluate("close()")
            shot('breath')

            # 2. Episode timer.
            tool('r17Episode');act('r17EpToggle');submit('r17Episode');ok('還在計時' in ferr(),'cannot save while timing')
            page.clock.fast_forward(83000);act('r17EpToggle')
            _m,_s=int(M.locator('[name=minutes]').input_value()),int(M.locator('[name=seconds]').input_value());ok(_m==1 and 23<=_s<=25,'83 s fills 1 min 23 s (WebKit real step time may add up to 2 s)')
            ok(M.locator('[data-r17-elapsed]').inner_text()=='01:23','elapsed shows 01:23')
            submit('r17Episode');ok('請選擇' in ferr(),'episode type is required')
            pick('what')
            M.locator('[name=seconds]').fill('75');submit('r17Episode');ok('之間' in ferr(),'seconds over 59 rejected')
            M.locator('[name=minutes]').fill('0');M.locator('[name=seconds]').fill('0');submit('r17Episode');ok('1 秒到 24 小時' in ferr(),'zero duration rejected')
            M.locator('[name=minutes]').fill('1');M.locator('[name=seconds]').fill('23');submit('r17Episode')
            page.wait_for_function("meta.state.health_records.some(r=>r.note.startsWith('⏱️'))")
            ep=state("meta.state.health_records.find(r=>r.note.startsWith('⏱️')).note")
            ok(ep.startswith('⏱️ 事件計時｜咳嗽｜1 分 23 秒｜') and ep.endswith('開始'),'episode saved with duration and start time')
            ok('咳嗽 · 1 分 23 秒' in M.locator('[data-r17-history]').inner_text(),'episode history lists the record')
            act('r17Contacts');ok('醫院與常用電話' in M.inner_text(),'episode sheet links to contacts')

            # 3. Heat-cycle log.
            tool('r17Heat')
            pick('phase','end');submit('r17Heat');ok('找不到' in ferr(),'end without a start rejected')
            pick('phase','start');M.locator('[name=occurred_on]').fill(plus(-40));submit('r17Heat')
            page.wait_for_function("meta.state.health_records.filter(r=>r.note.startsWith('🌸')).length===1")
            ok(M.locator('input[name=phase][value=end]').is_checked(),'an open cycle preselects Ended')
            pick('phase','start');M.locator('[name=occurred_on]').fill(plus(-40));submit('r17Heat');ok('已經記過開始' in ferr(),'duplicate start rejected')
            M.locator('[name=occurred_on]').fill(plus(-5));submit('r17Heat');ok('還沒記結束' in ferr(),'new start while one is open rejected')
            pick('phase','end');M.locator('[name=occurred_on]').fill(plus(-30));submit('r17Heat')
            page.wait_for_function("meta.state.health_records.filter(r=>r.note.startsWith('🌸')).length===2")
            pick('phase','start');M.locator('[name=occurred_on]').fill(plus(-1));submit('r17Heat')
            page.wait_for_function("meta.state.health_records.filter(r=>r.note.startsWith('🌸')).length===3")
            heat=M.inner_text()
            ok('持續 11 天' in heat and '和上一次相隔 39 天' in heat and '距離最近一次開始：1 天' in heat,'heat log shows duration, gap and days since')
            ok('預測' in heat and '不預測下一次' in heat,'heat log states it does not predict')
            ok(M.locator('[data-action=editHealth]').count()==3,'each heat date can be edited')

            # 4. Milestones.
            tool('r17Miles');submit('r17Mile');ok('請選擇' in ferr(),'milestone choice required')
            pick('what');submit('r17Mile')
            page.wait_for_function("meta.state.diary_entries.some(r=>r.note.startsWith('🏅'))")
            pick('what');submit('r17Mile');ok('已經記過同一個里程碑' in ferr(),'duplicate milestone rejected')
            pick('what','__custom');M.locator('[name=what_custom]').fill('第一次坐高鐵');M.locator('[name=occurred_on]').fill(plus(-3));M.locator('[name=note]').fill('假資料');submit('r17Mile')
            page.wait_for_function("meta.state.diary_entries.filter(r=>r.note.startsWith('🏅')).length===2")
            ok(state("meta.state.diary_entries.filter(r=>r.note.startsWith('🏅')).map(r=>r.note).sort()")==['🏅 里程碑｜第一次坐高鐵｜假資料','🏅 里程碑｜第一次洗澡'],'milestones saved as diary entries')
            ok('已經記下的里程碑（2）' in M.inner_text(),'milestone count shown')
            act('editDiary');ok(M.locator('form[data-form=diaryEdit]').count()==1,'milestone Edit opens the normal diary edit form');page.evaluate("close()")

            # 5. Hold and weigh.
            tool('r17Hold');M.locator('[name=total]').fill('60');M.locator('[name=self]').fill('64.3')
            ok('要比你自己的體重重' in M.locator('[data-r17-hold]').inner_text(),'live result explains a wrong order')
            submit('r17Hold');ok('要比你自己的體重重' in ferr(),'wrong order rejected on save')
            M.locator('[name=total]').fill('64.3');M.locator('[name=self]').fill('60')
            ok('4.30 公斤' in M.locator('[data-r17-hold]').inner_text(),'live result shows 4.30 kg')
            M.locator('[name=total]').fill('64.333');submit('r17Hold');ok('最多 2 位小數' in ferr(),'three decimals rejected')
            M.locator('[name=total]').fill('64.3');submit('r17Hold')
            page.wait_for_function("meta.state.health_records.some(r=>r.kind==='weight')")
            w=state("meta.state.health_records.find(r=>r.kind==='weight')")
            ok(abs(float(w['weight_kg'])-4.3)<1e-9 and w['pet_id']==A and set(w)=={'id','pet_id','kind','occurred_on','note','weight_kg','created_at'},'weight record saved without the owner weight')
            ok(state("meta.tab")=='health' and page.locator('.modal').count()==0,'after saving, the Health page is shown')

            # 6. On this day.
            tool('r17OnDay');text=M.inner_text()
            ok('一個月前的今天' in text and '假資料：一個月前今天的日記' in text and '1 年前的今天' in text and '假資料：一年前今天的日記' in text,'on-this-day shows one month and one year ago')
            ok('假資料：今天玩球' not in text,'on-this-day leaves out today')

            # 7. Recap.
            tool('r17Recap');rec=M.locator('[data-r17-recap]')
            ok('+NT$1,200' in rec.inner_text() and '−NT$350' in rec.inner_text(),'recap shows this month deposits and spending in TWD')
            ok(rec.locator('.r17-pos').count()==1 and rec.locator('.r17-neg').count()==1,'money colours follow sign')
            ok('1 次・45 分鐘' in rec.inner_text() and '4.30 kg' in rec.inner_text(),'recap shows activity and weight')
            for k in ['week','last','year','month']:
                act('r17Recap',k);ok(M.locator(f'[data-action=r17Recap][data-id={k}]').get_attribute('aria-pressed')=='true',f'recap period {k} selectable')
            act('r17Recap','last');ok('NT$0' in M.locator('[data-r17-recap]').inner_text() and M.locator('[data-r17-recap] .r17-pos').count()==0,'zero amounts stay uncoloured')
            act('r17Recap','month');act('r17RecapCopy');page.wait_for_function("window.__clip.length===1")
            ok('假資料麻糬 的回顧' in state("window.__clip[0]") and '+NT$1,200' in state("window.__clip[0]"),'recap text copied')
            shot('recap')

            # 8. Mood calendar.
            tool('r17Moods')
            ok(M.locator(f'.r17-cal-day.has[data-id="{today}"]').count()==1 and '🥰' in M.locator(f'.r17-cal-day.has[data-id="{today}"]').inner_text(),'today shows the mood of the latest diary entry (the milestone)')
            ok(M.locator('.r17-cal .r17-cal-head').count()==7,'calendar has seven weekday headers')
            ok(M.locator('[data-action=r17Moods]').last.is_disabled(),'cannot go past the current month')
            act('r17CalDay',today);ok('假資料：今天玩球' in M.locator('[data-r17-day]').inner_text(),'tapping a day lists its diary')
            M.locator('[data-action=r17Moods]').first.click();ok(state("r17Live.cal")==state("r17ShiftMonths(localDate().slice(0,8)+'01',-1).slice(0,7)"),'previous month opens')
            ok(not M.locator('[data-action=r17Moods]').last.is_disabled(),'next month is enabled from a past month')
            shot('moods')

            # 9. Contacts.
            tool('r17Contacts');ok(M.locator('[data-r17-empty]').count()==1,'contacts start empty')
            act('r17ContactEdit','');submit('r17Contact');ok('請填寫' in ferr(),'contact name required')
            name=M.get_by_label('名稱',exact=True);phone=M.get_by_label('電話',exact=True)
            address=M.get_by_label('地址（可略過）',exact=True)
            note=M.get_by_label('備註（可略過），例如看診時間',exact=True)
            ok(all(f.is_visible() for f in (name,phone,address,note)),'each contact field has its visible label as its accessible name')
            name.fill('假資料動物醫院');phone.fill('abc');submit('r17Contact');ok('電話只能有數字' in ferr(),'bad phone rejected')
            phone.fill('02-1234-5678');address.fill('假資料市測試路 1 號');M.locator('[name=h24]').check();M.locator('[name=star]').check();submit('r17Contact')
            page.wait_for_function("r17Read().contacts.length===1")
            ok(M.locator('[data-r17-call]').get_attribute('href')=='tel:0212345678','call link dials the digits')
            ok('⭐ 假資料動物醫院' in M.inner_text() and '24 小時' in M.inner_text(),'contact row shows star and 24 hours')
            act('r17ContactCopy');page.wait_for_function("window.__clip.length===2");ok(state("window.__clip[1]")=='假資料市測試路 1 號','address copied')
            act('r17ContactEdit','');M.locator('[name=name]').fill('假資料動物醫院');M.locator('[name=phone]').fill('0212345678');submit('r17Contact');ok('同名同電話' in ferr(),'duplicate contact rejected')
            pick('kind','__custom');M.locator('[name=kind_custom]').fill('寵物計程車');M.locator('[name=name]').fill('假資料車行');M.locator('[name=phone]').fill('+886 912 345 678');submit('r17Contact')
            page.wait_for_function("r17Read().contacts.length===2")
            cid=state("r17Read().contacts.find(c=>c.name==='假資料車行').id")
            act('r17ContactEdit',cid);ok(M.locator('[name=kind_custom]').input_value()=='寵物計程車' and M.locator('[name=kind_custom]').is_visible(),'custom type is kept when editing')
            M.locator('[name=name]').fill('假資料車行二號');submit('r17Contact');page.wait_for_function("r17Read().contacts.some(c=>c.name==='假資料車行二號')")
            ok(M.locator('[data-r17-contacts] [data-action=r17ContactDelNow]').count()==0 and '刪除' not in M.locator('[data-r17-contacts]').inner_text(),'no delete button on the list')
            act('r17ContactEdit',cid);ok(M.locator('[data-action=r17ContactDelNow]').count()==0,'delete needs a first step');act('r17ContactDelAsk')
            ok(M.locator('[data-r17-confirm]').count()==1 and state("r17Read().contacts.length")==2,'first tap only asks');act('r17ContactDelNow')
            page.wait_for_function("r17Read().contacts.length===1")
            page.evaluate("close()");page.evaluate(f"handleAction('editPet',{json.dumps(A)})");page.evaluate("document.querySelectorAll('.modal details').forEach(d=>d.open=true)");M.locator('[name=em_clinic]').fill('假資料二十四小時醫院');M.locator('[name=em_clinic_phone]').fill('07-765-4321');submit('petEdit')
            page.wait_for_function("meta.state.pets[0].profile_details?.emergency?.clinic==='假資料二十四小時醫院'")
            tool('r17Contacts');act('r17ContactFromProfile');page.wait_for_function("r17Read().contacts.length===2")
            ok(M.locator('[data-action=r17ContactFromProfile]').count()==0,'profile clinic is offered only once')
            shot('contacts')

            # 10. Outing list.
            tool('r17Trip');ok(M.locator('[data-r17-trip] .r17-tick').count()==8 and state("r17Read().pets")=={},'default outing list is shown without saving anything')
            M.locator('.r17-tick').nth(0).click();M.locator('.r17-tick').nth(2).click()
            ok('已準備 2／8' in M.inner_text() and M.locator('.r17-tick.on').count()==2,'two items ticked')
            submit('r17Add');ok('請填寫' in ferr(),'empty outing item rejected')
            M.locator('form[data-form=r17Add] [name=text]').fill('零食');submit('r17Add');ok('已經有「零食」' in ferr(),'duplicate outing item rejected')
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料雨衣');submit('r17Add');page.wait_for_function("r17Read().pets[meta.currentPet].trip.length===9")
            tid=state("r17Read().pets[meta.currentPet].trip.at(-1).id")
            act('r17ItemEdit','trip:'+tid);M.locator('[name=text]').fill('假資料小雨衣');submit('r17Item');page.wait_for_function("r17Read().pets[meta.currentPet].trip.at(-1).text==='假資料小雨衣'")
            act('r17ItemEdit','trip:'+tid);act('r17ItemDelAsk');ok(state("r17Read().pets[meta.currentPet].trip.length")==9,'first delete tap only asks');act('r17ItemDelNow')
            page.wait_for_function("r17Read().pets[meta.currentPet].trip.length===8")
            act('r17TripReset');ok(M.locator('.r17-tick.on').count()==0 and M.locator('[data-action=r17TripReset]').is_disabled(),'untick all clears every tick')

            # 11. Training log.
            tool('r17Tricks');act('r17TrickPreset');page.wait_for_function("r17Read().pets[meta.currentPet].tricks.length===1")
            kid=state("r17Read().pets[meta.currentPet].tricks[0].id")
            act('r17TrickPractice',kid);act('r17TrickPractice',kid)
            ok(state("r17Read().pets[meta.currentPet].tricks[0]")=={'id':kid,'name':'坐下','status':'learning','count':2,'last':today,'learned':None},'two practice taps counted with today as last date')
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料轉圈');submit('r17Add');page.wait_for_function("r17Read().pets[meta.currentPet].tricks.length===2")
            act('r17ItemEdit','tricks:'+kid);M.locator('[name=count]').fill('x');submit('r17Item');ok('請填數字' in ferr(),'bad session count rejected')
            M.locator('[name=count]').fill('5');pick('status','done');submit('r17Item')
            page.wait_for_function("r17Read().pets[meta.currentPet].tricks[0].status==='done'")
            ok('已學會 1／2' in M.inner_text() and '練習 5 次' in M.inner_text(),'training summary updated')
            k2=state("r17Read().pets[meta.currentPet].tricks[1].id");act('r17ItemEdit','tricks:'+k2);act('r17ItemDelAsk');act('r17ItemDelNow');page.wait_for_function("r17Read().pets[meta.currentPet].tricks.length===1")

            # 12. Pinned notes.
            tool('r17Pins')
            for text in ['不能吃雞肉','怕打雷','假資料第三則']:
                M.locator('form[data-form=r17Add] [name=text]').fill(text);submit('r17Add');page.wait_for_function(f"r17Read().pets[meta.currentPet].pins.some(p=>p.text==={json.dumps(text)})")
            ok(M.locator('form[data-form=r17Add]').count()==0 and '上限' in M.inner_text(),'fourth pinned note is not offered')
            pid3=state("r17Read().pets[meta.currentPet].pins[2].id");act('r17ItemEdit','pins:'+pid3);act('r17ItemDelAsk');act('r17ItemDelNow');page.wait_for_function("r17Read().pets[meta.currentPet].pins.length===2")
            page.evaluate("close()");page.locator('[data-tab=home]').first.click()
            ok([x.strip() for x in page.locator('#screen [data-r17-home-pins] .r17-pin-main').all_inner_texts()]==['📌 不能吃雞肉','📌 怕打雷'],'pinned notes show on Home')
            shot('home-pins')

            # 13. Weekly activity goal.
            tool('r17Goal');submit('r17Goal');ok('請選擇或填寫' in ferr(),'goal needs a value')
            pick('goal','__custom');M.locator('[name=goal_custom]').fill('5');submit('r17Goal');ok('之間' in ferr(),'goal under 10 minutes rejected')
            pick('goal','120');submit('r17Goal');page.wait_for_function("r17Read().pets[meta.currentPet].goalMin===120")
            ok('本週活動 45／120 分鐘' in M.inner_text() and '還差 75 分鐘' in M.inner_text(),'goal progress uses this week activity')
            page.evaluate("close()");pd_nav(page,'walk')
            ok('本週活動 45／120 分鐘' in page.locator('#screen [data-r17-goal]').inner_text(),'Activity page shows the goal')
            shot('walk-goal')
            tool('r17Goal');pick('goal','__custom');M.locator('[name=goal_custom]').fill('40');submit('r17Goal');page.wait_for_function("r17Read().pets[meta.currentPet].goalMin===40")
            ok('這週的目標達成了' in M.inner_text() and M.locator('[name=goal_custom]').input_value()=='40','custom goal kept and reached state shown')

            # 14. Target weight.
            tool('r17Target')
            for bad in ['0','abc','301','4.555']:
                M.locator('[name=target]').fill(bad);submit('r17Target');ok(re.search('數字|之間',ferr()),f'target {bad} rejected')
            M.locator('[name=target]').fill('4.5');submit('r17Target');page.wait_for_function("r17Read().pets[meta.currentPet].targetKg===4.5")
            ok('比目標少 0.20 kg' in M.locator('[data-r17-target-line]').inner_text(),'target line does the subtraction')
            page.evaluate("close()");page.locator('[data-tab=health]').first.click()
            ok('目標 4.50 kg' in page.locator('#screen [data-r17-target]').inner_text(),'Health page shows the target line')
            shot('health-target')

            # Pet switching: nothing of pet A leaks to pet B on the five pages or in the tools.
            switch(B)
            ok(page.locator('#screen [data-r17-home-pins]').count()==0,'pet B Home has no pinned notes')
            pd_nav(page,'diary');ok('第一次洗澡' not in page.locator('#screen').inner_text() and '第一次坐高鐵' not in page.locator('#screen').inner_text(),'pet B memories have no pet A milestone')
            page.locator('[data-tab=health]').first.click();ok(page.locator('#screen [data-r17-target]').count()==0 and '呼吸次數' not in page.locator('#screen').inner_text(),'pet B Health has no pet A target or records')
            pd_nav(page,'walk');ok(page.locator('#screen [data-r17-goal]').count()==0,'pet B Activity has no goal')
            page.locator('[data-tab=fund]').first.click();fund=page.locator('#screen').inner_text();ok('US$' in fund and 'NT$' not in fund,'pet B Fund shows only USD')
            tool('r17Recap');ok('+US$25.50' in M.locator('[data-r17-recap]').inner_text() and 'NT$' not in M.inner_text(),'pet B recap is in USD')
            tool('r17OnDay');ok(M.locator('[data-r17-empty]').count()==1,'pet B has no on-this-day entries')
            tool('r17Breath');ok(M.locator('[data-r17-history]').count()==0,'pet B has no breathing history')
            tool('r17Trip');ok(M.locator('.r17-tick').count()==8 and M.locator('.r17-tick.on').count()==0,'pet B has its own untouched outing list')
            tool('r17Tricks');ok(M.locator('[data-r17-empty]').count()==1,'pet B has no training items')
            tool('r17Contacts');ok(M.locator('[data-r17-contact]').count()==2,'contacts are shared by both pets')
            switch(A);page.locator('[data-tab=fund]').first.click();fund=page.locator('#screen').inner_text();ok('NT$' in fund and 'US$' not in fund,'pet A Fund shows only TWD')
            page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r17-home-pins]').count()==1,'pet A pinned notes return after switching back')

            # 15. Export and import: one combined sheet for the toolbox and the notebook lists (more cases in claude_round18_cases.py).
            tool('r18Port');ok('聯絡人 2 筆' in M.locator('[data-r18-port-count]').inner_text(),'export sheet counts the contacts')
            act('r18Export');link=M.locator('[data-r18-download]')
            ok(link.get_attribute('href').startswith('blob:') and re.fullmatch(r'pawdays-toolbox-\d{8}\.json',link.get_attribute('download')),'a real download link is offered')
            data=json.loads(page.evaluate("async()=>await (await fetch(document.querySelector('[data-r18-download]').href)).text()"))
            ok(data['schema']=='pawdays-toolbox' and data['version']==2 and len(data['contacts'])==2 and data['pets'][A]['name']=='假資料麻糬' and data['pets'][A]['goalMin']==40 and B not in data['pets'],'export file holds contacts and pet A lists only')
            before=state("localStorage.getItem(R17_PREFIX+r17Scope())")
            bad=t/'bad.json';bad.write_text('not json');M.locator('[data-r18-import]').set_input_files(str(bad));page.wait_for_function("document.getElementById('toast').textContent.includes('讀不懂')")
            wrong=t/'wrong.json';wrong.write_text(json.dumps({'schema':'other','version':1,'pets':{}}));M.locator('[data-r18-import]').set_input_files(str(wrong));page.wait_for_function("document.getElementById('toast').textContent.includes('不是 PawDays 清單匯出檔')")
            ok(state("localStorage.getItem(R17_PREFIX+r17Scope())")==before,'bad files change nothing')
            page.evaluate("localStorage.removeItem(R17_PREFIX+r17Scope());render()");page.evaluate("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r17-home-pins]').count()==0,'device data cleared for the import test')
            # An export made before the two exports were merged (version 1) must still import.
            old={'schema':'pawdays-toolbox','version':1,'exported_on':data['exported_on'],'contacts':data['contacts']+[{'id':'bad','name':'<img src=x onerror=alert(1)>','phone':'drop table'}],'pets':{**data['pets'],'unknown-pet-id':{'name':'不存在的毛孩','pins':[{'id':'x','text':'不該匯入'}]}}}
            good=t/'good.json';good.write_text(json.dumps(old));tool('r18Port');M.locator('[data-r18-import]').set_input_files(str(good));page.wait_for_selector('.modal [data-action=r18ImportAsk]')
            pv=M.locator('[data-r18-import-preview]').inner_text();ok('聯絡人 2 筆' in pv and '假資料麻糬' in pv and '略過 1 隻' in pv,'import preview counts contacts, matching pets and skipped pets')
            ok(state("localStorage.getItem(R17_PREFIX+r17Scope())") is None,'preview does not write');act('r18ImportAsk');ok(M.locator('[data-r18-confirm]').count()==1,'import asks before replacing');act('r18ImportNow')
            page.wait_for_function("r17Read().contacts.length===2")
            ok(state("JSON.stringify(r17Read())")==json.dumps(json.loads(before),ensure_ascii=False,separators=(',',':')),'import restores exactly the exported data')
            ok(state("Object.keys(r17Read().pets).length")==1,'unknown pets are not imported')

            # Device data survives a reload; deleting-pet pruning; storage key is scoped.
            page.reload();page.wait_for_function("meta.state.pets.length===2")
            page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}")
            ok(page.locator('#screen [data-r17-home-pins]').count()==1 and page.locator('#screen [data-action=r17Tools]').count()==1,'toolbox button and pinned notes are present right after reload')
            ok(state("Object.keys(localStorage).filter(k=>k.startsWith('pawdays-r17:'))")==['pawdays-r17:["guest",null]'],'device data uses one guest-scoped key')

            # English interface: a pet with an English name shows no Chinese in any tool.
            page.evaluate("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale')
            page.wait_for_function("isEnglishUI()");page.evaluate("close()")
            # The free preview allows two pets, so pet B is renamed (normal edit form) instead of adding a third.
            page.evaluate(f"handleAction('editPet',{json.dumps(B)})");M.locator('[name=name]').fill('Fake Kola');submit('petEdit');page.wait_for_function("meta.state.pets.some(p=>p.name==='Fake Kola')");switch(B)
            page.locator('[data-tab=home]').first.click();ok(' '.join(page.locator('#screen [data-action=r17Tools]').inner_text().split())=='🧰 Care toolbox','toolbox button is English')
            cjk=re.compile('[㐀-鿿]')
            page.locator('#screen [data-action=r17Tools]').click();ok(not cjk.search(M.inner_text()),'English toolbox has no Chinese')
            for a in TOOLS:
                tool(a)
                body=M.inner_text() if a!='r17Contacts' else M.inner_text().replace('假資料動物醫院','').replace('假資料市測試路 1 號','').replace('假資料二十四小時醫院','').replace('動物醫院','')
                ok(not cjk.search(body),f'English {a} sheet has no Chinese: '+''.join(cjk.findall(body))[:20])
                ok(page.evaluate("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1})()"),f'English {a} sheet has no sideways scroll')
            tool('r17Breath');M.locator('[name=rate]').fill('30');submit('r17Breath')
            page.wait_for_function("meta.state.health_records.some(r=>r.note.startsWith('🫁 Breathing rate'))")
            ok(state("meta.state.health_records.find(r=>r.note.startsWith('🫁 Breathing rate')).note")=='🫁 Breathing rate | 30 breaths/min | Asleep','English record uses English wording')
            ok('30 breaths/min' in M.locator('[data-r17-history]').inner_text(),'English history parses the English record')
            tool('r17Target');M.locator('[name=target]').fill('0');submit('r17Target');ok('must be between' in ferr(),'English validation message')
            shot('english')
            switch(A);tool('r17Breath');ok('24 次／分鐘' in M.locator('[data-r17-history]').inner_text(),'Chinese records keep their original wording in English mode')
            tool('r17Trip');ok('零食' in M.locator('[data-r17-trip]').inner_text() and 'Treats' not in M.locator('[data-r17-trip]').inner_text(),'the owner’s Chinese list items are not machine-translated in English mode')
            page.evaluate("close()");page.locator('[data-tab=home]').first.click();ok([x.strip() for x in page.locator('#screen [data-r17-home-pins] .r17-pin-main').all_inner_texts()]==['📌 不能吃雞肉','📌 怕打雷'],'pinned notes keep the owner’s wording in English mode')

            # Dark appearance: every sheet stays within 390px and every new control is at least 44px tall.
            page.evaluate("close()");page.evaluate("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');page.evaluate("close()")
            page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();shot('dark-toolbox')
            for a in TOOLS:
                tool(a)
                small=page.evaluate("""()=>[...document.querySelectorAll('.modal button:not(.close),.modal a.button,.modal .r17-chip span,.modal input.input')].filter(e=>e.offsetParent&&!e.closest('[hidden]')).map(e=>[e.dataset.action||e.name||e.textContent.trim().slice(0,12),Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)""")
                ok(small==[],f'dark {a}: controls under 44px: {small}')
                ok(M.locator('[data-quick-for]').count()==0,f'{a} has no unexplained −1/+1 stepper')
                ok(page.evaluate("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=390})()"),f'dark {a} sheet fits 390px')
                if a in('r17Contacts','r17Moods','r17Trip'): shot('dark-'+a)
            ok(errors==[],'no page errors or unexpected dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-17 care toolbox: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
