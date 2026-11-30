"""C100-021..030 (#31): quick log acceptance on the real entry points, one living fake dog and one rainbow fake cat.
Counts taps from the home screen, checks 未觀察 vs explicit 沒有, same-pet last value, a second entry, switching pets,
a failed save that keeps the form, and a retry/double tap that stores exactly one record. 390px, light and dark."""
from pathlib import Path
import os, shutil, json, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('C100_SHOTS','')) if os.environ.get('C100_SHOTS') else None
fails=[]
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
def boot(pw,dark):
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei',color_scheme='dark' if dark else 'light')
    p.clock.set_fixed_time('2026-11-30T19:00:00+08:00')
    errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    p.add_script_tag(content=(ROOT/'app.js').read_text())
    p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('假犬阿福');p.locator('form[data-form=pet] button:not([type=button])').click()
    p.wait_for_function('meta.state.pets.length===1')
    p.evaluate("""()=>{meta.state.pets.push({id:'c100-cat',name:'彩虹假貓咪咪',species:'cat',joined_on:'2015-01-01',fund_target_minor:0,profile_details:{stopped_on:'2026-10-01'}});saveGuest();meta.tab='home';render()}""")
    p.wait_for_timeout(200)
    return b,p,errs
OBS="meta.state.health_observations.filter(o=>o.pet_id===currentPet().id).map(o=>o.kind+':'+o.status)"
def home(p):p.evaluate("close&&close()");p.locator('[data-tab=home]:visible').first.click();p.wait_for_timeout(200)
def group(p,i):p.locator('[data-tab=health]:visible').first.click();p.wait_for_timeout(250);p.locator('[data-action=observationGroup]:visible').nth(i).click();p.wait_for_timeout(200);return p.locator('.modal').last
TICK=[0]
def tick(p):
    TICK[0]+=1;p.clock.set_fixed_time(f'2026-11-30T19:{TICK[0]:02d}:00+08:00')
def chip(m,name,val):m.locator(f'label:has(input[name={name}][value={val}])').click()
def layout(p,tag):
    r=p.evaluate("""()=>{const m=document.querySelector('.modal');const small=[...m.querySelectorAll('button:not([hidden]),label:has(>input[type=radio]),[role=button]')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent.trim().slice(0,12));
      const cut=[...m.querySelectorAll('button,label,legend,span')].filter(e=>e.offsetParent&&!e.closest('.pd-ic,[data-ic]')&&e.textContent.trim().length>2&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflow!=='visible').map(e=>e.textContent.trim().slice(0,12));
      return {over:document.documentElement.scrollWidth>innerWidth,small,cut,pm:m.querySelectorAll('[data-quick-step]').length}}""")
    ok(not r['over'] and not r['cut'],f'{tag}: 390px, no sideways scroll, no clipped text {r["cut"][:5]}')
    ok(not r['small'],f'{tag}: every tappable control is at least 44px tall {r["small"][:6]}')
    ok(r['pm']==0,f'{tag}: no unexplained −1／+1 keys')
    if 'cnt' in tag:
        c=p.evaluate("[...document.querySelectorAll('.modal [data-quick-for^=cnt_]')].map(b=>[...b.querySelectorAll('[data-quick-set]')].map(x=>x.textContent).join(','))")
        ok(c and all(x=='1,2,3,5,10' for x in c),f'{tag}: 次數 fields offer 1／2／3／5／10 picks {c}')
