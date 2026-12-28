#!/usr/bin/env python3
"""Guard for two owner decisions of 2026-12-23 (PR #97), so that a later merge cannot undo them unnoticed:
a new pet has no savings goal, and the plan costs NT$110 a month / NT$1,100 a year. Goals already saved stay as they are.
Real screens at 390 and 320, Chinese and English, fake data, no outside request. PAWDAYS_ROOT picks another checkout,
PAWDAYS_BROWSER=webkit the Safari engine."""
import functools,http.server,os,pathlib,re,sys,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(os.environ.get('PAWDAYS_ROOT') or pathlib.Path(__file__).resolve().parents[1]);ENGINE=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE=f'http://127.0.0.1:{srv.server_address[1]}/';fails=[];count=0
def ok(c,m):
    global count
    count+=1
    if not c:fails.append(m);print('FAIL '+m,flush=True)
def route(r):
    u=r.request.url
    if u.startswith(('blob:','data:')):return r.continue_()
    if not u.startswith(BASE):return r.abort()
    if u.split('?')[0].endswith('/config.js'):return r.fulfill(body='window.PAWDAYS_CONFIG={};',content_type='text/javascript')
    # app.js is a module: let the page's own code be reached for the cloud insert check only
    if u.split('?')[0].endswith('/app.js'):return r.fulfill(body=(ROOT/'app.js').read_text()+'\n;globalThis.__app=s=>eval(s);',content_type='text/javascript')
    r.continue_()
OLD_PRICE=re.compile(r'NT\$\s?120(?!\d)|1,?290|10%')
with sync_playwright() as pw:
    b=getattr(pw,ENGINE).launch()
    for width in (390,320):
        for lang in ('zh-TW','en'):
            W=f'{width} {lang}';en=lang=='en';errs=[]
            c=b.new_context(viewport={'width':width,'height':844},locale='zh-TW',timezone_id='Asia/Taipei',service_workers='block');c.route('**/*',route)
            p=c.new_page();p.set_default_timeout(8000);p.on('pageerror',lambda e:errs.append(str(e)[:200]))
            app=lambda s:p.evaluate('s=>__app(s)',s)
            def go():p.goto('about:blank');p.goto(BASE+'index.html');p.wait_for_selector('.tabbar button');p.wait_for_function('!!globalThis.__app');p.wait_for_timeout(300)
            def tab(t):p.locator(f'.tabbar [data-tab={t}]').click();p.wait_for_timeout(200);return p.locator('#screen').inner_text()
            pets=lambda:p.evaluate("(JSON.parse(localStorage['pawdays-v2-guest']||'{}').state||{}).pets||[]")
            save=lambda:(p.locator('.modal form').evaluate('f=>f.requestSubmit()'),p.wait_for_timeout(400))
            go();p.evaluate("l=>localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),l)",lang);go()

            # 1 a pet added with the real form has no goal, and the fund page says so instead of a sum or a percentage
            p.locator('#screen [data-action=addPet]').first.click();p.locator('.modal [name=name]').fill('Mochi');save()
            ok([x.get('fund_target_minor') for x in pets()]==[0],f'{W}: a new pet is saved with goal 0 {pets()}')
            t=tab('fund');ok(('Savings goal not set' if en else '尚未設定') in t and ('Set a savings goal' if en else '設定儲蓄目標') in t,f'{W}: fund page says no goal is set')
            ok('10,000' not in t and not re.search(r'\d%',t),f'{W}: no default sum and no progress without a goal')

            # 2 the owner can still set one; it survives a reload and an edit of the pet
            p.locator('#screen [data-action=fundGoal]').click();p.locator('.modal [name=amount]').fill('20000');save();go();t=tab('fund')
            ok('20,000' in t and '0%' in t and ('not set' if en else '尚未設定') not in t,f'{W}: a goal the owner sets is shown after a reload')
            app("handleAction('editPet',meta.state.pets[0].id)");p.wait_for_selector('.modal form [name=name]');p.locator('.modal [name=name]').fill('Mochi 2');save()
            ok(pets()[0]['name']=='Mochi 2' and '20,000' in tab('fund'),f'{W}: editing the pet keeps its goal {pets()}')

            # 3 a goal saved before this change (the old NT$10,000 default included) is not reset
            app("(()=>{const x=meta.state.pets[0];x.fund_target_minor=1000000;x.profile_details=null;saveGuest()})()");go();t=tab('fund')
            ok(pets()[0]['fund_target_minor']==1000000 and '10,000' in t,f'{W}: an older NT$10,000 goal stays')

            # 4 the cloud insert sends 0 itself: the database column still has a default of 1000000
            sent=app("""(async()=>{const keep=getClient,sent=[];const q={select:()=>q,single:async()=>({data:null,error:Error('stop')}),maybeSingle:async()=>({data:null,error:Error('stop')}),then:f=>Promise.resolve({data:null,error:Error('stop')}).then(f)};
              getClient=async()=>({from:t=>({insert:v=>{sent.push([t,v]);return q},upsert:v=>{sent.push([t,v]);return q}})});meta.mode='cloud';meta.user={id:'fake-user'};meta.cloudStatus='ready';meta.state.pets=[];
              handleAction('addPet');document.querySelector('.modal [name=name]').value='Cloud';document.querySelector('.modal form').requestSubmit();await new Promise(r=>setTimeout(r,500));getClient=keep;return sent})()""")
            ok([(x[0],x[1].get('fund_target_minor')) for x in sent][:1]==[('pets',0)],f'{W}: cloud insert carries goal 0 {sent}')

            # 5 the price, in the plan sheet people can open
            go();app("handleAction('premium')");p.wait_for_selector('.modal');t=p.locator('.modal').inner_text()
            ok(('Monthly NT$110 / Yearly NT$1,100' if en else '月費 NT$110／年費 NT$1,100') in t and 'NT$220' in t,f'{W}: plan sheet shows NT$110 / NT$1,100 and what a year saves')
            ok(('NT$110/mo · NT$1,100/yr' if en else 'NT$110／月・NT$1,100／年') in t and not OLD_PRICE.search(t),f'{W}: the comparison table agrees and no old price is left')
            ok(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'{W}: no sideways scroll')
            ok(not errs,f'{W}: page errors {errs}');c.close()
    b.close()
# 6 every copy of the old values, on a screen or not, is gone from the source a merge would bring back
src={f:(ROOT/f).read_text() for f in ('app.js','features/claude-round30.js','features/english-native.js')}
for f,s in src.items():
    left=[x for x in ('fund_target_minor:1000000','month:120,year:1290','NT$120','NT$1,290','<<<<<<<','>>>>>>>') if x in s];ok(not left,f'{f}: old values or conflict marks {left}')
print(f'goal and price contract ({ENGINE}): {count-len(fails)} passed, {len(fails)} failed');sys.exit(bool(fails))
