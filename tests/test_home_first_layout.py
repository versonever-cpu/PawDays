"""Opening home lays the page out once, not twice: the 「快記」 line waits until home is arranged. What is shown stays the same.
Synthetic records only; an isolated local server with an empty config never contacts a backend. PAWDAYS_BROWSER=chromium|webkit."""
import functools,os,shutil,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1]);ENGINE=os.environ.get('PAWDAYS_BROWSER','chromium')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();BASE=f'http://127.0.0.1:{server.server_port}/'
JS=(ROOT/'app.js').read_text()+'\n;globalThis.__app=s=>eval(s);'
def route(r):
    u=r.request.url.split('?')[0]
    if not u.startswith(BASE):return r.abort()
    if u.endswith('/config.js'):return r.fulfill(body='window.PAWDAYS_CONFIG={};',content_type='text/javascript')
    if u.endswith('/app.js'):return r.fulfill(body=JS,content_type='text/javascript')  # a module: reach its state for the set-up only
    r.continue_()
# a size question about home's tiles asked while they are still showing: the browser has to lay the whole page out for an answer that is thrown away
WATCH="""()=>{window.__early=0;const ask=Element.prototype.getClientRects;Element.prototype.getClientRects=function(){const r=ask.call(this);
 if(this.matches('.daily-observations,.daily-shortcuts')&&r.length)window.__early++;return r}}"""
LINE="()=>[...document.querySelectorAll('#screen [data-pd-home-ql]')].map(e=>[e.querySelector('.pd-home-ql-t').textContent,e.querySelector('button').textContent,e.getClientRects().length>0])"
failed=count=0
def ok(c,m,x=''):
    global failed,count
    count+=1
    if not c:failed+=1;print('FAIL',m,str(x)[:240],flush=True)
with sync_playwright() as pw:
    b=pw.webkit.launch() if ENGINE=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
    for width in (390,320):
        for lang in ('zh-TW','en'):
            W=f'{ENGINE} {width} {lang}';en=lang=='en';errors=[]
            c=b.new_context(viewport={'width':width,'height':844},locale='zh-TW',timezone_id='Asia/Taipei',service_workers='block');c.route('**/*',route);c.add_init_script('('+WATCH+')()')
            p=c.new_page();p.set_default_timeout(8000);p.on('pageerror',lambda e:errors.append(str(e)[:200]));app=lambda s:p.evaluate('s=>__app(s)',s)
            def go():
                p.goto('about:blank');p.goto(BASE+'index.html');p.wait_for_selector('.tabbar button');p.wait_for_function('()=>!!globalThis.__app');p.wait_for_timeout(400)
            go();ok(p.evaluate(LINE)==[],W+': no line without a pet',p.evaluate(LINE))
            app(f"localStorage.setItem('pawdays-locale:'+appearanceScope(),'{lang}');meta.state.pets=[{{id:'g1',name:'假犬甲',species:'dog',joined_on:'2025-01-01',profile_details:{{}}}}];meta.currentPet='g1';saveGuest()")
            go();r=p.evaluate(LINE);want=['📝 Quick log: 0 of 4 today','Log'] if en else ['📝 快記：今天已記 0／4','去記']
            ok(len(r)==1 and r[0]==want+[True],W+': the line is there right after opening',r)
            ok(p.evaluate('__early')==0,W+': the page is not laid out for an answer that is thrown away',p.evaluate('__early'))
            p.locator('[data-pd-act=homeQl]').click();p.wait_for_selector('.modal [data-pd-ql]');ok(True,W+': its button opens the quick rows');app("handleAction('close')")
            # the owner shows the quick tiles on home: the line is not needed, right after opening and after coming back to home
            app("(()=>{const x=pdHomePrefs();x.show.quick=true;x.show.shortcuts=true;pdHomeSave(x)})()")
            go();ok(p.locator('#screen .daily-observations').first.is_visible() and p.evaluate(LINE)==[],W+': no line while the tiles are shown',p.evaluate(LINE))
            p.locator('.tabbar [data-tab=health]').click();p.wait_for_timeout(200);p.locator('.tabbar [data-tab=home]').click();p.wait_for_timeout(300);ok(p.evaluate(LINE)==[],W+': the same after switching tabs',p.evaluate(LINE))
            app("(()=>{const x=pdHomePrefs();x.show.quick=false;x.show.shortcuts=false;pdHomeSave(x)})()");go();ok(len(p.evaluate(LINE))==1,W+': hiding the tiles brings the line back')
            app("meta.state.pets[0].profile_details={stopped_on:'2026-01-02'};saveGuest()");go();ok(p.evaluate(LINE)==[],W+': no line in memorial mode',p.evaluate(LINE))
            ok(not errors,W+': no page errors',errors);c.close()
    b.close()
print(f'home first layout ({ENGINE}): {count-failed} passed, {failed} failed');raise SystemExit(bool(failed))
