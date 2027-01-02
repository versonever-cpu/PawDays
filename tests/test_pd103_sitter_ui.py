"""PD-103 臨時保姆：畫面＋API 呼叫＋真 SQL（隔離 PGlite，含 RLS）一條龍。390／320px、中英文；PAWDAYS_BROWSER=webkit 跑 WebKit。
畫面送出的每個 select／rpc 都以該使用者身分在 tests/fixtures/pd103_server.mjs 執行；不是正式 Supabase、不是真 iPhone。
涵蓋：建立 1–14 天、15 天／0 天擋下、邀請、照護卡、勾選、投藥重複提醒、漏回覆重送、稽核（案 24）、
到期／撤銷／登出／換帳號／伺服器拒絕時清除（案 25）、裝置時鐘倒退、資料庫未啟用。"""
import json, os, re, shutil, subprocess, sys, tempfile, urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
WEBKIT = os.environ.get('PAWDAYS_BROWSER') == 'webkit'
SHOTS = os.environ.get('PD103_SHOTS'); DARK = os.environ.get('PD103_DARK') == '1'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def launch(pw):
    return pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
class Db:
    def __init__(s, **env):
        s.p = subprocess.Popen(['node', 'tests/fixtures/pd103_server.mjs'], cwd=ROOT, stdout=subprocess.PIPE, text=True, env={**os.environ, **env})
        line = s.p.stdout.readline(); assert line.startswith('READY'), line; s.url = f'http://127.0.0.1:{line.split()[1]}'
        s.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def __call__(s, **b): return json.loads(s.opener.open(s.url, json.dumps(b).encode(), timeout=30).read())
    def sql(s, q): r = s(sql=q); assert not r['error'], r; return r['data']
    def events(s, w='true'): return s.sql(f"select * from public.pet_sitter_events where {w} order by id")
    def close(s): s.p.kill()
CLIENT = """()=>{getClient=async()=>{const send=async b=>JSON.parse(await window.__db(JSON.stringify({...b,user:window.__user})));
 const from=table=>{const b={table,cols:'*',eq:[],order:[]},q={select(c){b.cols=c||'*';return q},eq(k,v){b.eq.push([k,v]);return q},order(k,o){b.order.push([k,o?.ascending!==false]);return q},range(a,z){b.offset=a;b.limit=z-a+1;return q},limit(n){b.limit=n;return q},
  insert(){throw Error('unexpected write to '+table)},update(){throw Error('unexpected write to '+table)},delete(){throw Error('unexpected write to '+table)},then(a,z){return send(b).then(a,z)}};return q};
 return {from,rpc:(rpc,args)=>send({rpc,args}),auth:{signOut:async()=>({error:null})},storage:{from:()=>({createSignedUrls:async()=>({data:[],error:null})})}}}}"""
LOGIN = "async([n,u])=>{window.__user=n;enterCloudUser({id:u,email:'fake'+n+'@example.invalid'});await loadCloud()}"
O, S, X, P = [f'00000000-0000-4000-8000-00000000000{i}' for i in (1, 2, 3)] + ['10000000-0000-4000-8000-000000000001']
NAME = '假狗豆豆'
# 假案：故意改壞畫面層；PD103_UI_MUTATE=<name> 時本測試必須失敗（tests/test_pd103_mutations.mjs 會逐一確認）
MUTATIONS = {
 'ui-no-expiry': ("const sitterOver=l=>performance.now()>=l.perf||Date.now()>=l.wall;", "const sitterOver=l=>false;"),
 'ui-trust-device-clock': ("performance.now()>=l.perf||", ""),
 'ui-keep-on-denied': ("if(sitterDenied(error)){if(here)sitterEnded();else if(", "if(sitterDenied(error)){if("),
 'ui-keep-on-signout': ("returnToGuest=function(...a){sitterReset();return base", "returnToGuest=function(...a){return base"),
 'ui-keep-on-close': ("if(sitter.card){sitter.card=null;sitterClearCard()}return r", "return r"),
 'ui-new-op-each-tap': ("if(!sitter.ops.has(key))sitter.ops.set", "sitter.ops.set"),
 'ui-home-folded': ("box.dataset.pdBlk='top';", ""),
 'ui-store-card': ("sitterArm();return sitter.card}", "localStorage.setItem('x',JSON.stringify(data));sitterArm();return sitter.card}"),
 'ui-no-repeat-warning': ("if(result?.status==='already_recorded')return sitterRepeat(med,slot);", ""),
 'ui-keep-late-reply': ("const sitterStale=(at,pet)=>", "const sitterStale=(at,pet)=>false&&"),
 'ui-limit-from-arrival': ("{const left=Date.parse(ends)-Date.parse(server);return {perf:at.perf+left,wall:at.wall+left}}", "{const left=Date.parse(ends)-Date.parse(server);return {perf:performance.now()+left,wall:Date.now()+left}}"),
 'ui-send-reply-any-card': ("const mine=()=>sitterShown()===c.pet.id&&!sitterStale(ctx.cut,c.pet.id);", "const mine=()=>true;"),
 'ui-recheck-any-card': ("sitterShown()!==petId", "!sitterShown()"),
 'ui-redraw-eats-tap': ("const tapUnderWay=()=>performance.now()<tapUntil;", "const tapUnderWay=()=>false;"),
 'ui-send-code': ("starts:start?start.toISOString():null,device:sitterDevice()", "starts:start?start.toISOString():null,device:code"),
}
STORES = """async()=>{let out=JSON.stringify(Object.entries(localStorage))+JSON.stringify(Object.entries(sessionStorage))+JSON.stringify(meta.state);
 for(const d of (await indexedDB.databases?.())||[]){const db=await new Promise((a,z)=>{const r=indexedDB.open(d.name);r.onsuccess=()=>a(r.result);r.onerror=z});
  for(const n of db.objectStoreNames)out+=JSON.stringify(await new Promise((a,z)=>{const r=db.transaction(n).objectStore(n).getAll();r.onsuccess=()=>a(r.result);r.onerror=z}));db.close()}
 if(window.caches)for(const k of await caches.keys())for(const r of await (await caches.open(k)).keys())out+=r.url;return out}"""
