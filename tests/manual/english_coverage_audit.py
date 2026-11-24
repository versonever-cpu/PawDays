"""English-locale coverage audit (fake data, guest mode, no network).

Seeds two pets with English-only user data, switches the UI to `en`, then visits every tab,
operates reachable data-action controls through two sheet levels, and fills visible form fields
using real Playwright input actions. Empty submissions surface validation copy. The report records
operated controls, field outcomes and skipped states; this is not proof of every possible app state. Every visible text run, aria-label, placeholder,
title and toast that still contains CJK characters is collected with the first place it was seen.

Output: JSON report (default /tmp/english_coverage.json) and a short summary. This is an audit,
not a pass/fail gate; `--max N` exits 1 when more than N distinct strings remain.
Usage: python3 tests/manual/english_coverage_audit.py [--out path] [--max N]
       PAWDAYS_BROWSER=webkit for WebKit.
"""
from pathlib import Path
import json, os, re, shutil, sys
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import tempfile

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
OUT = args[args.index('--out') + 1] if '--out' in args else '/tmp/english_coverage.json'
MAX = int(args[args.index('--max') + 1]) if '--max' in args else None

SEED = """()=>{
 const p1={id:'11111111-1111-4111-8111-111111111111',name:'Mochi',species:'cat',breed:'Mixed',sex:'female',birthday:'2018-03-01',joined_on:'2018-05-01',fund_target_minor:1000000,allergies:'Chicken',care_notes:'Scared of hair dryers',profile_details:{color:'#416b54',memo:'Loves boxes'},created_at:'2024-01-01T00:00:00Z'};
 const p2={id:'22222222-2222-4222-8222-222222222222',name:'Biscuit',species:'dog',joined_on:'2020-01-01',fund_target_minor:500000,profile_details:{currency:'USD'},created_at:'2024-01-02T00:00:00Z'};
 const s=meta.state;s.pets=[p1,p2];const d=(n)=>{const x=new Date('2026-11-05T12:00:00+08:00');x.setDate(x.getDate()-n);return localDate(x)};
 for(let i=0;i<8;i++)s.diary_entries.push({id:'dddddddd-0000-4000-8000-00000000000'+i,pet_id:p1.id,occurred_on:d(i*3),mood:['happy','calm','tired','sick'][i%4],note:'Fake diary '+i,created_at:d(i*3)+'T03:00:00Z'});
 for(let i=0;i<6;i++)s.health_records.push({id:'aaaaaaaa-0000-4000-8000-00000000000'+i,pet_id:p1.id,kind:i%2?'weight':'vet',occurred_on:d(i*10),value:i%2?4.2+i/10:null,note:'Fake health '+i,created_at:d(i*10)+'T03:00:00Z'});
 s.medications.push({id:'bbbbbbbb-0000-4000-8000-000000000001',pet_id:p1.id,name:'Fake supplement',instructions:'After meals',reminder_time:'08:00',active:true,created_at:'2026-10-01T00:00:00Z'});
 s.fund_transactions.push({id:'ffffffff-0000-4000-8000-000000000001',pet_id:p1.id,kind:'deposit',amount_minor:300000,occurred_on:d(2),note:'Deposit',created_at:d(2)+'T03:00:00Z'},{id:'ffffffff-0000-4000-8000-000000000002',pet_id:p1.id,kind:'expense',amount_minor:80000,occurred_on:d(1),category:'medical',note:'Checkup',created_at:d(1)+'T03:00:00Z'});
 s.walk_sessions.push({id:'cccccccc-0000-4000-8000-000000000001',pet_id:p1.id,started_at:d(1)+'T01:00:00Z',ended_at:d(1)+'T01:30:00Z',duration_seconds:1800,activity_type:'walk',created_at:d(1)+'T01:30:00Z'});
 localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');
 saveGuest();meta.currentPet=p1.id;meta.tab='home';render();
}"""

COLLECT = r"""(where)=>{
 const cjk=/[㐀-鿿！-～、-】]/;const out=[];
 const roots=[document.querySelector('#screen'),document.querySelector('.topbar'),document.querySelector('.tabbar'),document.querySelector('.modal'),...document.querySelectorAll('dialog[open]'),document.getElementById('toast')].filter(Boolean);
 for(const r of roots){
  const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);let n;
  while((n=w.nextNode())){const v=n.nodeValue.trim();if(!v||!cjk.test(v))continue;const el=n.parentElement;
   if(el&&(el.closest('script,style,template,.locale-choices span')))continue;
   if(el&&el.closest('textarea')&&!el.closest('#care-handoff-text')){out.push(['user-text',v.slice(0,200)]);continue}
   if(el&&r.id!=='toast'&&!el.getClientRects().length)continue;
   if(v.includes('\n')){for(const line of v.split('\n'))if(cjk.test(line))out.push(['text-line',line.trim().slice(0,200)]);continue}
   out.push(['text',v.slice(0,200)])}
  for(const el of r.querySelectorAll('[aria-label],[placeholder],[title],option,input[type=submit],input[type=button]')){
   for(const a of ['aria-label','placeholder','title']){const v=el.getAttribute(a);if(v&&cjk.test(v))out.push([a,v.slice(0,200)])}
   if(el.tagName==='OPTION'&&cjk.test(el.textContent))out.push(['option',el.textContent.trim().slice(0,200)]);
  }
 }
 if(cjk.test(document.title))out.push(['title',document.title]);
 return out}"""

