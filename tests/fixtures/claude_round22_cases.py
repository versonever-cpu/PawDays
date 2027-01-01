"""Claude round 22 (2026-11-17): 🧾 insurance-claim tracker on the Fund page (C-R22-F01..F15), fake pets only.
Guest mode on a local origin; every new button and field is operated from the Fund page tool tile.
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
_start='/* BEGIN GENERATED CLAUDE ROUND 22 — edit features/claude-round22.js */';_end='/* END GENERATED CLAUDE ROUND 22 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round22.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round22.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE ROUND (?:2[3-9]|[3-9]\d)[\s\S]*/\* END GENERATED CLAUDE ROUND (?:2[3-9]|[3-9]\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 21 */')<_app.index(_start),'the round-22 block must follow round 21 and come before any later Claude round only'
print('PASS claude round-22 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R22_SHOTS')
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
            page.goto(url)
            page.evaluate("()=>{window.__clip=[];Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}})}")
            M=page.locator('.modal');state=lambda e,*a: page.evaluate(e,*a)
            plus=lambda n: state(f"addDays(localDate(),{n})");today=state('localDate()')
            ago=min(5,int(today[8:])-1) if today[5:7]=='01' else 5   # the visit stays in this year, also on 1–5 January: the year summary counts it there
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
            else: state("handleAction('fundGoal')");M.locator('select[name=currency]').select_option('USD');submit('goal')
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");state("close()");switch(A)
            state("""async([A,B,ago])=>{const t=localDate();await write('fund_transactions',{pet_id:A,kind:'expense',amount_minor:320000,note:'假資料皮膚科回診',occurred_on:addDays(t,-ago)});
              await write('fund_transactions',{pet_id:A,kind:'expense',amount_minor:80000,note:'假資料洗牙前檢查',occurred_on:addDays(t,-200)});
              await write('fund_transactions',{pet_id:B,kind:'expense',amount_minor:4500,note:'fake kola vet',occurred_on:t});await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬看完醫生'});render()}""",[A,B,ago])
            cl=lambda: state("currentPet().profile_details?.claims||[]")
            cf=lambda n: M.locator(f'form[data-form=r22Claim] [name={n}]')
            def claims():
                state("close()");page.locator('[data-tab=fund]').first.click();page.locator('#screen [data-r18-panel=fund] [data-action=r22Claims]').click();page.wait_for_selector('.modal [data-r22-sheet]')
            def pick(name,value): M.locator(f'.r17-chip:has(input[name={name}][value="{value}"]) span').first.click()
            def save(): submit('r22Claim')
            def order_ok():
                return state("""(()=>{const bad=[];document.querySelectorAll('.modal button[type=submit]').forEach(s=>{[...s.parentElement.children].filter(b=>b.tagName==='BUTTON'&&b.type!=='submit'&&r21IsBack(b)).forEach(b=>{if(s.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)bad.push(s.textContent)})});return bad})()""")

            # Tile in the Fund page's existing tool panel; empty list.
            page.locator('[data-tab=fund]').first.click();tile=page.locator('#screen [data-r18-panel=fund] [data-action=r22Claims]')
            ok(tile.count()==1 and '保險理賠' in tile.inner_text(),'F01 tile in the Fund tools panel')
            ok(state("[...document.querySelectorAll('#screen [data-r18-panel=fund] .cl-tile')].map(b=>Math.round(b.getBoundingClientRect().height)).every(h=>h>=44)"),'Fund tool tiles are at least 44px')
            claims();ok(M.locator('[data-r22-empty]').count()==1,'empty list explains itself')
            # F02 start from a Fund expense: only this pet, last 180 days.
            act('r22FromFund');t=M.inner_text();ok('假資料皮膚科回診' in t and '假資料洗牙前檢查' not in t and 'fake kola' not in t,'F02 picks only this pet’s last-180-day expenses')
            eid=state("meta.state.fund_transactions.find(r=>r.note==='假資料皮膚科回診').id");act('r22UseFund',eid);page.wait_for_selector('.modal form[data-form=r22Claim]')
            ok(cf('visit_on').input_value()==plus(-ago) and cf('amount').input_value()=='3200' and '假資料皮膚科回診' in cf('title').input_value(),'F02 date, amount and title filled from the expense')
            ok(order_ok()==[],'claim form: back left, save right');ok(cf('amount').get_attribute('data-no-quick') is not None,'amount has no quick ±1 keys')
            ok(not cf('remind').is_checked(),'F06 Home reminder is off by default')
            # Real rendered date controls must stay readable in both browser engines.
            page.add_script_tag(path=str(ROOT/'tests/fixtures/contrast_audit.js'))
            appearance=state("localStorage.getItem('pawdays-appearance:'+appearanceScope())")
            themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
            for mode,accent,surface in themes:
                state("v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));applyAppearance()}",{'mode':mode,'accent':accent,'surface':surface})
                issues=state("__audit(document.querySelector('.r22-due-chips')).filter(x=>x.kind==='text')")
                ok(not issues,f'deadline text meets AA in {mode}/{accent}/{surface}: {issues}')
                ok(state("(()=>{const b=[...document.querySelectorAll('[data-r22-due]')].map(n=>n.getBoundingClientRect());return b.length===4&&b.every(r=>r.height>=44)&&Math.max(...b.map(r=>r.width))-Math.min(...b.map(r=>r.width))<=1})()"),'four deadline controls have equal widths and 44px targets')
            state("v=>{const k='pawdays-appearance:'+appearanceScope();if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v);applyAppearance()}",appearance)
            for width in [320,390,430]:
                page.set_viewport_size({'width':width,'height':844})
                ok(state("(()=>{const g=document.querySelector('.r22-due-chips');return g.scrollWidth<=g.clientWidth+1&&[...g.children].every(n=>n.scrollWidth<=n.clientWidth+1)})()"),f'deadline labels fit at {width}px')
                state("()=>{window.__r22Fonts=[...document.querySelectorAll('[data-r22-due]')].map(n=>[n.style.getPropertyValue('font-size'),n.style.getPropertyPriority('font-size')]);document.querySelectorAll('[data-r22-due]').forEach(n=>n.style.setProperty('font-size',parseFloat(getComputedStyle(n).fontSize)*2+'px','important'))}")
                ok(state("(()=>{const g=document.querySelector('.r22-due-chips');return g.scrollWidth<=g.clientWidth+1&&[...g.children].every(n=>n.scrollWidth<=n.clientWidth+1&&n.scrollHeight<=n.clientHeight+1)})()"),f'deadline labels wrap without clipping at 200% text / {width}px')
                state("()=>{document.querySelectorAll('[data-r22-due]').forEach((n,i)=>{const [v,p]=window.__r22Fonts[i];if(v)n.style.setProperty('font-size',v,p);else n.style.removeProperty('font-size')});delete window.__r22Fonts}")
            page.set_viewport_size({'width':390,'height':844})
            # wrong inputs
            before=cl()
            for field,val,msg in [('amount','12.5','整數'),('amount','0','1～9,999,999'),('approved','abc','整數'),('title','','請填寫看什麼')]:
                old=cf(field).input_value();state(f"document.querySelector('form[data-form=r22Claim] [name={field}]').removeAttribute('required')");cf(field).fill(val);save();toast(msg);ok(cl()==before,f'{field}={val!r} refused');cf(field).fill(old)
            cf('due_on').fill(plus(-10));save();toast('不能早於看診日')
            M.locator('[data-r22-due="0"]').click()
            ok(cf('due_on').input_value()=='' and cf('due_on').evaluate('(n)=>n.checkValidity()'),'optional date clear button restores a valid empty date')
            cf('remind').check();save();toast('請先填送件期限');cf('remind').uncheck()
            pick('insurer','__custom');save();toast('請寫保險公司名稱')
            cf('insurer_custom').fill('假資料保險')
            pick('status','paid');save();toast('實際入帳金額');pick('status','prep')
            # F04 docs, F05 deadline chip, F06 reminder, F09 claim number, F10 note
            M.locator('form[data-form=r22Claim] [name=doc_receipt]').check();M.locator('form[data-form=r22Claim] [name=doc_detail]').check()
            cf('doc_other').fill('假資料轉診單');M.locator('[data-r22-due="30"]').click();ok(cf('due_on').input_value()==plus(30-ago),'F05 “30 days after the visit” chip')
            cf('remind').check();cf('claim_no').fill('CLM-2611-001');cf('note').fill('假資料：記得附收據正本');save();toast('已新增理賠')
            c=cl()[0];ok(c['amount']==320000 and c['insurer']=='假資料保險' and c['claim_no']=='CLM-2611-001' and c['fund_id']==eid and c['remind'] and c['due_on']==plus(30-ago) and c['log']==[{'s':'prep','on':today}],'F01 saved: '+json.dumps(c,ensure_ascii=False)[:200])
            ok(state(f"meta.state.fund_transactions.find(r=>r.id==={json.dumps(eid)}).note")=='假資料皮膚科回診','F02 the original expense is unchanged')
            card=M.locator('.r22-item').first
            ok(card.locator('[data-r22-need]').inner_text()=='📎 文件還缺 4 項','F04 missing documents count: '+card.locator('[data-r22-need]').inner_text())
            ok(card.locator('[data-r22-due]').inner_text()==f'📅 送件期限 {plus(30-ago)}（還有 {30-ago} 天）','F05 deadline line')
            act('r22FromFund');ok('假資料皮膚科回診' not in M.inner_text(),'F02 an expense already used is not offered again');act('r22Back')
            # F06 Home reminder only within 7 days
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r22-home]').count()==0,'F06 no Home note 25 days out')
            claims();act('r22Edit',c['id']);cf('due_on').fill(plus(3));save();toast('已更新理賠')
            state("close()");page.locator('[data-tab=home]').first.click();ok('還有 3 天' in page.locator('#screen [data-r22-home]').inner_text(),'F06 Home note within 7 days')
            # F03 progress + timeline, F15 days since sending
            claims();act('r22Edit',c['id']);pick('status','sent');save();toast('已更新理賠')
            state("""(()=>{const p=currentPet();p.profile_details.claims[0].log=p.profile_details.claims[0].log.map(l=>l.s==='sent'?{...l,on:addDays(localDate(),-12)}:l);saveGuest();render()})()""")
            claims();card=M.locator('.r22-item').first;ok(card.locator('.r22-pill').inner_text().strip()=='📮 已送件' and card.locator('[data-r22-sent]').inner_text()=='⏳ 已送件 12 天','F03/F15 status pill and days since sending')
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-r22-home]').count()==0,'F06 Home note stops once sent')
            claims();act('r22Edit',c['id']);ok(M.locator('[data-r22-log] p').count()==2,'F03 progress timeline lists both steps')
            # F07 approved / paid; F08 deposit form prefilled, saved only by the owner
            pick('status','ok');cf('approved').fill('2,400');save();toast('已更新理賠')
            card=M.locator('.r22-item').first;ok('核准 NT$2,400（申請金額的 75%）' in card.locator('[data-r22-money]').inner_text(),'F07 approved share: '+card.locator('[data-r22-money]').inner_text())
            ok(card.locator('[data-r22-money] .money-pos').count()==1,'F07 approved amount is green')
            act('r22Edit',c['id']);pick('status','paid');cf('paid').fill('2400');save();toast('已更新理賠')
            ok(M.locator('[data-r22-need]').count()==0 and M.locator('[data-r22-empty]').count()==1,'F11 a paid claim leaves the “open” filter')
            act('r22Filter','done');ok(M.locator('.r22-item').count()==1,'F11 closed filter shows it');act('r22Filter','all');ok(M.locator('.r22-item').count()==1,'F11 all filter')
            ok(M.locator('[data-r22-stats]').inner_text()==f"{today[:4]} 年：1 件，申請 NT$3,200、核准 NT$2,400、已入帳 NT$2,400",'F12 year summary: '+M.locator('[data-r22-stats]').inner_text())
            n0=state("meta.state.fund_transactions.length")
            act('r22Edit',c['id']);act('r22Deposit',c['id']);page.wait_for_selector('.modal form[data-form=fund]')
            ok(M.locator('form[data-form=fund] [name=amount]').input_value()=='2400' and M.locator('[data-r22-deposit-note]').count()==1 and state("meta.state.fund_transactions.length")==n0,'F08 deposit form prefilled, nothing saved yet')
            submit('fund');page.wait_for_function(f"meta.state.fund_transactions.length==={n0+1}");ok(state("meta.state.fund_transactions.at(-1).kind")=='deposit','F08 the owner’s Save records the deposit')
            # F13 copy summary
            claims();act('r22Filter','all');act('r22Edit',c['id']);act('r22Copy',c['id']);cp=clip()
            ok(cp.startswith('假資料麻糬 保險理賠：假資料皮膚科回診') and '案件編號：CLM-2611-001' in cp and '已入帳：NT$2,400' in cp,'F13 summary text: '+cp)
            # status “not approved” rejects amounts
            claims();act('r22Filter','all');act('r22Edit',c['id']);pick('status','no');save();toast('不用填核准或入帳金額');state("close()")
            # second claim from scratch, then F14 delete with a second tap
            claims();act('r22New');cf('title').fill('假資料要刪的理賠');cf('amount').fill('500');save();toast('已新增理賠');act('r22Filter','all')
            did=[x for x in cl() if x['title']=='假資料要刪的理賠'][0]['id'];act('r22Edit',did);act('r22Del',did)
            ok(len(cl())==2 and '再按一次確認刪除' in M.locator('[data-action=r22Del]').inner_text(),'F14 first delete tap only asks');act('r22Del',did);page.wait_for_function("currentPet().profile_details.claims.length===1")
            ok(M.locator('[data-action=r22Del]').count()==0,'F14 no delete button on the list')
            # Reload keeps claims (guest storage).
            page.reload();page.wait_for_function("meta.state.pets.length===2");ok(len(cl())==1,'claims survive reload')
            # Other pet (US$)
            switch(B);claims();ok(M.locator('.r22-item').count()==0 and M.locator('[data-r22-stats]').count()==0,'pet B has none of pet A’s claims')
            act('r22FromFund');ok('fake kola vet' in M.inner_text() and '假資料' not in M.inner_text().replace('假資料可樂',''),'pet B sees only its own expense')
            eb=state("meta.state.fund_transactions.find(r=>r.note==='fake kola vet').id");act('r22UseFund',eb);ok(cf('amount').input_value()=='45.00' and 'US$' in M.locator('form[data-form=r22Claim]').inner_text(),'pet B claim in US$')
            cf('amount').fill('45.005');save();toast('2 位小數');cf('amount').fill('45.50');save();toast('已新增理賠')
            ok('US$45.50' in M.locator('.r22-item').first.inner_text(),'pet B card in US$')
            for tab in ['home','diary','health','walk','fund']:
                state("close()");pd_nav(page,tab);sc=page.locator('#screen').inner_text()
                ok(not any(m in sc for m in ['假資料皮膚科回診','假資料：麻糬看完醫生','假資料保險']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in sc and 'NT$' not in sc,'pet B Fund page shows only US$')
            switch(A);page.locator('[data-tab=fund]').first.click();sc=page.locator('#screen').inner_text();ok('NT$' in sc and 'US$' not in sc,'pet A Fund page shows only NT$')
            # English
            cjk=re.compile(r'[㐀-鿿]')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            page.locator('[data-tab=fund]').first.click();ok('Insurance claims' in tile.inner_text(),'English tile')
            claims();act('r22Filter','all');t=M.locator('[data-r22-sheet]').inner_text();bad=[x for x in t.split('\n') if cjk.search(x.replace('假資料皮膚科回診','').replace('假資料保險','').replace('假資料麻糬',''))];ok(bad==[],f'English list: {bad}')
            act('r22Edit',c['id']);t=M.locator('[data-r22-sheet]').inner_text();bad=[x for x in t.split('\n') if cjk.search(x.replace('假資料皮膚科回診','').replace('假資料保險','').replace('假資料轉診單','').replace('假資料：記得附收據正本',''))];ok(bad==[],f'English form: {bad}')
            ok(cf('note').input_value()=='假資料：記得附收據正本','English keeps the owner’s note as typed')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")
            # Dark 390px
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action^=r22],.modal [data-r22-due],.modal button[type=submit]')].filter(e=>e.offsetParent).map(e=>[e.dataset.action||'x',Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            for name,open in [('list',lambda:act('r22Filter','all')),('form',lambda:(act('r22Filter','all'),act('r22Edit',c['id']))),('fromFund',lambda:act('r22FromFund'))]:
                claims();open();ok(fits(),f'dark {name} fits 390px');small=state(SMALL);ok(small==[],f'dark {name}: under 44px {small}')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'r22-dark-{name}.png'),full_page=True)
            state("close()");page.locator('[data-tab=fund]').first.click();ok(state('document.documentElement.scrollWidth<=390'),'dark Fund page fits')
            if SHOTS: page.screenshot(path=str(Path(SHOTS)/'r22-dark-fund.png'),full_page=True)
            state(f"meta.state.pets.find(p=>p.id==={json.dumps(B)}).profile_details={{...meta.state.pets.find(p=>p.id==={json.dumps(B)}).profile_details,stopped_on:localDate()}};0");switch(B)
            page.locator('[data-tab=fund]').first.click();ok(page.locator('#screen [data-action=r22Claims]').count()==0,'memorial pet: no claims tile')
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-22 insurance claims: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