LAYOUT = """()=>{const bad=[];if(document.documentElement.scrollWidth>innerWidth)bad.push('page overflow '+document.documentElement.scrollWidth);const m=document.querySelector('.modal')||document.querySelector('[data-sitter-home]');
 if(m.scrollWidth>m.clientWidth+1)bad.push('sheet overflow '+m.scrollWidth+'>'+m.clientWidth);
 const vis=[...m.querySelectorAll('button,a,select,input:not([type=hidden])')].filter(e=>e.getClientRects().length),r=vis.map(e=>e.getBoundingClientRect());
 vis.forEach((e,i)=>{if(r[i].height<43.5||r[i].width<43.5)bad.push('small '+e.outerHTML.slice(0,80)+' '+r[i].width+'x'+r[i].height);if(r[i].right>innerWidth+.5||r[i].left<-.5)bad.push('cut '+e.outerHTML.slice(0,80));
  for(let j=0;j<i;j++){const x=Math.max(r[i].left-r[j].right,r[j].left-r[i].right),y=Math.max(r[i].top-r[j].bottom,r[j].top-r[i].bottom);if(x<7.5&&y<7.5)bad.push('touching '+e.outerHTML.slice(0,60)+' | '+vis[j].outerHTML.slice(0,60)+' '+x+','+y)}});return bad}"""

