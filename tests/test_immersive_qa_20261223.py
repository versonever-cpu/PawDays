#!/usr/bin/env python3
"""2026-12-23 immersive test regressions and the quick-entry links (manifest shortcuts / native widget buttons).
Fake data, guest mode, blank config, every outside request refused. PAWDAYS_ROOT picks another checkout (used to show the
same checks fail before the fix); PAWDAYS_BROWSER=webkit runs the Safari engine."""
import functools,http.server,json,os,pathlib,re,shutil,sys,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(os.environ.get('PAWDAYS_ROOT') or pathlib.Path(__file__).resolve().parents[1])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE=f'http://127.0.0.1:{srv.server_address[1]}/';fails=[]
def ok(c,m):
    print(('ok   ' if c else 'FAIL ')+m,flush=True)
    if not c:fails.append(m)
def route(r):
    u=r.request.url
    if u.startswith(('blob:','data:')):return r.continue_()
    if not u.startswith(BASE):return r.abort()
    if u.split('?')[0].endswith('/config.js'):return r.fulfill(body='window.PAWDAYS_CONFIG={};',content_type='text/javascript')
    r.continue_()
def check(name,f):
    try:f()
    except Exception as e:ok(False,name+' stopped: '+str(e).split('\n')[0][:160])
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']);errs=[]
    ctx=b.new_context(viewport={'width':390,'height':844},locale='zh-TW',timezone_id='Asia/Taipei',service_workers='block');ctx.route('**/*',route)
    p=ctx.new_page();p.set_default_timeout(6000);p.on('pageerror',lambda e:errs.append(str(e)[:200]))
    def go(h=''):p.goto('about:blank');p.goto(BASE+'index.html'+h);p.wait_for_selector('.tabbar button');p.wait_for_timeout(500)
    def tab(t):p.locator(f'.tabbar [data-tab={t}]').click();p.wait_for_timeout(200)
    state=lambda:p.evaluate("JSON.parse(localStorage['pawdays-v2-guest']||'{}').state||{}")
    rows=lambda:{k:len(v) for k,v in state().items() if isinstance(v,list)}
    def empty():
        go('#quick=weight');ok(p.locator('.modal').count()==0,'quick link without a pet opens no form')
        g=p.evaluate("(()=>{const b=document.querySelector('#screen .empty [data-action=addPet]').getBoundingClientRect(),r=document.createRange(),t=[...document.querySelectorAll('#screen .empty, #screen .empty p')].pop();r.selectNodeContents(t);const a=[...r.getClientRects()].filter(x=>x.width>20)[0];return [a.bottom,b.top]})()")
        ok(g[0]<=g[1],'first screen: the button sits below its sentence')
    def add():
        go();p.evaluate("document.addEventListener('invalid',e=>{window._prevented=e.defaultPrevented},true)")
        p.locator('#screen [data-action=addPet]').first.click();p.locator('.modal form').evaluate('f=>f.requestSubmit()');p.wait_for_timeout(300)
        ok(p.evaluate('window._prevented===true'),'empty name: no browser bubble over the message')
        ok(p.evaluate("document.activeElement?.name")=='name','empty name: the field has the focus')
        ok(p.locator('.modal .pd-ferr:visible').count()==1 and '請填寫' in p.locator('.modal .pd-ferr:visible').inner_text(),'empty name: reason beside the field')
        p.locator('.modal [name=name]').fill('測試麻糬');p.locator('.modal form').evaluate('f=>f.requestSubmit()');p.wait_for_timeout(500)
        ok(state()['pets'][0]['fund_target_minor']==0,'new pet has no savings goal the owner never set')
    def fund():
        tab('fund');t=p.locator('#screen').inner_text();ok('10,000' not in t and '確認記為' not in t and '尚未設定' in t,'fund page says the goal is not set')
        p.evaluate("localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),'en')");go();tab('fund');en=p.locator('#screen').inner_text();ok('Savings goal not set' in en and 'Set a savings goal' in en,'fund page says it in English too');p.evaluate("localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),'zh-TW')");go();tab('fund')
        g=p.evaluate("(()=>{const a=document.querySelector('[data-fund-entry-actions]'),r=a.getBoundingClientRect(),n=a.nextElementSibling.getBoundingClientRect();return n.top-r.bottom})()");ok(g>=8,f'fund buttons and card have a gap ({g:.0f}px)')
        p.locator('#screen [data-action=fundExpense]').first.click();a=p.locator('.modal [name=amount]');a.fill('99999999999');a.dispatch_event('change');p.locator('.modal form').evaluate('f=>f.requestSubmit()');p.wait_for_timeout(300)
        m=' '.join(p.locator('.modal [role=alert]:visible, .modal .pd-ferr:visible').all_inner_texts());ok('至少' not in m and '999,999,999' in m,'huge expense says the most it can be: '+m[:60])
        ok(not state().get('fund_transactions'),'huge expense is not saved')
    def goal_form():
        # C3 (2026-12-23): a goal nobody set is an empty box that says so; saving it empty means no goal (0), never an error
        send=lambda:(p.locator('.modal form').evaluate('f=>f.requestSubmit()'),p.wait_for_timeout(500))
        def shut():
            for _ in range(3):
                if not p.locator('.modal').count():return
                q=p.locator('.modal [data-draft-warning] button',has_text='放棄');(q if q.count() else p.locator('.modal .modal-top button')).first.click();p.wait_for_timeout(200)
        def box(sel='[data-action=fundGoal]'):tab('fund');p.locator('#screen '+sel).first.click();p.wait_for_timeout(200);return p.locator('.modal [name=amount], .modal [name=goal]').first
        go();a=box();ok(a.input_value()=='' and a.get_attribute('placeholder')=='尚未設定','goal form: empty with 尚未設定')
        send();ok(p.locator('.modal [role=alert]:visible, .modal .pd-ferr:visible').count()==0,'goal form: saving it empty is not an error');shut();go();tab('fund')
        ok(state()['pets'][0]['fund_target_minor']==0 and '尚未設定' in p.locator('[data-fund-savings]').inner_text(),'goal form: saved empty is still no goal after a reload')
        a=box();a.fill('2500');send();shut();go();a=box();ok(a.input_value()=='2500','goal form: a goal the owner set is filled in');a.fill('');send();shut();go();tab('fund');ok('尚未設定' in p.locator('[data-fund-savings]').inner_text(),'goal form: clearing it removes the goal')
        p.evaluate("localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),'en')");go();ok(box().get_attribute('placeholder')=='Not set','goal form: Not set in English');shut();p.evaluate("localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),'zh-TW')");go()
        tab('fund');p.locator('[data-fund-savings] button').filter(has_text='合併儲蓄').click();p.wait_for_timeout(300);a=box();ok(p.locator('form[data-form=fundPoolGoal]').count()==1 and a.input_value()=='' and a.get_attribute('placeholder')=='尚未設定','combined goal form: empty with 尚未設定')
        send();ok(p.locator('form[data-form=fundPoolGoal]').count()==0,'combined goal form: saving it empty works');shut();tab('fund');p.locator('[data-fund-savings] button').filter(has_text='分開儲蓄').click();p.wait_for_timeout(300)
        # an older pet still has NT$10,000 that was never confirmed in a currency: say so, and never wipe it with an empty save
        keep=p.evaluate("localStorage['pawdays-v2-guest']");p.evaluate("(()=>{const k='pawdays-v2-guest',d=JSON.parse(localStorage[k]),x=d.state.pets[0];x.fund_target_minor=1000000;x.profile_details={};localStorage[k]=JSON.stringify(d)})()");go();a=box()
        ok(a.input_value()=='' and '10,000' in (a.get_attribute('placeholder') or ''),'older goal: the form shows the amount it has now');send();shut();go();tab('fund');ok('10,000' in p.locator('[data-fund-savings]').inner_text(),'older goal: an empty save does not wipe it')
        p.evaluate("v=>{localStorage['pawdays-v2-guest']=v}",keep);go()
    def cloud_goal():
        # the signed-in form is its own template; open it with the ledger form switched off and read the box only
        src=(ROOT/'app.js').read_text(encoding='utf-8')+'\nwindow.__qa={meta,openModal};';hook=lambda r:r.fulfill(body=src,content_type='text/javascript');p.route('**/app.js',hook);go();tab('fund')
        h=p.evaluate("(()=>{const {meta,openModal}=window.__qa,m=meta.mode;meta.mode='cloud';try{openModal('fundGoal','pet')}finally{meta.mode=m}const i=document.querySelector('.modal form[data-form=goal] [name=goal]');return i?[i.value,i.placeholder,i.required]:'no form'})()");p.unroute('**/app.js',hook)
        ok(h==['','尚未設定',False],'signed-in goal form: empty with 尚未設定 '+str(h));go()
    # What must hold: the goal button can be brought into view, "＋" never lies over it at any scroll position, and a real click opens
    # the form. Whether the two ever share a height depends on the screen and the fonts, so that is not a condition.
    PROBE="""()=>{const s=document.querySelector('#screen'),b=s.querySelector('[data-fund-savings] [data-action=fundGoal]'),fab=document.getElementById('pd-fab');if(!b||!fab||fab.hidden)return ['missing'];
      const covered=[];let reach=false;for(let y=0,end=s.scrollHeight-s.clientHeight;;y=Math.min(y+10,end)){s.scrollTop=y;document.documentElement.removeAttribute('data-pd-fab-tuck');const r=b.getBoundingClientRect(),f=fab.getBoundingClientRect();
        if(r.width&&r.right>f.left&&r.left<f.right&&r.bottom>f.top&&r.top<f.bottom)covered.push(y);
        if(r.width&&[.15,.5,.85].every(i=>[.15,.5,.85].every(j=>b.contains(document.elementFromPoint(r.left+r.width*i,r.top+r.height*j)))))reach=true;if(y>=end)break}
      return [...(covered.length?['covered at scroll '+covered.slice(0,3)]:[]),...(reach?[]:['cannot be reached']),...(s.scrollWidth>s.clientWidth?['scrolls sideways']:[])]}"""
    def fab():
        sel='#screen [data-fund-savings] [data-action=fundGoal]'
        for w,h in((320,568),(375,667),(390,844)):
            p.set_viewport_size({'width':w,'height':h});go();tab('fund');p.wait_for_timeout(700)
            bad=p.evaluate(PROBE);ok(not bad,f'{w}x{h}: the savings goal button can be reached and "＋" never covers it {bad}')
            p.locator(sel).click();p.wait_for_timeout(300);ok(p.locator('.modal [name=amount]').count()==1,f'{w}x{h}: a real click on it opens the goal form')
            # The check itself must notice each kind of breakage.
            for name,css,want in(('covered by "＋"',sel+'{width:100%!important}#screen{padding-top:500px!important;padding-bottom:700px!important}','covered'),('gone',sel+'{display:none!important}','cannot be reached'),('not clickable',sel+'{pointer-events:none!important}','cannot be reached')):
                go();tab('fund');p.wait_for_timeout(700);p.evaluate("c=>{const e=document.createElement('style');e.textContent=c.replace('#screen [data-fund','html[data-pd-fab] body #screen [data-fund');document.head.append(e)}",css)
                bad=p.evaluate(PROBE);ok(any(want in x for x in bad),f'{w}x{h}: counterexample, button {name}, is reported {bad}')
        p.set_viewport_size({'width':390,'height':844});go()
    def goal():
        go();tab('fund');p.locator('#screen [data-action=fundGoal]').click();p.locator('.modal [name=amount]').fill('20000');p.locator('.modal form').evaluate('f=>f.requestSubmit()');p.wait_for_timeout(500)
        s=p.locator('#screen').inner_text();ok('20,000' in s and '0%' in s and '調整儲蓄目標' in s and '尚未設定' not in s,'a goal the owner sets shows on the fund page');go();tab('fund');ok('20,000' in p.locator('#screen').inner_text(),'and is still there after a reload')
    def care():
        go();tab('health');p.evaluate("document.querySelector('#screen [data-action=temporaryCareOpen]').click()");p.wait_for_timeout(300);p.locator('.modal button').filter(has_text='新交接計畫').click();p.wait_for_timeout(200)
        ok(p.locator('[data-tc-field=title]').input_value().startswith('臨時照護'),'handover plan: the name is filled in already')
        save=lambda:(p.locator('.modal button').filter(has_text='保存整份計畫').click(),p.wait_for_timeout(400));err=lambda:p.locator('[data-tc-error]').inner_text()
        save();ok('照護人姓名' in err(),'handover plan: missing caregiver is named: '+err())
        p.locator('[data-tc-field=caregiver-name]').fill('測試保母');p.locator('[data-tc-field=end]').fill('2020-01-01T10:00');save();m=err();ok(bool(m) and not re.search('[A-Za-z]{4}',m),'handover plan: other errors are in Chinese: '+m)
        p.locator('[data-tc-field=end]').fill(p.locator('[data-tc-field=start]').input_value()[:10]+'T18:00');save();ok('測試保母' in json.dumps(state()['pets'][0],ensure_ascii=False),'handover plan saves')
    def agenda():
        go();tab('health');p.evaluate("document.querySelector('#screen [data-action=visitAgendaOpen]').click()");p.wait_for_timeout(300);p.locator('.modal button').filter(has_text='新').first.click();p.wait_for_timeout(200)
        p.locator('.modal [data-va-field]').first.wait_for();p.evaluate("document.querySelectorAll('.modal [data-va-field]').forEach(n=>{if(n.type==='datetime-local')n.value=''})");p.locator('.modal [data-va-action=save]').click();p.wait_for_timeout(300);m=p.locator('[data-va-error]').inner_text();ok(bool(m) and not re.search('[A-Za-z]{4}',m),'visit agenda errors are in Chinese: '+m)
    def icons():
        s=(ROOT/'app.js').read_text(encoding='utf-8');ok('🪱' not in s and '🪮' not in s,'care icons exist on older phones')
    def quick():
        man=json.loads((ROOT/'manifest.webmanifest').read_text(encoding='utf-8'));sc=man.get('shortcuts',[]);ok(len(sc)==4 and all(s['name'] and '#quick=' in s['url'] for s in sc),'manifest has four long-press shortcuts')
        n=rows()
        for key,sel in [('log','.pd-fab-list'),('weight','form[data-form=quickWeight]'),('diary','form[data-form=diary]'),('expense','form[data-form=fund]')]:
            go('#quick='+key);p.wait_for_timeout(300);ok(p.locator('.modal '+sel).count()==1 and '#' not in p.url,'quick link opens '+key+' and leaves the address')
        go('#quick=abnormal');p.wait_for_timeout(300);ok(p.locator('.modal').count()==1,'quick link opens abnormal')
        p.reload();p.wait_for_timeout(500);ok(p.locator('.modal').count()==0,'a reload does not open it again')
        ok(rows()==n,'opening a quick link saves nothing')
        for bad in('constructor','zzz','%3Cimg%3E'):go('#quick='+bad);ok(p.locator('.modal').count()==0,'unknown quick link does nothing: '+bad)
        go();p.evaluate("location.hash='#quick=weight'");p.wait_for_timeout(400);w=p.locator('.modal [name=weight_value]');ok(w.count()==1,'works while the app is already open');w.fill('4.2')
        p.evaluate("location.hash='#quick=expense'");p.wait_for_timeout(400);ok(w.count()==1 and w.input_value()=='4.2','never replaces a form with unsaved input')
        p.locator('.modal form').evaluate('f=>f.requestSubmit()');p.wait_for_timeout(500);ok('4.2' in json.dumps(state()['health_records']),'weight from the quick link is saved');go();ok('4.2' in json.dumps(state()['health_records']),'and is still there after a reload')
    def native():
        c=b.new_context(viewport={'width':390,'height':844},locale='zh-TW',timezone_id='Asia/Taipei',service_workers='block',storage_state=ctx.storage_state());c.route('**/*',route)
        c.add_init_script("window.Capacitor={Plugins:{App:{addListener:(n,f)=>{window._open=f},getLaunchUrl:async()=>window.name==='cold'?{url:'pawdays://quick/weight'}:undefined}}}")
        q=c.new_page();q.set_default_timeout(6000);q.goto(BASE+'index.html');q.wait_for_selector('.tabbar button');q.wait_for_timeout(400);ok(q.locator('.modal').count()==0,'native shell: a normal start opens nothing')
        q.evaluate("window._open({url:'https://example.com/quick/weight'})");q.wait_for_timeout(200);ok(q.locator('.modal').count()==0,'native shell: other addresses are ignored')
        q.evaluate("window._open({url:'pawdays://quick/expense'})");q.wait_for_timeout(400);ok(q.locator('.modal form[data-form=fund]').count()==1,'native widget button opens expense in a running app')
        q.evaluate("window.name='cold'");q.goto(BASE+'index.html');q.wait_for_selector('.tabbar button');q.wait_for_timeout(600);ok(q.locator('.modal form[data-form=quickWeight]').count()==1,'native widget button opens weight on a cold start');c.close()
    for n,f in [('empty',empty),('add',add),('fund',fund),('goal_form',goal_form),('cloud_goal',cloud_goal),('fab',fab),('goal',goal),('care',care),('agenda',agenda),('icons',icons),('quick',quick),('native',native)]:check(n,f)
    ok(not errs,'no page errors '+str(errs[:2]));b.close()
print('Immersive QA 2026-12-23:',f'FAIL {len(fails)}' if fails else 'PASS');sys.exit(1 if fails else 0)
