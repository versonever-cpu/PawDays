"""C100-051..060 (#31): care schedule and fund acceptance, one living fake dog and one rainbow fake cat, 390px, light and dark.
Care (051..055): month-end, leap day, 今天先略過, 復原這次完成, 補記 with an earlier date — all through the real forms.
Fund (056..060, Codex area, verify only): no goal yet, goal reached once, original currency, balance after a correction,
period summary across two pets. Guest mode only; nothing here touches a cloud account."""
from pathlib import Path
import os, shutil, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
fails=[]
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
def at(p,day):p.clock.set_fixed_time(day+'T19:00:00+08:00')
def boot(pw,dark,day):
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',color_scheme='dark' if dark else 'light')
    at(p,day);errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k],key:i=>Object.keys(__store)[i]??null,get length(){return Object.keys(__store).length}}});window.PAWDAYS_CONFIG={}}""")
    p.add_script_tag(content=(ROOT/'app.js').read_text())
    p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button:not([type=button])').click()
    p.wait_for_function('meta.state.pets.length===1')
    p.evaluate("""()=>{meta.state.pets.push({id:'c100-cat',name:'彩虹假貓咪咪',species:'cat',joined_on:'2015-01-01',fund_target_minor:0,profile_details:{stopped_on:'2026-10-01'}});saveGuest();meta.tab='home';render()}""")
    p.wait_for_timeout(150)
    return b,p,errs
def close(p):
    p.evaluate("close&&close()");p.wait_for_timeout(100)
def tab(p,t):
    close(p);p.evaluate(f"meta.tab='{t}';render()");p.wait_for_timeout(200)
def layout(p,tag,scope='.modal'):
    r=p.evaluate("""s=>{const m=document.querySelector(s)||document.getElementById('screen');
      const small=[...m.querySelectorAll('button:not([hidden]),[role=button]')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.trim().slice(0,14));
      const cut=[...m.querySelectorAll('button,label,legend,small,strong')].filter(e=>e.offsetParent&&!e.closest('.pd-ic,[data-ic]')&&e.textContent.trim().length>2&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflow!=='visible').map(e=>e.textContent.trim().slice(0,14));
      return {over:document.documentElement.scrollWidth>innerWidth,small,cut}}""",scope)
    ok(not r['over'] and not r['cut'],f'{tag}: 390px, no sideways scroll, no clipped text {r["cut"][:4]}')
    ok(not r['small'],f'{tag}: buttons at least 44px tall {r["small"][:5]}')
def add_routine(p,title,every,unit,due,anchor):
    tab(p,'health');p.locator('.care-routines [data-action=addRoutine]').first.click();p.wait_for_timeout(200)
    f=p.locator('form[data-form=routine]');f.locator('[data-action=routinePreset][data-id=custom]').click();f.locator('[name=title]').fill(title);f.locator('[name=repeat_every]').fill(str(every))
    f.locator('[name=repeat_unit]').select_option(unit);f.locator('[name=next_due_on]').fill(due);f.locator('[name=anchor]').select_option(anchor)
    f.locator('button[type=submit]:not([data-with-calendar])').click();p.wait_for_timeout(300)
    return p.evaluate(f"meta.state.care_routines.find(r=>r.title==={title!r})")
def routine(p,title):return p.evaluate(f"meta.state.care_routines.find(r=>r.title==={title!r})")
def done(p,rid):
    tab(p,'health');p.locator(f'.care-routines [data-action=routineDone][data-id="{rid}"]').first.click();p.wait_for_timeout(300)
def care_records(p,title):return p.evaluate(f"meta.state.health_records.filter(r=>r.pet_id===currentPet().id&&((r.note||'')+'｜').startsWith('例行照護｜'+{title!r}+'｜')).map(r=>r.occurred_on).sort()")
def money_text(p):return p.locator('#screen [data-fund-savings] .figure').inner_text()

for dark in (False,True):
    T='dark' if dark else 'light'
    with sync_playwright() as pw:
        # ---------- 051 月底: monthly on the 31st, fixed date vs after-done ----------
        b,p,errs=boot(pw,dark,'2027-01-31')
        fx=add_routine(p,'假驅蟲固定','1','month','2027-01-31','fixed');af=add_routine(p,'假驅蟲順延','1','month','2027-01-31','after_done')
        layout(p,f'{T} 051 health page with routines','#screen')
        done(p,fx['id']);done(p,af['id'])
        r1,r2=routine(p,'假驅蟲固定'),routine(p,'假驅蟲順延')
        ok(r1['next_due_on']=='2027-02-28' and r2['next_due_on']=='2027-02-28',f'{T} 051 done on 1/31 → next 2/28 for both (no 3/3 overflow) {r1["next_due_on"]},{r2["next_due_on"]}')
        at(p,'2027-02-28');tab(p,'health');done(p,fx['id']);done(p,af['id'])
        r1,r2=routine(p,'假驅蟲固定'),routine(p,'假驅蟲順延')
        ok(r1['next_due_on']=='2027-03-31',f'{T} 051 固定日期 goes back to 3/31 after a short month (no drift) {r1["next_due_on"]}')
        ok(r2['next_due_on']=='2027-03-28',f'{T} 051 從完成那天往後算 continues from 2/28 → 3/28, as the form says {r2["next_due_on"]}')
        pv=p.evaluate("routineDates(meta.state.care_routines.find(r=>r.title==='假驅蟲固定'),6)")
        ok(pv==['2027-03-31','2027-04-30','2027-05-31','2027-06-30','2027-07-31','2027-08-31'],f'{T} 051 preview of the fixed schedule keeps month-ends {pv}')
        ok(care_records(p,'假驅蟲固定')==['2027-01-31','2027-02-28'],f'{T} 051 each completion writes one timeline record on its own day')
        b.close()
        # ---------- 052 閏日: yearly fixed on 2/29 ----------
        b,p,errs2=boot(pw,dark,'2028-02-29');errs+=errs2
        ly=add_routine(p,'假疫苗閏日','1','year','2028-02-29','fixed')
        pv=p.evaluate(f"routineDates(meta.state.care_routines.find(r=>r.id==='{ly['id']}'),5)")
        ok(pv==['2028-02-29','2029-02-28','2030-02-28','2031-02-28','2032-02-29'],f'{T} 052 yearly 2/29: 2/28 in common years, back to 2/29 in leap years {pv}')
        done(p,ly['id']);ok(routine(p,'假疫苗閏日')['next_due_on']=='2029-02-28',f'{T} 052 done on 2/29 → next 2029-02-28')
        at(p,'2029-02-28');done(p,ly['id']);ok(routine(p,'假疫苗閏日')['next_due_on']=='2030-02-28',f'{T} 052 2029 → 2030-02-28')
        tab(p,'health');p.evaluate("document.querySelectorAll('.care-routines details').forEach(d=>d.open=true)");t=p.locator('.care-routines').inner_text()
        ok('假疫苗閏日' in t and '2/28' in t and 'NaN' not in t and 'undefined' not in t and 'Invalid' not in t,f'{T} 052 the routine row reads cleanly and shows 2/28 {t[:200]!r}')
        b.close()
        # ---------- 053 略過 / 054 撤銷 / 055 歷史日期 ----------
        b,p,errs3=boot(pw,dark,'2026-11-30');errs+=errs3
        sk=add_routine(p,'假梳毛','1','day','2026-11-30','after_done')
        tab(p,'home');btn=p.locator(f'#screen [data-action=pdRoutineSkip][data-id="{sk["id"]}"]')
        ok(btn.count()==1,f'{T} 053 home list offers 今天先略過 for the routine')
        if btn.count():
            btn.first.click();p.wait_for_timeout(250)
            r=routine(p,'假梳毛');t=p.locator(f'#screen [data-task-id^="routine:{sk["id"]}"]').first.inner_text()
            ok(r['next_due_on']=='2026-11-30' and not r.get('last_done_on') and care_records(p,'假梳毛')==[],f'{T} 053 skip changes nothing in the schedule and writes no record')
            ok('已略過' in t and '取消略過' in t,f'{T} 053 the row reads 已略過 with 取消略過 {t[:40]!r}')
            layout(p,f'{T} 053 home with a skipped task','#screen')
            at(p,'2026-12-01');tab(p,'home');t=p.locator(f'#screen [data-task-id^="routine:{sk["id"]}"]').first.inner_text()
            ok('已略過' not in t and '今天先略過' in t,f'{T} 053 next day the task is back (skip is for one day only) {t[:40]!r}')
            at(p,'2026-11-30')
        # 054 undo a completion
        un=add_routine(p,'假剪指甲','2','week','2026-11-30','after_done')
        done(p,un['id']);a=routine(p,'假剪指甲')
        ok(a['next_due_on']=='2026-12-14' and care_records(p,'假剪指甲')==['2026-11-30'],f'{T} 054 done → next 12/14, one record')
        tab(p,'health');u=p.locator('#screen [data-action=routineUndo]')
        ok(u.count()==1,f'{T} 054 復原這次完成 shows after completing')
        u.first.click();p.wait_for_timeout(300);a=routine(p,'假剪指甲')
        ok(a['next_due_on']=='2026-11-30' and not a.get('last_done_on') and care_records(p,'假剪指甲')==[],f'{T} 054 undo restores 11/30 and removes the record {a["next_due_on"]} {care_records(p,"假剪指甲")}')
        ok(p.locator('#screen [data-action=routineUndo]').count()==0,f'{T} 054 the undo button goes away (no double undo)')
        # 055 backdated completion via 補記
        hs=add_routine(p,'假洗澡','14','day','2026-11-25','after_done')
        tab(p,'health');p.locator(f'.care-routines [data-action=editRoutine][data-id="{hs["id"]}"], .care-routines [data-id="{hs["id"]}"][data-action^=routineEdit]').first.click() if p.locator(f'.care-routines [data-action=editRoutine][data-id="{hs["id"]}"]').count() else p.evaluate(f"routineForm(meta.state.care_routines.find(r=>r.id==='{hs['id']}'))")
        p.wait_for_timeout(200);p.locator('[data-action=routineBackfill]').click();p.wait_for_timeout(200)
        f=p.locator('form[data-form=routineDone]');mx=f.locator('[name=done_on]').get_attribute('max')
        ok(mx=='2026-11-30',f'{T} 055 補記 date cannot be in the future (max {mx})')
        layout(p,f'{T} 055 補記 sheet')
        f.locator('[name=done_on]').fill('2026-11-27');f.locator('[name=note]').fill('假的補記');f.locator('button[type=submit]').click();p.wait_for_timeout(300)
        h=routine(p,'假洗澡')
        ok(h['last_done_on']=='2026-11-27' and h['next_due_on']=='2026-12-11',f'{T} 055 補記 11/27 → next counts from 11/27 (12/11) {h["last_done_on"]},{h["next_due_on"]}')
        ok(care_records(p,'假洗澡')==['2026-11-27'],f'{T} 055 timeline record is dated 11/27, not today {care_records(p,"假洗澡")} {p.evaluate("meta.state.health_records.map(r=>r.occurred_on+r.note)")}')
        p.evaluate(f"routineDoneModal(meta.state.care_routines.find(r=>r.id==='{hs['id']}'))");p.wait_for_timeout(150)
        mn=p.locator('form[data-form=routineDone] [name=done_on]').get_attribute('min')
        ok(mn=='2026-11-27',f'{T} 055 a second 補記 cannot go before the last completion (min {mn})')
        close(p)
        # rainbow cat: none of the dog's routines
        p.evaluate("changePet('c100-cat');meta.tab='health';render()");p.wait_for_timeout(200)
        ok(p.evaluate("routineRows().length")==0 and p.locator('#screen [data-action=routineDone]').count()==0,f'{T} 051-055 rainbow cat sees none of the dog\'s routines')
        p.evaluate("changePet(meta.state.pets[0].id)");b.close()
        # ---------- 056..060 基金 (verify only) ----------
        b,p,errs4=boot(pw,dark,'2026-11-30');errs+=errs4
        def set_goal(n,cur=None):
            tab(p,'fund');p.locator('#screen [data-action=fundGoal]').first.click();p.wait_for_timeout(150)
            g=p.locator('form[data-form=fcGoal]')
            if cur:g.locator('[name=currency]').select_option(cur)
            g.locator('[name=amount]').fill(str(n));g.locator('button[type=submit]').click();p.wait_for_timeout(300)
        set_goal(0);close(p);tab(p,'fund');t=p.locator('#screen').inner_text()
        ok(p.evaluate("fundSavings().goal")==0,f'{T} 056 goal can be set to 0 in the per-currency goal sheet (尚無目標) {p.evaluate("fundSavings().goal")}')
        ok('尚未設定' in t and 'NaN' not in t and 'Infinity' not in t,f'{T} 056 no goal yet: shows 尚未設定, no NaN／Infinity')
        ok(p.locator('#screen [data-goal-eta]').count()==0,f'{T} 056 no goal → no 「大約幾年幾月達成」 estimate')
        layout(p,f'{T} 056 fund page (empty)','#screen')
        def entry(kind,amt,day='2026-11-30',note=''):
            tab(p,'fund');p.locator(f'#screen [data-action={"fundDeposit" if kind=="d" else "fundExpense"}]').first.click();p.wait_for_timeout(150)
            f=p.locator('form[data-form=fund]');f.locator('[name=amount]').fill(str(amt));f.locator('[name=occurred_on]').fill(day)
            if note:f.locator('[name=note]').fill(note)
            f.locator('button:not([type=button])').last.click();p.wait_for_timeout(300)
        # 057 goal 1000, deposit 600 + 400 → celebrate once; another deposit → no second celebration
        set_goal(1000);close(p)
        ok(p.evaluate("fundSavings().goal")==100000,f'{T} 057 goal saved as NT$1,000 (per-currency goal)')
        entry('d',600,note='假存入一');ok(p.locator('[data-goal-celebrate]').count()==0,f'{T} 057 600／1000: no celebration yet')
        entry('d',400,note='假存入二');cel=p.locator('[data-goal-celebrate]').count()
        ok(cel==1,f'{T} 057 reaching 1000 shows the celebration once')
        if cel:layout(p,f'{T} 057 celebration sheet')
        close(p);entry('d',50,note='假存入三')
        ok(p.locator('[data-goal-celebrate]').count()==0 and p.evaluate("(Object.values(currentPet().profile_details||{}).find(v=>v&&Array.isArray(v.goals))?.goals||[]).reduce((n,g)=>n+g.history.length,0)")==1,f'{T} 057 going past the goal does not celebrate again (history {p.evaluate("(Object.values(currentPet().profile_details||{}).find(v=>v&&Array.isArray(v.goals))?.goals||[]).reduce((n,g)=>n+g.history.length,0)")})')
        # 059 correct an entry: 400 → 40, balance and period summary follow, no extra row
        tab(p,'fund');rid=p.evaluate("meta.state.fund_transactions.find(r=>r.note==='假存入二').id")
        p.locator(f'#screen [data-action=editFund][data-id="{rid}"]').first.click();p.wait_for_timeout(150)
        f=p.locator('form[data-form=fundEdit]');f.locator('[name=amount]').fill('40');f.locator('button:not([type=button])').last.click();p.wait_for_timeout(300)
        st=p.evaluate("({n:meta.state.fund_transactions.filter(r=>r.pet_id===currentPet().id).length,bal:moneyBalance(),amt:meta.state.fund_transactions.find(r=>r.note==='假存入二').amount_minor})")
        ok(st=={'n':3,'bal':69000,'amt':4000},f'{T} 059 after correcting 400 → 40: still 3 rows, balance 690 {st}')
        tab(p,'fund');ok('690' in money_text(p),f'{T} 059 the fund page shows the corrected balance {money_text(p)!r}')
        entry('e',-120,note='假回診');tab(p,'fund');p.locator('#screen [data-action=fundPeriod]').click();p.wait_for_timeout(200)
        s=p.locator('.fund-period-summary').inner_text().replace('\n',' ')
        ok('690' in s and '120' in s and '570' in s,f'{T} 059 period summary: 存入 690, 支出 120, 期末 570 {s[:120]!r}')
        layout(p,f'{T} 059 period summary sheet')
        # 060 across pets: a second living dog's money stays out of dog1's summary; 合併 adds same-currency pets only
        p.evaluate("""()=>{meta.state.pets.push({id:'c100-dog2',name:'假犬二號',species:'dog',joined_on:'2020-01-01',fund_target_minor:0,profile_details:{}});saveGuest()}""")
        p.evaluate("changePet('c100-dog2')");entry('d',300,'2026-11-29','假二號存入')
        # 058 original currency: dog2 also records US$12.34 through the 原幣別帳本 entry; it stays in USD, never converted
        tab(p,'fund');p.locator('#screen [data-action=fcOpen]').first.click();p.wait_for_timeout(200);p.locator('.modal [data-action=fcEntry]').click();p.wait_for_timeout(200)
        f=p.locator('form[data-form=fcEntry]');f.locator('[name=currency]').select_option('USD');f.locator('[name=kind]').select_option('deposit')
        f.locator('[name=amount]').fill('12.34');f.locator('[name=note]').fill('假美元');layout(p,f'{T} 058 original-currency entry sheet')
        f.locator('button[type=submit]').click();p.wait_for_timeout(350)
        usd=p.evaluate("meta.state.fund_transactions.filter(r=>r.note==='假美元').map(r=>[r.amount_minor,r.record_currency,r.pet_id])")
        ok(usd==[[1234,'USD','c100-dog2']],f'{T} 058 US$12.34 stored as 1234 cents tagged USD on dog2 {usd}')
        close(p);tab(p,'fund');ft=money_text(p)
        ok('300' in ft and '12.34' not in ft and '1,534' not in ft,f'{T} 058 dog2 NT$ balance stays NT$300; USD is not added or converted {ft!r}')
        p.evaluate("changePet(meta.state.pets[0].id)");tab(p,'fund');p.locator('#screen [data-action=fundPeriod]').click();p.wait_for_timeout(200)
        s=p.locator('.fund-period-summary').inner_text()
        ok('570' in s and '870' not in s,f'{T} 060 dog1 period summary leaves out dog2 ({s[-40:]!r})')
        ok(p.evaluate("[...document.querySelectorAll('.modal .entry')].every(e=>!e.textContent.includes('假二號')&&!e.textContent.includes('假美元'))"),f'{T} 060 dog1 period rows show none of dog2\'s entries')
        close(p);p.locator('#screen [data-action=fundSavingsMode][data-id=combined]').click();p.wait_for_timeout(250)
        cmb=p.evaluate("({bal:fundSavings().balance,n:fundSavings().pets.map(x=>x.name)})")
        ok(cmb['bal']==57000+30000 and '假犬二號' in cmb['n'],f'{T} 060 合併 mode sums both dogs in NT$ only (870, the US$12.34 left out) {cmb}')
        layout(p,f'{T} 060 fund page combined','#screen')
        p.locator('#screen [data-action=fundSavingsMode][data-id=separate]').click();p.wait_for_timeout(200)
        p.evaluate("changePet('c100-cat')");tab(p,'fund');t=p.locator('#screen').inner_text()
        ok('假二號' not in t and '假存入' not in t,f'{T} 056-060 rainbow cat\'s fund page shows none of the dogs\' entries')
        ok(not errs,f'{T} no page errors {errs[:2]}')
        b.close()
print('C100 care/fund:',('PASS' if not fails else f'FAIL {len(fails)}'))
sys.exit(1 if fails else 0)
