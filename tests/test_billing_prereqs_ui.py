"""收費前置：App 的付費狀態判斷要和資料庫一致，免費次數用完要說清楚。真 SQL（隔離 PGlite）＋假資料；PAWDAYS_BROWSER=webkit 跑 WebKit。
收費開關只在測試載入的 app.js 副本裡打開；正式的 PD_BILLING_ON 仍是 false，最後一段會確認關閉時完全不讀訂閱。
BILLING_UI_MUTATE=<name> 會先改壞副本，此時必須失敗；--mutations 逐一確認。"""
import json, os, re, subprocess, sys
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_pd103_sitter_ui import CLIENT, LAYOUT, LOGIN, ROOT, Db, O, S, X, P, Quiet, launch
MUTATIONS = {
 'old-status-names': ("['trialing','active','canceled'].includes(sub.status)", "['trialing','active','grace'].includes(sub.status)"),
 'no-grace': ("sub.status==='past_due'&&end+PD_GRACE_MS>now", "sub.status==='past_due'&&end>now"),
 'canceled-forever': ("includes(sub.status)?end>now:", "includes(sub.status)?true:"),
 'ignore-granted': ("||!!sub?.granted;", ";"),
 'never-load': ("await pdLoadSubscription();return r", "return r"),
 'keep-other-account': ("meta.subscription?.user_id===meta.user?.id?", "true?"),
}
MUTATE = os.environ.get('BILLING_UI_MUTATE')
APP = (ROOT / 'app.js').read_text('utf8'); assert APP.count('const PD_BILLING_ON=false;') == 1, '正式版收費開關必須是關閉'
ON = APP.replace('const PD_BILLING_ON=false;', 'const PD_BILLING_ON=true;')
if MUTATE:
    a, b = MUTATIONS[MUTATE]; assert ON.count(a) == 1, ('mutation must apply', ON.count(a)); ON = ON.replace(a, b)
    if MUTATE == 'keep-other-account':
        for t in ("if(meta.subscription&&meta.subscription.user_id!==meta.user?.id)meta.subscription=null;", "if(meta.subscription?.user_id!==user)meta.subscription=null;"): assert t in ON; ON = ON.replace(t, '')
CASES = [(None, None), ('trialing', '1 day'), ('trialing', '-1 minute'), ('active', '20 days'), ('active', '-1 minute'), ('canceled', '2 days'), ('canceled', '-1 minute'),
         ('past_due', '1 hour'), ('past_due', '-23 hours'), ('past_due', '-25 hours'), ('expired', '-1 day'), ('expired', '1 day')]

