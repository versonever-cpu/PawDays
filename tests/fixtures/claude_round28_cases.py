"""Claude round 28 (2026-11-18): owner 04:0x — histories fold to five rows, every merged tool re-checked in module mode, 📖 growth story (C-R28-F01..F15; PD30 R20).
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
_start='/* BEGIN GENERATED CLAUDE ROUND 28 — edit features/claude-round28.js */';_end='/* END GENERATED CLAUDE ROUND 28 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round28.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round28.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:29|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:29|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 27 */')<_app.index(_start),'the round-28 block must follow round 24 and end app.js'
print('PASS claude round-28 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R28_SHOTS')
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
            def tab(t): state("close()");pd_nav(page,t)
            # ---- A. five rows, the rest folded ----
            state("""(()=>{const p=currentPet(),t=localDate();for(let i=0;i<8;i++){
             meta.state.walk_sessions.push({id:'w-r28-'+i,pet_id:p.id,started_at:new Date(Date.now()-i*86400000-3600000).toISOString(),ended_at:new Date(Date.now()-i*86400000).toISOString(),duration_seconds:1800,activity_type:'walk',entry_mode:'manual',note:'假資料散步'+i});
             meta.state.diary_entries.push({id:'d-r28-'+i,pet_id:p.id,occurred_on:addDays(t,-i),mood:'happy',note:'假資料日記'+i});
             meta.state.health_observations.push({id:'o-r28-'+i,pet_id:p.id,kind:'water',status:'usual',utc_offset_minutes:480,occurred_on:addDays(t,-i),occurred_at:new Date(Date.now()-i*86400000).toISOString()})}render()})()""")
            vis=lambda sel: state(f"[...document.querySelectorAll({json.dumps(sel)})].filter(e=>e.offsetParent).length")
            for t,sel,kind,name in [('walk',"#screen .entry:has([data-action=activityEdit])",'walk','A1 活動歷史'),('diary',"#screen .entry:has([data-action=editDiary])",'diary','A2 回憶時間軸'),('health',"#screen section.observation-history .entry",'obs','A3 觀察歷史')]:
                tab(t);b=page.locator(f'#screen [data-r28-fold={kind}]')
                total=state(f"document.querySelectorAll({json.dumps(sel)}).length")
                ok(b.count()==1 and vis(sel)==5 and b.inner_text()==f'▼ 展開其餘 {total-5} 筆' and b.get_attribute('aria-expanded')=='false',f'{name}: 5 rows shown, {total-5} folded ({vis(sel)}/{total})')
                b.click();ok(vis(sel)==total and b.inner_text().startswith('▲ 收合'),f'{name}: tap shows all {total}')
                b.click();ok(vis(sel)==5,f'{name}: tap again folds back')
            tab('diary');page.locator('#screen [data-r28-fold=diary]').click();tab('walk');tab('diary');ok(vis("#screen .entry:has([data-action=editDiary])")==8,'A4 an opened list stays open while you move between pages')
            page.locator('#screen [data-r28-fold=diary]').click()
            switch(B);tab('diary');ok(page.locator('#screen [data-r28-fold]').count()==0,'A5 pet B with no records: no fold button');switch(A)
            state("meta.state.diary_entries=meta.state.diary_entries.filter(d=>!['d-r28-5','d-r28-6','d-r28-7'].includes(d.id));render()");tab('diary');ok(page.locator('#screen [data-r28-fold=diary]').count()==0 and vis("#screen .entry:has([data-action=editDiary])")==5,'A5 exactly five rows: nothing to fold')
            tab('health');page.locator('#screen [data-action=observationHistoryMode][data-id=hour]').click();page.wait_for_timeout(200);ok(vis("#screen section.observation-history .entry")<=5,'A3 hour view also keeps five rows')
            page.locator('#screen [data-action=observationHistoryMode][data-id=all]').click()
            # ---- B. 📖 growth story ----
            state(f"currentPet().joined_on=addMonthsClamped(localDate(),-14);render()")
            state("meta.state.diary_entries.push({id:'d-r28-mile',pet_id:currentPet().id,occurred_on:addDays(addMonthsClamped(localDate(),-14),10),mood:'happy',note:'🏅 里程碑｜第一次洗澡'},{id:'d-r28-x',pet_id:currentPet().id,occurred_on:addDays(localDate(),-40),mood:'happy',note:'假資料日記舊'});(()=>{const d=r18Read(),p=currentPet();d.pets[p.id]=d.pets[p.id]||r18CleanPet(null);d.pets[p.id].exps=[{name:'搭車',on:addDays(addMonthsClamped(localDate(),-14),20),feel:''}];r18Save(d)})()")
            state("meta.state.health_records.push({id:'hw1',pet_id:currentPet().id,kind:'weight',occurred_on:addDays(localDate(),-30),weight_kg:4.1,note:''},{id:'hw2',pet_id:currentPet().id,kind:'weight',occurred_on:localDate(),weight_kg:4.4,note:''})")
            tab('diary');t=page.locator('#screen [data-r18-panel] [data-action=r17Recap]').inner_text();ok('回顧與故事' in t and '期間回顧和成長故事' in t,'F01 期間回顧 tile is now 「回顧與故事」: '+t)
            page.locator('#screen [data-r18-panel] [data-action=r17Recap]').click();sw=lambda: state("[...document.querySelectorAll('.modal [data-r26-switch] button')].map(b=>b.dataset.action+':'+b.getAttribute('aria-pressed'))")
            ok(sw()==['r17Recap:true','r28Story:false'],'F01 recap opens with a switch to the story '+str(sw()))
            act('r28Story');ok(sw()==['r17Recap:false','r28Story:true'] and M.locator('[data-r28-story]').count()==1,'F01 the story is one tap away')
            ch=lambda: state("[...document.querySelectorAll('.modal [data-r28-ch]')].map(x=>x.dataset.r28Ch)")
            ok(ch()==['y0','y1'],'F02 two chapters for 14 months at home: '+str(ch()))
            y0=M.locator('[data-r28-ch=y0]');t=y0.inner_text();ok('來家裡第 1 年' in t and '1 個里程碑' in t and '1 個新體驗' in t,'F03 chapter facts: '+t)
            ok('體重' not in M.locator('[data-r28-list]').inner_text(),'F09 weight is left out by default')
            M.locator('[data-r28-health]').check();page.wait_for_function("r28Pet(currentPet()).health===true");ok('體重 4.1 → 4.4 公斤' in M.locator('[data-r28-ch=y1]').inner_text(),'F09 weight shown only after you allow it');M.locator('[data-r28-health]').uncheck();page.wait_for_function("r28Pet(currentPet()).health===false")
            act('r28Base','birth');ok(M.locator('[data-r28-empty]').count()==1 or ch()[0].startswith('c'),'F14 no birthday: no birthday chapters');act('r28Base','joined');ok(ch()==['y0','y1'],'F14 back to adoption-day chapters')
            # write a chapter
            act('r28Edit','y1');F=lambda n: M.locator(f'form[data-form=r28Ch] [name={n}]')
            ok(F('title').input_value()=='來家裡第 2 年' and M.locator('[name=from]').count()==0,'F04 automatic chapter: title editable, dates fixed')
            act('r28Starter','y1');ok(F('text').input_value().startswith('這段時間（') and '假資料麻糬' in F('text').input_value(),'F12 starting sentence from the records: '+F('text').input_value()[:40])
            ok(M.locator('[data-r28-count]').inner_text()==f"{len(F('text').input_value())}／1000",'F11 live character count')
            F('title').fill('長大的一年');F('text').fill('牠學會等門，也愛上曬太陽。');M.locator('.r17-chip:has(input[name=emoji][value="🌱"]) span').click()
            picks=M.locator('[data-r28-picks] input');ok(picks.count()==6,'F05 diary entries of this period to pick: '+str(picks.count()))
            for i in range(5): picks.nth(i).check()
            picks.nth(5).click();toast('最多挑 5 篇日記');ok(M.locator('[data-r28-picks] input:checked').count()==5,'F05 at most five picks')
            ok(state("(()=>{const r=document.querySelector('.modal .r17-save-row');const [a,b]=r.children;return a.textContent.includes('回故事')&&b.type==='submit'})()"),'back left, save right')
            submit('r28Ch');toast('已儲存這一章');x=state("r28Pet(currentPet()).ch.y1")
            ok(x['title']=='長大的一年' and x['emoji']=='🌱' and x['text']=='牠學會等門，也愛上曬太陽。' and len(x['picks'])==5,'F04/F05 chapter saved: '+str(x)[:120])
            ok('🌱 長大的一年' in M.locator('[data-r28-ch=y1]').inner_text() and '牠學會等門' in M.locator('[data-r28-ch=y1]').inner_text(),'F04 card shows the new title and story')
            # validation
            act('r28Edit','y0');M.locator('.r17-chip:has(input[name=emoji][value="__custom"]) span').click();ok(F('emoji_custom').is_visible(),'F06 ✏️ 自填 icon field appears');submit('r28Ch');toast('請自填一個表情符號')
            F('emoji_custom').fill('🐶');state("document.querySelector('.modal [name=text]').removeAttribute('maxlength')");F('text').fill('字'*1001);submit('r28Ch');toast('最多 1000 個字')
            F('text').fill('');submit('r28Ch');toast('已儲存這一章');ok(state("r28Pet(currentPet()).ch.y0.emoji")=='🐶','F06 own emoji saved')
            # custom chapter
            act('r28Edit','new');submit('r28Ch');toast('請填章節名稱');F('title').fill('搬家那段時間');submit('r28Ch');toast('請選擇開始和結束日期')
            F('from').fill(plus(-20));F('to').fill(plus(-30));submit('r28Ch');toast('不能早於開始日期');F('to').fill(plus(3));submit('r28Ch');toast('不能晚於今天')
            F('to').fill(plus(-5));F('text').fill('換了新家，牠第一天就找到最喜歡的窗台。');submit('r28Ch');toast('已儲存這一章')
            ok(len(ch())==3 and any(k.startswith('x:') for k in ch()),'F07 custom chapter joins the timeline: '+str(ch()))
            ck=[k for k in ch() if k.startswith('x:')][0];ok(ch().index(ck)==2,'F07 sorted by date')
            # hide
            act('r28Hide','y0');toast('不會放進故事');ok(M.locator('[data-r28-ch=y0]').get_attribute('data-hidden')=='true','F08 leave a chapter out')
            # read / copy / download
            act('r28Read');t=M.locator('[data-r28-read]').inner_text();ok(t.startswith('📖 假資料麻糬 的成長故事') and '🌱 長大的一年' in t and '牠學會等門' in t and '搬家那段時間' in t and '來家裡第 1 年' not in t and '假資料日記' in t,'F10 read the whole story (hidden chapter left out, picks included)')
            ok('體重' not in t and '假資料散步' not in t,'F09 no weight; activity notes not copied')
            act('r28Back');act('r28Copy');c=clip();ok(c==state("r28StoryText(currentPet())"),'F10 copy is the same text')
            with page.expect_download() as dl: act('r28Download')
            ok(dl.value.suggested_filename.startswith('pawdays-story-') and '長大的一年' in Path(dl.value.path()).read_bytes().decode('utf-8-sig'),'F13 text file download')
            # delete custom chapter (two taps)
            act('r28Edit',ck);act('r28Del',ck);ok(M.locator('[data-r28-confirm]').count()==1 and len(state("r28Pet(currentPet()).custom"))==1,'F07 first delete tap only asks');act('r28Del',ck);toast('已刪除這一章');ok(len(ch())==2,'F07 second tap deletes')
            # pets / reload
            switch(B);tab('diary');page.locator('#screen [data-r18-panel] [data-action=r17Recap]').click();act('r28Story');ok('假資料可樂' in M.inner_text() and state("r28Pet(currentPet()).custom.length")==0,'F15 pet B has its own story')
            page.reload();page.wait_for_function("meta.state.pets.length===2");page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}")
            switch(A);ok(state("r28Pet(currentPet()).ch.y1.title")=='長大的一年','F15 story survives reload')
            # English
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            state("handleAction('r28Story')");t=M.locator('[data-r28-story]').inner_text();bad=[x for x in t.split('\n') if cjk.search(re.sub(r'假資料\S*|長大的一年|牠學會等門，也愛上曬太陽。','',x))];ok(bad==[],f'English story sheet: {bad}')
            tab('diary');ok('Recap & story' in page.locator('#screen [data-r18-panel] [data-action=r17Recap]').inner_text(),'English merged tile')
            if page.locator('#screen [data-r28-fold=diary]').count(): ok(page.locator('#screen [data-r28-fold=diary]').inner_text().startswith('▼ Show the other'),'English fold button')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # dark
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action],.modal button[type=submit],.modal .r28-check,#screen [data-r28-fold]')].filter(e=>e.offsetParent&&!e.classList.contains('mini-link')&&!e.closest('summary')).map(e=>[e.dataset.action||e.className,Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            state("handleAction('r28Story')");ok(fits() and state(SMALL)==[],f'dark story fits, ≥44px {state(SMALL)}')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r28-dark-story.png'),full_page=True)
            act('r28Edit','y1');ok(fits() and state(SMALL)==[],f'dark chapter form fits {state(SMALL)}')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r28-dark-chapter.png'),full_page=True)
            tab('walk');ok(state("document.documentElement.scrollWidth<=390"),'dark Activity with fold fits')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r28-dark-walk.png'),full_page=True)
            # ---- C. module mode (the real app): every tool of every page is still reachable after the merges ----
            p2=browser.new_page(viewport={'width':390,'height':844});e2=[];p2.on('pageerror',lambda e:e2.append(str(e)));p2.on('dialog',lambda d:(e2.append('dialog '+d.message),d.dismiss()))
            p2.add_init_script("try{localStorage.setItem('pawdays-home-show:'+JSON.stringify(['guest','guest']),JSON.stringify({show:{pins:true,tasks:true,quick:true,feed:true,summary:true,shortcuts:true}}))}catch(e){}");p2.goto(url.replace('index.html','module.html'));p2.locator('[data-action=addPet]').click();p2.locator('.modal [name=name]').fill('假資料大狗');p2.locator('.modal form[data-form=pet] button[type=submit]').last.click();p2.wait_for_selector('.tabbar [data-tab=health]')
            def shut():
                while p2.locator('.modal [data-action=close]').count(): p2.locator('.modal [data-action=close]').first.click();p2.wait_for_timeout(50)
            reached=set();opened=0;dead=[]
            SW=".modal [data-r26-switch] [data-action],.modal [data-r18-miles-switch] [data-action],.modal [data-r18-calc-switch] [data-action],.modal [data-r26-week][data-action],.modal [data-pd-wtools] [data-action^=r17]"  # 11/24 20:10: the weight sheet's tools row leads to 抱著秤量, whose switch leads to 目標
            for tb in ['home','health','walk','diary','fund']:
                shut();pd_nav(p2,tb);acts=p2.eval_on_selector_all('#screen [data-cl-tile][data-action],#screen [data-r18-panel] [data-action]','e=>[...new Set(e.map(x=>x.dataset.action))]')
                for a in acts:
                    shut();pd_nav(p2,tb);el=p2.locator(f'#screen [data-action="{a}"]').first
                    if not el.is_visible(): continue
                    el.click();p2.wait_for_timeout(120);reached.add(a)
                    if p2.locator('.modal').count():
                        opened+=1;subs=p2.eval_on_selector_all(SW,'e=>e.map(x=>x.dataset.action)')
                        for s2 in subs:
                            if s2 in reached: continue
                            p2.locator(f'.modal [data-action="{s2}"]').first.click();p2.wait_for_timeout(120);reached.add(s2)
                            if not p2.locator('.modal').count(): dead.append(s2)
                    elif a not in ['quickAmounts']: dead.append(a)
            shut();p2.locator('.tabbar [data-tab=home]').click();p2.locator('#screen [data-action=r17Tools]').click()
            for a in p2.eval_on_selector_all('.modal .r17-tile','e=>e.map(x=>x.dataset.action)'):
                shut();p2.locator('#screen [data-action=r17Tools]').click();p2.locator(f'.modal .r17-tile[data-action={a}]').click();p2.wait_for_timeout(120);reached.add(a)
                for s2 in p2.eval_on_selector_all(SW,'e=>e.map(x=>x.dataset.action)'):
                    if s2 not in reached: p2.locator(f'.modal [data-action="{s2}"]').first.click();p2.wait_for_timeout(120);reached.add(s2)
            for tb,sel in [('calendar','#screen [data-pd-cal-moods] [data-action=r17Moods]'),('home','#screen [data-pd-notes] [data-action=r18Notes]')]:  # 11/24 D: moved out of the tool tiles
                shut();pd_nav(p2,tb);p2.locator(sel).first.click();p2.wait_for_timeout(120)
                if p2.locator('.modal').count(): reached.add(sel.split('=')[-1].rstrip(']'));opened+=1
            ALL=['r17Breath','r17Episode','r17Heat','r17Miles','r17Hold','r17OnDay','r17Recap','r17Moods','r17Contacts','r17Trip','r17Tricks','r17Pins','r17Goal','r17Target',
                 'r18Notes','r18Wish','r18Likes','r18Sizes','r18Places','r18Pals','r18Exps','r18Ideas','r18Timer','r18Costs','r18Units','r18Days','r18Search','r18Port','r24Routes','r22Claims','r26Cal','r28Story',
                 'insightGoal','insightWeight','insightActivityWeeks','insightActivityHours','insightFundYear','insightFundTop','insightBudget','supplyOpen','vetSummary','careHandoff']
            missing=[a for a in ALL if a not in reached];ok(missing==[],'module mode: every tool is still reachable after merging — missing '+str(missing))
            ok(dead==[],'module mode: every tile opens something '+str(dead));ok(opened>=40,f'module mode: {opened} tool sheets opened')
            ok(e2==[],'module mode: no page errors '+'; '.join(e2)[:300]);p2.close()
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-28 folded histories, merged-tool recheck and growth story: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