for dark in (False,True):
    TICK[0]=0
    T='dark' if dark else 'light'
    with sync_playwright() as pw:
        b,p,errs=boot(pw,dark)
        dog=p.evaluate('currentPet().id')
        # 021 喝水: 健康 → 飼糧｜補給 → 正常 → 儲存 = 4 taps from home
        tick(p);m=group(p,0);layout(p,f'{T} 021 飼糧 sheet')
        if OUT and not dark:p.screenshot(path=str(OUT/'c100_021_diet_light.png'))
        if OUT and dark:p.screenshot(path=str(OUT/'c100_021_diet_dark.png'))
        chip(m,'st_water','usual');m.locator('[data-batch-submit]').click();p.wait_for_timeout(300)
        ok(p.evaluate(OBS)==['water:usual'] and p.locator('.modal:visible').count()==0,f'{T} 021 water saved in 4 taps, sheet closes {p.evaluate(OBS)}')
        # 022 排泄: 健康 → 黃金｜泉水 → 便便成形 → 尿尿正常 → 儲存 = 5 taps
        home(p);tick(p);m=group(p,1);layout(p,f'{T} 022 排泄 sheet cnt')
        chip(m,'st_stool','formed');chip(m,'st_urine','usual')
        ok('2' in m.locator('[data-batch-submit]').inner_text(),f'{T} 022 save button says how many items: {m.locator("[data-batch-submit]").inner_text()}')
        m.locator('[data-batch-submit]').click();p.wait_for_timeout(300)
        ok(sorted(p.evaluate(OBS))==sorted(['water:usual','stool:formed','urine:usual']),f'{T} 022 stool+urine saved in 5 taps')
        # 023 體重: ＋記一筆 → 體重 → 4.25 → 保存 = 4 taps (+ typing)
        home(p);p.locator('#pd-fab').click();p.wait_for_timeout(200);p.locator('.modal').last.locator('button',has_text='體重').click();p.wait_for_timeout(250)
        layout(p,f'{T} 023 體重 sheet')
        f=p.locator('.modal').last;f.locator('[name=weight_value]').fill('4.25');f.locator('button[type=submit]').click();p.wait_for_timeout(300)
        w=p.evaluate("meta.state.health_records.filter(r=>r.pet_id===currentPet().id&&r.kind==='weight').map(r=>Number(r.value??r.weight_kg))")
        ok(w==[4.25],f'{T} 023 weight 4.25 kg saved from the ＋記一筆 sheet {w}')
        # 024 未觀察 stays its own state (single form), 025 沒有喝 is an explicit zero
        home(p);tick(p);m=group(p,0);m.locator('[data-action=observation][data-id=water]').click();p.wait_for_timeout(200)
        f=p.locator('.modal').last;f.locator('label:has(input[name=status][value=unobserved])').click();f.locator('button[type=submit]').click();p.wait_for_timeout(300)
        home(p);tick(p);m=group(p,0);chip(m,'st_water','none');m.locator('[data-batch-submit]').click();p.wait_for_timeout(300)
        rows=p.evaluate("meta.state.health_observations.filter(o=>o.kind==='water').map(o=>[o.status,o.amount])")
        ok(['unobserved',None] in rows and ['none',None] in rows,f'{T} 024/025 未觀察 and 沒有喝 are stored as different states, amount not forced to 0 {rows}')
        card=p.locator('[data-action=observationGroup]:visible').first.inner_text()
        ok('沒有喝' in card or '沒喝' in card,f'{T} 025 the card shows the latest explicit 沒有喝, not 正常: {card!r}')
        # 026 same-pet last value: the weight sheet now starts from 4.25; 帶入上次狀態 refills the last water state
        home(p);p.locator('#pd-fab').click();p.wait_for_timeout(200);p.locator('.modal').last.locator('button',has_text='體重').click();p.wait_for_timeout(250)
        t=p.locator('.modal').last.inner_text();ok('4.25' in t and '還沒有體重' not in t,f'{T} 026 weight sheet shows this pet\'s last weight')
        home(p);tick(p);m=group(p,0);m.locator('[data-action=observationBatchRepeat]').click();p.wait_for_timeout(200)
        ok(m.locator('input[name=st_water][value=none]').is_checked(),f'{T} 026 帶入上次狀態 brings back the last water state (沒有喝)')
        # 027 second entry of the same kind, 30 分鐘前 — earlier entries are kept
        chip(m,'st_water','more');m.locator('[data-b21-ago="30"]').first.click();m.locator('[data-batch-submit]').click();p.wait_for_timeout(300)
        n=p.evaluate("meta.state.health_observations.filter(o=>o.kind==='water').length")
        ok(n==4,f'{T} 027 a second (fourth) water entry is added, none replaced ({n})')
        # 028 switching pets: a picked-but-unsaved chip is not saved for anyone; the rainbow cat has no quick log and none of the dog's records
        home(p);tick(p);m=group(p,1);chip(m,'st_stool','soft');p.evaluate('close()');p.wait_for_timeout(200)
        if p.locator('.modal:visible').count():p.locator('.modal:visible button',has_text='放棄').first.click();p.wait_for_timeout(200)
        p.evaluate("changePet('c100-cat');meta.tab='health';render()");p.wait_for_timeout(300)
        cat=p.evaluate("({obs:meta.state.health_observations.filter(o=>o.pet_id==='c100-cat').length,soft:meta.state.health_observations.filter(o=>o.status==='soft').length,memorial:!!document.querySelector('[data-memorial-health]')})")
        ok(cat=={'obs':0,'soft':0,'memorial':True},f'{T} 028 rainbow cat: memorial health page (補記 allowed by design), none of the dog\'s or the unsaved draft\'s records {cat}')
        p.locator('#pd-fab').click(timeout=2000) if p.locator('#pd-fab:visible').count() else None
        fabt=p.locator('.modal:visible').last.inner_text() if p.locator('.modal:visible').count() else ''
        ok('異常快記' not in fabt and '體重' not in fabt,f'{T} 028 rainbow cat: ＋記一筆 offers no daily quick log')
        p.evaluate("close&&close()");p.evaluate(f"changePet('{dog}');meta.tab='home';render()");p.wait_for_timeout(200)
        # 029 a failed save keeps the sheet and the choice, stores nothing; 030 the retry stores exactly one, a double tap stores one
        before=p.evaluate("meta.state.health_observations.length")
        tick(p);m=group(p,1);chip(m,'st_urine','more')
        p.evaluate("""()=>{window.__realSave=saveGuest;let n=0;saveGuest=function(...a){if(n++===0)throw new Error('假的儲存空間已滿');return __realSave.apply(this,a)}}""")
        m.locator('[data-batch-submit]').click();p.wait_for_timeout(300)
        st=p.evaluate("({n:meta.state.health_observations.length,open:!!document.querySelector('.modal [data-batch-submit]'),kept:!!document.querySelector('.modal input[name=st_urine][value=more]:checked'),msg:(document.querySelector('.modal [data-observation-feedback]')?.textContent||'')+' '+[...document.querySelectorAll('.toast,[role=alert]')].map(e=>e.textContent).join(' ')})")
        ok(st['n']==before and st['open'] and st['kept'] and st['msg'].strip(),f'{T} 029 failed save: nothing stored, sheet and choice kept, message shown {st}')
        p.locator('.modal [data-batch-submit]').click();p.wait_for_timeout(300)
        ok(p.evaluate("meta.state.health_observations.length")==before+1,f'{T} 030 retry stores exactly one record')
        p.evaluate("saveGuest=__realSave")
        home(p);tick(p);m=group(p,1);chip(m,'st_urine','less');m.locator('[data-batch-submit]').dblclick();p.wait_for_timeout(400)
        ok(p.evaluate("meta.state.health_observations.filter(o=>o.status==='less'&&o.kind==='urine').length")==1,f'{T} 030 a double tap on 儲存 stores one record')
        ok(not errs,f'{T} no page errors {errs[:2]}')
        b.close()
print('C100 quicklog:',('PASS' if not fails else f'FAIL {len(fails)}'))
sys.exit(1 if fails else 0)