def scenario(browser, base, width, lang):
    zh = lang == 'zh'; T = lambda a, b: a if zh else b; db = Db(PAWDAYS_TEST_BILLING='1'); errors = []; state = {'down': False}
    def page_for(app, url=''):
        ctx = browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='Asia/Taipei', service_workers='block'); pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.route('**/app.js*', lambda r: r.fulfill(body=app, content_type='text/javascript; charset=utf-8'))
        pg.route('**/index.html*', lambda r: r.fulfill(body=(ROOT / 'index.html').read_text('utf8').replace('<script type="module" src="app.js">', '<script src="app.js">'), content_type='text/html; charset=utf-8'))
        pg.route('**/config.js*', lambda r: r.fulfill(body='window.PAWDAYS_CONFIG={};', content_type='text/javascript'))
        def bridge(raw):
            if state['down'] and ('"subscriptions"' in raw or 'my_entitlements' in raw): raise RuntimeError('offline')
            return json.dumps(db(**json.loads(raw)))
        pg.expose_function('__db', bridge); pg.goto(base + url); pg.evaluate(CLIENT); return pg
    def login(pg, n, u):
        pg.evaluate("l=>{if(!window.__w){window.__w=1;const b=enterCloudUser;enterCloudUser=function(x){const r=b(x);localStorage.setItem('pawdays-locale:'+appearanceScope(),l);return r}}}", 'zh-TW' if zh else 'en')
        pg.evaluate(LOGIN, [n, u]); pg.wait_for_function("meta.cloudStatus==='ready'")
    plan = lambda pg: pg.evaluate("pdEntitlement().plan")
    try:
        db.sql("update auth.users set email='fake'||right(id::text,1)||'@example.test',email_confirmed_at=now()")
        own = page_for(ON); login(own, 1, O); assert plan(own) == 'free'
        # 每一種狀態：App 和資料庫的答案必須相同
        for st, end in CASES:
            if st:
                if not db.sql(f"update public.subscriptions set status='{st}',current_period_end=now()+interval '{end}' where user_id='{O}' returning 1 x"):
                    db.sql(f"insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('{O}','subscriber','monthly','{st}',true,now()+interval '{end}','web') returning 1 x")
            own.evaluate('loadCloud()'); want = 'paid' if db.sql(f"select public.pawdays_effective_plan('{O}') p")[0]['p'] == 'subscriber' else 'free'
            assert plan(own) == want, (st, end, plan(own), want)
            assert own.evaluate('meta.subscription?.granted===false'), ('App 自己要認得這個狀態', st, end)
            own.evaluate('pdPlanSheet()'); now = own.locator('[data-pd-plan-now]').inner_text(); assert T('訂閱版', 'Subscription') in now if want == 'paid' else T('免費版', 'Free') in now, now
            pill = own.locator('[data-pd-plan-ends]'); assert pill.count() == (want == 'paid' and st in ('canceled', 'past_due')), (st, end, now)
            if pill.count(): assert T('已取消' if st == 'canceled' else '扣款失敗', 'Cancelled' if st == 'canceled' else 'Payment failed') in pill.inner_text(); assert zh or not re.search('[\u4e00-\u9fff]', now), now
            assert own.evaluate("document.documentElement.scrollWidth<=innerWidth&&document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1"), 'overflow'; own.evaluate('close()')
        # 打開著的畫面到期：不用重新讀取就變回免費
        db.sql(f"update public.subscriptions set status='active',current_period_end=now()+interval '3 seconds' where user_id='{O}' returning 1 x"); own.evaluate('loadCloud()'); assert plan(own) == 'paid'; own.wait_for_function("pdEntitlement().plan==='free'", timeout=8000)
        # 資料庫說是訂閱版、但自己沒有訂閱資料（例如家庭方案）
        src = db.sql("select pg_get_functiondef('public.pawdays_effective_plan(uuid)'::regprocedure) d")[0]['d']
        db.sql(f"create or replace function public.pawdays_effective_plan(u uuid) returns text language sql stable security definer set search_path='' as $$ select case when u='{X}' then 'subscriber' else 'free' end $$")
        login(own, 3, X); assert plan(own) == 'paid'
        # 斷線沿用同帳號結果；換帳號時即使讀不到也不能沿用別人的
        state['down'] = True; own.evaluate('loadCloud()'); assert plan(own) == 'paid'; login(own, 1, O); assert plan(own) == 'free', '不能沿用前一個帳號'; state['down'] = False
        login(own, 3, X); assert plan(own) == 'paid'; own.evaluate('returnToGuest()'); assert plan(own) == 'free' and own.evaluate('meta.subscription') is None; db.sql(src)
        # 免費版照顧者：兩張邀請只有一人能加入；說明清楚；撤銷後也不能再免費新增
        login(own, 1, O); db.sql(f"update public.subscriptions set status='expired',current_period_end=now()-interval '9 days' where user_id='{O}' returning 1 x"); own.evaluate('loadCloud()')
        def send():
            own.evaluate("handleAction('sitterOwner',%s)" % json.dumps(P)); own.wait_for_selector('#sitter-days'); own.locator('form[data-form=sitterInvite] button[type=submit]').click(); own.wait_for_selector('[data-invite-link], .form-error')
            return own.locator('.form-error').inner_text() if own.locator('.form-error').count() else re.search(r'#sit=(\w{28})$', own.locator('[data-invite-link]').input_value()).group(1)
        def join(n, u, code):
            pg = page_for(ON, '#sit=' + code); login(pg, n, u); pg.wait_for_selector('form[data-form=sitterJoin]'); pg.locator('form[data-form=sitterJoin] [name=display_name]').fill('假保姆'); pg.locator('form[data-form=sitterJoin] button[type=submit]').click()
            pg.wait_for_selector('[data-sitter-home] [data-action=sitterCard], .form-error'); return pg.locator('.form-error').inner_text() if pg.locator('.form-error').count() else None
        a, b = send(), send(); assert join(2, S, a) is None; msg = join(3, X, b); assert T('請和對方確認', 'check with them') in msg and not re.search('免費|訂閱|free|plan', msg, re.I), msg
        assert T('同時只能有 1 位', '1 sitter at a time') in send(); assert not own.evaluate(LAYOUT), own.evaluate(LAYOUT)
        db.sql("update public.pet_sitter_grants set revoked_at=now() where accepted_at is not null returning 1 x"); assert T('免費的 1 次已用完', '1 free use is finished') in send(); assert not own.evaluate(LAYOUT), own.evaluate(LAYOUT)
        # 正式版（開關關閉）：完全不讀訂閱，也不顯示付費狀態
        off = page_for(APP); db.sql(f"update public.subscriptions set status='active',current_period_end=now()+interval '9 days' where user_id='{O}' returning 1 x"); db(calls=1); login(off, 1, O)
        assert plan(off) == 'free' and not [c for c in db(calls=1)['data'] if c.get('table') == 'subscriptions' or c.get('rpc') == 'pawdays_my_entitlements'], '開關關閉時不能讀訂閱'
        assert not errors, errors
    finally: db.close()

def main():
    srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))); Thread(target=srv.serve_forever, daemon=True).start(); base = f'http://127.0.0.1:{srv.server_port}/index.html'
    with sync_playwright() as pw:
        b = launch(pw)
        for w, l in ([(390, 'zh')] if MUTATE else [(390, 'zh'), (320, 'en'), (320, 'zh'), (390, 'en')]): scenario(b, base, w, l)
        b.close()
    print(f'PASS 收費前置畫面：{len(CASES)} 種訂閱狀態與資料庫一致、換帳號、斷線、免費次數說明、開關關閉（{"WebKit" if os.environ.get("PAWDAYS_BROWSER") == "webkit" else "Chromium"}）')
if __name__ == '__main__':
    if '--mutations' in sys.argv:
        ps = {m: subprocess.Popen([sys.executable, __file__], env={**os.environ, 'BILLING_UI_MUTATE': m}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for m in MUTATIONS}
        for m, p in ps.items(): out = p.communicate()[0]; assert p.returncode and 'AssertionError' in out and 'mutation must apply' not in out, ('改壞沒有被抓到', m, out[-600:])
        print(f'PASS 收費前置畫面：故意改壞 {len(MUTATIONS)}/{len(MUTATIONS)} 都被抓到')
    else: main()
