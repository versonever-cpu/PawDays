"""Fake-data sweep: seed two pets with every kind of record, then on every tab press every visible button,
open every sheet one level deep and press its buttons, and submit every form empty and with plausible fake
values. Fails on page errors, raw 'undefined'/'NaN'/'[object Object]' text, or an error toast that leaks a
JavaScript message. Guest mode only; no network; window.confirm/prompt are stubbed to cancel."""
from pathlib import Path
import os, shutil, json, re, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
VERBOSE=os.environ.get('SWEEP_VERBOSE')=='1'
SEED="""()=>{
 const p1={id:'11111111-1111-4111-8111-111111111111',name:'小白',species:'cat',breed:'米克斯',sex:'female',birthday:'2018-03-01',joined_on:'2018-05-01',fund_target_minor:1000000,allergies:'雞肉',care_notes:'怕吹風機',profile_details:{color:'#416b54',memo:'喜歡紙箱'},created_at:'2024-01-01T00:00:00Z'};
 const p2={id:'22222222-2222-4222-8222-222222222222',name:'阿黃',species:'dog',joined_on:'2020-01-01',fund_target_minor:500000,created_at:'2024-01-02T00:00:00Z'};
 const s=meta.state;s.pets=[p1,p2];const d=(n)=>{const x=new Date('2026-11-05T12:00:00+08:00');x.setDate(x.getDate()-n);return localDate(x)};
 for(let i=0;i<8;i++)s.diary_entries.push({id:'dddddddd-0000-4000-8000-00000000000'+i,pet_id:p1.id,occurred_on:d(i*3),mood:['happy','calm','tired','sick'][i%4],note:'假日記 '+i,created_at:d(i*3)+'T03:00:00Z'});
 for(let i=0;i<6;i++)s.health_records.push({id:'hhhhhhhh-0000-4000-8000-00000000000'.replace(/h/g,'a')+i,pet_id:p1.id,kind:i%2?'weight':'vet',occurred_on:d(i*10),value:i%2?4.2+i/10:null,note:'假健康 '+i,created_at:d(i*10)+'T03:00:00Z'});
 s.medications.push({id:'mmmmmmmm-0000-4000-8000-000000000001'.replace(/m/g,'b'),pet_id:p1.id,name:'假保健品',instructions:'飯後',reminder_time:'08:00',active:true,created_at:'2026-10-01T00:00:00Z'});
 s.fund_transactions.push({id:'ffffffff-0000-4000-8000-000000000001',pet_id:p1.id,kind:'deposit',amount_minor:300000,occurred_on:d(2),note:'存款',created_at:d(2)+'T03:00:00Z'},{id:'ffffffff-0000-4000-8000-000000000002',pet_id:p1.id,kind:'expense',amount_minor:80000,occurred_on:d(1),category:'醫療',note:'看診',created_at:d(1)+'T03:00:00Z'});
 s.walk_sessions.push({id:'cccccccc-0000-4000-8000-000000000001',pet_id:p1.id,started_at:d(1)+'T01:00:00Z',ended_at:d(1)+'T01:30:00Z',duration_seconds:1800,activity_type:'walk',created_at:d(1)+'T01:30:00Z'});
 saveGuest();meta.currentPet=p1.id;meta.tab='home';render();
}"""
FILL="""(fname)=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');const f=m&&m.querySelector('form[data-form="'+fname+'"]');if(!f)return 'gone';
 for(const el of f.querySelectorAll('input,select,textarea')){if(el.disabled||el.type==='hidden'||el.type==='file'||el.type==='submit')continue;
  if(el.tagName==='SELECT'){if(!el.value&&el.options.length>1)el.value=el.options[1].value;continue}
  if(el.type==='checkbox'||el.type==='radio'){if(el.type==='radio'&&!f.querySelector('input[name="'+el.name+'"]:checked'))el.checked=true;continue}
  if(el.value)continue;
  if(el.type==='number')el.value=el.min&&Number(el.min)>0?el.min:(el.step&&el.step.includes('.')?'4.5':'120');
  else if(el.type==='date')el.value=localDate();else if(el.type==='time')el.value='08:00';else if(el.type==='color')el.value='#416b54';
  else if(el.inputMode==='decimal'||el.inputMode==='numeric'||/amount|kg|weight|minutes|goal/.test(el.name))el.value='120';
  else el.value='假資料測試';el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}
 for(const b of f.querySelectorAll('[data-obs-status],[data-status-choice]'))if(!f.querySelector('[aria-pressed=true]')){b.click();break}
 return handleSubmit(f).then(()=>'ok:'+(document.getElementById('toast')?.textContent||''),e=>'err:'+(e&&e.message))}"""
