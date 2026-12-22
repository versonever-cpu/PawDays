"""Claude round 23 (2026-11-17): owner 21:5x fixes (edit icons, one frame, pin colour, daily greeting) and the training plan (C-R23-F01..F15).
Guest mode on a local origin, fake pets only; the plan is operated from 活動頁 → 🎓 訓練紀錄.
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
_start='/* BEGIN GENERATED CLAUDE ROUND 23 — edit features/claude-round23.js */';_end='/* END GENERATED CLAUDE ROUND 23 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round23.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round23.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:2[4-9]|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:2[4-9]|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 22 */')<_app.index(_start),'the round-23 block must follow round 22 and come before any later Claude round only'
print('PASS claude round-23 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R23_SHOTS')
R26_VIA={'r17Target':('r17Hold','health'),'r17Episode':('r17Breath','health'),'r24Routes':('r17Trip','walk'),'r18Ideas':('r18Pals','walk'),'r17Goal':('insightGoal','walk')}  # ROUND 26 merged these into two-in-one tiles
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
            page=browser.new_page(viewport={'width':390,'height':844})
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
            if page.locator('#screen [data-action=fcOpen]').count():
                page.locator('#screen [data-action=fcOpen]').click();page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click()
                page.locator('form[data-form=fcDefault] [name=currency]').select_option('USD');page.locator('form[data-form=fcDefault] button[type=submit]').click()
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");state("close()");switch(A)
            state("""async([A,B])=>{const t=localDate(),s=new Date(Date.now()-3600000);await write('walk_sessions',{pet_id:A,started_at:s.toISOString(),ended_at:new Date(s.getTime()+1200000).toISOString(),duration_seconds:1200});
              await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料麻糬存入',occurred_on:t});await write('fund_transactions',{pet_id:B,kind:'deposit',amount_minor:2550,note:'fake kola deposit',occurred_on:t});
              await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬練坐下'});render()}""",[A,B])
            def order_ok():
                return state("""(()=>{const bad=[];document.querySelectorAll('.modal button[type=submit]').forEach(s=>{[...s.parentElement.children].filter(b=>b.tagName==='BUTTON'&&b.type!=='submit'&&r21IsBack(b)).forEach(b=>{if(s.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)bad.push(s.textContent)})});return bad})()""")
            def tool(a):
                if a in R26_VIA:
                    lead,tab=R26_VIA[a];state("close()");pd_nav(page,tab);page.locator(f'#screen [data-cl-tile][data-action={lead}]').first.click();page.locator(f'.modal [data-action={a}]').first.click();return
                state("close()");pd_nav(page,'walk');page.locator(f'#screen :is([data-r18-panel],[data-pd-cal-moods],[data-pd-notes]) [data-action={a}]').click()
            # A1 edit buttons retain their names and show the current line icon.
            pd_nav(page,'walk')
            ic=page.locator('#screen [data-r23-icon].pd-edit').first
            ic.wait_for()
            has_mask=ic.evaluate("""button=>{
              const icon=getComputedStyle(button,'::before');
              return [icon.maskImage,icon.webkitMaskImage].some(value=>value&&value!=='none');
            }""")
            ok(has_mask and ic.get_attribute('aria-label')=='編輯','A1 activity “編輯” shows the line pencil and keeps its accessible name')
            ok(state("[...document.querySelectorAll('#screen button')].filter(b=>b.offsetParent&&b.textContent.trim()==='編輯').length")==0,'A1 no plain “編輯” text buttons left on Activity')
            box=ic.bounding_box()
            ok(box['height']>=44 and box['width']>=44,'A1 icon button is at least 44×44')
            ic.click();page.wait_for_selector('.modal form');ok(M.count()==1,'A1 the icon still opens the editor');state("close()")
            state("handleAction('supplyAdd')");M.locator('form[data-form=supply] [name=name]').fill('假資料飼料');submit('supply');page.wait_for_selector('.modal .sup-item')
            ok(M.locator('.sup-item [data-action=supplyEdit][data-r23-icon]').count()==1,'A1 supplies “編輯” link is an icon too');state("close()")
            # A2 one frame: a details whose summary draws its own frame loses the outer frame
            page.locator('[data-tab=home]').first.click()
            state("""(()=>{const d=document.createElement('details');d.className='completed-tasks';d.id='r23-test-details';d.innerHTML='<summary>查看已完成 3 項</summary><p>x</p>';document.getElementById('screen').append(d)})()""")
            page.wait_for_function("document.getElementById('r23-test-details')?.classList.contains('r23-one-frame')||(getComputedStyle(document.querySelector('#r23-test-details>summary')).borderTopWidth==='0px')")
            fr=state("[getComputedStyle(document.getElementById('r23-test-details')).borderTopWidth,getComputedStyle(document.querySelector('#r23-test-details>summary')).borderTopWidth]")
            ok(not (fr[0]!='0px' and fr[1]!='0px'),f'A2 only one frame around “查看已完成”: {fr}')
            # A3 pinned note colour: amber, ≥4.5 contrast, not the greeting colour — light and dark
            state("close()");page.locator('#screen [data-action=r17Tools]').click();page.locator('.modal .r17-tile[data-action=r17Pins]').click()
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料不能吃雞肉');submit('r17Add');page.wait_for_function("r17Read().pets[meta.currentPet]?.pins.length===1");state("close()");page.locator('[data-tab=home]').first.click()
            PIN="""(()=>{const t=document.querySelector('#screen .r17-pin-main'),h=document.querySelector('#screen .heading h2'),c=r23Rgb(getComputedStyle(t).color),g=r23Rgb(getComputedStyle(h).color),bg=r23Bg(t.closest('.r17-pin-btn'));return [Math.round(r23Contrast(c,bg)*10)/10,c.join(','),g.join(','),c[0]>c[2]]})()"""
            for mode in ['light','dark']:
                state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option(mode);submit('appearance');state("close()");page.locator('[data-tab=home]').first.click();page.wait_for_timeout(150)
                r=state(PIN);ok(r[0]>=4.5 and r[1]!=r[2] and r[3],f'A3 {mode}: pin text contrast {r[0]}, colour {r[1]} differs from greeting {r[2]}, warm amber')
            themes=state("[...document.querySelectorAll('select[name=theme] option, [name=theme_id] option')].map(o=>o.value)") or []
            # A4 daily greeting
            g=page.locator('#screen .heading h2').inner_text().strip();ok(g==state("r23Greeting()"),'A4 Home greeting is today’s phrase: '+g)
            ok(len(set(state("[0,1,2,3,4,5,6].map(n=>r23Greeting(addDays(localDate(),n)))")))==7,'A4 seven different phrases over a week')
            ok(all(state(f"r23Greeting(addDays(localDate(),{n}))!==r23Greeting(addDays(localDate(),{n+1}))") for n in range(30)),'A4 never the same phrase two days running (owner 22:3x: random daily pick)')

            # B. Training plan from Activity → 🎓 訓練紀錄
            tool('r17Tricks');M.locator('.r17-chip-btn[data-action=r17TrickPreset][data-id="坐下"]').click();page.wait_for_function("r17Read().pets[meta.currentPet]?.tricks.length===1")
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料轉圈');submit('r17Add');page.wait_for_function("r17Read().pets[meta.currentPet].tricks.length===2")
            sit=state("r17Read().pets[meta.currentPet].tricks.find(x=>x.name==='坐下').id");spin=state("r17Read().pets[meta.currentPet].tricks.find(x=>x.name==='假資料轉圈').id")
            ok(M.locator('[data-r23-week]').inner_text()=='本週練習 0 次、0 個指令','F15 week summary starts at zero')
            ok(M.locator(f'[data-r17-trick="{sit}"] [data-action=r17ItemEdit][data-r23-icon]').count()==1,'A1 cue edit is an icon')
            act('r23Plan',sit);page.wait_for_selector('.modal form[data-form=r23Log]');ok(order_ok()==[],'plan sheet: back left, save right')
            lf=lambda n: M.locator(f'form[data-form=r23Log] [name={n}]');pf=lambda n: M.locator(f'form[data-form=r23Plan] [name={n}]')
            for n in ['tries','ok']: ok(lf(n).get_attribute('data-no-quick') is not None,f'{n} has no ±1 keys')
            # F01 wrong inputs
            for tries,okk,msg in [('0','0','1～99'),('3','5','不能比試的次數多'),('abc','1','格式不正確')]:
                lf('tries').fill(tries);lf('ok').fill(okk);submit('r23Log');toast(msg);ok(len(state(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan?.log||[]"))==0,f'F01 refused {tries}/{okk}')
            state("document.querySelector('form[data-form=r23Log] [name=on]').removeAttribute('max')");lf('on').fill(plus(2));lf('tries').fill('5');lf('ok').fill('3');submit('r23Log');toast('未來')
            # F01 six sessions over six days → F02 trend, F07 streak
            for day,tr,o in [(-5,5,1),(-4,5,2),(-3,5,2),(-2,5,4),(-1,5,4),(0,5,5)]:
                lf('on').fill(plus(day));lf('tries').fill(str(tr));lf('ok').fill(str(o));lf('note').fill('假資料' if day==0 else '');submit('r23Log');page.wait_for_function(f"(r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan?.log||[]).length==={day+6}")
            ok(M.locator('[data-r23-stats]').inner_text()=='連續練習 6 天 · 共記 6 次','F07 streak and count: '+M.locator('[data-r23-stats]').inner_text())
            ok(M.locator('[data-r23-trend]').inner_text()=='▲ 最近 3 次成功率 87%（前 3 次 33%）' and M.locator('[data-r23-trend].money-pos').count()==1,'F02 trend green ▲: '+M.locator('[data-r23-trend]').inner_text())
            ok(state(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').count")==6,'F01 each session also counts as practised')
            # edit a session (date/time editable) and delete with two taps
            M.locator('[data-r23-logs] [data-action=r23LogEdit]').first.click();page.wait_for_selector('.modal form[data-form=r23Log][data-idx]');lf('ok').fill('4');submit('r23Log');toast('已更新這次練習')
            M.locator('[data-r23-logs] [data-action=r23LogEdit]').first.click();act('r23LogDel');ok(len(state(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan.log"))==6,'first delete tap only asks')
            act('r23LogDel');page.wait_for_function(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan.log.length===5")
            # F03/F04 steps with the template, F05 days, F09 cue/hand, F10 reward, F14 category
            act('r23Template',sit);ok(len(pf('steps').input_value().split('\n'))==4,'F04 template fills four steps')
            pf('word').fill('坐');pf('hand').fill('手掌往上抬');M.locator('.r17-chip:has(input[name=cat][value="基本口令"]) span').click()
            M.locator('.r17-chip:has(input[name=reward][value="__custom"]) span').click();pf('reward_custom').fill('假資料雞肉乾')
            today_idx=state("r23Today()");M.locator(f'.r23-days .r17-chip:has(input[name=day_{today_idx}]) span').click()
            pf('steps').fill('\n'.join(['步驟'+str(i) for i in range(11)]));submit('r23Plan');toast('最多 10 步')
            act('r23Template',sit);act('r23Template',sit);submit('r23Plan');toast('已儲存計畫')
            p=state(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan")
            ok(p['word']=='坐' and p['hand']=='手掌往上抬' and p['cat']=='基本口令' and p['reward']=='假資料雞肉乾' and p['days']==[today_idx] and len(p['steps'])==4,'F03/F05/F09/F10/F14 saved: '+json.dumps(p,ensure_ascii=False)[:200])
            M.locator('[data-r23-steps] [data-action=r23Step]').first.click();page.wait_for_function(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan.steps[0].d===true")
            ok(M.locator('[data-r23-step-count]').inner_text()=='完成 1／4 步','F03 step ticked')
            # F11 copy
            act('r23Copy',sit);c=clip();ok(c.startswith('假資料麻糬 的訓練：坐下') and '口令：坐' and '獎勵：假資料雞肉乾' in c and '連續 5 天' in c,'F11 copied: '+c)
            # F06 Activity line, off by default
            act('r23Back');ok(not M.locator('[data-r23-show]').is_checked(),'F06 Activity line off by default');state("close()");pd_nav(page,'walk');ok(page.locator('#screen [data-r23-today]').count()==0,'F06 nothing on Activity while off')
            tool('r17Tricks');M.locator('[data-r23-show]').check();page.wait_for_function("r17Read().pets[meta.currentPet].r23Show===true");state("close()");pd_nav(page,'walk')
            ok('坐下' in page.locator('#screen [data-r23-today]').inner_text(),'F06 Activity shows today’s cue (already practised): '+page.locator('#screen [data-r23-today]').inner_text())
            # F12 pause, F08 days since, F13 sort, F15 week summary
            tool('r17Tricks');act('r23Plan',spin);pf('paused').check();submit('r23Plan');toast('已儲存計畫');act('r23Back')
            ok(M.locator(f'[data-r17-trick="{spin}"] [data-r23-paused]').count()==1,'F12 paused mark')
            state(f"(()=>{{const d=r17Read(),x=d.pets[meta.currentPet].tricks.find(t=>t.id==='{spin}');x.plan.paused=false;x.last=addDays(localDate(),-9);r17Save(d)}})()");tool('r17Tricks')
            ok(M.locator(f'[data-r17-trick="{spin}"] [data-r23-gap]').inner_text()=='已經 9 天沒練','F08 days since last practice')
            act('r23Sort','recent');ok(state("[...document.querySelectorAll('.modal [data-r17-trick]')].map(r=>r.dataset.r17Trick)")==[sit,spin],'F13 recent first')
            act('r23Sort','most');ok(state("[...document.querySelectorAll('.modal [data-r17-trick]')].map(r=>r.dataset.r17Trick)")[0]==sit,'F13 most practised first')
            import datetime as _dt;_t=_dt.date.fromisoformat(state('localDate()'));_mon=(_t-_dt.timedelta(days=_t.weekday())).isoformat()
            _n=sum(1 for l in state(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan.log") if l['on']>=_mon)  # today's session was deleted above, so on a Monday the week can be empty
            wk=M.locator('[data-r23-week]').inner_text();ok(wk==f'本週練習 {_n} 次、{1 if _n else 0} 個指令','F15 week summary counts only this week (Mon–today): '+wk)
            # reload, pet switch, five pages and currency
            page.reload();page.wait_for_function("meta.state.pets.length===2");ok(len(state(f"r17Read().pets[meta.currentPet].tricks.find(x=>x.id==='{sit}').plan.log"))==5,'plan survives reload')
            switch(B);tool('r17Tricks');ok(M.locator('[data-r17-trick]').count()==0 and '本週練習 0 次' in M.locator('[data-r23-week]').inner_text(),'pet B has none of pet A’s cues')
            state("close()");pd_nav(page,'walk');ok(page.locator('#screen [data-r23-today]').count()==0,'pet B Activity has no today line')
            for tab in ['home','diary','health','walk','fund']:
                state("close()");pd_nav(page,tab);sc=page.locator('#screen').inner_text()
                ok(not any(m in sc for m in ['假資料麻糬存入','假資料：麻糬練坐下','假資料不能吃雞肉']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in sc and 'NT$' not in sc,'pet B Fund page only US$');switch(A)
            # English
            cjk=re.compile(r'[㐀-鿿]')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            page.locator('[data-tab=home]').first.click();g=page.locator('#screen .heading h2').inner_text().strip();ok(g==state("r23Greeting()") and not cjk.search(g),'English greeting: '+g)
            ok(page.locator('#screen [data-r23-icon]').count()==0 or page.locator('#screen [data-r23-icon]').first.get_attribute('aria-label')=='Edit','English icon label')
            tool('r17Tricks');act('r23Plan',sit);t=M.locator('[data-r17-sheet]').inner_text()
            bad=[x for x in t.split('\n') if not x.startswith(('✅','⬜')) and cjk.search(x.replace('假資料麻糬','').replace('坐下','').replace('手掌往上抬','').replace('假資料雞肉乾','').replace('假資料','').replace('坐',''))];ok(bad==[],f'English plan sheet: {bad}')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # dark 390px
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action^=r23],.modal button[type=submit],.modal [data-r23-icon]')].filter(e=>e.offsetParent).map(e=>[e.dataset.action||'x',Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            for name,open in [('tricks',lambda:None),('plan',lambda:act('r23Plan',sit))]:
                tool('r17Tricks');open();ok(fits(),f'dark {name} fits 390px');small=state(SMALL);ok(small==[],f'dark {name}: under 44px {small}')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'r23-dark-{name}.png'),full_page=True)
            state("close()");page.locator('[data-tab=home]').first.click()
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r23-dark-home.png'))
            pd_nav(page,'walk')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r23-dark-walk.png'),full_page=True)
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-23 owner fixes and training plan: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
