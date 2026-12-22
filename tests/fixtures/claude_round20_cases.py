"""Claude round 20 (2026-11-17): fifteen small additions inside the round-17 tools (C-R20-F01..F15), fake pets only.
Guest mode on a local origin with real localStorage; every new button and field is operated through the page.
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
    # round 2: 健康小工具 shows 3 tools; 「更多工具（N）」 reveals the rest
    tier=pg.locator('#screen [data-pd-tier]')
    if tier.count() and tier.first.get_attribute('aria-expanded')=='false': tier.first.click()
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE ROUND 17 — edit features/claude-round17.js */';_end='/* END GENERATED CLAUDE ROUND 17 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round17.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round17.cjs before testing'
print('PASS claude round-17 block is in sync (round-20 additions live in the round-17 module)')
SHOTS=os.environ.get('PAWDAYS_R20_SHOTS')
R26_VIA={'r17Target':('r17Hold','health'),'r17Episode':('r17Breath','health'),'r24Routes':('r17Trip','walk'),'r18Ideas':('r18Pals','walk'),'r17Goal':('insightGoal','walk')}  # ROUND 26 merged these into two-in-one tiles
R26_HIDDEN=['r17Target','r17Episode','r18Ideas','r17Goal']
PAGES={'r17Breath':'health','r17Episode':'health','r17Heat':'health','r17Hold':'health','r17Target':'health','r17Contacts':'health','r17Goal':'walk','r17Tricks':'walk','r17Trip':'walk','r17Miles':'diary','r17Recap':'diary','r17Moods':'calendar'}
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
            page.goto(url)
            page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}});document.addEventListener('click',e=>{if(e.target.closest('[data-r17-call]'))e.preventDefault()})}")
            M=page.locator('.modal')
            state=lambda expr: page.evaluate(expr)
            act=lambda a,i=None: page.locator(f'.modal [data-action={a}]'+(f'[data-id="{i}"]' if i is not None else '')).first.click()
            submit=lambda form: page.locator(f'.modal form[data-form={form}] button[type=submit], .modal form[data-form={form}] button:not([type])').last.click()
            F=lambda form,name: M.locator(f'form[data-form={form}] [name={name}]')
            pick=lambda name,value: M.locator(f'.r17-chip:has(input[name={name}][value="{value}"]) span').first.click()
            ferr=lambda: page.locator('.modal [data-form-error]').last.inner_text()
            txt=lambda sel: M.locator(sel).inner_text() if M.locator(sel).count() else ''
            plus=lambda n: page.evaluate(f"addDays(localDate(),{n})")
            fits=lambda: page.evaluate("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=390})()")
            def tool(a):
                if a in R26_VIA:
                    lead,tab=R26_VIA[a];page.evaluate("close()");pd_nav(page,tab);page.locator(f'#screen [data-cl-tile][data-action={lead}]').first.click();page.locator(f'.modal [data-action={a}]').first.click();return
                page.evaluate("close()")
                if a in PAGES:
                    pd_nav(page,PAGES[a]);page.locator(f'#screen :is([data-r18-panel],[data-pd-cal-moods],[data-pd-notes]) [data-action={a}]').click()
                    if a=='r17Hold': page.locator('.modal .pd-wtools [data-action=r17Hold]').click()  # 11/24 20:10: the 體重工具 tile opens the weight sheet; 抱著秤量 sits in its tools row
                else: page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator(f'.modal .r17-tile[data-action={a}]').click()
            def clip():
                page.wait_for_function("window.__clip.length>0");return page.evaluate("window.__clip.splice(0).at(-1)")
            def add_pet(name,first=False,birthday=None):
                if first: page.locator('[data-action=addPet]').click()
                else:
                    page.evaluate("handleAction('pets')");act('addPet')
                page.locator('.modal [name=name]').fill(name)
                if birthday:
                    if page.locator('.modal #pet-age-choice').count():page.locator('.modal #pet-age-choice').select_option('birthday')  # F1 S6 (PR #77)
                    page.locator('.modal [name=birthday]').fill(birthday)
                page.locator('.modal form[data-form=pet] button[type=submit]').click()
                page.evaluate('pdHomeShowAll()')  # 11/24 20:10: home shows three sections by default; this test uses the other blocks
                page.wait_for_function(f"meta.state.pets.some(p=>p.name==={json.dumps(name)})")
                return page.evaluate(f"meta.state.pets.find(p=>p.name==={json.dumps(name)}).id")
            def switch(pid):
                page.evaluate("close()");page.evaluate("handleAction('pets')");act('choosePet',pid);page.wait_for_function(f"meta.currentPet==={json.dumps(pid)}");page.evaluate("close()")
            bday=state("r17ShiftMonths(localDate(),-14)")
            A=add_pet('假資料麻糬',True,bday);B=add_pet('假資料可樂')
            ok(state(f"meta.state.pets.find(p=>p.id==={json.dumps(A)}).birthday")==bday,'pet A birthday saved from the normal add-pet form')
            switch(B);page.locator('[data-tab=fund]').first.click()
            if page.locator('#screen [data-action=fcOpen]').count():  # since GPT CC4 (11/17) the pet's default currency is set in the original-currency ledger
                page.locator('#screen [data-action=fcOpen]').click();page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click()
                page.locator('form[data-form=fcDefault] [name=currency]').select_option('USD');page.locator('form[data-form=fcDefault] button[type=submit]').click()
            else: page.evaluate("handleAction('fundGoal')");page.locator('.modal select[name=currency]').select_option('USD');submit('goal')
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");page.evaluate("close()");switch(A)
            page.evaluate("""async([A,B])=>{const t=localDate();
              await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬今天玩球'});
              await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料麻糬存入',occurred_on:t});
              await write('fund_transactions',{pet_id:B,kind:'deposit',amount_minor:2550,note:'fake kola deposit',occurred_on:t});
              const s=new Date(Date.now()-3600000);await write('walk_sessions',{pet_id:A,started_at:s.toISOString(),ended_at:new Date(s.getTime()+2700000).toISOString(),duration_seconds:2700});
              const lw=new Date(r17Monday(t)+'T12:00:00');lw.setDate(lw.getDate()-7);await write('walk_sessions',{pet_id:A,started_at:lw.toISOString(),ended_at:new Date(lw.getTime()+1800000).toISOString(),duration_seconds:1800});render()}""",[A,B])
            today=state('localDate()');short=lambda d: f"{int(d[5:7])}/{int(d[8:])}"

            # F01 breathing summary names the sample dates (Codex E4).
            for rate,day in [('24',-5),('30',-2),('20',0)]:
                tool('r17Breath');F('r17Breath','rate').fill(rate);F('r17Breath','occurred_on').fill(plus(day));submit('r17Breath');page.wait_for_function("document.querySelector('.modal form[data-form=r17Breath] [name=rate]')?.value===''")
            s=txt('[data-r17-breath-stats]');ok(s.startswith(f'最近 3 次（{short(plus(-5))}～{short(today)}）：最低 20、最高 30、平均 24.7 次／分鐘') and '請問獸醫' in s,f'F01 breath summary with date range: {s}')
            F('r17Breath','rate').fill('abc');submit('r17Breath');ok('數字' in ferr(),'F01 a non-number rate is refused')
            # F02 / F03 episodes.
            for what,sec,day in [('咳嗽','30',0),('咳嗽','45',-3),('乾嘔','20',-10),('咳嗽','15',-40)]:
                tool('r17Episode');pick('what',what);F('r17Episode','seconds').fill(sec);F('r17Episode','occurred_on').fill(plus(day));submit('r17Episode');page.wait_for_function("document.querySelector('.modal form[data-form=r17Episode] [name=seconds]')?.value==='0'")
            ok(txt('[data-r20-ep-month]')=='最近 30 天：咳嗽 2 次、乾嘔 1 次','F02 30-day counts leave out the 40-day-old record: '+txt('[data-r20-ep-month]'))
            act('r20EpCopy');c=clip();ok(c.startswith('假資料麻糬 的事件計時紀錄') and c.count('\n・')==4 and f'・{today} 咳嗽 30 秒' in c,'F03 copy lists the four episodes: '+c[:120])
            tool('r17Episode');F('r17Episode','seconds').fill('0');pick('what','咳嗽');submit('r17Episode');ok('1 秒' in ferr(),'F02 a zero duration is refused')
            # F04 heat average.
            for phase,day in [('start',-60),('end',-55),('start',-30),('end',-27)]:
                tool('r17Heat');M.locator(f'input[name=phase][value={phase}]').check(force=True);F('r17Heat','occurred_on').fill(plus(day));submit('r17Heat');page.wait_for_function("!document.querySelector('.modal [data-form-error]')?.textContent")
            tool('r17Heat');ok(txt('[data-r20-heat-avg]').startswith('你記的 2 次，平均持續 5 天') and '不預測' in txt('[data-r20-heat-avg]'),'F04 heat average of the closed cycles: '+txt('[data-r20-heat-avg]'))
            # F05 hold-and-weigh difference.
            tool('r17Hold');F('r17Hold','total').fill('64.3');F('r17Hold','self').fill('60');ok(txt('[data-r20-hold-diff]')=='','F05 no comparison before any weight exists');submit('r17Hold');page.wait_for_function("meta.state.health_records.some(r=>r.kind==='weight')")
            tool('r17Hold');F('r17Hold','total').fill('64.5');F('r17Hold','self').fill('60');ok(txt('[data-r20-hold-diff]')==f'和上次 4.30 公斤（{today}）比：多 0.20 公斤','F05 heavier than last time: '+txt('[data-r20-hold-diff]'))
            F('r17Hold','total').fill('64.1');ok(txt('[data-r20-hold-diff]').endswith('少 0.20 公斤'),'F05 lighter than last time')
            F('r17Hold','self').fill('70');ok(txt('[data-r20-hold-diff]')=='' and '要比' in txt('[data-r17-hold]'),'F05 an impossible pair shows no comparison')
            ok(state("meta.state.health_records.filter(r=>r.kind==='weight').length")==1,'F05 typing never saves')
            # F06 target uses the latest weight.
            tool('r17Target');ok('4.30' in txt('[data-action=r20TargetFill]'),'F06 fill button shows the latest weight');act('r20TargetFill');ok(F('r17Target','target').input_value()=='4.30','F06 the target field gets 4.30')
            ok(state("r17PetView(currentPet()).targetKg")==None,'F06 filling does not save');submit('r17Target');page.wait_for_function("r17PetView(currentPet()).targetKg===4.3")
            # F07 last called.
            tool('r17Contacts');act('r17ContactEdit');F('r17Contact','name').fill('假資料動物醫院');F('r17Contact','phone').fill('07-1234567');submit('r17Contact')
            page.wait_for_function("r17Read().contacts.length===1");ok(M.locator('[data-r20-called]').count()==0,'F07 no call date before calling')
            M.locator('[data-r17-call]').first.click();page.wait_for_function("r17Read().contacts[0].called===localDate()");tool('r17Contacts');ok(txt('[data-r20-called]')=='上次從這裡撥打：今天','F07 contact shows it was called today')
            # F08 / F09 goal comparison.
            tool('r17Goal');pick('goal','120');submit('r17Goal');page.wait_for_function("r17PetView(currentPet()).goalMin===120")
            left=state("7-(dayNumber(localDate())-dayNumber(r17Monday(localDate())))");per=-(-75//left)
            ok(txt('[data-r20-goal-last]')=='上週共 30 分鐘（這週 ▲15 分鐘）','F08 last week vs this week: '+txt('[data-r20-goal-last]'))
            ok(txt('[data-r20-goal-left]')==f'這週還剩 {left} 天（含今天），平均每天約 {per} 分鐘就能達成。','F09 what is left: '+txt('[data-r20-goal-left]'))
            page.evaluate("close()");pd_nav(page,'walk');ok(page.locator('#screen [data-r17-goal] [data-r20-goal-left]').count()==1,'F09 the Activity page bar shows it too')
            tool('r17Goal');pick('goal','__custom');F('r17Goal','goal_custom').fill('30');submit('r17Goal');page.wait_for_function("r17PetView(currentPet()).goalMin===30");ok(M.locator('[data-r20-goal-left]').count()==0 and '達成了' in txt('[data-r17-goal-bar]'),'F09 no per-day line once the goal is reached')
            # F10 learned date.
            tool('r17Tricks');act('r17TrickPreset','坐下');tid=state("r17PetView(currentPet()).tricks[0].id");ok(M.locator('[data-r20-learned]').count()==0,'F10 no date while learning')
            act('r17ItemEdit','tricks:'+tid);M.locator('input[name=status][value=done]').check(force=True);submit('r17Item');page.wait_for_function("r17PetView(currentPet()).tricks[0].learned===localDate()")
            ok(txt('[data-r20-learned]')==f'🎓 {today} 學會','F10 learned date shows')
            act('r17ItemEdit','tricks:'+tid);M.locator('input[name=status][value=learning]').check(force=True);submit('r17Item');page.wait_for_function("r17PetView(currentPet()).tricks[0].learned===null");ok(M.locator('[data-r20-learned]').count()==0,'F10 back to learning clears the date')
            # F11 / F12 outing list.
            tool('r17Trip');n=M.locator('[data-r17-trip] .r17-tick').count();ok(M.locator('[data-r20-trip-only]').count()==0,'F11 no filter while nothing is ticked')
            M.locator('[data-r17-trip] .r17-tick').first.click();page.wait_for_function("document.querySelector('[data-r20-trip-only]')")
            ok(txt('[data-r20-trip-only]')==f'只看還沒準備的（{n-1}）','F11 filter button counts the open items');act('r20TripOnly')
            ok(M.locator('[data-r17-trip] .r17-item:visible').count()==n-1 and txt('[data-r20-trip-only]')==f'顯示全部（{n}）','F11 ticked items are hidden')
            act('r20TripOnly');ok(M.locator('[data-r17-trip] .r17-item:visible').count()==n,'F11 show everything again')
            while M.locator('[data-r17-trip] .r17-tick:not(.on)').count(): M.locator('[data-r17-trip] .r17-tick:not(.on)').first.click()
            ok('全部準備好了' in txt('[data-r20-trip-ready]') and M.locator('[data-r20-trip-only]').count()==0,'F12 all-packed line')
            act('r17TripReset');ok(M.locator('[data-r20-trip-ready]').count()==0,'F12 untick all clears the line')
            # F13 milestone age.
            tool('r17Miles');pick('what','第一次洗澡');submit('r17Mile');page.wait_for_function("document.querySelector('.modal [data-r20-age]')")
            ok(txt('[data-r20-age]')=='那時 1 歲 2 個月大','F13 milestone age from the birthday: '+txt('[data-r20-age]'))
            # F14 recap comparison.
            tool('r17Recap');act('r17Recap','week');d=txt('[data-r20-recap-delta]')
            ok(d.startswith('和前一段（') and '活動 持平' in d and '活動時間 ▲15 分鐘' in d,'F14 week recap compares with last week: '+d)
            act('r17Recap','month');ok(M.locator('[data-r20-recap-delta]').count()==1,'F14 month recap comparison')
            # F15 mood calendar.
            tool('r17Moods');ok(txt('[data-r20-mood-days]')=='這個月有 1 天寫了日記' and M.locator('[data-r20-mood-now]').count()==0,'F15 day count and no back button on this month')
            prev=state("r17ShiftMonths(localDate().slice(0,8)+'01',-1).slice(0,7)");act('r17Moods',prev);ok(M.locator('[data-r20-mood-now]').count()==1,'F15 back button on an earlier month')
            page.locator('.modal [data-r20-mood-now]').click();ok(state("r17Live.cal")==today[:7] and M.locator('[data-r20-mood-now]').count()==0,'F15 back to this month')

            # Pet B sees none of pet A's numbers, and the five pages stay separate.
            switch(B)
            for a,sel in [('r17Breath','[data-r17-breath-stats]'),('r17Episode','[data-r20-ep-month]'),('r17Heat','[data-r20-heat-avg]'),('r17Target','[data-action=r20TargetFill]'),('r17Tricks','[data-r20-learned]'),('r17Miles','[data-r20-age]')]:
                tool(a);ok(M.locator(sel).count()==0,f'pet B {a} shows nothing of pet A')
            tool('r17Hold');F('r17Hold','total').fill('10');F('r17Hold','self').fill('5');ok(txt('[data-r20-hold-diff]')=='','pet B hold has no earlier weight to compare')
            for tab in ['home','diary','health','walk','fund']:
                page.evaluate("close()");pd_nav(page,tab);s=page.locator('#screen').inner_text()
                ok(not any(m in s for m in ['假資料：麻糬今天玩球','假資料麻糬存入','假資料動物醫院']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in s and 'NT$' not in s,'pet B Fund page shows only US$')
            switch(A);page.locator('[data-tab=fund]').first.click();s=page.locator('#screen').inner_text();ok('NT$' in s and 'US$' not in s,'pet A Fund page shows only NT$')

            # English interface.
            cjk=re.compile(r'[㐀-鿿]')
            page.evaluate("close()");page.evaluate("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");page.evaluate("close()")
            tool('r17Breath');ok(txt('[data-r17-breath-stats]').startswith(f'Last 3 counts ({state("pdMdL(addDays(localDate(),-5))")} to {state("pdMdL(localDate())")}): lowest 20'),'English F01')
            tool('r17Episode');e=txt('[data-r20-ep-month]');ok(e.startswith('Last 30 days: 咳嗽 ×2'),'English F02 keeps the owner’s Chinese choice: '+e);ok('Copy recent records' in txt('[data-action=r20EpCopy]'),'English F03')
            tool('r17Heat');ok(txt('[data-r20-heat-avg]').startswith('Your 2 recorded cycles lasted 5 days on average'),'English F04')
            tool('r17Hold');F('r17Hold','total').fill('64.5');F('r17Hold','self').fill('60');ok(txt('[data-r20-hold-diff]')==f'Compared with the last 4.30 kg ({today}): 0.20 kg more','English F05')
            tool('r17Target');ok(txt('[data-action=r20TargetFill]')=='Use the latest weight, 4.30 kg','English F06')
            tool('r17Contacts');ok(txt('[data-r20-called]')=='Last called from here: today','English F07')
            tool('r17Goal');ok(txt('[data-r20-goal-last]')=='Last week: 30 min (this week ▲15 min)' and M.locator('[data-r20-goal-left]').count()==0,'English F08/F09')
            tool('r17Trip');M.locator('[data-r17-trip] .r17-tick').first.click();page.wait_for_function("document.querySelector('[data-r20-trip-only]')");ok(txt('[data-r20-trip-only]').startswith('Show only what is not packed'),'English F11');act('r17TripReset')
            tool('r17Miles');ok(txt('[data-r20-age]')=='1 year 2 months old then','English F13')
            tool('r17Recap');ok(txt('[data-r20-recap-delta]').startswith('Compared with the period before'),'English F14')
            tool('r17Moods');ok(txt('[data-r20-mood-days]')=='Diary entries on 1 day this month','English F15')
            for a in ['r17Episode','r17Heat','r17Goal','r17Recap','r17Moods','r17Target']:
                tool(a);bad=[x for x in M.locator('[data-r20-ep-month],[data-r20-heat-avg],[data-r20-goal-last],[data-r20-goal-left],[data-r20-recap-delta],[data-r20-mood-days],[data-action=r20TargetFill],[data-action=r20EpCopy]').all_inner_texts() if cjk.search(x.replace('咳嗽','').replace('乾嘔',''))]
                ok(bad==[],f'English {a}: no leftover Chinese in our own wording: {bad}')

            # Dark appearance at 390px: changed sheets fit and new controls are at least 44px tall.
            page.evaluate("close()");page.evaluate("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');page.evaluate("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action^=r20],.modal [data-r20-mood-now],.modal [data-r20-trip-only]')].filter(e=>e.offsetParent).map(e=>[e.dataset.action,Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            for a in ['r17Breath','r17Episode','r17Heat','r17Hold','r17Target','r17Contacts','r17Goal','r17Tricks','r17Trip','r17Miles','r17Recap','r17Moods']:
                tool(a)
                if a=='r17Trip': M.locator('[data-r17-trip] .r17-tick').first.click();page.wait_for_function("document.querySelector('[data-r20-trip-only]')")
                if a=='r17Moods': act('r17Moods',prev)
                ok(fits(),f'dark {a} fits 390px')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'dark-{a}.png'),full_page=True);small=page.evaluate(SMALL);ok(small==[],f'dark {a}: new controls under 44px: {small}')
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-20 additions: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
