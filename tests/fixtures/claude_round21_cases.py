"""Claude round 21 (2026-11-17): sixteen additions inside the 🛒 supplies tool (C-R21-F01..F16), fake pets only.
Guest mode on a local origin; every new button and field is operated through the Health tab's supplies tile.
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
_start='/* BEGIN GENERATED CLAUDE ROUND 21 — edit features/claude-round21.js */';_end='/* END GENERATED CLAUDE ROUND 21 */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-round21.js').read_text().rstrip()
assert _app.count(_start)==1 and _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_round21.cjs before testing'
assert __import__('re').sub(r'/\* BEGIN GENERATED CLAUDE (?:ROUND 2[2-9]|ROUND 3\d)[\s\S]*/\* END GENERATED CLAUDE (?:ROUND 2[2-9]|ROUND 3\d) \*/\s*$','',_app).rstrip().endswith(_end) and _app.index('/* END GENERATED CLAUDE ROUND 18 */')<_app.index(_start),'the round-21 block must follow round 18 and come before any later Claude round only'
print('PASS claude round-21 block is in sync and is the last block of app.js')
SHOTS=os.environ.get('PAWDAYS_R21_SHOTS')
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
            if page.locator('#screen [data-action=fcOpen]').count():  # GPT CC4 original-currency ledger owns the default currency since 11/17 20:xx
                page.locator('#screen [data-action=fcOpen]').click();page.locator('[data-fc-sheet] [data-action=fcDefault]').first.click()
                page.locator('form[data-form=fcDefault] [name=currency]').select_option('USD');page.locator('form[data-form=fcDefault] button[type=submit]').click()
            else: state("handleAction('fundGoal')");M.locator('select[name=currency]').select_option('USD');submit('goal')
            page.wait_for_function("petCurrency(meta.state.pets.find(p=>p.name==='假資料可樂'))==='USD'");state("close()");switch(A)
            state("""async([A,B])=>{const t=localDate();await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料麻糬存入',occurred_on:t});
              await write('fund_transactions',{pet_id:B,kind:'deposit',amount_minor:2550,note:'fake kola deposit',occurred_on:t});await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：麻糬吃新飼料'});render()}""",[A,B])

            # F01 / F08 / F13: spare packs, lot and after-opening days through the normal add form.
            sheet();act('supplyAdd');ok(M.locator('[data-r21-more]').count()==1 and M.locator('[data-action=r21SupDel]').count()==0,'add form has the packs section and no delete button')
            for n in ['r21_spare','r21_open']: ok(sf(n).get_attribute('data-no-quick') is not None,f'{n} has no −1/＋1 quick keys')
            ok(not sf('r21_paused').is_checked(),'F12 pause switch is off by default')
            sf('name').fill('假資料乾飼料');sf('opened_on').fill(plus(-10));sf('days').fill('30');sf('r21_spare').fill('2');sf('r21_lot').fill('L2611A')
            M.locator('[data-r21-open-days="30"]').click();ok(sf('r21_open').input_value()=='30','F13 30-day chip fills the field')
            M.locator('[data-r21-open-days="0"]').click();ok(sf('r21_open').input_value()=='','F13 clear chip empties the field')
            M.locator('[data-r21-open-days="30"]').click();save_supply();page.wait_for_selector('.modal [data-sup-sheet] .sup-item')
            s=one('假資料乾飼料');sid=s['id'];r=s['r21']
            ok(r['spare']==2 and r['lot']=='L2611A' and r['open_days']==30 and r['paused'] is False and r['buys']==[],f'F01/F08/F13 saved inside the item: {r}')
            ok(line(sid,'data-r21-spare')=='🏠 家裡還有備品 2 包（還沒開封）','F01 row shows the spares: '+line(sid,'data-r21-spare'))
            ok(line(sid,'data-r21-lot')=='🏷️ 這包批號：L2611A','F08 row shows the lot')
            ok(line(sid,'data-r21-open')==f'🥫 開封後請在 {plus(20)} 前用完（還有 20 天）','F13 after-opening line: '+line(sid,'data-r21-open'))
            ok(row(sid).locator('[data-action=supplyDelete]').count()==0,'fix: no delete button on the list any more')
            # wrong inputs are refused and nothing changes
            for field,val,msg in [('r21_spare','abc','格式不正確'),('r21_spare','100','0～99'),('r21_open','0','1～365'),('r21_open','2.5','格式不正確'),('r21_lot','L'*41,'最多 40')]:
                state("close()");sheet();row(sid).locator('[data-action=supplyEdit]').click()
                state(f"document.querySelector('form[data-form=supply] [name={field}]').removeAttribute('maxlength')");sf(field).fill(val);save_supply();toast(msg)
                ok(one('假資料乾飼料')['r21']==r,f'{field}={val!r} refused, nothing saved')
            # the original edit form (name change) keeps the round-21 data
            state("close()");sheet();row(sid).locator('[data-action=supplyEdit]').click();sf('name').fill('假資料雞肉乾飼料');save_supply()
            page.wait_for_function("currentPet().profile_details.supplies.some(s=>s.name==='假資料雞肉乾飼料')");ok(one('假資料雞肉乾飼料')['r21']==r,'editing the name keeps spares, lot and after-opening days')

            # F02 one tap uses a spare pack; F11 undo needs a second tap.
            sheet();row(sid).locator('[data-action=supplyRefill]').click();toast('備品剩 1 包')
            s=one('假資料雞肉乾飼料');ok(s['opened_on']==today and s['history']==[plus(-10)] and s['r21']['spare']==1 and s['r21']['lot']=='','F02 restock today: spare 2→1, new pack has no lot yet')
            ok(s['r21']['undo']['opened_on']==plus(-10) and s['r21']['undo']['spare']==2,'F11 undo point kept')
            act('r21Buy',sid);page.wait_for_selector('.modal form[data-form=r21Buy]');u=M.locator('[data-action=r21Undo]')
            ok('復原上一次開封' in u.inner_text() and plus(-10) in u.inner_text(),'F11 undo button names the date: '+u.inner_text());u.click()
            ok(u.inner_text().strip()=='再按一次確認復原' and one('假資料雞肉乾飼料')['opened_on']==today,'F11 first tap only asks')
            u.click();page.wait_for_function(f"currentPet().profile_details.supplies[0].opened_on==={json.dumps(plus(-10))}")
            s=one('假資料雞肉乾飼料');ok(s['history']==[] and s['r21']['spare']==2 and s['r21']['lot']=='L2611A' and 'undo' not in s['r21'],'F11 second tap restores date, spares and lot')
            ok(M.locator('[data-action=r21Undo]').count()==0,'F11 undo is gone after use (one level only)')

            # F03-F07 "record a restock" sheet: wrong inputs first.
            def buy(**kw):
                state("close()");sheet();act('r21Buy',sid);page.wait_for_selector('.modal form[data-form=r21Buy]')
                if kw.get('nomax'): state("document.querySelector('form[data-form=r21Buy] [name=on]').removeAttribute('max')")
                for k in ['on','qty','price','expires','lot']:
                    if k in kw: bf(k).fill(kw[k])
                if kw.get('opened') is False: bf('opened').uncheck()
                if 'shop' in kw:
                    if kw['shop'].startswith('+'): shop_chip('__custom');bf('r21_shop_custom').fill(kw['shop'][1:])
                    else: shop_chip(kw['shop'])
                save_buy()
            before=one('假資料雞肉乾飼料')
            for kw,msg in [(dict(on=plus(-12)),'不能早於目前這包'),(dict(on=plus(-10)),'已經記過開封'),(dict(on=plus(2),nomax=True),'未來'),(dict(on=plus(-3),opened=False),'買了幾包'),
                           (dict(on=plus(-3),price='800'),'也填買了幾包'),(dict(on=plus(-3),qty='1',price='12.5'),'整數'),(dict(on=plus(-3),qty='abc'),'格式不正確'),
                           (dict(on=plus(-3),qty='1',expires=plus(-5)),'有效期限不能早於'),(dict(on=plus(-3),qty='1',opened=False,expires=plus(100)),'等開封時再填'),(dict(on=plus(-3),qty='1',shop='+'),'請寫店家名稱')]:
                buy(**kw);toast(msg);ok(one('假資料雞肉乾飼料')==before,f'refused {kw}: nothing saved')
            ok(M.locator('[data-r21-nobuys]').count()==1,'F10 empty purchase history says so')
            # valid: back-dated opening with 2 packs bought, price with comma, custom shop, new expiry and lot
            buy(on=plus(-3),qty='2',price='1,700',shop='+假資料寵物店',expires=plus(200),lot='L2612B');toast('已記錄')
            s=one('假資料雞肉乾飼料');ok(s['opened_on']==plus(-3) and s['history']==[plus(-10)] and s['expires_on']==plus(200) and s['r21']['spare']==3 and s['r21']['lot']=='L2612B','F03/F06 back-dated opening, expiry and lot; spares 2+2−1=3: '+json.dumps(s['r21'],ensure_ascii=False)[:200])
            ok(s['r21']['buys']==[{'on':plus(-3),'qty':2,'price':170000,'shop':'假資料寵物店','lot':'L2612B'}],'F04/F05 purchase saved in NT$ minor units with the shop')
            # buy-only (kept as spares) with the remembered shop chip
            buy(on=today,qty='1',price='900',opened=False,shop='假資料寵物店');toast('備品共 4 包')
            s=one('假資料雞肉乾飼料');ok(s['opened_on']==plus(-3) and s['r21']['spare']==4 and len(s['r21']['buys'])==2,'F07 buy-only adds to spares and keeps the opened date')
            sheet()
            ok(line(sid,'data-r21-last')==f'🧾 上次購買 {today}：1 包 · NT$900 · 在 假資料寵物店','F05 last purchase line: '+line(sid,'data-r21-last'))
            ok(line(sid,'data-r21-trend')=='▲ 每包比上次多 NT$50（NT$850 → NT$900）' and row(sid).locator('[data-r21-trend=up]').count()==1,'F14 unit price compared: '+line(sid,'data-r21-trend'))
            ok(line(sid,'data-r21-year').startswith('📆 過去一年記了 2 次購買、共 3 包；有填價格的合計 NT$2,600；以最近價格和約 30 天估算，每天約 NT$30.0'),'F15 year line: '+line(sid,'data-r21-year'))
            ok(M.locator('[data-r21-total]').inner_text().startswith('過去一年你記下的用品花費：NT$2,600（2 筆有填價格'),'F15 list total: '+M.locator('[data-r21-total]').inner_text())
            neg=state("getComputedStyle(document.documentElement).getPropertyValue('--money-neg').trim()")
            ok(row(sid).locator('[data-r21-trend=up].money-neg').count()==1 and state(f"getComputedStyle(document.querySelector('[data-sup=\"{sid}\"] [data-r21-trend]')).color")!=state(f"getComputedStyle(document.querySelector('[data-sup=\"{sid}\"] [data-r21-year]')).color"),'F14 dearer price is red (owner 11/17 21:0x)')
            act('r21Buy',sid);page.wait_for_selector('.modal form[data-form=r21Buy]')
            ok(M.locator('[data-r21-buys] p').all_inner_texts()==[f'🧾 {today} 買 1 包 · NT$900 · 假資料寵物店',f'🧾 {plus(-3)} 買 2 包 · NT$1,700 · 假資料寵物店 · 批號 L2612B'],'F10 purchases newest first: '+str(M.locator('[data-r21-buys] p').all_inner_texts()))
            ok(M.locator('[data-r21-opens] p').all_inner_texts()==[f'📦 {plus(-3)} 開封（前一包用了 7 天）',f'📦 {plus(-10)} 開封'],'F10 openings with days used')
            ok(M.locator('.r17-chip:has(input[name=r21_shop][value="假資料寵物店"])').count()==1,'F05 earlier shop offered as a chip')
            # F09 copy pack details
            act('r21CopyPack',sid);c=clip();ok(c==f'假資料麻糬：假資料雞肉乾飼料\n開封日：{plus(-3)}\n批號：L2612B\n有效期限：{plus(200)}\n最近購買：{today} · 假資料寵物店 · NT$900','F09 copied text: '+c)

            # F16 shopping list notes spares and the last shop; F12 pause removes the item from lists and reminders.
            state("close()");sheet();act('supplyAdd');sf('name').fill('假資料罐頭');sf('opened_on').fill(plus(-13));sf('days').fill('14');sf('expires_on').fill(plus(2));sf('remind').check();save_supply()
            page.wait_for_function("currentPet().profile_details.supplies.some(s=>s.name==='假資料罐頭')");cid=one('假資料罐頭')['id']
            buy_id=cid;state("close()");sheet();act('r21Buy',cid);page.wait_for_selector('.modal form[data-form=r21Buy]');bf('opened').uncheck();bf('qty').fill('1');shop_chip('__custom');bf('r21_shop_custom').fill('假資料超市');save_buy();toast('備品共 1 包')
            sheet();act('supplyCopy');c=clip();ok('☐ 假資料罐頭（剩 1 天，效期 還有 2 天，家裡還有備品 1 包，上次在 假資料超市 買）' in c and '雞肉乾飼料' not in c,'F16 shopping list notes: '+c)
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-sup-exp-note]').count()==1,'home expiry reminder shows before pausing')
            page.locator('[data-tab=health]').first.click();tile=page.locator('#screen [data-cl-tools=top] [data-action=supplyOpen].cl-tile');ok('快用完' in tile.inner_text(),'health tile counts it before pausing')
            sheet();row(cid).locator('[data-action=supplyEdit]').click();sf('r21_paused').check();save_supply();page.wait_for_function(f"currentPet().profile_details.supplies.find(s=>s.id==={json.dumps(cid)}).r21.paused===true")
            ok(row(cid).locator('.sup-pill').inner_text()=='⏸ 已暫停' and row(cid).locator('[data-r21-paused-note]').count()==1,'F12 paused pill and note')
            ok(M.locator('[data-r21-paused-count]').inner_text()=='⏸ 1 項暫停追蹤' and M.locator('[data-action=supplyCopy]').count()==0,'F12 summary count; nothing left for the shopping list')
            state("close()");page.locator('[data-tab=home]').first.click();ok(page.locator('#screen [data-sup-exp-note]').count()==0,'F12 no home reminder while paused')
            page.locator('[data-tab=health]').first.click();ok('快用完' not in tile.inner_text() and '快過期' not in tile.inner_text(),'F12 health tile no longer counts it: '+tile.inner_text())
            state("handleAction('supplyCopy')");toast('目前沒有快用完')
            sheet();row(cid).locator('[data-action=supplyEdit]').click();sf('r21_paused').uncheck();save_supply();page.wait_for_function(f"currentPet().profile_details.supplies.find(s=>s.id==={json.dumps(cid)}).r21.paused===false")
            ok(row(cid).locator('.sup-pill').inner_text()!='⏸ 已暫停','F12 switching it off resumes tracking')
            # F13 states: 3 days after opening, opened 3 days ago -> today, warning colour
            row(sid).locator('[data-action=supplyEdit]').click();sf('r21_open').fill('3');save_supply();page.wait_for_selector(f'.modal [data-sup="{sid}"] [data-r21-open=soon]')
            ok(line(sid,'data-r21-open')==f'⚠️ 開封後請在 {today} 前用完（今天）','F13 today state: '+line(sid,'data-r21-open'))
            row(sid).locator('[data-action=supplyEdit]').click();sf('r21_open').fill('1');save_supply();page.wait_for_selector(f'.modal [data-sup="{sid}"] [data-r21-open=expired]')
            ok(line(sid,'data-r21-open')==f'⛔ 已超過開封後保存期限 2 天（{plus(-2)}）','F13 past state')
            # delete moved into the edit sheet with a second tap
            act('supplyAdd');sf('name').fill('假資料要刪的');save_supply();page.wait_for_function("currentPet().profile_details.supplies.length===3");did=one('假資料要刪的')['id']
            row(did).locator('[data-action=supplyEdit]').click();d=M.locator(f'[data-action=r21SupDel][data-id="{did}"]');d.click()
            ok(d.inner_text().strip().startswith('再按一次確認刪除') and len(sup())==3,'fix: first delete tap only asks');d.click();page.wait_for_function("currentPet().profile_details.supplies.length===2")
            ok(state("Math.round(document.querySelector('.modal')?document.querySelector('.modal .sup-item [data-action=r21Buy]').getBoundingClientRect().height:0)")>=44,'record-a-restock button is at least 44px')

            # Reload keeps everything (guest storage).
            page.reload();page.wait_for_function("meta.state.pets.length===2");ok(one('假資料雞肉乾飼料')['r21']['spare']==4 and len(one('假資料雞肉乾飼料')['r21']['buys'])==2,'round-21 data survives reload')

            # Other pet (US$): nothing of pet A, own currency, two decimals allowed.
            switch(B);sheet();ok('假資料' not in M.inner_text() or '假資料罐頭' not in M.inner_text(),'pet B list has none of pet A’s supplies')
            ok(M.locator('[data-r21-total]').count()==0,'pet B has no spending total')
            act('supplyAdd');sf('name').fill('fake kibble');sf('r21_spare').fill('1');save_supply();page.wait_for_function("currentPet().profile_details.supplies.length===1");kid=sup()[0]['id']
            state("close()");sheet();act('r21Buy',kid);page.wait_for_selector('.modal form[data-form=r21Buy]')
            ok(M.locator('.r17-chip:has(input[name=r21_shop][value="假資料寵物店"])').count()==0,'pet B does not see pet A’s shops');ok('US$' in M.locator('form[data-form=r21Buy]').inner_text(),'pet B price label in US$')
            bf('opened').uncheck();bf('qty').fill('1');bf('price').fill('12.505');save_buy();toast('2 位小數')
            bf('price').fill('12.50');save_buy();toast('備品共 2 包');sheet()
            ok(line(kid,'data-r21-last')==f'🧾 上次購買 {today}：1 包 · US$12.50','pet B purchase in US$: '+line(kid,'data-r21-last'))
            for tab in ['home','diary','health','walk','fund']:
                state("close()");pd_nav(page,tab);sc=page.locator('#screen').inner_text()
                ok(not any(m in sc for m in ['假資料麻糬存入','假資料：麻糬吃新飼料','假資料罐頭']),f'pet B {tab} page shows nothing of pet A')
            ok('US$' in sc and 'NT$' not in sc,'pet B Fund page shows only US$')
            switch(A);page.locator('[data-tab=fund]').first.click();sc=page.locator('#screen').inner_text();ok('NT$' in sc and 'US$' not in sc,'pet A Fund page shows only NT$')
            ok(state("meta.state.fund_transactions.length")==2,'supply purchases are not added to the Fund')

            # Owner 11/17 21:0x: save on the right, back on the left, in every pair we touch.
            def order_ok():
                return state("""(()=>{const bad=[];document.querySelectorAll('.modal button[type=submit]').forEach(s=>{const row=s.parentElement;[...row.children].filter(b=>b.tagName==='BUTTON'&&b.type!=='submit'&&r21IsBack(b)).forEach(b=>{if(s.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)bad.push(s.textContent+' before '+b.textContent)})});return bad})()""")
            sheet();row(sid).locator('[data-action=supplyEdit]').click();ok(order_ok()==[],'supply edit: back left, save right')
            r=state("(()=>{const f=document.querySelector('.modal form[data-form=supply] .form-actions');const k=[...f.children];return [k[0].textContent.trim(),k.at(-1).type]})()");ok(r[0]=='返回清單' and r[1]=='submit','supply edit: 返回清單 then 保存: '+str(r))
            state("close()");sheet();act('r21Buy',sid);page.wait_for_selector('.modal form[data-form=r21Buy]');ok(order_ok()==[],'record-a-restock: back left, save right')
            state("close()");sheet();act('supplyAdd');ok(order_ok()==[],'add supply: back left, save right');state("close()")
            for a in ['fundDeposit','fundExpense','addHealth','addDiary','addMedication','addWeight','addWalk']:
                try: state(f"handleAction('{a}')")
                except Exception: continue
                if M.count(): ok(order_ok()==[],f'{a}: no save button before a back button');state("close()")
            # Owner 11/17 21:0x: pinned notes at the very top of Home; tap to edit / save / delete.
            state("close()");page.locator('[data-tab=home]').first.click();page.locator('#screen [data-action=r17Tools]').click();page.locator('.modal .r17-tile[data-action=r17Pins]').click()
            M.locator('form[data-form=r17Add] [name=text]').fill('假資料不能吃雞肉');submit('r17Add');page.wait_for_function("r17Read().pets[meta.currentPet]?.pins.length===1")
            state("close()");page.locator('[data-tab=home]').first.click()
            ok(state("document.getElementById('screen').firstElementChild?.matches('[data-r17-home-pins]')"),'pins are the first thing on Home')
            pin=page.locator('#screen [data-r17-home-pins] [data-action=r17PinHome]').first;ok('假資料不能吃雞肉' in pin.inner_text() and pin.bounding_box()['height']>=44,'pin is a tap target of at least 44px')
            pin.click();page.wait_for_selector('.modal form[data-form=r17Item]');ok(order_ok()==[] and '回首頁' in M.locator('.r17-save-row').inner_text(),'pin edit sheet: ← 回首頁 left, 儲存 right')
            M.locator('form[data-form=r17Item] [name=text]').fill('假資料不能吃雞肉和牛肉');submit('r17Item');page.wait_for_function("!document.querySelector('.modal')")
            ok('假資料不能吃雞肉和牛肉' in page.locator('#screen [data-r17-home-pins]').inner_text(),'edited pin saved and back on Home')
            page.locator('#screen [data-action=r17PinHome]').first.click();act('r17ItemDelAsk');ok(state("r17Read().pets[meta.currentPet].pins.length")==1,'first delete tap only asks')
            act('r17ItemDelNow');page.wait_for_function("!document.querySelector('.modal')");ok(page.locator('#screen [data-r17-home-pins]').count()==0,'pin deleted from Home after the second tap')

            # English interface: our wording in English, the owner's shop and lot kept as typed.
            cjk=re.compile(r'[㐀-鿿]')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=en]').check(force=True);submit('locale');page.wait_for_function("isEnglishUI()");state("close()")
            sheet();ok(line(sid,'data-r21-spare')=='🏠 Spare at home: 4 packs unopened','English F01')
            ok(line(sid,'data-r21-last')==f'🧾 Last bought {today}: 1 pack · NT$900 · at 假資料寵物店','English F05 keeps the shop name: '+line(sid,'data-r21-last'))
            ok(line(sid,'data-r21-trend').startswith('▲ NT$50 more per pack'),'English F14');ok(line(sid,'data-r21-year').startswith('📆 Past year: 2 purchases, 3 packs'),'English F15')
            ok(M.locator('[data-r21-total]').inner_text().startswith('Supplies you recorded in the past year: NT$2,600'),'English list total')
            ok(' '.join(row(sid).locator('[data-action=r21Buy]').inner_text().split())=='🧾 Record a restock','English F03 button')
            act('r21Buy',sid);page.wait_for_selector('.modal form[data-form=r21Buy]');t=M.locator('[data-r21-sheet]').inner_text()
            bad=[x for x in t.split('\n') if cjk.search(x.replace('假資料寵物店','').replace('假資料超市','').replace('假資料麻糬','').replace('假資料雞肉乾飼料',''))];ok(bad==[],f'English restock sheet: no leftover Chinese in our wording: {bad}')
            state("close()");sheet();row(sid).locator('[data-action=supplyEdit]').click();t=M.locator('[data-r21-more]').inner_text();ok('Unopened spare packs' in t and 'Delete this item' in t and not cjk.search(t),'English edit section')
            state("close()");state("handleAction('language')");M.locator('input[name=locale_id][value=zh-TW]').check(force=True);submit('locale');page.wait_for_function("!isEnglishUI()");state("close()")

            # Dark appearance at 390px: list, edit sheet and restock sheet fit; new controls at least 44px.
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('dark');submit('appearance');state("close()")
            SMALL="()=>[...document.querySelectorAll('.modal [data-action^=r21],.modal [data-r21-open-days],.modal [data-action=supplyRefill]')].filter(e=>e.offsetParent).map(e=>[e.dataset.action||'chip',Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<44)"
            for name,open in [('list',lambda:None),('edit',lambda:row(sid).locator('[data-action=supplyEdit]').click()),('restock',lambda:act('r21Buy',sid))]:
                sheet();open();ok(fits(),f'dark {name} fits 390px');small=state(SMALL);ok(small==[],f'dark {name}: controls under 44px: {small}')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'r21-dark-{name}.png'),full_page=True)
            state("close()");state("handleAction('appearance')");M.locator('select[name=appearance_mode]').select_option('light');submit('appearance');state("close()")
            for name,open in [('list',lambda:None),('restock',lambda:act('r21Buy',sid))]:
                sheet();open();ok(fits(),f'light {name} fits 390px')
                if SHOTS: page.screenshot(path=str(Path(SHOTS)/f'r21-light-{name}.png'),full_page=True)
            # memorial pet: no restock button
            state(f"meta.state.pets.find(p=>p.id==={json.dumps(B)}).profile_details={{...meta.state.pets.find(p=>p.id==={json.dumps(B)}).profile_details,stopped_on:localDate()}};0");switch(B)
            state("handleAction('supplyOpen')");ok(M.locator('[data-action=r21Buy]').count()==0,'memorial pet: no restock button')
            ok(errors==[],'no page errors or dialogs: '+'; '.join(errors)[:300])
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude round-21 supplies additions: {passed} checks (guest mode, fake pets, Chromium unless PAWDAYS_BROWSER=webkit)')
