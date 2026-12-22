"""Claude round 27 (2026-11-18): 🔐 trust and sharing on the existing contacts (C-R27-F01..F15; PD30 R12).
Guest mode on a local origin, fake pets only. Cloud mode, WebKit (unless PAWDAYS_BROWSER=webkit) and a real iPhone are NOT covered here."""
from pathlib import Path
import json, os, re, shutil, tempfile
cjk=re.compile(r'[\u3400-\u9fff]')
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE ROUND 27 — edit features/claude-round27.js */';_end='/* END GENERATED CLAUDE ROUND 27 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round27.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round27.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:2[8-9]|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:2[8-9]|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 26 */')<_app.index(_start),'the round-27 block must follow round 24 and end app.js'
print('PASS claude round-27 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R27_SHOTS')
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

            A=add_pet('假資料麻糬',True);B=add_pet('假資料可樂');switch(A)
            state("meta.state.medications.push({id:'m-r27',pet_id:currentPet().id,name:'假資料心臟藥',dose:'半顆',instructions:'',repeat_kind:'daily',dose_times:['08:00'],reminder_time:'08:00',active:true,alarm_offsets:[0],start_on:localDate()})")
            def contacts():
                state("close()");page.locator('[data-tab=health]').first.click();page.locator('#screen [data-r18-panel] [data-action=r17Contacts]').click();page.wait_for_selector('.modal [data-r17-sheet]')
            pick=lambda name,v: M.locator(f'.r17-chip:has(input[name={name}][value="{v}"]) span').first.click()
            cid=lambda name: state(f"r17Read().contacts.find(c=>c.name==={json.dumps(name)})?.id||null")
            ext=lambda i: state(f"r27Read().c[{json.dumps(i)}]||null")
            row=lambda i: M.locator(f'[data-r17-contact="{i}"]')
            def editor(i=''):
                contacts();state(f"handleAction('r17ContactEdit',{json.dumps(i)})");page.wait_for_selector('.modal form[data-form=r17Contact]')
            def openauth():
                if M.locator('[data-r27-auth]').get_attribute('open') is None: M.locator('[data-r27-auth] summary').click()
            tick=lambda n,v: M.locator(f'input[name={n}][value="{v}"]').check()
            F=lambda n: M.locator(f'form[data-form=r17Contact] [name={n}]')
            # F01 section is folded on a new contact
            editor();ok(M.locator('[data-r27-auth]').count()==1 and M.locator('[data-r27-auth]').get_attribute('open') is None,'F01 「🔐 授權與分享」 is a folded section in the contact form')
            ok(M.locator('[data-r27-auth] [name=r27_share][value=basic]').is_checked() and not M.locator('[data-r27-auth] [name=r27_share][value=chip]').is_checked(),'F06 a data card shares only the basics by default')
            pick('kind','動物醫院');F('name').fill('假資料陳醫師');F('phone').fill('02-1234-5678');M.locator('form[data-form=r17Contact] [name=star]').check();submit('r17Contact');toast('已儲存聯絡人')
            vet=cid('假資料陳醫師');ok(vet and ext(vet) is None,'F01 a contact saved without trust settings stores no extra data')
            ok(row(vet).locator('[data-r27-acts] button').count()==3 and row(vet).locator('[data-r27-badges]').count()==0,'F08 each contact gets 資料卡 / 今天聯絡過 / 封存')
            # F02-F07 full entry
            editor();pick('kind','保母');F('name').fill('假資料保母小美');F('phone').fill('0912-345-678');openauth()
            ok(M.locator('[data-r27-pets] input').count()==2,'F02 both pets can be chosen')
            section=M.locator('[data-r27-auth]')
            for label, name in [('自填一項','r27_role_other'),('就醫決定金額上限','r27_limit'),('授權到哪一天','r27_until'),('給他的話（可略過）','r27_msg')]:
                labelled=section.get_by_label(label)
                ok(labelled.count()==1 and labelled.get_attribute('name')==name,f'{name} has its visible label')
            tick('r27_pets',A);[tick('r27_roles',k) for k in ['pickup','key','vet']];F('r27_limit').fill('3000');F('r27_until').fill(plus(30))
            [tick('r27_share',k) for k in ['meds','sos','msg']];F('r27_msg').fill('散步走左邊，怕機車聲');F('r27_role_other').fill('倒貓砂')
            submit('r17Contact');toast('已儲存聯絡人');sit=cid('假資料保母小美');x=ext(sit)
            ok(x['pets']==[A] and x['roles']==['pickup','key','vet'] and x['limit']==300000 and x['cur']=='TWD' and x['until']==plus(30) and x['share']==['basic','meds','sos','msg'] and x['msg']=='散步走左邊，怕機車聲' and x['role_other']=='倒貓砂','F02–F07 every field saved: '+str(x))
            b=row(sit).locator('[data-r27-badges]').inner_text()
            ok('可以接送、有家裡鑰匙、可代為決定就醫、倒貓砂' in b and '就醫上限 NT$3,000' in b and '負責：假資料麻糬' in b and '授權到' in b,'F08 badges: '+b)
            # invalid input: nothing changes
            for setup,msg in [(lambda:(M.locator('[name=r27_roles][value=vet]').uncheck()),'請先勾選「可代為決定就醫」'),(lambda:F('r27_limit').fill('0'),'1 到 9999999'),(lambda:F('r27_limit').fill('12.5'),'1 到 9999999'),
                              (lambda:F('r27_until').fill(plus(-1)),'不能早於今天'),(lambda:F('r27_msg').fill(''),'請填寫內容或取消勾選'),
                              (lambda:(state("document.querySelector('[name=r27_role_other]').removeAttribute('maxlength')"),F('r27_role_other').fill('一'*21)),'最多 20 個字')]:
                editor(sit);openauth();setup();submit('r17Contact');toast(msg);ok(ext(sit)==x,'refused input leaves the trust data alone: '+msg)
            editor(sit);openauth();ok(M.locator('[data-r27-auth]').get_attribute('open') is not None and F('r27_limit').input_value()=='3000','F01 an existing contact opens its filled section')
            # F09 data card
            contacts();row(sit).locator('[data-action=r27Card]').click();c=clip()
            ok(c.startswith('給 假資料保母小美 的 假資料麻糬 資料') and '假資料心臟藥 半顆' in c and '不是用藥建議' in c and '假資料陳醫師 02-1234-5678' in c and '散步走左邊' in c and '可代為決定就醫' in c and '就醫決定上限 NT$3,000' in c,'F09 data card has the chosen parts: '+c[:120])
            ok('晶片' not in c and '【動物醫院】' not in c and '0912' not in c,'F09 unticked parts (chip, clinics) and their own number are left out')
            row(vet).locator('[data-action=r27Card]').click();c=clip();ok('【基本資料】' in c and '用藥' not in c and '【你可以】' not in c,'F09 default card: basics only')
            # F10 contacted today
            row(sit).locator('[data-action=r27Touch]').click();toast('已記下今天聯絡過');ok('上次聯絡 今天' in row(sit).locator('[data-r27-badges]').inner_text(),'F10 last contacted today')
            # F12 authorisation note
            M.locator('[data-action=r27Auth]').click();c=clip();ok('假資料麻糬 照顧授權說明' in c and '假資料保母小美（0912-345-678）：可以接送' in c and '不是法律文件' in c and '假資料陳醫師' not in c,'F12 authorisation note lists only trusted people: '+c[:100])
            # F15 emergency sheet
            state("close()");state("handleAction('emergencySheet')");page.wait_for_selector('.modal [data-r27-sos]')
            calls=state("[...document.querySelectorAll('.modal [data-r27-call]')].map(a=>a.textContent+'|'+a.getAttribute('href'))")
            ok(len(calls)==2 and calls[0].startswith('📞 假資料陳醫師 · ⭐|tel:0212345678') and '假資料保母小美 · 🚗 🏥|tel:0912345678' in calls[1],'F15 🆘 sheet lists ⭐ and pickup/vet people with call links: '+str(calls))
            # pet B: not responsible
            switch(B);contacts();row(sit).locator('[data-action=r27Card]').click();toast('沒有負責 假資料可樂')
            M.locator('[data-r27-only]').check();page.wait_for_selector('.modal [data-r27-hidden]');ok(row(sit).is_hidden() and row(vet).is_visible() and '另有 1 位' in M.locator('[data-r27-hidden]').inner_text(),'F11 only people for this pet (the sitter is hidden)')
            M.locator('[data-r27-only]').uncheck();page.wait_for_function("!document.querySelector('.modal [data-r27-hidden]')");ok(row(sit).is_visible(),'F11 filter off shows everyone')
            M.locator('[data-action=r27Auth]').click();toast('還沒有人被授權照顧 假資料可樂')
            state("close()");state("handleAction('emergencySheet')");ok(state("[...document.querySelectorAll('.modal [data-r27-call]')].length")==1,'F15 pet B: only the ⭐ contact');switch(A)
            # F13 archive
            contacts();row(vet).locator('[data-action=r27Archive]').click();toast('已封存');ok(M.locator('[data-r27-archived] [data-r17-contact]').count()==1 and '已封存 1 位' in M.locator('[data-r27-archived] summary').inner_text(),'F13 archived contact folds away at the bottom')
            state("close()");state("handleAction('emergencySheet')");ok(state("[...document.querySelectorAll('.modal [data-r27-call]')].map(a=>a.textContent)")==['📞 假資料保母小美 · 🚗 🏥'],'F13 archived people are not offered in 🆘')
            contacts();M.locator('[data-r27-archived] summary').click();row(vet).locator('[data-action=r27Archive]').click();toast('已取消封存');ok(M.locator('[data-r27-archived]').count()==0,'F13 unarchive')
            # expired trust
            state(f"(()=>{{const d=r27Read();d.c[{json.dumps(sit)}].until=addDays(localDate(),-2);localStorage.setItem(r27Key(),JSON.stringify(d))}})()");contacts()
            b=row(sit).locator('[data-r27-badges]');ok(b.get_attribute('data-expired')=='true' and '⛔ 授權已在' in b.inner_text(),'F08 expired trust is marked')
            row(sit).locator('[data-action=r27Card]').click();ok('授權已於' in clip(),'F09 card says the trust ended')
            state("close()");state("handleAction('emergencySheet')");ok('小美' not in state("[...document.querySelectorAll('.modal [data-r27-call]')].map(a=>a.textContent).join()"),'F15 expired people are not offered')
            editor(sit);openauth();F('r27_msg').fill('散步走左邊');submit('r17Contact');toast('已儲存聯絡人');ok(ext(sit)['msg']=='散步走左邊' and ext(sit)['until']==plus(-2),'an old end date can stay when editing other fields')
            # reload, F14 delete
            page.reload();page.wait_for_function("meta.state.pets.length===2");page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}");switch(A);contacts();ok(ext(sit)['roles']==['pickup','key','vet'] and row(sit).locator('[data-r27-badges]').count()==1,'trust data survives reload')
            ok(fits(),'contacts sheet fits 390px')
            state(f"handleAction('r17ContactEdit',{json.dumps(sit)})");act('r17ContactDelAsk',sit);ok(ext(sit) is not None,'F14 first delete tap keeps everything');act('r17ContactDelNow',sit);toast('已刪除聯絡人');ok(ext(sit) is None and cid('假資料保母小美') is None,'F14 deleting the contact removes its trust data')
            # English
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            editor(vet);openauth();t=M.locator('[data-r27-auth]').inner_text();bad=[x for x in t.split('\n') if cjk.search(re.sub(r'假資料\S*','',x))];ok(bad==[],f'English trust section: {bad}')
            tick('r27_roles','vet');F('r27_limit').fill('50');submit('r17Contact');toast('Contact saved')
            b=row(vet).locator('[data-r27-badges]').inner_text();ok('May decide on vet care' in b and 'Vet limit NT$50' in b,'English badges: '+b)
            ok(not cjk.search(row(vet).locator('[data-r27-acts]').inner_text()),'English contact buttons')
            row(vet).locator('[data-action=r27Card]').click();c=clip();ok(c.startswith('假資料麻糬 — notes for 假資料陳醫師'),'English data card: '+c[:60])
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # Dark 390px
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action],.modal button[type=submit],.modal .r27-check,.modal [data-r27-call]')].filter(e=>e.offsetParent&&!e.classList.contains('mini-link')).map(e=>[e.dataset.action||e.className,Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            contacts();ok(fits() and state(SMALL)==[],f'dark contacts fit, buttons ≥44px {state(SMALL)}')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r27-dark-contacts.png'),full_page=True)
            editor(vet);openauth();ok(fits() and state(SMALL)==[],f'dark trust form fits {state(SMALL)}')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r27-dark-form.png'),full_page=True)
            state("close()");state("handleAction('emergencySheet')");ok(fits(),'dark 🆘 sheet fits')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r27-dark-sos.png'),full_page=True)
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-27 contacts trust and sharing: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
