"""Claude round 25 (lost-pet search log, C-R25-F01..F15) — derived from round 24: (2026-11-18): owner 22:3x requests (pin reminders, 45 daily greetings, fund keyboard/confirm) and walking routes (C-R24-F01..F15).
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
_start='/* BEGIN GENERATED CLAUDE ROUND 25 — edit features/claude-round25.js */';_end='/* END GENERATED CLAUDE ROUND 25 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round25.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round25.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:2[6-9]|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:2[6-9]|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 24 */')<_app.index(_start),'the round-25 block must follow round 24 (only later Claude rounds may follow it)'
print('PASS claude round-25 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R25_SHOTS')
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
            page.goto(url)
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
              await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬在家'});render()}""",[A,B])
            def order_ok():
                return state("""(()=>{const bad=[];document.querySelectorAll('.modal button[type=submit]').forEach(s=>{[...s.parentElement.children].filter(b=>b.tagName==='BUTTON'&&b.type!=='submit'&&r21IsBack(b)).forEach(b=>{if(s.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)bad.push(s.textContent)})});return bad})()""")
            def sheet():
                state("close()");page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=emergencySheet]').first.click();page.locator('.modal [data-action=r25Sheet]').click();page.wait_for_selector('.modal [data-r25-sheet]')
            f=lambda form,n: M.locator(f'form[data-form={form}] [name={n}]')
            case=lambda: state("r25Open(currentPet())")
            ago=lambda h: state(f"(()=>{{const d=new Date(Date.now()-{h}*3600000);return localDate(d)+'T'+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}})()")
            # Entry from the existing emergency sheet, no case yet
            page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=emergencySheet]').first.click()
            ok(M.locator('[data-action=r25Sheet][data-r25-entry]').count()==1 and M.locator('[data-action=lostPoster]').count()==1,'entry sits next to the lost poster')
            sheet();ok(M.locator('[data-r25-none]').count()==1,'no open case yet')
            # F01 start a case; wrong inputs first
            act('r25Start');page.wait_for_selector('.modal form[data-form=r25Case]');ok(order_ok()==[],'case form: back left, save right')
            fut=state("addDays(localDate(),1)");state("document.querySelector('form[data-form=r25Case] [name=day]').removeAttribute('max')");f('r25Case','day').fill(fut);submit('r25Case');toast('不能是未來')
            lost=ago(50);f('r25Case','day').fill(lost[:10]);f('r25Case','time').fill(lost[11:])
            f('r25Case','last_area').fill('假資料河濱公園東側');f('r25Case','looks').fill('假資料紅色項圈、右耳有缺口');f('r25Case','contact_other').fill('假資料寵物美容店');submit('r25Case');toast('已開始協尋紀錄')
            c=case();ok(c['lost_at']==lost and c['last_area']=='假資料河濱公園東側' and c['contact_other']=='假資料寵物美容店','F01 case saved: '+json.dumps(c,ensure_ascii=False)[:160])
            ok(M.locator('[data-r25-elapsed]').inner_text().startswith('🆘 協尋中：已經 2 天 2 小時'),'F06 elapsed time: '+M.locator('[data-r25-elapsed]').inner_text())
            ok(M.locator('[data-action=r25Start]').count()==0,'only one open case at a time')
            # F02/F05 log: searched place, posters (count validated), call, online post
            def log(kind,hours,place='',note='',count=None,who=None):
                act('r25Add',kind);page.wait_for_selector('.modal form[data-form=r25Log]');at=ago(hours);f('r25Log','day').fill(at[:10]);f('r25Log','time').fill(at[11:])
                if place: f('r25Log','place').fill(place)
                if note: f('r25Log','note').fill(note)
                if count is not None: f('r25Log','count').fill(count)
                if who is not None: f('r25Log','who').fill(who)
                submit('r25Log')
            def leave():  # typed input asks first (E3b), then discarding goes on to the sheet
                act('r25Sheet');ok('還有未儲存的修改' in M.locator('[data-draft-warning]').inner_text(),'leaving a filled-in form asks first');act('discardDraft')
            act('r25Add','place');ok(f('r25Log','count').count()==0 and order_ok()==[],'place form has no count; back left, save right');submit('r25Log');toast('請填寫地點');act('r25Sheet')
            log('place',60,'假資料公園');toast('不能早於走失時間');leave()
            log('place',48,'假資料河濱公園');toast('已記下')
            log('place',30,'假資料河濱公園',note='第二次');toast('已記下')
            log('poster',40,'假資料便利商店',count='0');toast('1～999');leave()
            log('poster',40,'假資料便利商店',count='12');toast('已記下')
            log('call',20,'假資料動物醫院',note='留了電話');toast('已記下')
            log('post',10,'假資料在地社團');toast('已記下')
            # F03 sighting with reporter
            log('seen',3,'假資料超市後巷','往北走、看起來很害怕',who='假資料鄰居');toast('已記下')
            ok(M.locator('[data-r25-last-seen]').inner_text().startswith('👀 最新目擊') and '假資料超市後巷' in M.locator('[data-r25-last-seen]').inner_text(),'F03 latest sighting shown')
            ok(M.locator('[data-r25-stats]').inner_text()=='已記 6 筆 · 找過 1 個地方 · 貼了 12 張海報 · 聯絡 0／7 個單位','F14/F05 stats (same place counted once): '+M.locator('[data-r25-stats]').inner_text())
            ok(M.locator('[data-r25-log] .entry').first.inner_text().startswith('👀 目擊回報 · 假資料超市後巷'),'F02 timeline newest first')
            # F04 contacts: tap notes today, tap again clears
            act('r25Contact','shelter');ok(case()['contacts']['shelter']==today,'F04 contact date noted')
            act('r25Contact','other');ok(case()['contact_other_on']==today,'F04 custom contact noted')
            act('r25Contact','shelter');ok(case()['contacts']['shelter'] is None,'F04 second tap clears');act('r25Contact','shelter')
            ok('聯絡 2／7 個單位' in M.locator('[data-r25-stats]').inner_text(),'contacts counted')
            # F13 edit / delete an entry (two taps)
            eid=[l for l in case()['log'] if l['kind']=='post'][0]['id'];act('r25EditLog',eid);ok(M.locator('form[data-form=r25Log]').count()==1 and f('r25Log','place').input_value()=='假資料在地社團','F13 edit opens the entry')
            f('r25Log','place').fill('假資料在地社團二');submit('r25Log');toast('已更新');ok([l for l in case()['log'] if l['id']==eid][0]['place']=='假資料在地社團二','F13 edit saved')
            act('r25EditLog',eid);act('r25DelLog',eid);ok(len(case()['log'])==6,'F13 first delete tap only asks');act('r25DelLog',eid);ok(len(case()['log'])==5,'F13 deleted')
            # F08/F09 post without / with the last-seen area; F15 full log
            act('r25CopySummary');c1=clip();ok(c1.startswith('【協尋】假資料麻糬') and '假資料河濱公園東側' not in c1 and '假資料紅色項圈' in c1 and '聯絡方式請自行補上' in c1,'F08/F09 post leaves out the area by default: '+c1)
            M.locator('[data-r25-area]').check();act('r25CopySummary');c2=clip();ok('最後看到：假資料河濱公園東側' in c2,'F09 switch adds the area')
            act('r25CopyAll');c3=clip();ok(c3.startswith('假資料麻糬 走失協尋紀錄') and '貼海報 ×12：假資料便利商店' in c3 and '目擊回報：假資料超市後巷（假資料鄰居）' in c3 and '已聯絡：收容所／動保處 '+today in c3,'F15 full log: '+c3)
            # F12 Home banner while searching
            state("close()");page.locator('[data-tab=home]').first.click();ok(state("document.getElementById('screen').querySelector('[data-r25-home-banner]')!==null"),'F12 Home banner while searching')
            ok('協尋中' in page.locator('#screen [data-r25-home-banner]').inner_text(),'banner text')
            page.locator('#screen [data-r25-home-banner]').click();page.wait_for_selector('.modal [data-r25-sheet]');ok(M.locator('[data-r25-open]').count()==1,'banner opens the log')
            # case edit: lost time later than an entry is refused
            act('r25CaseEdit');at=ago(5);f('r25Case','day').fill(at[:10]);f('r25Case','time').fill(at[11:]);submit('r25Case');toast('更早的紀錄')
            leave()
            # F07 found + F10 checklist + F11 past cases
            act('r25Found');at2=ago(60);f('r25Found','day').fill(at2[:10]);f('r25Found','time').fill(at2[11:]);submit('r25Found');toast('不能早於走失時間')
            ft=ago(1);f('r25Found','day').fill(ft[:10]);f('r25Found','time').fill(ft[11:]);f('r25Found','place').fill('假資料鄰居家門口');submit('r25Found');toast('太好了')
            ok(M.locator('[data-r25-home] [data-action=r25HomeTick]').count()==5,'F10 after-home checklist')
            M.locator('[data-r25-home] [data-action=r25HomeTick]').first.click();ok(state("r25Cases(currentPet())[0].home.chip")==True,'F10 tick saved')
            sheet();ok(M.locator('[data-r25-none]').count()==1 and '尋獲' in M.locator('[data-r25-past]').inner_text() and '2 天 1 小時' in M.locator('[data-r25-past]').inner_text(),'F07/F11 closed case listed with duration: '+M.locator('[data-r25-past]').inner_text())
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r25-home-banner]').count()==0,'F12 banner gone once found')
            # delete a mistaken case (two taps)
            sheet();act('r25Start');f('r25Case','day').fill(today);f('r25Case','time').fill('00:00');submit('r25Case');toast('已開始')
            act('r25CaseEdit');act('r25DelCase');ok(case() is not None,'first case-delete tap only asks');act('r25DelCase');ok(case() is None and len(state("r25Cases(currentPet())"))==1,'mistaken case deleted, closed case kept')
            # reload, other pet, five pages
            page.reload();page.wait_for_function("meta.state.pets.length===2");ok(len(state("r25Cases(currentPet())"))==1,'log survives reload')
            switch(B);sheet();ok(M.locator('[data-r25-past]').count()==0 and M.locator('[data-r25-none]').count()==1,'pet B has none of pet A’s cases')
            for tab in ['home','diary','health','walk','fund']:
                state("close()");pd_nav(page,tab);sc=page.locator('#screen').inner_text()
                ok(not any(m in sc for m in ['假資料麻糬存入','假資料：麻糬在家','假資料河濱公園']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in sc and 'NT$' not in sc,'pet B Fund page only US$');switch(A)
            # English
            cjk=re.compile(r'[㐀-鿿]')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            sheet();act('r25Start');t=M.locator('[data-r25-sheet]').inner_text();ok(not cjk.search(t),'English case form: '+str([x for x in t.split('\n') if cjk.search(x)]))
            f('r25Case','day').fill(today);f('r25Case','time').fill('00:00');submit('r25Case');page.wait_for_selector('.modal [data-r25-open]')
            t=M.locator('[data-r25-sheet]').inner_text();bad=[x for x in t.split('\n') if cjk.search(x.replace('假資料麻糬','').replace('假資料鄰居家門口',''))];ok(bad==[],f'English log sheet: {bad}')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # dark 390px
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action^=r25],.modal button[type=submit],.modal [data-r23-icon]')].filter(e=>e.offsetParent).map(e=>[e.dataset.action||'x',Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            for name,open in [('log',lambda:None),('entry',lambda:act('r25Add','seen'))]:
                sheet();open();ok(fits(),f'dark {name} fits 390px');small=state(SMALL);ok(small==[],f'dark {name}: under 44px {small}')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'r25-dark-{name}.png'),full_page=True)
            state("close()");page.locator('[data-tab=home]').first.click();ok(state("document.documentElement.scrollWidth<=390"),'dark Home with banner fits')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r25-dark-home.png'))
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-25 lost-pet search log: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
