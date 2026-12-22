"""Claude round 29 (2026-11-18): ♿ reading & input aids (C-R29-F01..F15; PD30 R29). Everything off by default.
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
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE ROUND 29 — edit features/claude-round29.js */';_end='/* END GENERATED CLAUDE ROUND 29 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round29.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round29.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 28 */')<_app.index(_start),'the round-29 block must come after round 28 and be the last block (later Claude rounds may follow)'
print('PASS claude round-29 block is in sync and is the last block of app.js')
assert 'globalThis[' not in _src and 'window[' not in _src,'round 29 must not reach functions through window/globalThis (module mode)'
assert 'pawdays-r29' not in (ROOT/'backup.js').read_text(),'reading aids are device preferences, not backup data'
SHOTS=os.environ.get('PAWDAYS_R29_SHOTS')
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
            def tab(t): state("close()");pd_nav(page,t)
            def tap(loc):
                # A real tap at the element's on-screen centre. Playwright's own click maths ignores CSS zoom (used by 文字大小),
                # so this also proves that what the owner taps is what gets hit.
                xy=loc.first.evaluate("e=>{e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}");page.mouse.click(*xy)
            submit=lambda form: tap(page.locator(f'.modal form[data-form={form}] button[type=submit]').last)
            def act(a,i=None): tap(M.locator(f'[data-action={a}]'+(f'[data-id="{i}"]' if i is not None else '')))
            KEY="'pawdays-r29:'+appearanceScope()"
            stored=lambda: state(f"JSON.parse(localStorage.getItem({KEY})||'null')")
            attrs=lambda: state("Object.keys(document.documentElement.dataset).filter(k=>k.startsWith('r29')&&k!=='r29Focusfield').sort()")
            records=lambda: state("JSON.stringify([meta.state.pets,meta.state.diary_entries,meta.state.walk_sessions,meta.state.fund_transactions||null])")
            before=records()
            def open_aids():
                state("close()");state("handleAction('account')");tap(M.locator('[data-action=r29Sheet]'));page.wait_for_selector('.modal form[data-form=r29Prefs]')
            pf=lambda n: M.locator(f'form[data-form=r29Prefs] [name={n}]')
            def tog(k,on=True):
                c=M.locator(f'[data-r29-tog={k}]')
                if c.is_checked()!=on: tap(c)
            def radio(n,v): tap(M.locator(f'form[data-form=r29Prefs] input[name={n}][value={v}]'))
            # ---- A. settings entry, all off by default (F14/F15) ----
            state("handleAction('account')");btn=M.locator('[data-action=r29Sheet]')
            ok(btn.count()==1 and (btn.get_attribute('aria-label') or btn.inner_text()).endswith('閱讀與輸入輔助（目前關閉）') and '♿' in btn.inner_text(),'A1 Settings › 顯示與偏好 has 「♿ 閱讀與輸入輔助（目前關閉）」')
            ok(state("document.querySelector('.modal [data-action=r29Sheet]').previousElementSibling.dataset.action")=='appearance','A2 it sits right after 外觀 in the same group')
            btn.click();page.wait_for_selector('.modal form[data-form=r29Prefs]')
            ok(M.locator('[data-r29-tog]:checked').count()==0 and M.locator('[data-r29-tog]').count()==5,'A3 the 5 reading toggles start off')
            ok(M.locator('[data-r29-always-item]').count()==6 and '已自動開啟，不用設定' in M.locator('[data-r29-always]').inner_text() and M.locator('[data-r29-tog=dates],[data-r29-tog=enternext]').count()==0,'A3b 站長 11/18：the 6 input aids are listed as always on, with no switch')
            ok('r29Focusfield' in state("Object.keys(document.documentElement.dataset)"),'A3c the field highlight is on before anything is saved')
            ok(pf('size').locator('xpath=.').count()>0 and M.locator('input[name=size][value=std]').is_checked() and M.locator('input[name=toast][value=std]').is_checked(),'A4 text size and message time start at 標準／一般')
            ok('不會改到任何紀錄' in M.inner_text() and '目前全部關閉' in M.locator('[data-r29-state]').inner_text(),'A5 the sheet says it changes no record and shows the state')
            ok(state("[...document.querySelectorAll('.modal .r17-save-row .button')].map(b=>b.type+':'+(b.dataset.action||''))")==['button:r29Back','submit:'],'A6 返回 on the left, 儲存 on the right')
            ok(stored() is None and attrs()==[],'A7 nothing stored or applied before saving')
            # ---- B. text size preview / back / custom validation (F01, F14) ----
            radio('size','l');ok(attrs()==['r29Size'] and state("document.documentElement.style.getPropertyValue('--r29-zoom')")=='1.12','B1 「大」 previews at once (112 %)')
            ok('目前開啟 1 項' in M.locator('[data-r29-state]').inner_text(),'B2 state line counts the preview')
            act('r29Back');ok(attrs()==[] and stored() is None and M.count()==0,'B3 返回 drops the preview and saves nothing')
            open_aids();radio('size','custom');ok(M.locator('[data-r29-custom=size]').is_visible() and pf('sizePct').get_attribute('data-no-quick')=='','B4 ✏️ 自填 shows a number field (no −1／＋1)')
            ok(state("Math.round(document.querySelector('.modal [name=sizePct]').getBoundingClientRect().width)")>=200 and state("Math.round(document.querySelector('.modal [name=sizePct]').getBoundingClientRect().height)")>=44,'B4b the custom field is full width and ≥ 44 px tall (not squeezed like the radio dots)')
            pf('sizePct').fill('200');submit('r29Prefs');toast('90～160');ok(stored() is None,'B5 200 % is refused')
            pf('sizePct').fill('');submit('r29Prefs');toast('90～160')
            pf('sizePct').fill('12.5');submit('r29Prefs');toast('90～160')
            pf('sizePct').fill('130');submit('r29Prefs');toast('已儲存閱讀與輸入輔助')
            ok(stored()['size']=='custom' and stored()['sizePct']==130 and attrs()==['r29Size'],'B6 130 % saved and applied')
            state("handleAction('account')");ok('已開啟 1 項' in M.locator('[data-action=r29Sheet]').inner_text(),'B7 the settings button shows 已開啟 1 項')
            for t in ['home','diary','health','walk','fund']:
                tab(t);ok(state("document.documentElement.scrollWidth<=390&&document.querySelector('.body-area').scrollWidth<=document.querySelector('.body-area').clientWidth+1"),f'B8 130 % text: {t} page has no sideways scroll')
            open_aids();ok(fits() and state("document.querySelector('.modal').getBoundingClientRect().bottom<=845"),'B9 130 % text: the settings sheet still fits the phone')
            state("close()");state("handleAction('addDiary')");ok(fits(),'B10 130 % text: the diary form fits 390px')
            # ---- C. reading aids (F02–F06) ----
            open_aids()
            for k in ['bold','spacing','motion','underline','bigtap']: tog(k)
            ok(attrs()==sorted(['r29Size','r29Bold','r29Spacing','r29Motion','r29Underline','r29Bigtap']),'C1 five reading aids preview at once')
            ok(int(state("getComputedStyle(document.querySelector('.modal .caption')).fontWeight"))>=600,'C2 粗體文字: captions turn bold')
            ok(float(state("parseFloat(getComputedStyle(document.querySelector('.modal .caption')).lineHeight)/parseFloat(getComputedStyle(document.querySelector('.modal .caption')).fontSize)"))>=1.9,'C3 行距加大: line spacing ×2')
            ok(state("getComputedStyle(document.getElementById('toast')).transitionDuration")=='0s','C4 減少動態: no fade on messages')
            ok('underline' in state("getComputedStyle(document.querySelector('[data-r29-demo]')).textDecorationLine"),'C5 可點的字加底線 (sample link)')
            ok(state("Math.round(document.querySelector('.modal .r17-save-row .button').getBoundingClientRect().height)")>=52,'C6 按鈕加大: buttons ≥ 52 px')
            submit('r29Prefs');toast('已儲存');ok(stored()['bold'] and stored()['bigtap'] and stored()['sizePct']==130,'C7 saved with the custom size kept')
            tab('walk');ok(state("[...document.querySelectorAll('#screen .button')].filter(b=>b.offsetParent).every(b=>b.getBoundingClientRect().height>=52*1.0)"),'C8 Activity page buttons are ≥ 52 px')
            # ---- D. input aids (F07–F10, F12, F13) ----
            open_aids()
            submit('r29Prefs');toast('已儲存');state("handleAction('account')")
            ok('已開啟 6 項' in M.locator('[data-action=r29Sheet]').inner_text(),'D0 settings button counts only the reading aids and size: 已開啟 6 項')
            state("close()");state("handleAction('addDiary')");page.wait_for_timeout(100)
            ok(M.locator('[data-insight-dates]').count()==1 and M.locator('[data-r29-quick=date]').count()==0,'D1 the diary date already has the app\'s 今天／昨天 chips, so no second row is added')
            state("close()");state("handleAction('addPet')");page.wait_for_timeout(100)

            state("[...document.querySelectorAll('.modal [data-r29-quick=date]')].find(r=>r._r29For?.name==='birthday').dataset.probe='b'");dq=M.locator('[data-r29-quick=date][data-probe=b]')
            ok(dq.count()==1 and dq.locator('button').all_inner_texts()==['今天','昨天','前天'] and state("[...document.querySelectorAll('.modal [data-r29-quick=date]')].map(r=>r._r29For.name)")==['joined_on','birthday','estimated_on'],'D1b the pet form date fields (no shortcuts before: 收編日、生日、估計日) get 今天／昨天／前天')
            if M.locator('#pet-age-choice').count():M.locator('#pet-age-choice').select_option('birthday')  # F1 S6 (PR #77): birthday sits behind the age choice
            tap(dq.locator('button',has_text='前天'));ok(M.locator('input[name=birthday]').input_value()==plus(-2),'D2 前天 fills the date two days ago')
            tap(dq.locator('button',has_text='昨天'));ok(M.locator('input[name=birthday]').input_value()==plus(-1),'D3 昨天 fills yesterday')
            ok(state("sheetHasUnsavedChanges(document.querySelector('.modal'))"),'D4 a shortcut counts as an edit (unsaved-change warning still works)')
            ok(state("(()=>{const m=document.querySelector('.modal');const shown=b=>b.getClientRects().length>0;return [...m.querySelectorAll('.r29-quick button')].filter(shown).every(b=>b.getBoundingClientRect().height>=44)&&new Set([...m.querySelectorAll('[data-r29-quick=date] button')].filter(shown).map(b=>Math.round(b.getBoundingClientRect().width))).size===1})()"),'D5 shown shortcut buttons are equal width and ≥ 44 px')  # F1 S6 (PR #77): the unchosen age option stays hidden
            state("(()=>{const f=document.querySelector('.modal form');const i=document.createElement('input');i.type='date';i.name='r29probe';i.min=localDate();i.className='input';f.prepend(i);const t=document.createElement('input');t.type='time';t.name='r29time';t.className='input';f.prepend(t);const n=document.createElement('input');n.type='number';n.name='r29num';n.value='125';n.className='input';f.prepend(n)})()")
            page.wait_for_timeout(100)
            ok(state("(()=>{const r=[...document.querySelectorAll('.modal [data-r29-quick=date]')].find(r=>r._r29For?.name==='r29probe');return [...r.querySelectorAll('button')].map(b=>b.disabled)})()")==[False,True,True],'D6 a date that must be today or later disables 昨天／前天')
            state("[...document.querySelectorAll('.modal [data-r29-quick=time]')].find(r=>r._r29For?.name==='r29time').dataset.probe=''")
            ok(M.locator('[data-r29-quick=time][data-probe] button').all_inner_texts()==['🕒 現在','15 分鐘前','1 小時前'],'D7 time field gets 現在／15 分鐘前／1 小時前')
            tap(M.locator('[data-r29-quick=time][data-probe] button',has_text='現在'));ok(M.locator('input[name=r29time]').input_value() in state("[r29Hm(),r29Hm(new Date(Date.now()-60000))]"),'D8 「🕒 現在」 fills the current time')
            tap(M.locator('[data-r29-quick=time][data-probe] button',has_text='15 分鐘前'));ok(M.locator('input[name=r29time]').input_value() in state("[r29Hm(new Date(Date.now()-15*60000)),r29Hm(new Date(Date.now()-16*60000))]"),'D9 「15 分鐘前」 fills the time 15 minutes ago')
            tap(M.locator('input[name=r29num]'));page.keyboard.type('7');ok(M.locator('input[name=r29num]').input_value()=='7','D10 tapping a number field selects it, so 7 replaces 125')
            M.locator('form[data-form=pet] [name=name]').focus()
            ok(state("(()=>{const e=document.querySelector('.modal form[data-form=pet] [name=name]'),s=getComputedStyle(e),z=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--r29-zoom'))||1;return document.activeElement===e&&s.outlineStyle==='solid'&&parseFloat(s.outlineWidth)*z>=2.9&&s.backgroundColor!=='rgb(255, 255, 255)'})()"),'D11 the field being typed in is highlighted (3 px border, tint)')
            nl=state("document.querySelector('label[for='+document.querySelector('.modal form[data-form=pet] [name=name]').id+']')")
            ok(state("(()=>{const l=document.querySelector('label[for='+document.querySelector('.modal form[data-form=pet] [name=name]').id+']');return !!l.dataset.b20Req&&!l.querySelector('.r29-req')})()"),'D11b the app\'s own 必填 tag stays; no second tag is added')
            hints=state("r29Fields(document.querySelector('.modal form[data-form=pet]')).filter(e=>e.tagName!=='TEXTAREA').map(i=>[i.getAttribute('enterkeyhint'),i.dataset.r29Hint||''])")
            ours=[h for h,app in hints if not app];own=[(h,app) for h,app in hints if app]
            ok(len(ours)>=2 and hints[-1][0]=='done' and set(ours[:-1])<={'next','done'} and ours.count('next')>=len(ours)-2 and all(h==app for h,app in own),f'D12 下一項／完成 on our fields; hints the app set itself (e.g. 完成 on numbers) are kept {hints}')
            n0=state("meta.state.pets.length");M.locator('form[data-form=pet] [name=name]').fill('假資料測試');M.locator('form[data-form=pet] [name=name]').press('Enter')
            ok(state("document.activeElement.name")!='name' and state("meta.state.pets.length")==n0 and M.count()==1,'D13 Enter in the name field moves on instead of saving')
            M.locator('form[data-form=pet] [name=name]').focus();state("document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',isComposing:true,bubbles:true,cancelable:true}))")
            ok(state("document.activeElement.name")=='name','D14 Enter while choosing Chinese characters (IME) does nothing')
            state("close()")
            tab('diary');state("(()=>{const p=currentPet(),t=localDate();for(let i=0;i<40;i++)meta.state.diary_entries.push({id:'d-r29-'+i,pet_id:p.id,occurred_on:addDays(t,-i),mood:'happy',note:'假資料日記'+i});render()})()")
            if page.locator('#screen [data-r28-fold=diary]').count(): tap(page.locator('#screen [data-r28-fold=diary]'))
            state("(()=>{const a=document.querySelector('.body-area');a.scrollTop=0;a.dispatchEvent(new Event('scroll'))})()");page.wait_for_timeout(50)
            ok(state("document.querySelector('#r29-top')?.hidden!==false"),'D15 at the top of the page there is no back-to-top button')
            state("(()=>{const a=document.querySelector('.body-area');a.scrollTop=a.scrollHeight;a.dispatchEvent(new Event('scroll'))})()");page.wait_for_timeout(100)
            # owner 11/24 20:02 (iPhone): the round ↑ sat on 「＋記一筆」 and on the medication card, so it never shows; re-tapping the current tab goes to the top
            ok(not page.locator('#r29-top').is_visible(),'D16 at the bottom of a long page no round ↑ covers the page')
            tap(page.locator('.tabbar [data-tab=diary]'));page.wait_for_function("document.querySelector('.body-area').scrollTop<5");page.wait_for_timeout(100)
            ok(state("document.querySelector('.body-area').scrollTop<5"),'D17 re-tapping the current tab goes back to the top')
            state("meta.state.diary_entries=meta.state.diary_entries.filter(d=>!d.id.startsWith('d-r29-'));render()")
            # ---- E. messages stay longer, tap to close (F11) ----
            open_aids();radio('toast','custom');pf('toastSec').fill('2');submit('r29Prefs');toast('3～15')
            pf('toastSec').fill('20');submit('r29Prefs');toast('3～15')
            radio('toast','long');submit('r29Prefs');toast('已儲存');ok(stored()['toastSec']==6,'E1 較久 = 6 s saved')
            state("toast('假資料提示')");page.wait_for_timeout(4200);ok(state("document.getElementById('toast').classList.contains('show')"),'E2 the message is still there after 4 s')
            ok(state("(t=>{const r=t.getBoundingClientRect();return !!document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)?.closest('#toast')})(document.getElementById('toast'))"),'E3a the message itself takes the tap (not a button underneath)')
            page.locator('#toast').click(force=True);ok(not state("document.getElementById('toast').classList.contains('show')"),'E3 one tap closes it')
            # ---- F. pets, pages, records untouched ----
            for pid,cur in [(A,'TWD'),(B,'USD'),(A,'TWD')]:
                switch(pid)
                for t in ['home','diary','health','walk','fund']:
                    tab(t);ok(state("document.documentElement.scrollWidth<=390"),f'F1 {cur} pet {t} page fits with all aids on')
                ok(state("petCurrency(currentPet())")==cur,f'F2 {cur} pet keeps its currency')
            ok(records()==before,'F3 aids never change pets, diary, activities or fund data')
            # ---- G. reload keeps the choice ----
            page.reload();page.wait_for_function("meta.state.pets.length>=2");ok('r29Bold' in attrs() and 'r29Size' in attrs(),'G1 after reload the aids are still applied')
            # ---- H. English ----
            state("close()");state("handleAction('language')");state("document.querySelector('.modal input[name=locale_id][value=en]').click()");submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            state("handleAction('account')");ok('Reading & input aids' in M.locator('[data-action=r29Sheet]').inner_text() and 'on: 7' in M.locator('[data-action=r29Sheet]').inner_text(),'H1 English settings button')
            tap(M.locator('[data-action=r29Sheet]'));ok(not cjk.search(M.inner_text()),'H2 the whole sheet is English: '+''.join(cjk.findall(M.inner_text()))[:40])
            ok('15 min ago' in M.inner_text() and 'Back to top' in M.inner_text(),'H3 English names for the time shortcuts and back-to-top')
            state("close()");state("handleAction('addPet')");page.wait_for_timeout(100);ok(M.locator('[data-r29-quick=date]').first.locator('button').all_inner_texts()==['Today','Yesterday','2 days ago'],'H4 English date shortcuts on the birthday field')
            state("close()");state("handleAction('language')");state("document.querySelector('.modal input[name=locale_id][value=zh-TW]').click()");submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # ---- I. dark + 390 ----
            state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            open_aids();SMALL="()=>[...document.querySelectorAll('.modal [data-action],.modal button[type=submit],.modal .r29-tog,.modal .r29-quick button')].filter(e=>e.offsetParent&&!e.classList.contains('mini-link')).map(e=>[e.dataset.action||e.className,Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            ok(fits() and state(SMALL)==[],f'I1 dark settings sheet fits, ≥44px {state(SMALL)}')
            bg=state("getComputedStyle(document.querySelector('.modal .r29-sample')).backgroundColor");ink=state("getComputedStyle(document.querySelector('.modal .r29-sample')).color");ok(bg!=ink,f'I2 dark sample box keeps contrast {bg} / {ink}')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r29-dark-sheet.png'),full_page=True)
            state("close()");state("handleAction('addPet')");ok(fits(),'I3 dark pet form with shortcuts fits')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r29-dark-diary.png'))
            # ---- I2. always-on aids stay out of side-by-side and schedule fields (站長 11/18 13:16) ----
            state("close()");state("handleAction('addMedication')");page.wait_for_timeout(200)
            mt=state("(()=>{const t=[...document.querySelectorAll('.modal input[type=time]')];return [t.length,t.filter(i=>i.dataset.r29Now!==undefined&&i.nextElementSibling?.matches?.('.r29-quick')).length,document.querySelectorAll('.modal [data-r29-quick=time]').length]})()")
            ok(mt[0]>=2 and mt[1]==0 and mt[2]==0,f'I4 the medication\'s daily times (side by side) get no 現在／15 分鐘前 row {mt}')
            ok(M.locator('[data-r29-quick=date]').count()>=1 and fits(),'I5 the medication start date still gets 今天／昨天／前天 and the sheet fits 390px')
            narrow=state("[...document.querySelectorAll('.modal .r29-quick button')].filter(b=>b.offsetParent).map(b=>Math.round(b.getBoundingClientRect().width)).filter(w=>w<44)")
            ok(narrow==[],f'I6 every shortcut button is at least 44px wide {narrow}')
            # ---- J. restore defaults ----
            open_aids();act('r29Reset');ok(M.locator('[data-r29-tog]:checked').count()==0 and M.locator('input[name=size][value=std]').is_checked() and attrs()==[],'J1 ↺ 恢復預設 unticks everything and clears the preview')
            ok(stored()['bold'],'J2 nothing is saved until 儲存');submit('r29Prefs');toast('已儲存')
            s=stored();ok(not any(s[k] for k in ['bold','spacing','motion','underline','bigtap']) and all(s[k] for k in ['dates','now','selectnum','enternext','focusfield','totop']) and s['size']=='std' and s['toast']=='std','J3 reading aids saved off; input aids stay on')
            state("close()");state("handleAction('addPet')");page.wait_for_timeout(100);ok(M.locator('.r29-quick').count()>0 and M.locator('[enterkeyhint=next]').count()>0,'J4 restoring defaults keeps the input aids on the forms')
            state("close()");state("toast('假資料')");page.wait_for_timeout(3600);ok(not state("document.getElementById('toast').classList.contains('show')"),'J5 messages hide at the normal time again')
            # ---- K. module mode (the real app) ----
            p2=browser.new_page(viewport={'width':390,'height':844});e2=[];p2.on('pageerror',lambda e:e2.append(str(e)));p2.on('dialog',lambda d:(e2.append('dialog '+d.message),d.dismiss()))
            p2.goto(url.replace('index.html','module.html'));p2.locator('[data-action=addPet]').click();p2.locator('.modal [name=name]').fill('假資料大狗');p2.locator('.modal form[data-form=pet] button[type=submit]').last.click();p2.wait_for_selector('.tabbar [data-tab=health]')
            p2.locator('[data-action=account]').first.click();p2.locator('.modal [data-action=r29Sheet]').click();p2.locator('.modal [data-r29-tog=bold]').click()
            p2.locator('.modal form[data-form=r29Prefs] button[type=submit]').click();p2.wait_for_timeout(200)
            ok(p2.evaluate("'r29Bold' in document.documentElement.dataset"),'K1 module mode: open from Settings, tick, save, applied')
            ok(e2==[],'K2 module mode: no page errors '+'; '.join(e2)[:300]);p2.close()
            # ---- L. module mode, every aid ON at 125 % (特大): open every tool sheet on all five pages ----
            p3=browser.new_page(viewport={'width':390,'height':844});e3=[];p3.on('pageerror',lambda e:e3.append(str(e)));p3.on('dialog',lambda d:(e3.append('dialog '+d.message),d.dismiss()))
            p3.goto(url.replace('index.html','module.html'));p3.locator('[data-action=addPet]').click();p3.locator('.modal [name=name]').fill('假資料大狗');p3.locator('.modal form[data-form=pet] button[type=submit]').last.click();p3.wait_for_selector('.tabbar [data-tab=health]')
            p3.evaluate("""()=>{const k=Object.keys(localStorage).find(k=>k.startsWith('pawdays-appearance:'))||'';const scope=k?k.slice('pawdays-appearance:'.length):JSON.stringify(['guest',null]);
             localStorage.setItem('pawdays-r29:'+scope,JSON.stringify({size:'xl',toast:'long',toastSec:6,bold:true,spacing:true,motion:true,underline:true,bigtap:true,dates:true,now:true,selectnum:true,enternext:true,focusfield:true,totop:true}))}""")
            p3.reload();p3.wait_for_selector('.tabbar [data-tab=health]')
            ok(p3.evaluate("'r29Size' in document.documentElement.dataset&&document.documentElement.style.getPropertyValue('--r29-zoom')==='1.25'"),'L1 module mode: 特大 (125 %) and every aid applied after reload')
            def shut3(): p3.evaluate("()=>{for(let i=0;i<5&&document.querySelector('.modal');i++)document.querySelector('.modal [data-action=close]')?.click()}");p3.wait_for_timeout(40)
            wide=[];sheets=0;dates=0;shortcut=0
            for tb in ['home','health','walk','diary','fund']:
                shut3();pd_nav(p3,tb);p3.wait_for_timeout(80)
                ok(p3.evaluate("document.documentElement.scrollWidth<=390&&document.querySelector('.body-area').scrollWidth<=document.querySelector('.body-area').clientWidth+1"),f'L2 125 %: {tb} page has no sideways scroll')
                acts=p3.eval_on_selector_all('#screen [data-cl-tile][data-action],#screen [data-r18-panel] [data-action]','e=>[...new Set(e.map(x=>x.dataset.action))]')
                for a in acts:
                    shut3();pd_nav(p3,tb)
                    if not p3.evaluate(f"!!document.querySelector('#screen [data-action=\"{a}\"]')?.offsetParent"): continue
                    p3.evaluate(f"document.querySelector('#screen [data-action=\"{a}\"]').click()");p3.wait_for_timeout(120)
                    if p3.locator('.modal').count():
                        sheets+=1;r=p3.evaluate("(()=>{const m=document.querySelector('.modal');return [m.scrollWidth-m.clientWidth,document.documentElement.scrollWidth,[...m.querySelectorAll('input[type=date]')].filter(i=>!i.disabled&&!i.readOnly&&!i.nextElementSibling?.matches('[data-insight-dates]')).length,m.querySelectorAll('[data-r29-quick=date]').length]})()")
                        if r[0]>1 or r[1]>390: wide.append(f'{tb}/{a}:{r[0]}')
                        dates+=r[2];shortcut+=r[3]
            ok(sheets>=25,f'L3 125 %: {sheets} tool sheets opened from the five pages')
            ok(wide==[],'L4 125 %: no tool sheet scrolls sideways '+str(wide))
            ok(shortcut==dates,f'L5 every date field in those sheets got shortcuts ({shortcut}/{dates})')
            ok(e3==[],'L6 module mode with every aid on: no page errors '+'; '.join(e3)[:300]);p3.close()
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-29 reading & input aids: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