def scenario(browser, base, width, lang):
    zh = lang == 'zh'; T = lambda a, b: a if zh else b; db = Db(); errors = []; layout = []; shot = 0
    try:
        def page_for(url=''):
            ctx = browser.new_context(color_scheme='dark' if DARK else 'light', viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei', device_scale_factor=2 if SHOTS else 1, service_workers='block')
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
            state = {'drop': False}
            def bridge(raw):
                r = db(**json.loads(raw))
                if state['drop'] and 'sitter_check' in raw: state['drop'] = False; raise RuntimeError('reply lost')
                return json.dumps(r)
            pg.expose_function('__db', bridge); pg.state = state
            pg.clock.install(time='2026-12-28T04:00:00Z'); pg.goto(base + url); pg.evaluate(CLIENT)
            return pg
        def login(pg, n, u):
            pg.evaluate("l=>{appearanceScope;window.__lang=l;const b=enterCloudUser;if(!window.__wrapped){window.__wrapped=1;enterCloudUser=function(x){const r=b(x);localStorage.setItem('pawdays-locale:'+appearanceScope(),window.__lang);return r}}}", 'zh-TW' if zh else 'en')
            pg.evaluate(LOGIN, [n, u])
            pg.wait_for_function("meta.cloudStatus==='ready'")  # 重新連線的自動重讀可能蓋過這一次
            assert pg.evaluate('currentLocale()') == ('zh-TW' if zh else 'en'), pg.evaluate('currentLocale()')
        def snap(pg, label):
            nonlocal shot; shot += 1
            if SHOTS: pg.screenshot(path=f"{SHOTS}/{'webkit' if WEBKIT else 'chromium'}-{width}-{lang}-{shot:02d}-{label}.png")
        def look(pg, label):
            pg.wait_for_timeout(120); bad = pg.evaluate(LAYOUT); layout.extend((label, b) for b in bad); snap(pg, label)
            if not zh:
                txt = pg.evaluate("(document.querySelector('.modal')||document.querySelector('[data-sitter-home]')).innerText")
                for w in (NAME, '柴犬', '雞肉', '一天兩餐，散步要牽繩', '假聯絡人', '假動物醫院', '假保健品', '一顆', '飯後', '假保姆'): txt = txt.replace(w, '')
                assert not re.search(r'[\u4e00-\u9fff]', txt), (label, re.findall(r'[\u4e00-\u9fff]+', txt))
        def cleared(pg, label):
            assert pg.locator('[data-sitter-card]').count() == 0, label; assert pg.evaluate('sitter.card') is None, label; assert pg.evaluate('sitter.ops.size') == 0, label
            assert NAME not in pg.evaluate('document.documentElement.outerHTML'), label; assert NAME not in pg.evaluate(STORES), label
        db(clock='2026-12-28T12:00:00+08:00')

        # ---- 主照顧者：入口、天數 1–14、竄改成 15／0 天被擋、邀請只送雜湊
        own = page_for(); login(own, 1, O)
        own.evaluate("handleAction('family',%s)" % json.dumps(P)); own.locator('[data-sitter-entry] button').click(); own.wait_for_selector('form[data-form=sitterInvite]')
        assert own.locator('#sitter-days option').count() == 14; look(own, 'owner')
        for d in ('15', '0', '-1', '1.5'):
            own.evaluate("d=>{const s=document.querySelector('#sitter-days');s.innerHTML='<option value=\"'+d+'\"></option>'}", d); own.locator('form[data-form=sitterInvite] button[type=submit]').click(); own.wait_for_selector('.form-error')
            assert '1–14' in own.locator('.form-error').inner_text(); assert db.sql('select 1 from public.pet_sitter_grants') == []
            r = own.evaluate("async d=>(await getClient()).rpc('pawdays_sitter_invite',{target_pet:%s,invite_hash:'0'.repeat(64),days:Math.trunc(d)>0&&d<15?0:Math.trunc(d)})" % json.dumps(P), float(d)); assert r['error']['code'] == '22023', r
        def invite(days):
            own.evaluate("handleAction('sitterOwner',%s)" % json.dumps(P)); own.wait_for_selector('#sitter-days'); own.locator('#sitter-days').select_option(str(days)); own.locator('form[data-form=sitterInvite] button[type=submit]').click()
            own.wait_for_selector('[data-invite-link]'); return re.search(r'#sit=([A-Za-z0-9]{28})$', own.locator('[data-invite-link]').input_value()).group(1)
        db(calls=1); code = invite(1); look(own, 'invite-link'); assert code not in json.dumps(db(calls=1)), '邀請碼本身不得送到伺服器'

        # ---- 保姆：連結不留在網址，先要求登入，再加入
        sit = page_for('#sit=' + code); assert sit.evaluate('location.hash') == ''; sit.clock.run_for(3000); sit.wait_for_selector('[data-sitter-needs-login]')
        login(sit, 2, S); sit.wait_for_selector('form[data-form=sitterJoin]'); look(sit, 'join'); sit.locator('form[data-form=sitterJoin] [name=display_name]').fill('假保姆'); sit.locator('form[data-form=sitterJoin] button[type=submit]').click()
        sit.wait_for_selector('[data-sitter-home] [data-action=sitterCard]'); assert sit.evaluate("sessionStorage.getItem('pawdays-sit')") is None; look(sit, 'home')
        assert sit.evaluate('meta.state.pets.length') == 0, '保姆的 App 狀態裡沒有這隻毛孩'
        sit.locator('[data-action=sitterCard]').click(); sit.wait_for_selector('[data-sitter-card]'); look(sit, 'card')
        txt = sit.locator('[data-sitter-card]').inner_text(); assert NAME in txt and '雞肉' in txt and '0900-000-000' in txt and 'SECRET' not in txt and '900000000000001' not in txt, txt
        assert sit.locator('[data-sitter-card] a[href="tel:0900-000-000"], [data-sitter-card] a[href="tel:0900000000"]').count() == 1
        acts = set(sit.evaluate("[...document.querySelectorAll('.modal [data-action]')].map(b=>b.dataset.action)")); assert acts <= {'close', 'sitterCheck', 'sitterDose'}, ('照護卡只能有勾選與回報', acts)
        assert NAME not in sit.evaluate(STORES), '照護卡不得寫進任何儲存'

        # ---- 勾選四種、漏回覆重送只有一筆
        for i, k in enumerate(['feed', 'water', 'walk', 'toilet']):
            sit.locator(f'[data-action=sitterCheck][data-id={k}]').click(); sit.wait_for_function("k=>/1/.test(document.querySelector('[data-action=sitterCheck][data-id='+k+'] small')?.innerText||'')&&!sitter.busy", arg=k); assert len(db.events(f"kind='{k}'")) == 1, k
        sit.state['drop'] = True; feed = sit.locator('[data-action=sitterCheck][data-id=feed]'); feed.click(); sit.wait_for_function("!sitter.busy&&sitter.ops.size===1"); assert len(db.events("kind='feed'")) == 2
        feed.click(); sit.wait_for_function("!sitter.busy&&sitter.ops.size===0"); sit.wait_for_function("/2/.test(document.querySelector('[data-action=sitterCheck][data-id=feed] small')?.innerText||'')"); assert len(db.events("kind='feed'")) == 2, '重送不得多記'
        # ---- 投藥：另一方剛記過 → 先提醒，取消零寫入，確認才多記
        dose = sit.locator('[data-action=sitterDose][data-slot="08:00"]'); db.sql(f"insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,dose_time,status) values('{P}','{O}','20000000-0000-4000-8000-000000000001','2026-12-28','08:00','taken')")
        dose.click(); sit.wait_for_selector('[data-sitter-repeat]'); look(sit, 'repeat'); sit.locator('[data-action=sitterRepeatNo]').click(); assert db.events("kind='medication_given'") == []
        dose.click(); sit.wait_for_selector('[data-sitter-repeat]'); sit.locator('[data-action=sitterRepeatYes]').click(); sit.wait_for_function("!sitter.busy&&!document.querySelector('[data-sitter-repeat]')"); m = db.events("kind='medication_given'"); assert len(m) == 1 and m[0]['repeat_confirmed'] is True, m
        sit.locator('[data-action=sitterDose][data-slot="20:00"]').click(); sit.wait_for_function("document.querySelectorAll('[data-sitter-card] .sitter-given').length===2"); assert len(db.sql("select 1 from public.medication_logs where status='taken'")) == 2
        # ---- 案 24：稽核有角色＋時間＋裝置，主照顧者看得到
        ev = [e for e in db.events() if e['actor_role'] == 'temporary_sitter' and e['kind'] == 'feed'][0]; assert ev['device'] and ev['device'] == sit.evaluate('sitterDevice()') and ev['created_at'] and ev['actor_id'] == S, ev
        own.evaluate("handleAction('sitterOwner',%s)" % json.dumps(P)); own.wait_for_selector('.sitter-log'); log = own.locator('.sitter-log').inner_text(); assert T('臨時保姆 餵食', 'Sitter Feed') in log and ev['device'] in log and '假保健品' in log and re.search(r'12:00', log), log; look(own, 'audit')

        # ---- 案 25a：裝置時鐘倒退不延長；到期自動關閉並清除
        sit.clock.set_system_time('2026-12-20T04:00:00Z'); assert sit.locator('[data-sitter-card]').count() == 1
        db(clock='2026-12-29T12:00:00+08:00'); sit.clock.run_for(1000); sit.clock.fast_forward('23:59:50'); sit.clock.run_for(15000); sit.wait_for_function('!sitter.card'); cleared(sit, '到期'); snap(sit, 'expired')
        sit.clock.set_system_time('2026-12-29T04:00:10Z')
        r = sit.evaluate("async()=>{const c=await getClient();return [await c.rpc('pawdays_sitter_card',{target_pet:%s}),await c.rpc('pawdays_sitter_check',{target_pet:%s,op:crypto.randomUUID(),task:'feed',device:'x'})]}" % (json.dumps(P), json.dumps(P))); assert [x['status'] for x in r] == [403, 403], r
        n = len(db.events())

        # ---- 案 25b：主照顧者按兩下撤銷 → 保姆回到前景立刻清除
        def join(days=2):
            c = invite(days); sit.evaluate("c=>{sessionStorage.setItem('pawdays-sit',c);sitterJoinSheet()}", c); sit.locator('form[data-form=sitterJoin] [name=display_name]').fill('假保姆'); sit.locator('form[data-form=sitterJoin] button[type=submit]').click()
            sit.wait_for_function('renderedLocalDay===localDate()') # 時鐘調到另一天後，App 關閉視窗時會重畫一次首頁；等它畫完再點
            sit.wait_for_selector('[data-sitter-home] [data-action=sitterCard]'); sit.locator('[data-action=sitterCard]').click(); sit.wait_for_selector('[data-sitter-card]')
        own.clock.set_system_time('2026-12-29T04:00:10Z'); join(); own.evaluate("handleAction('sitterOwner',%s)" % json.dumps(P)); b = own.locator('[data-action=sitterRevoke]'); b.first.wait_for(); assert b.count() == 1, '只有有效的授權能撤銷'
        b.click(); assert T('再按一次', 'Tap again') in b.inner_text(); assert db.sql("select 1 from public.pet_sitter_grants where revoked_at is not null") == []
        b.click(); own.wait_for_function("document.querySelectorAll('[data-action=sitterRevoke]').length===0"); sit.evaluate("window.dispatchEvent(new Event('focus'))"); sit.wait_for_function('!sitter.card'); sit.wait_for_function("!document.querySelector('[data-sitter-home]')"); cleared(sit, '撤銷')
        # ---- 案 25c：畫面還開著但伺服器已過期 → 勾選被拒、零寫入、清除
        join(1); n = len(db.events()); db(clock='2026-12-30T12:00:10+08:00'); sit.locator('[data-action=sitterCheck][data-id=feed]').click(); sit.wait_for_function('!sitter.card'); cleared(sit, '伺服器拒絕'); assert len(db.events()) == n
        # ---- 案 25d：離線期間仍依期限清除；重新連線向伺服器確認
        own.clock.set_system_time('2026-12-30T04:00:10Z'); sit.clock.set_system_time('2026-12-30T04:00:10Z'); join(1); sit.context.set_offline(True); sit.clock.fast_forward('24:00:05'); sit.wait_for_function('!sitter.card'); cleared(sit, '離線到期'); sit.context.set_offline(False)
        # ---- 案 25e：登出、換帳號
        db(clock='2026-12-31T12:01:00+08:00'); own.clock.set_system_time('2026-12-31T04:01:00Z'); sit.clock.set_system_time('2026-12-31T04:01:00Z'); join(3); sit.evaluate('returnToGuest()'); cleared(sit, '登出'); assert sit.evaluate('sitter.grants.length===0&&sitter.user===null'), '登出後記憶體不得留下授權清單'
        login(sit, 3, X); assert sit.locator('[data-sitter-home]').count() == 0; assert NAME not in sit.evaluate('document.documentElement.outerHTML'), '換帳號看不到'
        login(sit, 2, S); sit.wait_for_selector('[data-sitter-home] [data-action=sitterCard]'); sit.locator('[data-action=sitterCard]').click(); sit.wait_for_selector('[data-sitter-card]'); sit.locator('.modal .close').click(); assert sit.evaluate('sitter.card') is None, '關閉就清'
        # ---- 尚未開始：看不到名字與卡片
        db.sql("update public.pet_sitter_grants set revoked_at=now() where revoked_at is null"); db.sql(f"insert into public.pet_sitter_grants(pet_id,owner_id,sitter_id,code_hash,code_expires_at,starts_at,ends_at,accepted_at,created_at) values('{P}','{O}','{S}',repeat('e',64),'2026-12-31T05:00Z','2026-12-31T05:01Z','2027-01-01T05:01Z','2026-12-31T04:00Z','2026-12-31T04:00Z')")
        sit.evaluate('sitterLoad()'); sit.wait_for_selector('[data-sitter-upcoming]'); assert NAME not in sit.evaluate('document.documentElement.outerHTML'); look(sit, 'upcoming')
        assert not errors, errors
        assert not layout, layout
        print(f"PASS {'WebKit' if WEBKIT else 'Chromium'} {width}px {lang}：建立／邀請／照護卡／勾選／投藥／稽核 24／清除 25")
    finally: db.close()

def not_enabled(browser, base):
    """資料庫還沒套用 PD-103：雲端照常讀取、沒有壞按鈕、主照顧者看到說明。"""
    db = Db(PD103_NO_PATCH='1')
    try:
        pg = browser.new_context(color_scheme='dark' if DARK else 'light', viewport={'width': 390, 'height': 844}, service_workers='block').new_page(); pg.expose_function('__db', lambda raw: json.dumps(db(**json.loads(raw)))); pg.goto(base); pg.evaluate(CLIENT); pg.evaluate(LOGIN, [1, O])
        assert pg.evaluate('meta.cloudStatus') == 'ready' and pg.evaluate('meta.state.pets.length') == 1 and pg.evaluate('sitter.available') is False
        pg.evaluate("handleAction('sitterOwner',%s)" % json.dumps(P)); pg.wait_for_selector('[data-sitter-unavailable]'); print('PASS 資料庫未啟用：既有雲端功能不受影響，只顯示說明')
    finally: db.close()

def own_pets_home(browser, base, width, lang):
    """保姆自己也有毛孩、同時照顧兩隻：首頁會分區，照護卡要一直看得到、按得到，兩張卡之間至少 8px。"""
    zh = lang == 'zh'; db = Db(); own = ['20000000-0000-4000-8000-00000000000%d' % i for i in (1, 2)]; second = '10000000-0000-4000-8000-000000000002'
    try:
        db(clock='2026-12-28T12:00:00+08:00')
        db.sql("insert into public.pets(id,owner_id,name,species,joined_on) values" + ','.join(f"('{p}','{S}','自家{i}','dog','2025-01-01')" for i, p in enumerate(own)))
        db.sql("insert into public.pet_sitter_grants(pet_id,owner_id,sitter_id,code_hash,code_expires_at,starts_at,ends_at,accepted_at,created_at) values" + ','.join(
            f"('{p}','{o}','{S}',repeat('{h}',64),'2026-12-28T05:00Z','2026-12-28T03:00Z','2026-12-30T03:00Z','2026-12-28T03:30Z','2026-12-28T03:00Z')" for p, o, h in ((P, O, 'a'), (second, X, 'b'))))
        ctx = browser.new_context(color_scheme='dark' if DARK else 'light', viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei', service_workers='block')
        pg = ctx.new_page(); errors = []; pg.on('pageerror', lambda e: errors.append(str(e))); pg.expose_function('__db', lambda raw: json.dumps(db(**json.loads(raw))))
        pg.clock.install(time='2026-12-28T04:00:00Z'); pg.goto(base); pg.evaluate(CLIENT); pg.evaluate(LOGIN, [2, S]); pg.evaluate("l=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);render()}", 'zh-TW' if zh else 'en')
        def seen(label):
            pg.wait_for_timeout(120); boxes = pg.evaluate("[...document.querySelectorAll('[data-sitter-home] [data-action=sitterCard]')].map(e=>{const r=e.getBoundingClientRect();return [r.top,r.bottom,r.width,r.height]})")
            assert len(boxes) == 2 and all(b[2] > width * .7 and b[3] >= 44 for b in boxes), ('照護卡入口看不到', label, width, lang, boxes)
            assert boxes[1][0] - boxes[0][1] >= 8, ('兩張照護卡靠太近', label, width, lang, boxes); assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'), label
        pg.wait_for_selector('.pet-overview'); assert pg.evaluate("pdHomePrefs().show.summary") is False, '要用預設首頁測'
        seen('first'); pg.evaluate("changePet(%s)" % json.dumps(own[1])); seen('switch pet'); pg.locator('.tabbar [data-tab=health]').click(); assert pg.locator('#screen [data-sitter-home]').count() == 0
        pg.locator('.tabbar [data-tab=home]').click(); seen('back home')
        for i in (0, 1):
            pg.locator('[data-sitter-home] [data-action=sitterCard]').nth(i).click(); pg.wait_for_selector('[data-sitter-card]'); pg.locator('.modal .close').click(); seen('after card')
        assert not errors, errors; print(f"PASS {'WebKit' if WEBKIT else 'Chromium'} {width}px {lang}：保姆有自己的毛孩＋兩張照護卡，首頁都看得到")
    finally: db.close()

def late_replies(browser, base, width, lang):
    """慢到的舊回覆：到期或撤銷清除後才收到，不得把名字或照護卡放回來，期限也不因傳輸時間變長。
    一般重畫不吃掉保姆首頁的點擊；手指還按著時，撤銷仍然立刻清除。"""
    zh = lang == 'zh'; db = Db(); second = '10000000-0000-4000-8000-000000000002'; who = f"{'WebKit' if WEBKIT else 'Chromium'} {width}px {lang}"; bad = []
    def ok(c, label): (None if c else bad.append(label)); print(('ok   ' if c else 'FAIL ') + who + ' ' + label)
    def case(run):
        """每一案都是新的頁面；保姆有自己的毛孩，也照顧兩隻。現在 12/28 12:00，授權到 12/30 11:00（台北）。"""
        db(clock='2026-12-28T12:00:00+08:00'); old = len(db.events()); db.sql('delete from public.medication_logs'); db.sql('update public.pet_sitter_grants set revoked_at=now() where revoked_at is null'); db.sql(f"delete from public.pets where owner_id='{S}'")
        db.sql(f"insert into public.pets(id,owner_id,name,species,joined_on) values('20000000-0000-4000-8000-000000000001','{S}','自家','dog','2025-01-01')")
        db.sql("insert into public.pet_sitter_grants(pet_id,owner_id,sitter_id,code_hash,code_expires_at,starts_at,ends_at,accepted_at,created_at) values" + ','.join(
            f"('{p}','{o}','{S}','{h}','2026-12-28T05:00Z','2026-12-28T03:00Z','2026-12-30T03:00Z','2026-12-28T03:30Z','2026-12-28T03:00Z')" for p, o, h in ((P, O, os.urandom(32).hex()), (second, X, os.urandom(32).hex()))))
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei', service_workers='block'); pg = ctx.new_page(); errors = []; pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.expose_function('__db', lambda raw: json.dumps(db(**json.loads(raw)))); pg.clock.install(time='2026-12-28T04:00:00Z'); pg.goto(base); pg.evaluate(CLIENT); pg.evaluate(LOGIN, [2, S]); pg.wait_for_function("meta.cloudStatus==='ready'")
        pg.evaluate("l=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);render()}", 'zh-TW' if zh else 'en')
        # 扣住下一個指定的回覆：伺服器已經回答，App 還沒收到
        pg.evaluate("""()=>{const send=window.__db;window.__hold='';window.__held=null;window.__db=async raw=>{const r=await send(raw),b=JSON.parse(raw);if(!__hold||b.rpc!==__hold)return r;__hold='';await new Promise(a=>{__held=a});return r};
         window.__clicks=[];document.addEventListener('click',e=>__clicks.push([e.isTrusted,e.target.closest('[data-action]')?.dataset.action||'']),true);window.__draws=0;const d=render;render=function(...a){__draws++;return d.apply(this,a)}}""")
        pg.locator(f'[data-sitter-home] [data-id="{P}"]').wait_for(); pg.set_default_timeout(6000); db(calls=1)
        try: run(pg); pg.wait_for_timeout(150)
        except Exception as e: ok(False, run.__doc__ + '：做不下去 ' + str(e).split('\n')[0])
        want = {send_recorded: [(P, 'feed')], send_closed: [(second, 'feed')]}.get(run, []); ok([(e['pet_id'], e['kind']) for e in db.events()[old:]] == want, run.__doc__ + f'：照護紀錄剛好 {len(want)} 筆'); ok(not errors, run.__doc__ + f'：沒有程式錯誤 {errors[:1]}'); ctx.close()
    card = lambda pg, pet=P: pg.locator(f'[data-sitter-home] [data-id="{pet}"]')
    def hold(pg, rpc, act): pg.evaluate("r=>{__held=null;__hold=r}", rpc); act(); pg.wait_for_function('Boolean(__held)')
    def release(pg): pg.evaluate('__held()'); pg.wait_for_timeout(200)
    def revoke(): db.sql(f"update public.pet_sitter_grants set revoked_at=pawdays_private.sitter_now() where pet_id='{P}'")
    def expire(pg): db(clock='2026-12-30T11:00:05+08:00'); pg.clock.fast_forward('47:00:05'); pg.clock.run_for(1500)
    def gone(pg, label):
        ok(pg.evaluate("n=>sitter.card?.pet.name!==n&&!sitter.grants.some(g=>g.pet_name===n)", NAME), label + '：記憶體沒有名字和照護卡'); ok(NAME not in pg.evaluate('document.documentElement.outerHTML'), label + '：畫面沒有名字'); ok(card(pg).count() == 0 and pg.locator(f'[data-sitter-card="{P}"]').count() == 0, label + '：首頁入口和照護卡都不在')
    def open_expired(pg):
        """開卡的回覆在到期後才到"""
        hold(pg, 'pawdays_sitter_card', lambda: card(pg).click()); expire(pg); ok(card(pg).count() == 0, '到期時首頁已清除'); release(pg); gone(pg, open_expired.__doc__)
    def open_revoked(pg):
        """開卡的回覆在撤銷後才到"""
        hold(pg, 'pawdays_sitter_card', lambda: card(pg).click()); revoke(); pg.evaluate('sitterLoad()'); ok(card(pg).count() == 0, '撤銷時首頁已清除'); release(pg); gone(pg, open_revoked.__doc__)
        card(pg, second).click(); pg.wait_for_selector(f'[data-sitter-card="{second}"]'); ok(True, open_revoked.__doc__ + '：另一隻的照護卡照常打開')
    def recheck_denied(pg):
        """重新確認的回覆在撤銷、改開另一張卡後才到"""
        card(pg).click(); pg.wait_for_selector('[data-sitter-card]'); hold(pg, 'pawdays_sitter_card', lambda: pg.evaluate('void sitterRevalidate()')); revoke()
        pg.locator('[data-action=sitterCheck][data-id=feed]').click(); pg.wait_for_function('!sitter.card'); gone(pg, '勾選被拒後'); card(pg, second).click(); pg.wait_for_selector(f'[data-sitter-card="{second}"]')
        release(pg); gone(pg, recheck_denied.__doc__); ok(pg.locator(f'[data-sitter-card="{second}"]').count() == 1, recheck_denied.__doc__ + '：另一張卡還開著')
    def recheck_other(pg):
        """重新確認的回覆在關卡、改開另一張有效的卡後才到"""
        card(pg).click(); pg.wait_for_selector('[data-sitter-card]'); hold(pg, 'pawdays_sitter_card', lambda: pg.evaluate('void sitterRevalidate()')); pg.locator('.modal .close').click(); card(pg, second).click(); pg.wait_for_selector(f'[data-sitter-card="{second}"]')
        release(pg); ok(pg.locator(f'[data-sitter-card="{second}"]').count() == 1 and pg.evaluate('sitter.card?.pet.id') == second, recheck_other.__doc__ + '：畫面仍是剛打開的那一隻')
    def list_expired(pg):
        """授權清單的回覆在到期後才到"""
        hold(pg, 'pawdays_sitter_mine', lambda: pg.evaluate('void sitterLoad()')); expire(pg); release(pg); gone(pg, list_expired.__doc__)
    def list_revoked(pg):
        """授權清單的舊回覆在撤銷後才到"""
        hold(pg, 'pawdays_sitter_mine', lambda: pg.evaluate('void sitterLoad()')); revoke(); pg.evaluate('sitterLoad()'); gone(pg, '新清單'); release(pg); gone(pg, list_revoked.__doc__); ok(card(pg, second).count() == 1, list_revoked.__doc__ + '：另一隻還在')
    def slow_reply(pg):
        """回覆慢了 10 分鐘、仍在期限內"""
        hold(pg, 'pawdays_sitter_card', lambda: card(pg).click()); db(clock='2026-12-28T12:10:00+08:00'); pg.clock.fast_forward('10:00'); release(pg); pg.wait_for_selector('[data-sitter-card]')
        left = pg.evaluate('Math.min(sitter.card.limit.perf-performance.now(),sitter.card.limit.wall-Date.now())'); ok(left <= (46 * 60 + 50) * 60e3, slow_reply.__doc__ + f'：照護卡打開，剩餘時間沒有變長（多 {max(0, round(left / 1000) - 168600)} 秒）')
    def other_open(pg, label):
        ok(pg.locator(f'[data-sitter-card="{second}"]').count() == 1 and pg.evaluate('sitter.card?.pet.id') == second and pg.locator('[data-sitter-repeat]').count() == 0 and card(pg, second).count() == 1, label + '：另一張卡沒有被關掉，也沒有出現別隻的提醒')
        ok(pg.evaluate("[...document.querySelectorAll('[data-sitter-card] button')].every(b=>!b.disabled)"), label + '：另一張卡的按鈕可以按')
    def switch(pg): card(pg, second).click(); pg.wait_for_selector(f'[data-sitter-card="{second}"]')
    def tap_held(pg, sel): hold(pg, 'pawdays_sitter_check', lambda: pg.locator(sel).click())
    def send_recorded(pg):
        """勾選已寫入，回覆在撤銷、改開另一張卡後才到"""
        card(pg).click(); pg.wait_for_selector('[data-sitter-card]'); tap_held(pg, '[data-action=sitterCheck][data-id=feed]'); revoke(); pg.evaluate('sitterLoad()'); gone(pg, '撤銷後'); switch(pg); release(pg); gone(pg, send_recorded.__doc__); other_open(pg, send_recorded.__doc__)
    def send_denied(pg):
        """勾選被拒的回覆在撤銷、改開另一張卡後才到"""
        card(pg).click(); pg.wait_for_selector('[data-sitter-card]'); revoke(); tap_held(pg, '[data-action=sitterCheck][data-id=feed]'); pg.evaluate('sitterLoad()'); gone(pg, '撤銷後'); switch(pg); release(pg); gone(pg, send_denied.__doc__); other_open(pg, send_denied.__doc__)
    def send_closed(pg):
        """關掉卡、改開另一張並勾選後，前一張被拒的回覆才到"""
        card(pg).click(); pg.wait_for_selector('[data-sitter-card]'); revoke(); tap_held(pg, '[data-action=sitterCheck][data-id=feed]'); pg.locator('.modal .close').click(); switch(pg)
        pg.locator('[data-action=sitterCheck][data-id=feed]').click(); pg.wait_for_function("/1/.test(document.querySelector('[data-action=sitterCheck][data-id=feed] small')?.innerText||'')"); release(pg); gone(pg, send_closed.__doc__); other_open(pg, send_closed.__doc__)
    def send_repeat(pg):
        """「這一劑已有紀錄」的回覆在改開另一張卡後才到"""
        card(pg).click(); pg.wait_for_selector('[data-sitter-card]'); db.sql(f"insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,dose_time,status) values('{P}','{O}','20000000-0000-4000-8000-000000000001','2026-12-28','08:00','taken')")
        tap_held(pg, '[data-action=sitterDose][data-slot="08:00"]'); pg.locator('.modal .close').click(); switch(pg); release(pg); other_open(pg, send_repeat.__doc__); ok('已經有紀錄' in pg.locator('#toast').inner_text() or 'already' in pg.locator('#toast').inner_text(), send_repeat.__doc__ + '：告訴使用者剛才那筆沒有記錄')
    def press(pg):
        card(pg).scroll_into_view_if_needed(); pg.clock.run_for(600); b = card(pg).bounding_box(); pg.evaluate('__clicks=[];__draws=0'); pg.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2); pg.mouse.down()
    def opened_once(pg, label):
        pg.wait_for_timeout(200); ok(pg.evaluate('__clicks') == [[True, 'sitterCard']] and pg.locator(f'[data-sitter-card="{P}"]').count() == 1, label + f"：一次真實點擊，打開正確的照護卡 {pg.evaluate('__clicks')}")
        pg.evaluate("document.querySelector('.modal')&&close()"); pg.clock.run_for(1500); ok(pg.evaluate('__draws') > 0 and card(pg).count() == 1 and pg.evaluate('renderedLocalDay===localDate()'), label + '：放開後補上重畫')
    def tap_new_day(pg):
        """按著時遇到換日重畫"""
        press(pg); db(clock='2026-12-29T09:00:00+08:00'); pg.clock.set_system_time('2026-12-29T01:00:00Z'); pg.clock.run_for(700); pg.mouse.up(); opened_once(pg, tap_new_day.__doc__)
    def tap_refresh(pg):
        """按著時遇到 30 秒提醒重畫"""
        pg.clock.pause_at('2026-12-28T04:05:00Z'); pg.evaluate("dailyReminderView='';__draws=0"); n = 0
        while pg.evaluate('__draws') == 0 and n < 320: pg.clock.run_for(100); n += 1
        pg.clock.run_for(28500); pg.evaluate("dailyReminderView=''"); press(pg); pg.clock.run_for(1500); pg.mouse.up(); pg.wait_for_timeout(200); ok(pg.evaluate('__clicks') == [[True, 'sitterCard']] and pg.locator(f'[data-sitter-card="{P}"]').count() == 1, tap_refresh.__doc__ + f"：一次真實點擊，打開正確的照護卡 {pg.evaluate('__clicks')}")
    def held_revoked(pg):
        """手指還按著時被撤銷"""
        press(pg); revoke(); pg.evaluate('sitterLoad()'); gone(pg, held_revoked.__doc__ + '，還沒放開'); pg.mouse.up(); pg.wait_for_timeout(200); gone(pg, held_revoked.__doc__ + '，放開後'); ok(not [a for _, a in pg.evaluate('__clicks') if a], held_revoked.__doc__ + '：沒有按到別的按鈕')
    def held_expired(pg):
        """手指還按著時到期"""
        db(clock='2026-12-30T10:59:58+08:00'); pg.clock.fast_forward('46:59:57'); pg.evaluate('sitterLoad()'); card(pg).wait_for(); press(pg); db(clock='2026-12-30T11:00:05+08:00'); pg.clock.run_for(4000); gone(pg, held_expired.__doc__ + '，還沒放開'); pg.mouse.up(); pg.wait_for_timeout(200); gone(pg, held_expired.__doc__ + '，放開後')
    try:
        for run in (open_expired, open_revoked, recheck_denied, recheck_other, list_expired, list_revoked, slow_reply, send_recorded, send_denied, send_closed, send_repeat, tap_new_day, tap_refresh, held_revoked, held_expired): case(run)
        assert not bad, bad
        print(f'PASS {who}：慢到的舊回覆不復活、重畫不吃點擊、按著時照樣清除')
    finally: db.close()

if __name__ == '__main__':
    combos = [(390, 'zh'), (320, 'zh'), (390, 'en'), (320, 'en')]
    if os.environ.get('PD103_VIEW'): w, l = os.environ['PD103_VIEW'].split('-'); combos = [(int(w), l)]
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        for f in ['style.css', 'app.js', 'backup.js', 'sw.js', 'manifest.webmanifest']: shutil.copy(ROOT/f, t/f)
        shutil.copytree(ROOT/'icons', t/'icons')
        if os.environ.get('PD103_UI_MUTATE'):
            a, b = MUTATIONS[os.environ['PD103_UI_MUTATE']]; src = (t/'app.js').read_text(); assert src.count(a) == 1, 'mutation must apply'; (t/'app.js').write_text(src.replace(a, b))
        (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>', '<script src="app.js"></script>')); (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
        srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=td)); Thread(target=srv.serve_forever, daemon=True).start(); base = f'http://127.0.0.1:{srv.server_port}/index.html'
        with sync_playwright() as pw:
            browser = launch(pw)
            if os.environ.get('PD103_ONLY') != 'late':
                for c in combos: scenario(browser, base, *c)
                for c in combos: own_pets_home(browser, base, *c)
                if (390, 'zh') in combos: not_enabled(browser, base)
            for c in combos: late_replies(browser, base, *c)
            browser.close()
        srv.shutdown()