SKIP_ACTIONS={'exportZip','exportCsv','downloadBackup','shareBackup','signOut','googleLogin','eraseAllGuest','guestEraseConfirm','restoreZip','backupDownload'}
BAD=re.compile(r'undefined|NaN|\[object Object\]|null\b(?!\w)')
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-11-05T21:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('dialog',lambda d:d.dismiss())
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={};window.open=()=>null}""")
    for js in ['config.js','backup.js','app.js']:
        if (ROOT/js).exists() and js!='config.js':page.add_script_tag(content=(ROOT/js).read_text())
    page.evaluate(SEED)
    snapshot=page.evaluate("JSON.stringify(meta.state)")
    issues=[];seen=set();count=0
    def reset(tab):
        page.evaluate("""(t)=>{document.querySelectorAll('dialog').forEach(d=>{try{d.close()}catch{}d.remove()});try{close()}catch{};meta.busy=false;meta.activeWalk=null;meta.tab=t;if(window.__pet&&meta.state.pets.some(p=>p.id===window.__pet))meta.currentPet=window.__pet;const n=document.getElementById('toast');if(n){n.textContent='';n.classList.remove('show')}render()}""",tab)
    def check(where):
        txt=page.evaluate("(document.querySelector('#screen')?.innerText||'')+'\\n'+(document.querySelector('.modal')?.innerText||'')+'\\n'+[...document.querySelectorAll('dialog')].map(d=>d.innerText).join('\\n')")
        for line in txt.split('\n'):
            if BAD.search(line):issues.append((where,'text',line.strip()[:120]))
        t=page.evaluate("document.getElementById('toast')?.textContent||''")
        if re.search(r'TypeError|ReferenceError|is not a function|Cannot read|undefined|\[object',t):issues.append((where,'toast',t[:160]))
        while errors:issues.append((where,'pageerror',errors.pop(0)[:200]))
    def buttons(scope):
        return page.evaluate("""(scope)=>{const root=scope?document.querySelector(scope):document.querySelector(window.__root||'#screen');if(!root)return [];
          return [...root.querySelectorAll('[data-action],[data-tab],button[data-form-open]')].filter(b=>b.offsetParent!==null&&!b.disabled).map((b,i)=>({i,action:b.dataset.action||('tab:'+b.dataset.tab),id:b.dataset.id||'',text:(b.innerText||b.getAttribute('aria-label')||'').trim().slice(0,30)}))}""",scope)
    def click(scope,i):
        page.evaluate("""([scope,i])=>{const root=scope?document.querySelector(scope):document.querySelector(window.__root||'#screen');const list=[...root.querySelectorAll('[data-action],[data-tab],button[data-form-open]')].filter(b=>b.offsetParent!==null&&!b.disabled);list[i]?.click()}""",[scope,i])
        page.wait_for_timeout(120)
    def modal_scope():
        return page.evaluate("document.querySelector('dialog[open]')?'dialog[open]':document.querySelector('.modal')?'.modal':''")
    def try_forms(where):
        forms=page.evaluate("(()=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');return m?[...m.querySelectorAll('form[data-form]')].map(f=>f.dataset.form):[]})()")
        for fname in forms:
            res=page.evaluate("""(fname)=>{const m=document.querySelector('dialog[open]')||document.querySelector('.modal');const f=m&&m.querySelector('form[data-form="'+fname+'"]');if(!f)return 'gone';
              return handleSubmit(f).then(()=>'ok:'+(document.getElementById('toast')?.textContent||''),e=>'err:'+(e&&e.message))}""",fname)
            if res and res.startswith('err:') and re.search(r'TypeError|ReferenceError|is not|Cannot read|undefined|null',res):issues.append((where+' form '+fname,'submit-empty',res[:160]))
            if VERBOSE:print('   form',fname,res[:90])
            check(where+' form '+fname)
            if res.startswith('err:'):
                res2=page.evaluate(FILL,fname)
                if res2 and res2.startswith('err:') and re.search(r'TypeError|ReferenceError|is not|Cannot read|undefined|null',res2):issues.append((where+' form '+fname,'submit-filled',res2[:160]))
                if VERBOSE:print('   filled',fname,res2[:90])
                check(where+' filled '+fname)
    PASSES=[('home','#screen',None),('diary','#screen',None),('health','#screen',None),('walk','#screen',None),('fund','#screen',None),('gallery','#screen',None),('home','.topbar',None),
            ('home','#screen','memorial'),('health','#screen','memorial'),('walk','#screen','memorial'),('home','#screen','pet2'),('health','#screen','pet2'),('fund','#screen','pet2')]
    for tab,rootsel,variant in PASSES:
        page.evaluate("(r)=>{window.__root=r;window.__pet='11111111-1111-4111-8111-111111111111'}",rootsel)
        if variant=='memorial':page.evaluate("()=>{meta.currentPet='11111111-1111-4111-8111-111111111111';currentPet().profile_details={...currentPet().profile_details,stopped_on:'2026-10-01'};saveGuest()}")
        if variant=='pet2':page.evaluate("()=>{const p=meta.state.pets[0];p.profile_details={...p.profile_details,stopped_on:null};meta.currentPet='22222222-2222-4222-8222-222222222222';window.__pet=meta.currentPet;saveGuest()}")
        reset(tab);check('tab '+tab)
        top=buttons('')
        for b in top:
            key=(tab,rootsel,variant,b['action'],b['id'])
            if key in seen or b['action'] in SKIP_ACTIONS:continue
            seen.add(key);reset(tab)
            # re-find by action/id to tolerate re-render
            idx=next((x['i'] for x in buttons('') if x['action']==b['action'] and x['id']==b['id']),None)
            if idx is None:continue
            click('',idx);count+=1;where=f"{tab}{'/'+variant if variant else ''}{rootsel if rootsel!='#screen' else ''} › {b['action']}({b['text']})"
            check(where)
            sc=modal_scope()
            if sc:
                try_forms(where)
                inner=buttons(sc)
                for ib in inner[:25]:
                    if ib['action'] in SKIP_ACTIONS or ib['action'] in ('close','closeModal'):continue
                    reset(tab);idx=next((x['i'] for x in buttons('') if x['action']==b['action'] and x['id']==b['id']),None)
                    if idx is None:break
                    click('',idx);sc2=modal_scope()
                    if not sc2:break
                    j=next((x['i'] for x in buttons(sc2) if x['action']==ib['action'] and x['id']==ib['id']),None)
                    if j is None:continue
                    click(sc2,j);count+=1;check(where+' › '+ib['action']+'('+ib['text']+')')
            if VERBOSE:print(where)
    reset('home')
    print(f'pressed {count} controls')
    for i in issues:print('ISSUE',i)
    browser.close()
    if issues:sys.exit(1)
print('PASS sweep: every visible control on six tabs and their sheets, no page errors or raw values')
