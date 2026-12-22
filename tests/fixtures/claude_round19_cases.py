"""Claude round 19 (2026-11-17, owner-directed round): fifteen small additions inside the regrouped tools (C-R19-F01..F15), fake pets only.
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
_start='/* BEGIN GENERATED CLAUDE ROUND 18 — edit features/claude-round18.js */';_end='/* END GENERATED CLAUDE ROUND 18 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round18.js').read_text().rstrip()
assert _app.count(_start)==1 and _app.count(_end)==1,'generated round-18 markers missing'
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round18.cjs before testing'
assert _app.index('/* END GENERATED CLAUDE ROUND 17 */')<_app.index(_start) and __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE (?:ROUND 2\d|ROUND 3\d)[\s\S]*/\* END GENERATED CLAUDE (?:ROUND 2\d|ROUND 3\d) \*/\s*$','',_app).rstrip().endswith(_end),'the round-18 block must follow round 17 and stay at the end of app.js'
print('PASS claude round-18 block is in sync (round-19 additions live in the round-17 and round-18 modules)')
SHOTS=os.environ.get('PAWDAYS_R19_SHOTS')
R26_VIA={'r17Target':('r17Hold','health'),'r17Episode':('r17Breath','health'),'r24Routes':('r17Trip','walk'),'r18Ideas':('r18Pals','walk'),'r17Goal':('insightGoal','walk')}  # ROUND 26 merged these into two-in-one tiles
R26_HIDDEN=['r17Target','r17Episode','r18Ideas','r17Goal']
TOOLS=['r18Notes','r18Wish','r18Likes','r18Sizes','r18Places','r18Pals','r18Exps','r18Ideas','r18Timer','r18Costs','r18Units','r18Days','r18Search','r18Port']
# Owner 2026-11-17: tools live on the page they belong to; only the rest stays in the care toolbox. The cleaning log was removed.
# 11/24 D: 照護計時 moved to the health tools, 心情月曆 into 月曆, 記事本 to the home memo strip
PAGES=[('health',['r17Breath','r18Timer','r17Episode','r17Heat','r17Hold','r17Target','r17Contacts','r18Sizes','r18Likes']),('walk',['r17Goal','r17Tricks','r17Trip','r18Pals','r18Ideas']),('diary',['r17Miles','r17OnDay','r17Recap']),('fund',['r18Wish','r18Costs'])]
PLACE={a:tab for tab,tools in PAGES for a in tools};PLACE.update({'r17Moods':'calendar','r18Notes':'home'})
BOX=['r17Pins','r18Places','r18Units','r18Search','r18Port']
VIA={'r18Exps':('r17Miles','[data-r18-miles-switch]'),'r18Days':('r18Units','[data-r18-calc-switch]')}
BACK={a:('r18Leave' if a in PLACE else 'r17Tools') for a in TOOLS};BACK['r18Exps']='r18Leave'
KINDS=['notes','wish','likes','sizes','places','pals','exps','ideas','costs']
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
            state=lambda expr: page.evaluate(expr)
            toast=lambda: page.locator('#toast').text_content()
            ferr=lambda: page.locator('.modal [data-form-error]').last.inner_text()
            act=lambda a,i=None: page.locator(f'.modal [data-action={a}]'+(f'[data-id="{i}"]' if i is not None else '')).first.click()
            def tool(a):
                if a in R26_VIA:
                    lead,tab=R26_VIA[a];page.evaluate("close()");pd_nav(page,tab);page.locator(f'#screen [data-cl-tile][data-action={lead}]').first.click();page.locator(f'.modal [data-action={a}]').first.click();return
                page.evaluate("close()");first=VIA[a][0] if a in VIA else a
                if first in PLACE: pd_nav(page,PLACE[first]);page.locator(f'#screen :is([data-r18-panel],[data-pd-cal-moods],[data-pd-notes]) [data-action={first}]').click()
                else: page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator(f'.modal .r17-tile[data-action={first}]').click()
                if a in VIA: page.locator(f'.modal {VIA[a][1]} [data-action={a}]').click()
            def add(kind,text=None,**more):
                f=M.locator(f'form[data-r18-add={kind}]')
                if text is not None: f.locator('[name=text]').fill(text)
                for k,v in more.items(): f.locator(f'[name={k}]').fill(v)
                f.locator('button[type=submit]').click()
            submit=lambda form: page.locator(f'.modal form[data-form={form}] button[type=submit], .modal form[data-form={form}] button:not([type])').last.click()
            fill=lambda name,v: M.locator(f'form[data-form=r18Item] [name={name}]').fill(v)
            blocked=lambda name: M.locator(f'form[data-form=r18Item] [name={name}]').evaluate('e=>e.validity.rangeOverflow&&!e.form.checkValidity()') and M.locator('form[data-form=r18Item]').count()==1
            save=lambda: M.locator('form[data-form=r18Item] button[type=submit]').click()
            pick=lambda name,value: M.locator(f'.r17-chip:has(input[name={name}][value="{value}"]) span').first.click()
            rid=lambda kind,name: state(f"r18List(r18PetView(currentPet()),'{kind}').find(x=>x[R18_L.{kind}.key]==={json.dumps(name)}).id")
            data=lambda kind: state(f"r18PetView(currentPet()).{kind}")
            item=lambda kind,name: state(f"r18List(r18PetView(currentPet()),'{kind}').find(x=>x[R18_L.{kind}.key]==={json.dumps(name)})")
            rows=lambda kind: M.locator(f'[data-r18-row={kind}]')
            fits=lambda: page.evaluate("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=390})()")
            def edit(kind,name):
                r=rid(kind,name);act('r18ItemEdit',f'{kind}:{r}');return f'{kind}:{r}'
            def clip():
                page.wait_for_function("window.__clip.length>0");return page.evaluate("window.__clip.splice(0).at(-1)")
            def toast_has(text): page.wait_for_function(f"document.getElementById('toast').textContent.includes({json.dumps(text)})")
            CONTRAST="""()=>{const lum=c=>{const [r,g,b]=c.match(/[\\d.]+/g).slice(0,3).map(v=>{v=v/255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*r+.7152*g+.0722*b};
              return [...document.querySelectorAll('.modal .r18-presets .on,.modal .r18-kinds .on,.modal .r17-seg .on,.modal .r17-chip input:checked+span')].filter(e=>e.offsetParent).map(e=>{const s=getComputedStyle(e),x=lum(s.color),y=lum(s.backgroundColor);return [e.textContent.trim().slice(0,10),Math.round((Math.max(x,y)+.05)/(Math.min(x,y)+.05)*10)/10]}).filter(x=>x[1]<4.5)}"""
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
            nt=lambda minor: state(f"formatMoney({minor},'TWD')");us=lambda minor: state(f"formatMoney({minor},'USD')")
            # Pet B uses USD (normal fund-goal form).
            switch(B);page.locator('[data-tab=fund]').first.click()
            if page.locator('#screen [data-action=fcOpen]').count():  # since GPT CC4 (11/17) the pet's default currency is set in the original-currency ledger
                page.locator('#screen [data-action=fcOpen]').click();page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click()
                page.locator('form[data-form=fcDefault] [name=currency]').select_option('USD');page.locator('form[data-form=fcDefault] button[type=submit]').click()
            else: page.evaluate("handleAction('fundGoal')");page.locator('.modal select[name=currency]').select_option('USD');submit('goal')
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");page.evaluate("close()")
            switch(A)
            # Fake history through the app's own write path, so the five pages have something that must not leak between pets.
            page.evaluate("""async([A,B])=>{const t=localDate();
              await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬今天玩球'});
              await write('health_records',{pet_id:A,type:'other',occurred_on:t,note:'假資料：麻糬健康備註'});
              await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料麻糬存入',occurred_on:t});
              await write('fund_transactions',{pet_id:A,kind:'expense',amount_minor:35000,note:'假資料麻糬飼料',occurred_on:t});
              await write('fund_transactions',{pet_id:B,kind:'deposit',amount_minor:2550,note:'fake kola deposit',occurred_on:t});
              const s=new Date(Date.now()-3600000),e=new Date(s.getTime()+2700000);
              await write('walk_sessions',{pet_id:A,started_at:s.toISOString(),ended_at:e.toISOString(),duration_seconds:2700});render()}""",[A,B])

            submit17=lambda form: page.locator(f'.modal form[data-form={form}] button[type=submit], .modal form[data-form={form}] button:not([type])').last.click()
            sizeadd=lambda v: (M.locator('form[data-r18-add=sizes] [name=value]').fill(v),M.locator('form[data-r18-add=sizes] button[type=submit]').click())
            chk=lambda name,on=True: (M.locator(f'form[data-form=r18Item] [name={name}]').check() if on else M.locator(f'form[data-form=r18Item] [name={name}]').uncheck())

            # F01 Size card: each part remembers the previous measurement and shows the difference.
            tool('r18Sizes');sizeadd('32');ok('比上次' not in rows('sizes').inner_text() and '和上次一樣' not in rows('sizes').inner_text(),'a first measurement has nothing to compare with')
            sizeadd('33.5');ok('比上次 +1.5 公分' in rows('sizes').inner_text(),'a second measurement shows the change')
            sizeadd('33.5');ok('和上次一樣' in rows('sizes').inner_text(),'an equal measurement says so')
            pick('unit','in');sizeadd('13');ok('頸圍 13 英吋' in rows('sizes').inner_text() and '比上次 −0.2 英吋' in rows('sizes').inner_text(),'the change is worked out across units')
            edit('sizes','頸圍');fill('value','14');save();ok('比上次 +1 英吋' in rows('sizes').inner_text() and item('sizes','頸圍')['pv']==13,'editing the number keeps the previous one for comparison')
            edit('sizes','頸圍');fill('on',plus(-1));save();ok(item('sizes','頸圍')['pv']==13,'changing only the date does not overwrite the previous value')

            # F02 Likes: mark the most important ones; they come first and lead the copied text.
            tool('r18Likes');add('likes','假資料雞肉乾');add('likes','假資料牛肉');pick('tag','不喜歡');add('likes','假資料葡萄')
            edit('likes','假資料葡萄');ok(not M.locator('form[data-form=r18Item] [name=star]').is_checked(),'important mark is off by default');chk('star');save()
            edit('likes','假資料牛肉');chk('star');save()
            ok(M.locator('[data-r18-row=likes] strong').all_inner_texts()==['⭐ 假資料牛肉','假資料雞肉乾','⭐ 假資料葡萄'],'important items lead their group')
            act('r18LikesCopy');ok(clip()=='假資料麻糬 的喜好\n⭐ 最重要：假資料牛肉（喜歡）、假資料葡萄（不喜歡）\n喜歡：假資料雞肉乾、假資料牛肉\n不喜歡：假資料葡萄','copied text starts with the important line')
            edit('likes','假資料牛肉');chk('star',False);save();ok(M.locator('[data-r18-row=likes] strong').all_inner_texts()[:2]==['假資料雞肉乾','假資料牛肉'],'unmarking restores the order')

            # F03 Play picker: pick the idea not played for the longest time.
            tool('r18Ideas');page.evaluate("window.__rand=Math.random;Math.random=()=>0");act('r18IdeaPick');page.evaluate("Math.random=window.__rand");act('r18IdeaPlayed')
            act('r18IdeaOldest');ok(M.locator('[data-r18-pick]').inner_text()=='抽到：拔河','never-played ideas come first, in list order')
            act('r18IdeaOldest');ok(M.locator('[data-r18-pick]').inner_text()=='抽到：躲貓貓','pressing again moves to the next oldest instead of repeating')
            ok(item('ideas','丟球')['count']==1 and item('ideas','拔河')['count']==0,'picking does not log anything by itself')

            # F04 Playmates: a short note for the latest meet-up; the last five are kept.
            tool('r18Pals');add('pals','假資料奶茶');edit('pals','假資料奶茶');ok(M.locator('form[data-form=r18Item] [name=lognote]').count()==0 and M.locator('[data-r18-pal-log]').count()==0,'no meet-up note before the first meet-up')
            act('r18ItemBack','pals');p=rid('pals','假資料奶茶');act('r18PalMet',p);edit('pals','假資料奶茶');fill('lognote','一起去河濱公園');save()
            ok('上次：一起去河濱公園' in rows('pals').inner_text() and item('pals','假資料奶茶')['log']==[{'on':today,'note':'一起去河濱公園'}],'the latest meet-up keeps its note')
            edit('pals','假資料奶茶');ok(today in M.locator('[data-r18-pal-log]').inner_text() and '一起去河濱公園' in M.locator('[data-r18-pal-log]').inner_text(),'the edit sheet lists recent meet-ups')
            page.evaluate("(()=>{const d=r18Read(),x=r18PetData(d,currentPet()).pals[0];x.log=[1,2,3,4,5,6,7].map(i=>({on:addDays(localDate(),-i),note:'n'+i}));x.last=addDays(localDate(),-1);r18Save(d)})()")
            ok(len(item('pals','假資料奶茶')['log'])==5,'at most five meet-ups are kept');tool('r18Pals');act('r18PalMet',p);ok(item('pals','假資料奶茶')['log'][0]=={'on':today,'note':''} and len(item('pals','假資料奶茶')['log'])==5,'a new meet-up goes to the front')

            # F05 Care timer: counts today's finished runs per timer and offers "run again".
            tool('r18Timer');clock=M.locator('[data-r18-clock]');go=M.locator('[data-r18-timer-go]');label=M.locator('[data-r18-timer-label]');tc=M.locator('form[data-form=r18TimerCustom]')
            tc.locator('[name=min]').fill('1');tc.locator('button[type=submit]').click();act('r18TimerToggle');page.clock.fast_forward(61000);page.wait_for_function("document.querySelector('[data-r18-clock]').textContent==='00:00'")
            ok(label.inner_text()=='自訂：完成 ✅（今天第 1 次）' and go.inner_text()=='🔁 再來一次','a finished run is counted')
            act('r18TimerToggle');ok(go.inner_text()=='⏸ 暫停' and clock.inner_text() in('01:00','00:59'),'run again restarts the same length')
            page.clock.fast_forward(61000);page.wait_for_function("document.querySelector('[data-r18-timer-label]').textContent.includes('今天第 2 次')")
            ok(state("r18PetView(currentPet()).tdone")=={'day':today,'n':{'自訂':2}},'today’s count is stored per timer')
            act('r18TimerReset');ok(clock.inner_text()=='01:00' and go.inner_text()=='▶ 開始' and state("r18PetView(currentPet()).tdone.n['自訂']")==2,'reset does not change the count')

            # F06 Notebook: pin a note to the top.
            tool('r18Notes');add('notes','假資料甲');fill('body','甲的內容');save();add('notes','假資料乙');fill('body','乙的內容');save()
            ok(M.locator('[data-r18-row=notes] strong').all_inner_texts()==['假資料甲','假資料乙'],'notes keep their order before pinning')
            edit('notes','假資料乙');chk('pin');save();ok(M.locator('[data-r18-row=notes] strong').all_inner_texts()==['📌 假資料乙','假資料甲'] and item('notes','假資料乙')['pin'] is True,'a pinned note moves to the top')
            edit('notes','假資料乙');ok(M.locator('form[data-form=r18Item] [name=pin]').is_checked(),'the edit form remembers the pin');chk('pin',False);save();ok(M.locator('[data-r18-row=notes] strong').all_inner_texts()==['假資料甲','假資料乙'],'unpinning restores the order')

            # F07 New experiences: show only the ones not yet experienced.
            tool('r18Exps');act('r18ExpTick','dexps0');act('r18ExpFilter','todo')
            ok(rows('exps').count()==11 and '吸塵器的聲音' not in M.locator('[data-r18-list=exps]').inner_text() and '已經歷 1／12' in M.locator('[data-r18-exp-count]').inner_text(),'the filter hides experienced items but the count stays complete')
            act('r18ExpTick','dexps1');ok(rows('exps').count()==10 and M.locator('[data-r18-exp-filter] .on').inner_text()=='還沒經歷的','ticking inside the filter keeps the filter')
            act('r18ExpFilter','all');ok(rows('exps').count()==12,'all items come back')
            page.evaluate("(()=>{const d=r18Read(),l=r18List(r18PetData(d,currentPet()),'exps');l.forEach(x=>x.on=localDate());r18Save(d)})()");tool('r18Exps');act('r18ExpFilter','todo');ok('清單上的都經歷過了' in M.inner_text() and rows('exps').count()==0,'an empty filter says everything is done')

            # F08 Wishlist: bought items fold away; the to-buy list can be copied.
            tool('r18Wish');add('wish','假資料飲水機');edit('wish','假資料飲水機');fill('price','1200');fill('shop','假資料寵物店');save();add('wish','假資料項圈')
            ok(M.locator('[data-r18-bought]').count()==0,'nothing is folded while nothing is bought')
            act('r18WishCopy');ok(clip()=='假資料麻糬 的待買清單\n・假資料飲水機（'+nt(120000)+'） — 假資料寵物店\n・假資料項圈','to-buy text lists name, price and shop')
            act('r18WishToggle',rid('wish','假資料項圈'));ok(M.locator('[data-r18-bought] summary').inner_text().strip()=='已買到（1）' and M.locator('[data-r18-bought] [data-r18-row=wish]').is_hidden() and rows('wish').first.inner_text().startswith('⬜'),'bought items fold under a closed heading')
            sh=page.eval_on_selector('.modal [data-r18-bought] summary','e=>Math.round(e.getBoundingClientRect().height)');ok(sh>=44,'the fold heading is at least 44px tall')
            act('r18WishToggle',rid('wish','假資料飲水機'));ok(M.locator('[data-action=r18WishCopy]').is_disabled(),'nothing to copy when everything is bought')
            M.locator('[data-r18-bought] summary').click();act('r18WishToggle',rid('wish','假資料飲水機'))

            # F09 Cost per day: work out the days from two dates.
            tool('r18Costs');f=M.locator('form[data-r18-add=costs]');ok(f.locator('[name=from]').is_hidden(),'the date helper is folded by default')
            f.locator('[data-r18-cost-dates] summary').click();f.locator('[name=text]').fill('假資料飼料甲');f.locator('[name=price]').fill('600')
            f.locator('[name=from]').fill(plus(-29));f.locator('[name=to]').fill(today);ok(f.locator('[name=days]').input_value()=='30' and 'NT$20' in M.locator('[data-r18-cost-out]').inner_text(),'first and last day inclusive give the days and the result')
            f.locator('[name=to]').fill(plus(-40));ok('日期不對' in M.locator('[data-r18-cost-out]').inner_text() and f.locator('[name=days]').input_value()=='30','an end before the start is explained and changes nothing')
            f.locator('[name=to]').fill(plus(-29));ok(f.locator('[name=days]').input_value()=='1','same day counts as one day')
            f.locator('[name=to]').fill(today);f.locator('button[type=submit]').click();ok(item('costs','假資料飼料甲')=={'id':rid('costs','假資料飼料甲'),'name':'假資料飼料甲','price':60000,'days':30},'only the price and days are saved, not the dates')

            # F10 Search: recent searches.
            tool('r18Search');ok(M.locator('[data-r18-recent]').count()==0,'no recent searches at first')
            q=M.locator('form[data-form=r18Search] [name=q]');q.fill('找不到zzz');M.locator('form[data-form=r18Search] button[type=submit]').click();ok(state("r18PetView(currentPet()).recent")==[],'a search without results is not remembered')
            q.fill('奶茶');M.locator('form[data-form=r18Search] button[type=submit]').click();ok(state("r18PetView(currentPet()).recent")==['奶茶'],'a submitted search with results is remembered')
            q.fill('飲水機');M.locator('[data-r18-hit] button').first.click();ok(state("r18PetView(currentPet()).recent")==['飲水機','奶茶'],'opening a result remembers the words')
            tool('r18Search');ok(M.locator('[data-r18-recent] [data-action=r18SearchAgain]').all_inner_texts()==['飲水機','奶茶'],'recent searches are offered, newest first')
            M.locator('[data-r18-recent] [data-action=r18SearchAgain]').nth(1).click();ok(M.locator('form[data-form=r18Search] [name=q]').input_value()=='奶茶' and M.locator('[data-r18-hit] strong').all_inner_texts()==['假資料奶茶'],'tapping one searches again')
            for i in range(6):
                M.locator('form[data-form=r18Search] [name=q]').fill('假資料'+'甲乙飼項飲牛'[i]);M.locator('form[data-form=r18Search] button[type=submit]').click()
            ok(len(state("r18PetView(currentPet()).recent"))==5,'at most five recent searches are kept')
            tool('r18Search');act('r18SearchClear');ok(M.locator('[data-r18-recent]').count()==0 and state("r18PetView(currentPet()).recent")==[],'recent searches can be cleared')

            # F11 Outing list: ready-made sets add only what is missing.
            tool('r17Trip');n0=M.locator('[data-r17-trip] .r17-item').count();act('r17TripPreset','vet');toast_has('已加入 4 項');ok(M.locator('[data-r17-trip] .r17-item').count()==n0+4 and '想問醫生的事' in M.locator('[data-r17-trip]').inner_text(),'the vet-visit set adds four items')
            act('r17TripPreset','vet');toast_has('這些都已經在清單裡了');ok(M.locator('[data-r17-trip] .r17-item').count()==n0+4,'adding the same set again adds nothing')
            act('r17TripPreset','car');toast_has('已加入 2 項');ok(M.locator('[data-r17-trip] .r17-item').count()==n0+6,'a set skips items already on the list')
            pw3=page.eval_on_selector_all('.modal [data-r17-trip-presets] button','e=>e.map(x=>[Math.round(x.getBoundingClientRect().width),Math.round(x.getBoundingClientRect().height)])');ok(len(pw3)==3 and max(w for w,h in pw3)-min(w for w,h in pw3)<=1 and min(h for w,h in pw3)>=44,'three equal set buttons, at least 44px tall')

            # F12 Vet contacts: copy everything at once.
            tool('r17Contacts');ok(M.locator('[data-action=r17ContactsCopyAll]').count()==0,'nothing to copy without contacts')
            act('r17ContactEdit','');M.locator('[name=name]').fill('假資料動物醫院');M.locator('[name=phone]').fill('02-1234-5678');M.locator('[name=address]').fill('假資料市測試路 1 號');M.locator('[name=h24]').check();M.locator('[name=star]').check();submit17('r17Contact')
            act('r17ContactEdit','');M.locator('[name=name]').fill('假資料美容');M.locator('[name=phone]').fill('0912-345-678');submit17('r17Contact')
            act('r17ContactsCopyAll');c=clip();ok(c.startswith('⭐ 假資料動物醫院') and '・24 小時' in c and '02-1234-5678\n假資料市測試路 1 號' in c and c.split('\n\n')[1].startswith('假資料美容') and '0912-345-678' in c,'all contacts are copied, starred first')

            # F13 Breath count: plain lowest / highest / average of the last counts.
            tool('r17Breath');ok(M.locator('[data-r17-breath-stats]').count()==0,'no summary without records')
            for v in ['20','30','24']:
                M.locator('form[data-form=r17Breath] [name=rate]').fill(v);submit17('r17Breath');page.wait_for_function(f"meta.state.health_records.filter(r=>r.pet_id===currentPet().id&&r.note.startsWith('🫁')).length>={['20','30','24'].index(v)+1}")
            tool('r17Breath');ok(M.locator('[data-r17-breath-stats]').inner_text().startswith('最近 3 次（') and '）：最低 20、最高 30、平均 24.7 次／分鐘' in M.locator('[data-r17-breath-stats]').inner_text() and '請問獸醫' in M.locator('[data-r17-breath-stats]').inner_text(),'summary is plain arithmetic with no judgement')

            # F14 On this day: copy as text.
            page.evaluate("async()=>{await write('diary_entries',{pet_id:currentPet().id,occurred_on:r17ShiftMonths(localDate(),-1),mood:'calm',note:'假資料：一個月前的散步'});render()}")
            tool('r17OnDay');act('r17OnDayCopy');c=clip();ok(c.startswith('假資料麻糬 的那年今日（'+today+'）') and '・假資料：一個月前的散步' in c,'on-this-day text can be copied')

            # F15 Pinned notes: move one to the top.
            tool('r17Pins');
            for text in ['假資料不能吃雞肉','假資料怕打雷','假資料左後腳舊傷']:
                M.locator('form[data-form=r17Add] [name=text]').fill(text);M.locator('form[data-form=r17Add] button[type=submit]').click()
            ids=state("r17PetView(currentPet()).pins.map(x=>x.id)");act('r17ItemEdit','pins:'+ids[0]);ok(M.locator('[data-action=r17PinTop]').count()==0,'the first pinned note has no move button')
            act('r17ItemBack','pins');act('r17ItemEdit','pins:'+ids[2]);act('r17PinTop','pins:'+ids[2]);toast_has('已移到最上面')
            page.evaluate("close()");page.locator('[data-tab=home]').first.click();ok([x.strip() for x in page.locator('#screen [data-r17-home-pins] .r17-pin-main').all_inner_texts()]==['📌 假資料左後腳舊傷','📌 假資料不能吃雞肉','📌 假資料怕打雷'],'home shows the pinned notes in the new order')
            lum=page.eval_on_selector('#screen [data-r17-home-pins] .r17-pin-btn',"e=>{const m=getComputedStyle(e).backgroundColor.match(/[\\d.]+/g).map(Number),k=getComputedStyle(e).backgroundColor.startsWith('color(')?255:1,f=v=>{v=v*k/255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])}")
            ok(lum>0.8,f'pinned notes use a light card in the light theme (luminance {lum:.2f})')
            if SHOTS: page.locator('#screen [data-r17-home]').screenshot(path=str(Path(SHOTS)/'pins-light.png'))

            # Switching pets: nothing added for pet A shows for pet B; currencies stay apart.
            switch(B)
            tool('r18Likes');ok(rows('likes').count()==0,'pet B has no likes of pet A')
            tool('r18Notes');ok(rows('notes').count()==0,'pet B has no notes of pet A')
            tool('r18Search');ok(M.locator('[data-r18-recent]').count()==0,'pet B has no recent searches of pet A')
            tool('r18Timer');ok(state("r18PetView(currentPet()).tdone.day") is None,'pet B has no timer counts of pet A')
            tool('r17Breath');ok(M.locator('[data-r17-breath-stats]').count()==0,'pet B has no breath summary of pet A')
            tool('r17OnDay');ok(M.locator('[data-action=r17OnDayCopy]').count()==0,'pet B has nothing to copy for on this day')
            tool('r18Wish');add('wish','Fake fountain');edit('wish','Fake fountain');fill('price','12.5');save();act('r18WishCopy');ok(clip()=='假資料可樂 的待買清單\n・Fake fountain（'+us(1250)+'）','pet B to-buy text uses US$')
            tool('r18Costs');f=M.locator('form[data-r18-add=costs]');f.locator('[data-r18-cost-dates] summary').click();f.locator('[name=text]').fill('Fake food');f.locator('[name=price]').fill('25.50');f.locator('[name=from]').fill(plus(-29));f.locator('[name=to]').fill(today)
            ok('US$0.85' in M.locator('[data-r18-cost-out]').inner_text() and 'NT$' not in M.inner_text(),'pet B date helper result uses US$');f.locator('button[type=submit]').click()
            for tab in ['home','diary','health','walk','fund']:
                page.evaluate("close()");pd_nav(page,tab);txt=page.locator('#screen').inner_text()
                ok(not any(m in txt for m in ['假資料：麻糬今天玩球','假資料：麻糬健康備註','假資料麻糬存入','假資料麻糬飼料','假資料左後腳舊傷','假資料：一個月前的散步']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in txt and 'NT$' not in txt,'pet B Fund page shows only US$')
            switch(A);page.locator('[data-tab=fund]').first.click();txt=page.locator('#screen').inner_text();ok('NT$' in txt and 'US$' not in txt and 'fake kola deposit' not in txt,'pet A Fund page shows only NT$')

            # English interface: the additions have English wording; the owner's own text is left alone.
            cjk=re.compile(r'[㐀-鿿]')
            page.evaluate("close()");page.evaluate("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");page.evaluate("close()")
            page.evaluate(f"handleAction('editPet',{json.dumps(B)})");M.locator('[name=name]').fill('Fake Kola');submit('petEdit');page.wait_for_function("meta.state.pets.some(p=>p.name==='Fake Kola')");switch(B)
            tool('r18Sizes');sizeadd('12');sizeadd('12.5');ok('+0.5 cm vs last time' in rows('sizes').inner_text() and not cjk.search(M.inner_text()),'English size comparison')
            tool('r18Wish');act('r18WishToggle',rid('wish','Fake fountain'));ok(M.locator('[data-r18-bought] summary').inner_text().strip()=='Bought (1)' and not cjk.search(M.inner_text()),'English wishlist fold')
            tool('r18Costs');ok('Not sure how many days?' in M.inner_text() and not cjk.search(M.inner_text()),'English date helper')
            tool('r18Ideas');ok('Pick the one not played for longest' in M.inner_text() and not cjk.search(M.inner_text()),'English play picker button')
            tool('r18Exps');ok(M.locator('[data-r18-exp-filter]').inner_text().split('\n')==['All','Not yet'] and not cjk.search(M.inner_text()),'English experience filter')
            tool('r18Timer');tc=M.locator('form[data-form=r18TimerCustom]');tc.locator('[name=min]').fill('1');tc.locator('button[type=submit]').click();act('r18TimerToggle');page.clock.fast_forward(61000);page.wait_for_function("document.querySelector('[data-r18-timer-label]').textContent.includes('time 1 today')")
            ok(M.locator('[data-r18-timer-label]').inner_text()=='Custom: done ✅ (time 1 today)' and M.locator('[data-r18-timer-go]').inner_text()=='🔁 Run again','English timer count')
            tool('r18Search');M.locator('form[data-form=r18Search] [name=q]').fill('fake');M.locator('form[data-form=r18Search] button[type=submit]').click();tool('r18Search');ok('Recent searches' in M.inner_text() and not cjk.search(M.inner_text()),'English recent searches')
            tool('r17Trip');act('r17TripPreset','night');ok('Usual food' in M.locator('[data-r17-trip]').inner_text() and not cjk.search(M.inner_text()),'English outing set')
            tool('r18Notes');add('notes','Fake note');chk('pin');save();ok(rows('notes').inner_text().startswith('📌 Fake note') and not cjk.search(M.inner_text()),'English pinned note')
            tool('r18Likes');add('likes','Fake jerky');edit('likes','Fake jerky');ok('Very important' in M.inner_text() and not cjk.search(M.inner_text()),'English important mark')
            switch(A);tool('r18Likes');ok('假資料雞肉乾' in M.inner_text() and '⭐ 假資料葡萄' in M.inner_text(),'pet A likes keep the owner’s Chinese text in English mode')
            tool('r17Breath');ok(M.locator('[data-r17-breath-stats]').inner_text().startswith('Last 3 counts (') and '): lowest 20, highest 30, average 24.7 breaths/min' in M.locator('[data-r17-breath-stats]').inner_text(),'English breath summary reads the Chinese records')

            # Dark appearance: changed sheets fit 390px, controls are at least 44px tall, selected controls are readable.
            page.evaluate("close()");page.evaluate("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');page.evaluate("close()")
            SMALL="""()=>[...document.querySelectorAll('.modal button:not(.close),.modal a.button,.modal .r17-chip span,.modal input.input,.modal textarea.input,.modal summary')].filter(e=>e.offsetParent&&!e.closest('[hidden]')).map(e=>[e.dataset.action||e.name||e.textContent.trim().slice(0,12),Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"""
            def tidy(label):
                small=page.evaluate(SMALL);ok(small==[],f'dark {label}: controls under 44px: {small}')
                ok(fits(),f'dark {label} fits 390px')
                low=page.evaluate(CONTRAST);ok(low==[],f'dark {label}: selected controls are readable: {low}')
                ok(M.locator('[data-quick-for]').count()==0,f'dark {label} has no stepper buttons')
            for a in ['r18Sizes','r18Likes','r18Ideas','r18Pals','r18Timer','r18Notes','r18Exps','r18Wish','r18Costs','r18Search','r17Trip','r17Contacts','r17Breath','r17OnDay','r17Pins']:
                tool(a);tidy(a)
                if a in('r18Wish','r18Search','r17Trip'): shot('dark-'+a)
            tool('r18Costs');M.locator('[data-r18-cost-dates] summary').click();tidy('cost dates open')
            tool('r18Wish');M.locator('[data-r18-bought] summary').click();tidy('wishlist bought open')
            for ref in ['likes','notes','pals']:
                first=state(f"r18List(r18PetView(currentPet()),'{ref}')[0].id");page.evaluate(f"handleAction('r18ItemEdit','{ref}:{first}')");tidy('edit '+ref)
            page.evaluate("close()");page.locator('[data-tab=home]').first.click()
            if SHOTS: page.locator('#screen [data-r17-home]').screenshot(path=str(Path(SHOTS)/'pins-dark.png'))
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-19 additions: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
