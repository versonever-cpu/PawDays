"""English-locale coverage audit (fake data, guest mode, no network).

Seeds two pets with English-only user data, switches the UI to `en`, then visits every tab,
presses every visible control, opens each sheet one level deep, presses its buttons and submits
its forms empty (to surface validation copy). Every visible text run, aria-label, placeholder,
title and toast that still contains CJK characters is collected with the first place it was seen.

Output: JSON report (default /tmp/english_coverage.json) and a short summary. This is an audit,
not a pass/fail gate; `--max N` exits 1 when more than N distinct strings remain.
Usage: python3 tests/manual/english_coverage_audit.py [--out path] [--max N]
       PAWDAYS_BROWSER=webkit for WebKit.
"""
from pathlib import Path
import json, os, re, shutil, sys
from playwright.sync_api import sync_playwright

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

with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='America/Los_Angeles', locale='en-US')
    page.clock.set_fixed_time('2026-11-05T21:00:00-08:00')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('dialog', lambda d: d.dismiss())
    page.set_content((ROOT / 'index.html').read_text())
    page.add_style_tag(content=(ROOT / 'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={};window.open=()=>null}""")
    for js in ['backup.js', 'app.js']:
        if (ROOT / js).exists():
            page.add_script_tag(content=(ROOT / js).read_text())
    page.evaluate(SEED)
    found = {}
    visits = 0

    def collect(where):
        for kind, text in page.evaluate(COLLECT, where):
            key = text
            if key not in found:
                found[key] = {'text': text, 'kind': kind, 'first_seen': where, 'count': 0}
            found[key]['count'] += 1

    def reset(tab, pet):
        page.evaluate("""([t,p])=>{document.querySelectorAll('dialog').forEach(d=>{try{d.close()}catch{}d.remove()});try{close()}catch{};meta.busy=false;meta.activeWalk=null;meta.tab=t;meta.currentPet=p;const n=document.getElementById('toast');if(n){n.textContent='';n.classList.remove('show')}render()}""", [tab, pet])

    LIST = """(scope)=>{const root=document.querySelector(scope);if(!root)return [];return [...root.querySelectorAll('[data-action],[data-tab]')].filter(b=>b.offsetParent!==null&&!b.disabled).map((b,i)=>({i,action:b.dataset.action||('tab:'+b.dataset.tab),id:b.dataset.id||'',text:(b.innerText||b.getAttribute('aria-label')||'').trim().slice(0,30)}))}"""
    CLICK = """([scope,action,id])=>{const root=document.querySelector(scope);const b=[...root.querySelectorAll('[data-action],[data-tab]')].filter(b=>b.offsetParent!==null&&!b.disabled).find(b=>(b.dataset.action||('tab:'+b.dataset.tab))===action&&(b.dataset.id||'')===id);if(b){b.click();return true}return false}"""
    MODAL = "document.querySelector('dialog[open]')?'dialog[open]':document.querySelector('.modal')?'.modal':''"
    SUBMIT = """async(fname)=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');const f=m&&m.querySelector('form[data-form="'+fname+'"]');if(!f)return '';try{await handleSubmit(f);return ''}catch(e){return String(e&&e.message||'')}}"""

    FILL = """async(fname)=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');const f=m&&m.querySelector('form[data-form="'+fname+'"]');if(!f)return '';
      for(const el of f.querySelectorAll('input,select,textarea')){if(el.disabled||el.type==='hidden'||el.type==='file')continue;
       if(el.tagName==='SELECT'){if(!el.value){const o=[...el.options].find(o=>o.value);if(o)el.value=o.value}continue}
       if(el.type==='radio'){if(!f.querySelector('input[type=radio][name="'+el.name+'"]:checked'))el.checked=true;continue}
       if(el.type==='checkbox'||el.value)continue;
       if(el.type==='date')el.value=localDate();else if(el.type==='time')el.value='08:30';else if(el.type==='email')el.value='fake@example.com';
       else if(el.type==='number'||el.dataset.numericInput==='1')el.value=String(Math.max(1,Number(el.min)||1));else if(el.name!=='confirm_name'&&el.type!=='password')el.value='Test';}
      try{await handleSubmit(f);return ''}catch(e){return String(e&&e.message||'')}}"""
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
                    if not page.evaluate(CLICK, [root, b['action'], b['id']]):
                        continue
                    page.wait_for_timeout(60)
                    visits += 1
                    where = f"{tab} › {b['action']}"
                    collect(where)
                    sc = page.evaluate(MODAL)
                    if not sc:
                        continue
                    forms = page.evaluate("(()=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');return m?[...m.querySelectorAll('form[data-form]')].map(f=>f.dataset.form):[]})()")
                    for fname, how in [(f, x) for f in forms for x in (SUBMIT, FILL)]:
                        if how is FILL and fname in ('deletePet', 'eraseAll', 'restore', 'login', 'otp', 'signup', 'family', 'invite'):
                            continue
                        msg = page.evaluate(how, fname)
                        page.wait_for_timeout(30)
                        msg = page.evaluate("m=>typeof PawDaysEnglishNative!=='undefined'?PawDaysEnglishNative.translate(m):m", msg) if msg else msg
                        if msg and re.search(r'[㐀-鿿]', msg):
                            found.setdefault(msg, {'text': msg, 'kind': 'error', 'first_seen': where + ' submit ' + fname, 'count': 0})['count'] += 1
                        collect(where + ' submit ' + fname)
                        reset(tab, pet)
                        page.evaluate(CLICK, [root, b['action'], b['id']])
                        page.wait_for_timeout(40)
                    sc = page.evaluate(MODAL)
                    if not sc:
                        continue
                    for ib in page.evaluate(LIST, sc)[:25]:
                        if ib['action'] in SKIP or ib['action'] in ('close', 'closeModal'):
                            continue
                        reset(tab, pet)
                        page.evaluate(CLICK, [root, b['action'], b['id']])
                        page.wait_for_timeout(40)
                        sc2 = page.evaluate(MODAL)
                        if not sc2 or not page.evaluate(CLICK, [sc2, ib['action'], ib['id']]):
                            continue
                        page.wait_for_timeout(60)
                        visits += 1
                        collect(where + ' › ' + ib['action'])
    browser.close()

user = sorted((v for v in found.values() if v['kind'] == 'user-text'), key=lambda x: x['text'])
items = sorted((v for v in found.values() if v['kind'] != 'user-text'), key=lambda x: (x['first_seen'], x['text']))
Path(OUT).write_text(json.dumps({'visits': visits, 'distinct': len(items), 'page_errors': errors[:20], 'items': items, 'stored_text_in_textareas': user}, ensure_ascii=False, indent=1))
print(f'visited {visits} controls; {len(items)} distinct CJK UI strings remain in en; {len(user)} stored texts shown in edit fields; page errors {len(errors)}; report {OUT}')
if MAX is not None and len(items) > MAX:
    sys.exit(1)