SKIP = {'exportZip', 'exportCsv', 'downloadBackup', 'shareBackup', 'signOut', 'googleLogin', 'eraseAllGuest',
        'guestEraseConfirm', 'restoreZip', 'backupDownload'}

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
site_tmp=tempfile.TemporaryDirectory();site=Path(site_tmp.name)
for name in ['app.js','backup.js','style.css','sw.js','offline-queue.js','manifest.webmanifest']:
    shutil.copy(ROOT/name,site/name)
shutil.copytree(ROOT/'icons',site/'icons')
(site/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
(site/'config.js').write_text('window.PAWDAYS_CONFIG={};')
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=site_tmp.name));Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':390,'height':844},timezone_id='America/Los_Angeles',locale='en-US',service_workers='block',accept_downloads=True)
    page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin) else route.abort())
    page.set_default_timeout(2500)
    page.clock.set_fixed_time('2026-11-05T21:00:00-08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.dismiss())
    page.goto(origin);page.wait_for_selector('[data-action=addPet]')
    page.evaluate("window.open=()=>null;undefined")
    page.evaluate(SEED)
    found = {}
    visits = 0
    field_operations=[]
    control_operations=[]
    skipped_forms=[]

    def collect(where):
        for kind, text in page.evaluate(COLLECT, where):
            key = text
            if key not in found:
                found[key] = {'text': text, 'kind': kind, 'first_seen': where, 'count': 0}
            found[key]['count'] += 1

    def reset(tab, pet):
        page.wait_for_function("!meta.busy && !document.querySelector(\'form[data-saving=true]\')",timeout=15000)
        page.evaluate("""([t,p])=>{document.querySelectorAll('dialog').forEach(d=>{try{d.close()}catch{}d.remove()});try{close()}catch{};meta.activeWalk=null;meta.tab=t;meta.currentPet=p;localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');const n=document.getElementById('toast');if(n){n.textContent='';n.classList.remove('show')}render()}""", [tab, pet])

    LIST = """(scope)=>{const root=document.querySelector(scope);if(!root)return [];return [...root.querySelectorAll('[data-action],[data-tab]')].filter(b=>b.offsetParent!==null&&!b.disabled).map((b,i)=>({i,action:b.dataset.action||('tab:'+b.dataset.tab),id:b.dataset.id||'',text:(b.innerText||b.getAttribute('aria-label')||'').trim().slice(0,30)}))}"""
    CLICK = """([scope,action,id])=>{const root=document.querySelector(scope);const b=[...root.querySelectorAll('[data-action],[data-tab]')].filter(b=>b.offsetParent!==null&&!b.disabled).find(b=>(b.dataset.action||('tab:'+b.dataset.tab))===action&&(b.dataset.id||'')===id);if(b){b.setAttribute('data-audit-click-target','1');return true}return false}"""
    MODAL = "document.querySelector('dialog[open]')?'dialog[open]':document.querySelector('.modal')?'.modal':''"
    SUBMIT = """async(fname)=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');const f=m&&m.querySelector('form[data-form="'+fname+'"]');if(!f)return '';try{await handleSubmit(f);return ''}catch(e){return String(e&&e.message||'')}}"""

    def click_control(scope,action,ident):
        if scope in ('#screen','.topbar') and page.locator('.modal').count():page.evaluate('close()')
        attribute='data-tab' if action.startswith('tab:') else 'data-action'
        value=action[4:] if action.startswith('tab:') else action
        selector='['+attribute+'='+json.dumps(value,ensure_ascii=False)+']'
        selector+='[data-id='+json.dumps(ident,ensure_ascii=False)+']' if ident else ':is(:not([data-id]),[data-id=""])'
        # A semantic locator survives legitimate rerenders; a temporary DOM marker does not.
        node=page.locator(scope).first.locator(selector).first
        if not node.count():
            control_operations.append({'scope':scope,'action':action,'id':ident,'outcome':'not-present-after-reset'})
            return False
        try:
            for _ in range(8):
                closed=node.locator('xpath=ancestor::details[not(@open)]')
                if not closed.count():break
                closed.first.locator('xpath=./summary').click(timeout=2500)
            if not node.is_visible():
                control_operations.append({'scope':scope,'action':action,'id':ident,'outcome':'hidden-in-current-state'})
                return False
            if not node.is_enabled():
                control_operations.append({'scope':scope,'action':action,'id':ident,'outcome':'disabled-in-current-state'})
                return False
            node.click(timeout=5000)
            control_operations.append({'scope':scope,'action':action,'id':ident,'outcome':'clicked'})
            return True
        except Exception as exc:
            control_operations.append({'scope':scope,'action':action,'id':ident,'outcome':'click-failed','error':str(exc)[:2200]})
            return False
        finally:
            if len(control_operations)%50==0:print('audit progress: controls='+str(len(control_operations))+' fields='+str(len(field_operations)),flush=True)

    def fill_fields(fname,where):
        sheet=page.locator('dialog[open],.modal').last
        form=sheet.locator('form[data-form="'+fname+'"]')
        if not form.count():return ''
        fields=form.locator('input,select,textarea')
        snapshot=fields.evaluate_all("ns=>ns.map((n,i)=>({index:i,name:n.name,type:n.type,tag:n.tagName,value:n.value,min:n.min,max:n.max,step:n.step,maxLength:n.maxLength,readonly:n.readOnly,disabled:n.disabled}))")
        snapshot.sort(key=lambda n:n['tag']=='SELECT')
        for spec in snapshot:
            item={'where':where,'form':fname,'name':spec['name'],'type':spec['type'],'index':spec['index']}
            selector=spec['tag'].lower()+'[name='+json.dumps(spec['name'])+']'
            if spec['type'] in ('checkbox','radio') and form.locator(selector).count()>1:selector+='[value='+json.dumps(spec['value'])+']'
            node=form.locator(selector).first
            try:
                if not node.count() or node.evaluate('(n)=>n.type')!=spec['type']:item['outcome']='removed-by-an-earlier-field'
                elif spec['disabled'] or spec['readonly'] or not node.is_visible():item['outcome']='hidden-disabled-or-readonly'
                elif spec['type']=='file':item['outcome']='file-covered-by-dedicated-file-tests'
                elif spec['name']=='locale':
                    node.select_option('en',timeout=1200);item['outcome']='operated'
                elif spec['tag']=='SELECT':
                    values=node.locator('option').evaluate_all('ns=>ns.filter(n=>!n.disabled).map(n=>n.value)')
                    applied=[]
                    for value in values:
                        if not node.count() or not node.is_visible():break
                        node.select_option(value,timeout=1000)
                        if node.count():assert node.input_value()==value
                        applied.append(value)
                    item.update(outcome='operated' if applied else 'no-selectable-option',options=applied)
                elif spec['type']=='checkbox':
                    prior=node.is_checked();node.set_checked(not prior,timeout=1000);node.set_checked(prior,timeout=1000);item['outcome']='operated'
                elif spec['type']=='radio':node.check(timeout=1000);item['outcome']='operated'
                elif spec['type']=='range':node.focus();node.press('ArrowRight');item['outcome']='operated'
                elif spec['type']=='color':item['outcome']='native-colour-picker-covered-by-appearance-tests'
                elif spec['type'] in ('submit','button','reset','hidden'):item['outcome']='not-an-editable-field'
                else:
                    kind=spec['type'];name=spec['name']
                    if kind=='date':value='2026-11-05'
                    elif kind=='datetime-local':value='2026-11-05T08:30'
                    elif kind=='time':value='08:30'
                    elif kind=='email':value='synthetic@example.invalid'
                    elif kind=='url':value='https://example.invalid/'
                    elif kind=='number' or node.get_attribute('inputmode') in ('decimal','numeric'):
                        low=float(spec['min'] or 0);high=float(spec['max'] or 1000000);value=str(min(high,max(low,1))).removesuffix('.0')
                    elif kind=='tel':value='0912000111'
                    elif 'microchip' in name:value='900123456789012'
                    elif 'date' in name or name.endswith('_on'):value='2026-11-05'
                    else:value='Synthetic English input'
                    limit=spec.get('maxLength',-1)
                    if isinstance(limit,int) and limit>=0:value=value[:limit]
                    if kind=='number' and node.input_value():
                        # WebKit may clear a prefilled number when Playwright replaces it with fill().
                        node.focus(timeout=1200)
                        node.press('ControlOrMeta+a',timeout=1200)
                        node.press('Backspace',timeout=1200)
                        node.press_sequentially(value,timeout=1200)
                    else:
                        node.fill(value,timeout=1200)
                    if node.count():
                        actual=node.input_value()
                        assert actual==value, f'Expected {value!r} after editing, got {actual!r}'
                    item.update(outcome='operated',input=value)
            except Exception as exc:
                item.update(outcome='operation-failed',error=str(exc).partition('\n')[0] or type(exc).__name__)
            field_operations.append(item)
        for disabled in form.locator('button[type=submit]:disabled,input[type=submit]:disabled').all():
            control_operations.append({'form':fname,'action':'submit','outcome':'disabled-in-current-state','label':disabled.text_content()})
        submit=form.locator('button[type=submit]:enabled:not([data-med-calendar]),input[type=submit]:enabled')
        if submit.count() and submit.first.is_visible():
            try:
                submit.first.click(timeout=2500)
                page.wait_for_function("!meta.busy && !document.querySelector('form[data-saving=true]')",timeout=15000)
                control_operations.append({'form':fname,'action':'submit','outcome':'clicked'})
            except Exception as exc:control_operations.append({'form':fname,'action':'submit','outcome':'click-failed','error':str(exc)[:2200]})
        return ''

    pets = ['11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-222222222222']
    tabs = ['home', 'diary', 'health', 'walk', 'fund', 'gallery']
    seen = set()
    for pet in pets:
        for tab in tabs:
            for root in ['#screen', '.topbar']:
                reset(tab, pet)
                collect(f'{tab}')
                for b in page.evaluate(LIST, root):
                    key = (tab, root, b['action'], b['id'])
                    if key in seen or b['action'] in SKIP or (pet == pets[1] and root == '.topbar'):
                        continue
                    seen.add(key)
                    reset(tab, pet)
                    if not click_control(root,b['action'],b['id']):
                        continue
                    page.wait_for_timeout(60)
                    visits += 1
                    where = f"{tab} › {b['action']}"
                    collect(where)
                    sc = page.evaluate(MODAL)
                    if not sc:
                        continue
                    forms = page.evaluate("(()=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');return m?[...m.querySelectorAll('form[data-form]')].map(f=>f.dataset.form):[]})()")
                    for fname, how in [(f, x) for f in forms for x in ('empty', 'filled')]:
                        if how == 'filled' and fname in ('deletePet', 'eraseAll', 'restore', 'login', 'otp', 'signup', 'family', 'invite'):
                            skipped_forms.append({'where':where,'form':fname,'reason':'account/destructive flow has a dedicated isolated test'})
                            continue
                        msg = fill_fields(fname,where) if how=='filled' else page.evaluate(SUBMIT,fname)
                        page.wait_for_timeout(30)
                        msg = page.evaluate("m=>typeof PawDaysEnglishNative!=='undefined'?PawDaysEnglishNative.translate(m):m", msg) if msg else msg
                        if msg and re.search(r'[㐀-鿿]', msg):
                            found.setdefault(msg, {'text': msg, 'kind': 'error', 'first_seen': where + ' submit ' + fname, 'count': 0})['count'] += 1
                        collect(where + ' submit ' + fname)
                        reset(tab, pet)
                        click_control(root,b['action'],b['id'])
                        page.wait_for_timeout(40)
                    sc = page.evaluate(MODAL)
                    if not sc:
                        continue
                    for ib in page.evaluate(LIST, sc):
                        if ib['action'] in SKIP or ib['action'] in ('close', 'closeModal'):
                            continue
                        reset(tab, pet)
                        click_control(root,b['action'],b['id'])
                        page.wait_for_timeout(40)
                        sc2 = page.evaluate(MODAL)
                        if not sc2 or not click_control(sc2,ib['action'],ib['id']):
                            continue
                        page.wait_for_timeout(60)
                        visits += 1
                        collect(where + ' › ' + ib['action'])
    browser.close()
server.shutdown();server.server_close();site_tmp.cleanup()

user = sorted((v for v in found.values() if v['kind'] == 'user-text'), key=lambda x: x['text'])
items = sorted((v for v in found.values() if v['kind'] != 'user-text'), key=lambda x: (x['first_seen'], x['text']))
Path(OUT).write_text(json.dumps({'visits': visits, 'distinct': len(items), 'page_errors': errors[:20], 'items': items, 'stored_text_in_textareas': user,'field_operations':field_operations,'control_operations':control_operations,'skipped_forms':skipped_forms,'scope_notice':'Reachable local guest states through two sheet levels; file/native/auth flows need dedicated tests; no claim of all possible states'}, ensure_ascii=False, indent=1))
print(f'visited {visits} controls; {len(items)} distinct CJK UI strings remain in en; {len(user)} stored texts shown in edit fields; page errors {len(errors)}; report {OUT}')
print(f'fields operated: {sum(i["outcome"]=="operated" for i in field_operations)}; field operation failures: {sum(i["outcome"]=="operation-failed" for i in field_operations)}; skipped forms: {len(skipped_forms)}')
if MAX is not None and (len(items) > MAX or errors or any(i['outcome']=='operation-failed' for i in field_operations) or any(i['outcome']=='click-failed' for i in control_operations)):
    sys.exit(1)
