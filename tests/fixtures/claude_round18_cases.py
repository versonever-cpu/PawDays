"""Claude round 18 (2026-11-17, scheduled run): the fifteen life-notebook tools, exercised with fake pets only.
Guest mode on a local origin with real localStorage; every new button and field is operated through the page.
Set PAWDAYS_BROWSER=webkit to run in WebKit. Cloud mode and real iPhones are outside this fixture."""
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
print('PASS claude round-18 block in app.js matches features/claude-round18.js')
SHOTS=os.environ.get('PAWDAYS_R18_SHOTS')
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

            # 0. Entry points: one toolbox button on Home, tool panels on the four pages, each tool opens and returns to where it lives.
            page.locator('[data-tab=home]').first.click()
            ok(page.locator('#screen [data-action=r18Book]').count()==0 and page.locator('#screen [data-r17-home] button').count()==1,'home keeps one toolbox button; the separate notebook entry is gone')
            page.locator('#screen [data-action=r17Tools]').click()
            ok(page.eval_on_selector_all('.modal .r17-tile','e=>e.map(x=>x.dataset.action)')==BOX+['r26Cal'],'the toolbox keeps only the tools that fit no page (+ ROUND 26 calendar overview)')
            tr=page.eval_on_selector_all('.modal .r17-tile','e=>e.map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.left),Math.round(r.right),Math.round(r.top)]})');br=page.eval_on_selector('.modal .r17-tiles','e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.right)]}')
            ok(tr[0][0]<=br[0]+1 and tr[2][1]>=br[1]-1 and tr[-1][1]>=br[1]-1 and tr[3][2]==tr[-1][2] and abs((tr[3][1]-tr[3][0])-(tr[-1][1]-tr[-1][0]))<=1,'toolbox tiles fill both rows with no gap on the right')
            ok('假資料麻糬' in M.inner_text(),'toolbox names the current pet')
            shot('toolbox');page.evaluate("close()")
            for tab,want in PAGES:
                pd_nav(page,tab);panel=page.locator('#screen [data-r18-panel]')
                ok(panel.count()==1 and page.eval_on_selector_all('#screen [data-r18-panel] [data-action]','e=>e.map(x=>x.dataset.action)')==(lambda v:[a for a in ['r17Hold','r17Contacts','r17Breath'] if a in v]+[a for a in v if a not in ['r17Hold','r17Contacts','r17Breath']] if tab=='health' else v)([a for a in want if a not in R26_HIDDEN])+(['r22Claims'] if tab=='fund' else []),f'{tab} page offers its own tools in one panel')  # F1 S1 (PR #76): health puts the three shortcuts first
                geo=page.eval_on_selector_all('#screen [data-r18-panel] .cl-tile','e=>e.map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.height),Math.round(r.right),Math.round(r.top)]})');pr=page.eval_on_selector('#screen [data-r18-panel] .cl-tools','e=>Math.round(e.getBoundingClientRect().right)')
                ok(min(g[0] for g in geo)>=44 and geo[-1][1]>=pr-2 and page.evaluate('document.documentElement.scrollWidth<=390'),f'{tab} tool tiles are at least 44px tall, fill the last row and fit 390px')
                if SHOTS: panel.screenshot(path=str(Path(SHOTS)/f'panel-{tab}.png'))
            ok(state("!Object.hasOwn(R18_ACTIONS,'r18Clean')&&!Object.hasOwn(R18_L,'clean')") and page.locator('[data-action=r18Clean]').count()==0,'the cleaning log is gone')
            for a in TOOLS:
                tool(a)
                ok(M.locator('.r17-back').count()==1 and M.locator('.r17-back').get_attribute('data-action')==BACK[a],f'{a} sheet has a way back to where it lives')
                ok(fits(),f'{a} sheet has no sideways scroll')
                ok(M.locator('[data-r18-sheet][data-no-translate]').count()==1,f'{a} sheet keeps owner text untranslated')
                low=page.evaluate(CONTRAST);ok(low==[],f'{a}: selected controls are readable in light mode: {low}')
            tool('r18Wish');M.locator('.r17-back').click();ok(page.locator('.modal').count()==0 and state('meta.tab')=='fund','the back button of a page tool closes the sheet on its own page')
            tool('r18Units');M.locator('.r17-back').click();ok(M.locator('.r17-tile').count()==len(BOX)+1,'the back button of a toolbox tool returns to the toolbox')
            tool('r18Days');ok(M.locator('[data-r18-calc-switch] .on').inner_text().strip()=='📅 天數計算' and M.locator('form[data-form=r18Shift]').count()==1,'unit converter and date calculator share one entry with a switch')
            tool('r18Exps');ok(M.locator('[data-r18-miles-switch] .on').inner_text().strip()=='🌈 新體驗','milestones and new experiences share one entry with a switch')
            M.locator('[data-r18-miles-switch] [data-action=r17Miles]').click();ok(M.locator('[data-r18-miles-switch] .on').inner_text().strip()=='🏅 里程碑' and M.locator('form[data-form=r17Mile]').count()==1,'the switch goes back to milestones')
            
            # 1. Notebook.
            tool('r18Notes');ok('還沒有記事' in M.inner_text(),'notes start empty')
            add('notes','');ok('請填寫標題' in ferr(),'a note needs a title')
            add('notes','假資料：醫生交代');ok(M.locator('form[data-form=r18Item] textarea[name=body]').count()==1,'adding a note opens its editor')
            fill('body','第一行：一天兩次\n第二行：飯後');save();toast_has('已儲存')
            row=rows('notes').inner_text();ok('假資料：醫生交代' in row and '第一行：一天兩次' in row and '第二行' not in row and today in row,'note row shows title, first line and date')
            add('notes','假資料：醫生交代');ok('已經有' in ferr(),'duplicate note title is refused')
            ref=edit('notes','假資料：醫生交代');page.evaluate("document.querySelector('.modal textarea[name=body]').value='字'.repeat(2001)");save();ok('最多 2000' in ferr(),'note text over 2000 characters is refused')
            act('r18NoteCopy',ref.split(':')[1]);ok(clip()=='假資料：醫生交代\n第一行：一天兩次\n第二行：飯後','copy gives the saved note')
            ok(M.locator('[data-action=r18ItemDelNow]').count()==0,'delete needs a first press')
            act('r18ItemDelAsk',ref);ok(M.locator('[data-r18-confirm]').count()==1 and len(data('notes'))==1,'first delete press only asks')
            act('r18ItemDelNow',ref);toast_has('已刪除');ok(data('notes')==[] and '還沒有記事' in M.inner_text(),'second press deletes the note')
            add('notes','假資料：驅蟲藥');fill('body','ABC Keyword 放在冰箱門邊');save()
            # Unsaved text in an edit form is protected: closing asks first, and "back to the list" needs a second press.
            ref=edit('notes','假資料：驅蟲藥');fill('body','還沒存的字');M.locator('.close').click()
            ok(M.locator('[data-draft-warning]').count()==1 and M.locator('form[data-form=r18Item]').count()==1,'closing an edited note asks before discarding')
            act('keepDraft');ok(M.locator('form[data-form=r18Item] [name=body]').input_value()=='還沒存的字','keep editing keeps the typed text')
            act('r18ItemBack','notes');toast_has('還有未儲存的修改');ok(M.locator('form[data-form=r18Item]').count()==1,'back to the list warns once about unsaved text')
            act('r18ItemBack','notes');ok(rows('notes').count()==1 and item('notes','假資料：驅蟲藥')['body']=='ABC Keyword 放在冰箱門邊','a second press discards the unsaved text and keeps the saved note')
            edit('notes','假資料：驅蟲藥');M.locator('.close').click();ok(page.locator('.modal').count()==0,'an untouched edit form closes at once')
            tool('r18Notes')
            shot('notes')

            # 2. Wishlist (TWD for pet A).
            tool('r18Wish');ok('願望清單還是空的' in M.locator('[data-r18-wish-sum]').inner_text(),'wishlist starts empty')
            add('wish','假資料飲水機');ok(rows('wish').count()==1 and M.locator('form[data-r18-add=wish]').count()==1,'wishlist item is added and the list stays open')
            add('wish','假資料飲水機');ok('已經有' in ferr(),'duplicate wishlist item is refused')
            ref=edit('wish','假資料飲水機');ok('NT$' in M.inner_text() and 'US$' not in M.inner_text(),'pet A price label is NT$')
            for bad,msg in [('abc','整數'),('12.5','整數'),('0','1～9,999,999')]:
                fill('price',bad);save();ok(msg in ferr(),f'wishlist price {bad} is refused')
            fill('price','1,200');fill('shop','假資料寵物店');fill('bought',plus(1));save();ok(blocked('bought') and item('wish','假資料飲水機')['price'] is None,'a future bought date is blocked by the date field and nothing is saved')
            M.locator('button[data-r18-clear-date]').click()
            ok(M.locator('[name=bought]').evaluate("e=>e.value===''&&e.validity.valid") and M.locator('[name=shop]').input_value()=='假資料寵物店','clear date resets validation and preserves the unsaved note')
            quick_today=M.locator('[name=bought] + [data-r29-quick=date] [data-r29-day="0"]')
            if quick_today.count():
                quick_today.click()
                ok(M.locator('[name=bought]').input_value()==today,'today shortcut still reaches the date field after clearing it')
                M.locator('button[data-r18-clear-date]').click()
            save();toast_has('已儲存')
            ok(item('wish','假資料飲水機')['bought'] is None and item('wish','假資料飲水機')['shop']=='假資料寵物店','wishlist saves an empty purchase date and the edited note')
            ok('還沒買 1 項，預估合計 '+nt(120000) in M.locator('[data-r18-wish-sum]').inner_text(),'wishlist total uses NT$')
            add('wish','假資料新項圈');s=M.locator('[data-r18-wish-sum]').inner_text();ok('還沒買 2 項' in s and '其中 1 項沒填價格' in s,'unpriced items are counted separately')
            act('r18WishToggle',rid('wish','假資料飲水機'));ok(item('wish','假資料飲水機')['bought']==today and '還沒買 1 項' in M.locator('[data-r18-wish-sum]').inner_text() and M.locator('[data-r18-bought] summary').inner_text().strip()=='已買到（1）' and rows('wish').count()==2,'ticking marks the item bought today and folds it under Bought')
            M.locator('[data-r18-bought] summary').click();ok('買到：'+today in M.locator('[data-r18-bought] [data-r18-row=wish]').inner_text(),'the folded list shows the bought date')
            edit('wish','假資料飲水機');M.locator('button[data-r18-clear-date]').click();save();toast_has('已儲存')
            ok(item('wish','假資料飲水機')['bought'] is None,'clearing a previously saved purchase date moves the item back to the wishlist')
            act('r18WishToggle',rid('wish','假資料飲水機'))
            M.locator('[data-r18-bought] summary').click()
            act('r18WishToggle',rid('wish','假資料飲水機'));ok(item('wish','假資料飲水機')['bought'] is None,'ticking again clears bought')
            page.evaluate("close()");page.locator('[data-tab=fund]').first.click()
            ok(page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish] .cl-sub').inner_text().strip()=='2 項還沒買','pet A Fund page shows how many wishlist items are still to buy')
            page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish]').click();ok(rows('wish').count()==2,'the Fund tile opens the wishlist')
            # Pet B: separate list, USD.
            switch(B);tool('r18Wish');ok(rows('wish').count()==0 and '假資料飲水機' not in M.inner_text(),'pet B does not see pet A wishlist')
            add('wish','Fake fountain');edit('wish','Fake fountain');ok('US$' in M.inner_text() and 'NT$' not in M.inner_text(),'pet B price label is US$')
            fill('price','12.555');save();ok('最多 2 位小數' in ferr(),'USD price allows two decimals only')
            fill('price','12.5');save();ok(us(1250) in M.locator('[data-r18-wish-sum]').inner_text() and 'NT$' not in M.inner_text(),'pet B wishlist total uses US$')
            page.evaluate("close()");page.locator('[data-tab=fund]').first.click();ok(page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish] .cl-sub').inner_text().strip()=='1 項還沒買' and 'NT$' not in page.locator('#screen').inner_text(),'pet B Fund page shows only US$')
            switch(A)

            # 3. Likes and dislikes.
            tool('r18Likes');add('likes','');ok('請填寫內容' in ferr(),'a like needs text')
            cw=page.eval_on_selector_all('.modal form[data-r18-add=likes] .r17-chip','e=>e.map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.left),Math.round(r.right),Math.round(r.top)]})');fw=page.eval_on_selector('.modal form[data-r18-add=likes] .r17-chips','e=>Math.round(e.getBoundingClientRect().right)')
            ok(len(cw)==4 and cw[1][1]>=fw-1 and cw[3][1]>=fw-1 and cw[0][2]==cw[1][2] and cw[2][2]==cw[3][2] and abs((cw[0][1]-cw[0][0])-(cw[3][1]-cw[3][0]))<=1,'four choices sit two by two, equal width, no gap on the right')
            add('likes','假資料雞肉乾');ok(M.locator('[data-r18-like-group]').all_inner_texts()==['喜歡（1）'],'default group is Likes')
            pick('tag','不喜歡');add('likes','假資料吹風機')
            pick('tag','__custom');ok(M.locator('form[data-r18-add=likes] [name=tag_custom]').is_visible(),'custom group field appears')
            add('likes','假資料洗澡');ok('請填寫分類' in ferr(),'custom group cannot be empty')
            M.locator('form[data-r18-add=likes] [name=tag_custom]').fill('只在外面才怕');add('likes','假資料洗澡')
            ok(M.locator('[data-r18-like-group]').all_inner_texts()==['喜歡（1）','不喜歡（1）','只在外面才怕（1）'],'likes are grouped by the owner’s own groups')
            ref=edit('likes','假資料洗澡');ok(M.locator('form[data-form=r18Item] [name=tag_custom]').input_value()=='只在外面才怕' and M.locator('input[name=tag][value=__custom]').is_checked(),'edit form keeps the custom group')
            pick('tag','害怕');save();ok(item('likes','假資料洗澡')['tag']=='害怕','group can be changed')
            act('r18LikesCopy');ok(clip()=='假資料麻糬 的喜好\n喜歡：假資料雞肉乾\n不喜歡：假資料吹風機\n害怕：假資料洗澡','likes copy text is grouped')
            ref=edit('likes','假資料吹風機');act('r18ItemDelAsk',ref);act('r18ItemBack','likes');ok(len(data('likes'))==3,'leaving after the first delete press keeps the item')
            ref=edit('likes','假資料吹風機');ok(M.locator('[data-action=r18ItemDelNow]').count()==0,'the delete question does not stay armed');act('r18ItemDelAsk',ref);act('r18ItemDelNow',ref);ok(len(data('likes'))==2,'likes item deleted after two presses')
            shot('likes')

            # 4. Size card.
            tool('r18Sizes');f=M.locator('form[data-r18-add=sizes]')
            cw=page.eval_on_selector_all('.modal form[data-r18-add=sizes] .r17-chips .r17-chip','e=>e.map(x=>Math.round(x.getBoundingClientRect().right))');fw=page.eval_on_selector('.modal form[data-r18-add=sizes] .r17-chips','e=>Math.round(e.getBoundingClientRect().right)')
            ok(len(cw)==5 and cw[2]>=fw-1 and cw[4]>=fw-1,'five choices fill both rows to the right edge')
            for bad,msg in [('','請填數字'),('0','0.1～300'),('abc','請填數字'),('32.55','請填數字'),('301','0.1～300')]:
                f.locator('[name=value]').fill(bad);f.locator('button[type=submit]').click();ok(msg in ferr(),f'size {bad!r} is refused')
            f.locator('[name=value]').fill('32.5');f.locator('button[type=submit]').click()
            row=rows('sizes').inner_text();ok('頸圍 32.5 公分' in row and '約 12.8 英吋' in row and today in row,'neck size saved with its inch conversion')
            M.locator('form[data-r18-add=sizes] [name=value]').fill('33');M.locator('form[data-r18-add=sizes] button[type=submit]').click();toast_has('已更新')
            ok(rows('sizes').count()==1 and '頸圍 33 公分' in rows('sizes').inner_text(),'measuring the same part again updates it')
            pick('part','胸圍');pick('unit','in');M.locator('form[data-r18-add=sizes] [name=value]').fill('20');M.locator('form[data-r18-add=sizes] button[type=submit]').click()
            ok('胸圍 20 英吋' in rows('sizes').nth(1).inner_text() and '約 50.8 公分' in rows('sizes').nth(1).inner_text(),'inch entry converts to cm')
            pick('part','__custom');M.locator('form[data-r18-add=sizes] [name=part_custom]').fill('假資料腳長');M.locator('form[data-r18-add=sizes] [name=value]').fill('8');M.locator('form[data-r18-add=sizes] button[type=submit]').click();ok(rows('sizes').count()==3,'custom part is added')
            edit('sizes','假資料腳長');fill('on',plus(1));save();ok(blocked('on'),'future measuring date is blocked by the date field')
            ok(M.locator('button[data-r18-clear-date]').count()==0,'required measuring date has no clear shortcut')
            fill('on',plus(-3));fill('value','8.5');save();ok(item('sizes','假資料腳長')=={'id':rid('sizes','假資料腳長'),'part':'假資料腳長','v':8.5,'unit':'cm','on':plus(-3),'pv':8,'pu':'cm'},'size edit saves value, date and the previous value')
            act('r18SizesCopy');c=clip();ok(c.startswith('假資料麻糬 的尺寸：頸圍 33 公分（約 13 英吋）') and '胸圍 20 英吋（約 50.8 公分）' in c,'size copy text')
            shot('sizes')

            # 5. Where things are.
            tool('r18Places');add('places','假資料疫苗本');ok(M.locator('form[data-form=r18Item] [name=where]').count()==1,'adding an item opens the place field')
            fill('where','書櫃第二層');save();ok('假資料疫苗本' in rows('places').inner_text() and '書櫃第二層' in rows('places').inner_text(),'item and place are listed')
            add('places','假資料外出籠');act('r18ItemBack','places');ok('（還沒填放在哪裡）' in rows('places').nth(1).inner_text(),'an item without a place says so')

            # 6. Playmates.
            tool('r18Pals');add('pals','假資料布丁');ok('還沒記過見面' in rows('pals').inner_text(),'new playmate has no meet-ups')
            p=rid('pals','假資料布丁');act('r18PalMet',p);ok(item('pals','假資料布丁')['count']==1 and item('pals','假資料布丁')['last']==today,'met today is logged once')
            ok(M.locator(f'[data-action=r18PalMet][data-id="{p}"]').is_disabled() and '今天已記 ✓' in rows('pals').inner_text(),'met-today button is disabled for the rest of the day')
            edit('pals','假資料布丁');fill('count','abc');save();ok('見面次數請填數字' in ferr(),'times met must be a number')
            fill('count','3');fill('owner','假資料王小姐');fill('last',plus(1));save();ok(blocked('last') and item('pals','假資料布丁')['count']==1,'future meet date is blocked by the date field')
            M.locator('button[data-r18-clear-date]').click();save();toast_has('已儲存')
            ok(item('pals','假資料布丁')['last'] is None and item('pals','假資料布丁')['count']==3,'optional meet date clears without losing the count')
            edit('pals','假資料布丁')
            fill('last',plus(-1));save();row=rows('pals').inner_text();ok('假資料布丁（假資料王小姐）' in row and '見面 3 次' in row and '昨天' in row,'playmate card shows owner, count and last meet')
            act('r18PalMet',p);ok(item('pals','假資料布丁')['count']==4,'met today adds one after an earlier day')

            # 7. New experiences (starter list keeps stable ids).
            tool('r18Exps');ok(rows('exps').count()==12 and '已經歷 0／12' in M.locator('[data-r18-exp-count]').inner_text(),'twelve starter experiences')
            act('r18ExpTick','dexps0');ok('已經歷 1／12' in M.locator('[data-r18-exp-count]').inner_text() and data('exps')[0]['on']==today,'first tap records today')
            act('r18ExpTick','dexps1');ok('已經歷 2／12' in M.locator('[data-r18-exp-count]').inner_text(),'a second starter row still responds after the list is saved')
            act('r18ExpTick','dexps0');ok(M.locator('form[data-form=r18Item]').count()==1,'tapping a done experience opens its editor instead of clearing it')
            pick('feel','緊張');save();ok(today+' · 緊張' in rows('exps').first.inner_text(),'reaction is shown with the date')
            act('r18ItemEdit','exps:dexps2');pick('feel','自在');save();ok('請先填第一次經歷的日期' in ferr(),'a reaction needs a date')
            fill('on',plus(-10));save();ok('已經歷 3／12' in M.locator('[data-r18-exp-count]').inner_text(),'date can be filled in by hand')
            act('r18ItemEdit','exps:dexps2');M.locator('button[data-r18-clear-date]').click();save()
            ok('請先填第一次經歷的日期' in ferr() and data('exps')[2]['on']==plus(-10),'clearing the date still requires removing a reaction before saving')
            fill('on',plus(-10));save()
            act('r18ItemEdit','exps:dexps1');pick('feel','__custom');fill('feel_custom','先躲起來後來好奇');save();ok('先躲起來後來好奇' in rows('exps').nth(1).inner_text(),'custom reaction is saved')
            add('exps','假資料搭高鐵');ok(rows('exps').count()==13,'own experience is added')
            shot('exps')

            # 8. Play picker.
            tool('r18Ideas');ok(rows('ideas').count()==6 and M.locator('[data-r18-pick]').count()==0,'six starter ideas, nothing drawn yet')
            page.evaluate("window.__rand=Math.random;Math.random=()=>0");act('r18IdeaPick');ok(M.locator('[data-r18-pick]').inner_text()=='抽到：丟球','draw picks an idea')
            act('r18IdeaPick');ok(M.locator('[data-r18-pick]').inner_text()=='抽到：拔河','drawing again never repeats the last idea')
            page.evaluate("Math.random=()=>0.999");act('r18IdeaPick');ok(M.locator('[data-r18-pick]').inner_text()=='抽到：紙箱探險','draw covers the end of the list')
            page.evaluate("Math.random=window.__rand")
            act('r18IdeaPlayed');toast_has('已記下今天玩了');ok(item('ideas','紙箱探險')['count']==1 and M.locator('[data-action=r18IdeaPlayed]').is_disabled(),'played today is logged once')
            ok('玩過 1 次' in rows('ideas').nth(5).inner_text(),'idea row shows the count')
            add('ideas','假資料吹泡泡');ok(rows('ideas').count()==7,'own idea is added')
            ref=edit('ideas','假資料吹泡泡');fill('count','abc');save();ok('玩過幾次請填數字' in ferr(),'times played must be a number')
            act('r18ItemDelAsk',ref);act('r18ItemDelNow',ref);ok(rows('ideas').count()==6,'idea deleted after two presses')

            # 9. The cleaning log was removed (owner 2026-11-17): data left by the earlier version is ignored and dropped on the next save.
            page.evaluate("(()=>{const k=R18_PREFIX+r17Scope(),d=JSON.parse(localStorage.getItem(k));d.pets[currentPet().id].clean=[{id:'c1',name:'水碗',every:3,last:'2026-11-01',home:true}];localStorage.setItem(k,JSON.stringify(d));render()})()")
            page.evaluate("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r18-due]').count()==0 and 'clean' not in state('r18PetView(currentPet())') and '該清了' not in page.locator('#screen').inner_text(),'old cleaning data shows nowhere')
            tool('r18Ideas');add('ideas','假資料暫存點子');r=edit('ideas','假資料暫存點子');act('r18ItemDelAsk',r);act('r18ItemDelNow',r);ok('clean' not in state("JSON.parse(localStorage.getItem(R18_PREFIX+r17Scope())).pets[currentPet().id]"),'old cleaning data is dropped on the next save')
            
            # 10. Care timer (fake clock).
            tool('r18Timer');clock=M.locator('[data-r18-clock]');go=M.locator('[data-r18-timer-go]');label=M.locator('[data-r18-timer-label]')
            ok(M.locator('[data-action=r18TimerSet]').count()==3 and clock.inner_text()=='02:00' and label.inner_text()=='刷牙：共 2 分鐘' and go.inner_text()=='▶ 開始','timer starts on the first preset')
            act('r18TimerToggle');page.clock.fast_forward(61500);page.wait_for_function("document.querySelector('[data-r18-clock]').textContent==='00:59'");ok(go.inner_text()=='⏸ 暫停','timer counts down')
            act('r18TimerToggle');ok(go.inner_text()=='▶ 繼續','timer pauses');page.clock.fast_forward(30000);ok(clock.inner_text()=='00:59','a paused timer does not move')
            act('r18TimerToggle');act('r18TimerSet','1');toast_has('正在計時');ok(clock.inner_text()!='05:00','length cannot change while running')
            add('timers','假資料計時中',min='3');ok('正在計時' in ferr() and data('timers')==[] and clock.inner_text()!='02:00','a running countdown is not reset by adding a saved timer')
            M.locator('form[data-r18-add=timers] [name=text]').fill('');M.locator('form[data-r18-add=timers] [name=min]').fill('')
            page.clock.fast_forward(60000);page.wait_for_function("document.querySelector('[data-r18-clock]').textContent==='00:00'");toast_has('時間到：刷牙')
            ok(label.inner_text()=='刷牙：完成 ✅（今天第 1 次）' and go.inner_text()=='🔁 再來一次' and go.is_enabled(),'timer finishes, says so and counts today’s runs')
            act('r18TimerReset');ok(clock.inner_text()=='02:00' and go.is_enabled(),'reset restores the length')
            act('r18TimerSet','1');ok(clock.inner_text()=='05:00' and label.inner_text()=='梳毛：共 5 分鐘' and M.locator('[data-action=r18TimerSet].on').count()==1,'another preset loads')
            tc=M.locator('form[data-form=r18TimerCustom]')
            for bad,msg in [('0','1～120'),('121','1～120'),('abc','請填數字')]:
                tc.locator('[name=min]').fill(bad);tc.locator('button[type=submit]').click();toast_has(msg);ok(clock.inner_text()=='05:00' and tc.locator('[data-form-error]').count()==0,f'custom minutes {bad} is refused in place')
            tc.locator('[name=min]').fill('1');tc.locator('button[type=submit]').click();ok(clock.inner_text()=='01:00' and label.inner_text()=='自訂：共 1 分鐘' and M.locator('[data-action=r18TimerSet].on').count()==0,'custom minutes load')
            add('timers','假資料擦腳');ok('分鐘數請填數字' in ferr(),'a saved timer needs minutes')
            add('timers','假資料擦腳',min='4');ok(M.locator('[data-action=r18TimerSet]').count()==4 and '4 分鐘' in rows('timers').inner_text(),'own timer is saved and offered as a preset')
            act('r18TimerSet','3');ok(M.locator('[data-r18-clock]').inner_text()=='04:00','own preset loads')
            pw4=page.eval_on_selector_all('.modal .r18-presets button','e=>e.map(x=>[Math.round(x.getBoundingClientRect().left),Math.round(x.getBoundingClientRect().right)])');box=page.eval_on_selector('.modal .r18-presets','e=>[Math.round(e.getBoundingClientRect().left),Math.round(e.getBoundingClientRect().right)]')
            ok(len(pw4)==4 and pw4[1][1]>=box[1]-1 and pw4[3][1]>=box[1]-1 and abs((pw4[0][1]-pw4[0][0])-(pw4[3][1]-pw4[3][0]))<=1,'four presets sit two by two, equal width, with no gap on the right')
            ref=edit('timers','假資料擦腳');fill('min','121');save();ok('1～120' in ferr(),'saved timer minutes are limited')
            fill('min','6');save();ok('6 分鐘' in rows('timers').inner_text(),'saved timer is edited')
            shot('timer')

            # 11. Cost per day (TWD for pet A).
            tool('r18Costs');f=M.locator('form[data-r18-add=costs]');out=M.locator('[data-r18-cost-out]')
            f.locator('[name=text]').fill('假資料飼料甲');f.locator('[name=price]').fill('800');f.locator('[name=days]').fill('60')
            ok(out.inner_text()=='每天約 NT$13.3，30 天約 '+nt(40000),'live result divides price by days')
            f.locator('[name=price]').fill('12.5');ok('整數' in out.inner_text(),'live result explains a bad TWD price')
            f.locator('[name=price]').fill('800');f.locator('[name=days]').fill('0');ok('1～3650' in out.inner_text(),'live result explains bad days')
            f.locator('button[type=submit]').click();ok('1～3650' in ferr() and data('costs')==[],'bad days are not saved')
            M.locator('form[data-r18-add=costs] [name=days]').fill('60');M.locator('form[data-r18-add=costs] button[type=submit]').click()
            row=rows('costs').inner_text();ok('假資料飼料甲：每天約 NT$13.3' in row and nt(80000)+' ÷ 60 天 · 30 天約 '+nt(40000) in row,'saved sum shows the working')
            add('costs','假資料飼料乙',price='1200',days='60');add('costs','假資料飼料丙',price='300',days='30')
            ok([x.split('：')[0] for x in M.locator('[data-r18-row=costs] strong').all_inner_texts()]==['假資料飼料丙','假資料飼料甲','假資料飼料乙'],'saved sums are ordered by cost per day')
            add('costs','假資料飼料丁',price='',days='5');ok('價格請填整數' in ferr(),'price is required')
            edit('costs','假資料飼料乙');fill('days','abc');save();ok('用了幾天請填數字' in ferr(),'edited days must be a number')
            fill('days','120');save();ok('假資料飼料乙：每天約 NT$10' in M.inner_text(),'edited sum is recalculated')
            ok('US$' not in M.inner_text(),'pet A sums never show US$')
            shot('costs')
            switch(B);tool('r18Costs');ok('還沒有存任何試算' in M.inner_text() and '假資料飼料' not in M.inner_text() and 'US$' in M.inner_text(),'pet B has its own empty list in US$')
            f=M.locator('form[data-r18-add=costs]');f.locator('[name=text]').fill('Fake food B');f.locator('[name=price]').fill('25.50');f.locator('[name=days]').fill('30')
            ok('US$0.85' in M.locator('[data-r18-cost-out]').inner_text(),'USD live result keeps cents');f.locator('button[type=submit]').click()
            ok('Fake food B：每天約 US$0.85' in rows('costs').inner_text() and 'NT$' not in M.inner_text(),'pet B sums use US$ only')
            switch(A)

            # 12. Unit converter.
            tool('r18Units');kw=page.eval_on_selector_all('.modal .r18-kinds button','e=>e.map(x=>Math.round(x.getBoundingClientRect().width))')
            ok(len(kw)==5 and max(kw)-min(kw)<=1,'five equal unit buttons')
            v=M.locator('form[data-form=r18Units] [name=value]');out=M.locator('[data-r18-unit-out]')
            v.fill('1');ok(out.inner_text()=='1 公斤 = 2.2 磅','kg to lb')
            pick('dir','b');ok(out.inner_text()=='1 磅 = 0.45 公斤','changing direction recalculates')
            for bad,msg in [('-1','不能是負數'),('abc','請填數字'),('100001','太大'),('1.2345','最多 3 位小數')]:
                v.fill(bad);ok(msg in out.inner_text(),f'unit value {bad} is explained')
            act('r18UnitCopy');toast_has('還沒有可以複製的結果')
            v.fill('');M.locator('form[data-form=r18Units] button[type=submit]').click();toast_has('請先填要換算的數字');ok(M.locator('[data-form-error]').count()==0,'converter errors are not shown as a failed save')
            for kind,direction,value,expect in [('length','a','2.54','2.54 公分 = 1 英吋'),('temp','a','38.5','38.5 °C = 101.3 °F'),('temp','a','-40','-40 °C = -40 °F'),('temp','b','212','212 °F = 100 °C'),('volume','a','100','100 毫升 = 3.38 液量盎司'),('distance','a','5','5 公里 = 3.11 英里')]:
                act('r18UnitKind',kind);pick('dir',direction);M.locator('form[data-form=r18Units] [name=value]').fill(value);ok(M.locator('[data-r18-unit-out]').inner_text()==expect,f'{kind} {value} converts')
            act('r18UnitCopy');ok(clip()=='5 公里 = 3.11 英里','result can be copied')

            # 13. Date calculator.
            tool('r18Days');fb=M.locator('form[data-form=r18Between]');bo=M.locator('[data-r18-between-out]')
            ok(bo.is_hidden(),'no result before calculating')
            fb.locator('[name=from]').fill('2026-01-01');fb.locator('[name=to]').fill('2026-03-01');fb.locator('button[type=submit]').click();ok(bo.inner_text()=='2026-01-01 到 2026-03-01 相差 59 天（8 週又 3 天）','days between two dates')
            fb.locator('[name=from]').fill('2026-03-01');fb.locator('[name=to]').fill('2026-01-01');fb.locator('button[type=submit]').click();ok('相差 59 天' in bo.inner_text(),'order of dates does not matter')
            fb.locator('[name=to]').fill('2026-03-01');fb.locator('button[type=submit]').click();ok(bo.inner_text()=='2026-03-01 到 2026-03-01 相差 0 天','same day is zero')
            fb.locator('[name=from]').fill('');fb.locator('button[type=submit]').click();ok('開始日不正確' in bo.inner_text() and M.locator('[data-form-error]').count()==0,'missing date is explained in place')
            fb.locator('[name=from]').fill('2026-03-01')
            end_date=fb.locator('[name=to]')
            end_date.fill('')
            fb.locator('button[type=submit]').click()
            ok('結束日不正確' in bo.inner_text() and M.locator('[data-form-error]').count()==0,'missing end date replaces the previous result')
            end_date.fill('2026-03-01')
            fb.locator('button[type=submit]').click()
            ok(bo.inner_text()=='2026-03-01 到 2026-03-01 相差 0 天','correcting the date restores the calculation')
            fs=M.locator('form[data-form=r18Shift]');so=M.locator('[data-r18-shift-out]')
            def shift(base,n,unit,direction):
                fs.locator('[name=base]').fill(base);fs.locator('[name=n]').fill(n);pick('unit',unit);pick('dir',direction);fs.locator('button[type=submit]').click();return so.inner_text()
            ok(shift('2026-11-17','14','d','after')=='2026-11-17 的 14 天之後是 2026-12-01（星期二）','days after a date')
            fs.locator('[name=base]').fill('')
            fs.locator('button[type=submit]').click()
            ok('起算日不正確' in so.inner_text() and M.locator('[data-form-error]').count()==0,'clearing the starting date replaces the previous result')
            ok(shift('2026-11-17','2','w','after')=='2026-11-17 的 2 週之後是 2026-12-01（星期二）','weeks after a date')
            ok(shift('2026-01-31','1','m','after')=='2026-01-31 的 1 個月之後是 2026-02-28（星期六）','month end is clamped')
            ok(shift('2026-03-31','1','m','before')=='2026-03-31 的 1 個月之前是 2026-02-28（星期六）','months before a date')
            ok(shift('2026-01-15','13','m','before')=='2026-01-15 的 13 個月之前是 2024-12-15（星期日）','months before across years')
            for bad,msg in [('0','1～3650'),('3651','1～3650'),('abc','請填數字'),('','請填數字')]:
                ok(msg in shift('2026-11-17',bad,'d','after'),f'date number {bad!r} is explained')
            ok('超出可計算的範圍' in shift('2100-12-01','3650','d','after'),'out-of-range result is refused')
            shot('days')

            # 14. Search across the notebook and the round-17 lists.
            page.evaluate("close()");page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator('.modal .r17-tile[data-action=r17Pins]').click()
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料不能吃雞肉');M.locator('form[data-form=r17Add] button[type=submit]').click()
            tool('r18Search');q=M.locator('form[data-form=r18Search] [name=q]');res=M.locator('[data-r18-results]')
            q.fill('假資料');t1=res.inner_text();n=int(re.search(r'找到 (\d+) 筆',t1).group(1))
            ok(n>=14 and M.locator('[data-r18-hit]').count()==n and all(x in t1 for x in ['📝 記事本','🎁 願望清單','💗 喜好清單','📏 尺寸小卡','📍 東西放哪','🐾 玩伴名單','🌈 新體驗','🧮 每日花費','⏲️ 照護計時','📌 釘選備忘']),'search covers every list')
            q.fill('雞肉');ok(M.locator('[data-r18-hit] strong').all_inner_texts()==['假資料雞肉乾','假資料不能吃雞肉'],'search finds notebook and toolbox items')
            q.fill('abc keyword');ok(M.locator('[data-r18-hit]').count()==1 and 'ABC Keyword 放在冰箱門邊' in res.inner_text(),'search ignores letter case and shows the matching text')
            q.fill('找不到的字zzz');ok('找不到「找不到的字zzz」' in res.inner_text(),'no match is stated')
            q.fill('');M.locator('form[data-form=r18Search] button[type=submit]').click();toast_has('請先輸入想找的字')
            q.fill('書櫃');ok('書櫃第二層' in res.inner_text(),'search reaches the place text');M.locator('[data-r18-hit] button').click();ok(M.locator('form[data-form=r18Item] [name=where]').input_value()=='書櫃第二層','a result opens that item')
            tool('r18Search');M.locator('form[data-form=r18Search] [name=q]').fill('不能吃');M.locator('[data-r18-hit] button').click();ok(M.locator('form[data-form=r17Add]').count()==1 and '假資料不能吃雞肉' in M.inner_text(),'a toolbox result opens the toolbox list')
            switch(B);tool('r18Search');M.locator('form[data-form=r18Search] [name=q]').fill('假資料');ok('找不到' in M.locator('[data-r18-results]').inner_text(),'pet B search does not reach pet A data')
            M.locator('form[data-form=r18Search] [name=q]').fill('fake');ok(M.locator('[data-r18-hit] strong').all_inner_texts()==['Fake fountain','Fake food B'],'pet B search finds its own items')
            switch(A)

            # 15. Export / import: one file for the toolbox lists and these lists (owner 2026-11-17: the two exports are merged).
            tool('r18Port');pc=M.locator('[data-r18-port-count]').inner_text();ok('聯絡人 0 筆' in pc and '2 隻毛孩' in pc,'export counts contacts and both pets')
            act('r18Export');link=M.locator('[data-r18-download]')
            ok(link.get_attribute('href').startswith('blob:') and re.fullmatch(r'pawdays-toolbox-\d{8}\.json',link.get_attribute('download')),'a real download link is offered')
            exported=page.evaluate("async()=>JSON.parse(await (await fetch(document.querySelector('[data-r18-download]').href)).text())")
            ok(exported['schema']=='pawdays-toolbox' and exported['version']==2 and exported['notebook'][A]['name']=='假資料麻糬' and exported['notebook'][A]['notes'][0]['title']=='假資料：驅蟲藥' and exported['notebook'][B]['wish'][0]=={'id':exported['notebook'][B]['wish'][0]['id'],'name':'Fake fountain','price':1250,'shop':'','bought':None} and exported['pets'][A]['pins'][0]['text']=='假資料不能吃雞肉' and 'clean' not in exported['notebook'][A],'one export file holds both pets’ lists and the toolbox lists, with no cleaning data')
            bad=t/'bad.json';bad.write_text('not json');M.locator('[data-r18-import]').set_input_files(str(bad));toast_has('讀不懂')
            wrong=t/'wrong.json';wrong.write_text(json.dumps({'schema':'other','version':1,'pets':{}}));M.locator('[data-r18-import]').set_input_files(str(wrong));toast_has('不是 PawDays 清單匯出檔')
            BOTH="JSON.stringify([r17Read(),r18Read()])";before=state(BOTH)
            page.evaluate("localStorage.removeItem(R18_PREFIX+r17Scope());localStorage.removeItem(R17_PREFIX+r17Scope());render()")
            extra=json.loads(json.dumps(exported));extra['notebook']['moved-id']=extra['notebook'].pop(B);extra['notebook']['zz-unknown']={'name':'不存在的毛孩','notes':[{'title':'x'}]}
            extra['notebook'][A]['costs'].append({'id':'bad1','name':'壞資料','price':500,'days':0});extra['notebook'][A]['wish'].append({'id':'bad2','name':'','price':100});extra['notebook'][A]['clean']=[{'id':'c','name':'水碗'}]
            good=t/'good.json';good.write_text(json.dumps(extra));tool('r18Port');ok('0 隻毛孩' in M.locator('[data-r18-port-count]').inner_text(),'the device lists are empty before importing')
            M.locator('[data-r18-import]').set_input_files(str(good));page.wait_for_selector('.modal [data-action=r18ImportAsk]')
            pv=M.locator('[data-r18-import-preview]').inner_text();ok('聯絡人 0 筆' in pv and '假資料麻糬' in pv and '假資料可樂' in pv and '略過 1 隻' in pv,'preview names matching pets (by id or by name) and counts the skipped one')
            ok(state(BOTH)==state("JSON.stringify([r17Clean(null),r18Clean(null)])"),'nothing is imported before confirming')
            act('r18ImportAsk');ok(M.locator('[data-r18-confirm]').count()==1 and state("localStorage.getItem(R18_PREFIX+r17Scope())") is None and state("localStorage.getItem(R17_PREFIX+r17Scope())") is None,'first import press only asks')
            act('r18ImportNow');toast_has('已匯入清單資料');ok(state(BOTH)==before,'import restores exactly what was exported (toolbox and notebook lists) and drops invalid rows')
            # A notebook-only export made before the merge (version 1) still imports, and leaves contacts and toolbox lists alone.
            page.evaluate("localStorage.removeItem(R18_PREFIX+r17Scope());render()")
            legacy=t/'legacy.json';legacy.write_text(json.dumps({'schema':'pawdays-notebook','version':1,'pets':exported['notebook']}));tool('r18Port');M.locator('[data-r18-import]').set_input_files(str(legacy));page.wait_for_selector('.modal [data-action=r18ImportAsk]')
            ok('不含聯絡人' in M.locator('[data-r18-import-preview]').inner_text(),'an old notebook export is recognised as having no contacts');act('r18ImportAsk');act('r18ImportNow');ok(state(BOTH)==before,'an old notebook-only export still imports')
            only=t/'none.json';only.write_text(json.dumps({'schema':'pawdays-notebook','version':1,'pets':{'zz':{'name':'沒有這隻','notes':[{'title':'x'}]}}}));M.locator('[data-r18-import]').set_input_files(str(only));page.wait_for_function("document.querySelector('[data-r18-import-preview]').textContent.includes('略過 1 隻')")
            ok(M.locator('[data-action=r18ImportAsk]').count()==0,'a file with no matching pet offers nothing to import')

            # Reload keeps everything; storage key is scoped to this guest profile.
            page.reload();page.wait_for_function("meta.state.pets.length===2")
            page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}")
            ok(state(BOTH)==before and page.locator('#screen [data-action=r17Tools]').count()==1,'device lists and the toolbox button are back after a reload')
            ok(state("Object.keys(localStorage).filter(k=>k.startsWith('pawdays-r18:')).length")==1 and state("localStorage.getItem('pawdays-r18:'+JSON.stringify(['guest',null]))!==null"),'one scoped storage key')

            # Switching pets: the five pages keep each pet's records and currency apart.
            A_MARKS=['假資料：麻糬今天玩球','假資料：麻糬健康備註','假資料麻糬存入','假資料麻糬飼料','假資料飲水機','假資料不能吃雞肉']
            switch(B)
            for tab in ['home','diary','health','walk','fund']:
                pd_nav(page,tab);txt=page.locator('#screen').inner_text()
                ok(not any(m in txt for m in A_MARKS),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in txt and 'NT$' not in txt and 'fake kola deposit' in txt and page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish] .cl-sub').inner_text().strip()=='1 項還沒買','pet B Fund shows only USD, its own deposit and its own wishlist count')
            switch(A)
            seen={}
            for tab in ['home','diary','health','walk','fund']:
                pd_nav(page,tab);seen[tab]=page.locator('#screen').inner_text()
                ok('fake kola deposit' not in seen[tab] and 'Fake fountain' not in seen[tab],f'pet A {tab} page shows nothing of pet B')
            ok('假資料：麻糬今天玩球' in seen['diary'] and '假資料：麻糬健康備註' in seen['health'] and '假資料麻糬存入' in seen['fund'],'pet A records are still on their own pages')
            ok('NT$' in seen['fund'] and 'US$' not in seen['fund'] and page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish] .cl-sub').inner_text().strip()=='2 項還沒買','pet A Fund shows only TWD and its own wishlist count')
            ok(state("meta.state.fund_transactions.length")==3 and state("meta.state.health_records.length")==1 and state("meta.state.diary_entries.length")==1,'the notebook wrote no records of its own')

            # English interface: a pet with English data shows no Chinese in any sheet.
            cjk=re.compile(r'[㐀-鿿]')
            page.evaluate("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale')
            page.wait_for_function("isEnglishUI()");page.evaluate("close()")
            # The free preview allows two pets, so pet B is renamed (normal edit form) instead of adding a third.
            page.evaluate(f"handleAction('editPet',{json.dumps(B)})");M.locator('[name=name]').fill('Fake Kola');submit('petEdit');page.wait_for_function("meta.state.pets.some(p=>p.name==='Fake Kola')");switch(B)
            page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();ok(not cjk.search(M.inner_text()) and M.locator('.r17-tile').count()==len(BOX)+1,'English toolbox has no Chinese');page.evaluate("close()")
            for tab,want in PAGES:
                pd_nav(page,tab);ptxt=page.locator('#screen [data-r18-panel]').inner_text();ok(not cjk.search(ptxt),f'English {tab} tool panel has no Chinese: {ptxt[:40]}')
            for a in TOOLS:
                tool(a);body=M.inner_text()
                ok(not cjk.search(body),f'English {a} sheet has no Chinese: '+''.join(cjk.findall(body))[:20])
                ok(fits(),f'English {a} sheet has no sideways scroll')
            tool('r18Wish');edit('wish','Fake fountain');fill('price','abc');save();ok('must be a number' in ferr() and not cjk.search(M.inner_text()),'English validation message and edit form')
            tool('r18Sizes');pick('unit','in');M.locator('form[data-r18-add=sizes] [name=value]').fill('12');M.locator('form[data-r18-add=sizes] button[type=submit]').click()
            ok('Neck 12 in' in rows('sizes').inner_text() and 'about 30.5 cm' in rows('sizes').inner_text(),'English size card')
            tool('r18Exps');act('r18ExpTick','dexps0');ok(data('exps')[0]['name']=='Vacuum cleaner noise' and '1 of 12 experienced' in M.inner_text(),'English starter list is saved in English')
            tool('r18Costs');ok('Fake food B: about US$0.85 a day' in rows('costs').inner_text(),'English cost line')
            tool('r18Units');M.locator('form[data-form=r18Units] [name=value]').fill('1');ok(M.locator('[data-r18-unit-out]').inner_text()=='1 kg = 2.2 lb','English converter')
            tool('r18Days');fs=M.locator('form[data-form=r18Shift]');so=M.locator('[data-r18-shift-out]')
            ok(shift('2026-11-17','14','d','after')=='14 days after 2026-11-17 is 2026-12-01 (Tuesday)' and shift('2026-11-17','1','w','before')=='1 week before 2026-11-17 is 2026-11-10 (Tuesday)','English date results with plurals')
            fb=M.locator('form[data-form=r18Between]');fb.locator('[name=from]').fill('2026-01-01');fb.locator('[name=to]').fill('2026-01-02');fb.locator('button[type=submit]').click();ok(M.locator('[data-r18-between-out]').inner_text()=='1 day between 2026-01-01 and 2026-01-02','English singular day')
            tool('r18Timer');ok(M.locator('[data-r18-timer-label]').inner_text()=='Brushing: 2 min in total' and M.locator('[data-r18-timer-go]').inner_text()=='▶ Start','English timer')
            tool('r18Search');M.locator('form[data-form=r18Search] [name=q]').fill('fake');ok('Found 2' in M.locator('[data-r18-results]').inner_text() and '🎁 Wishlist' in M.locator('[data-r18-results]').inner_text(),'English search')
            page.evaluate("close()");page.locator('[data-tab=fund]').first.click();ok(page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish]').inner_text().split()==['🎁','Wishlist','1','to','buy'] or 'Wishlist' in page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish]').inner_text() and '1 to buy' in page.locator('#screen [data-r18-panel=fund] [data-action=r18Wish]').inner_text(),'English Fund tile')
            shot('english')
            # The owner's Chinese text is never machine-translated in English mode.
            switch(A);tool('r18Likes');ok(M.locator('[data-r18-like-group]').all_inner_texts()==['喜歡（1）','害怕（1）'] and '假資料雞肉乾' in M.inner_text(),'likes keep the owner’s Chinese groups and text in English mode')
            tool('r18Exps');ok('吸塵器的聲音' in rows('exps').first.inner_text() and 'Vacuum' not in M.inner_text() and '緊張' in rows('exps').first.inner_text(),'a list saved in Chinese stays Chinese in English mode')
            tool('r18Notes');ok('假資料：驅蟲藥' in rows('notes').inner_text() and 'ABC Keyword 放在冰箱門邊' in rows('notes').inner_text(),'notes keep the owner’s wording in English mode')

            # Dark appearance: every sheet and every edit form stays within 390px, controls are at least 44px tall, no −1/＋1 steppers.
            page.evaluate("close()");page.evaluate("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');page.evaluate("close()")
            SMALL="""()=>[...document.querySelectorAll('.modal button:not(.close),.modal a.button,.modal .r17-chip span,.modal input.input,.modal textarea.input')].filter(e=>e.offsetParent&&!e.closest('[hidden]')).map(e=>[e.dataset.action||e.name||e.textContent.trim().slice(0,12),Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"""
            def tidy(label):
                small=page.evaluate(SMALL);ok(small==[],f'dark {label}: controls under 44px: {small}')
                ok(fits(),f'dark {label} fits 390px')
                low=page.evaluate(CONTRAST);ok(low==[],f'dark {label}: selected controls are readable: {low}')
                ok(M.locator('[data-quick-for]').count()==0 and not re.search(r'[−-]1\s*[＋+]1',M.inner_text()),f'dark {label} has no stepper buttons')
            page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();shot('dark-toolbox');tidy('toolbox')
            for a in TOOLS:
                tool(a);tidy(a)
                if a in('r18Wish','r18Units','r18Exps','r18Notes'): shot('dark-'+a)
            for kind in KINDS+['timers']:
                first=state(f"r18List(r18PetView(currentPet()),'{kind}')[0].id");page.evaluate(f"handleAction('r18ItemEdit','{kind}:{first}')");tidy('edit '+kind)
                if kind in('wish','clean','exps'): shot('dark-edit-'+kind)
            page.evaluate("close()");page.locator('[data-tab=health]').first.click();page.locator('#screen [data-r18-panel] [data-action=r17Breath]').click()
            low=page.evaluate(CONTRAST);ok(low==[] and M.locator('.r17-seg:not([data-r26-switch]) .on').count()==1,f'dark round-17 breath sheet: selected controls are readable: {low}')
            page.evaluate("close()");page.locator('[data-tab=home]').first.click();ok(page.evaluate("document.documentElement.scrollWidth<=390"),'dark home fits 390px');
            if SHOTS: page.locator('#screen [data-r17-home]').screenshot(path=str(Path(SHOTS)/'dark-home-row.png'))
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-18 life notebook: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
