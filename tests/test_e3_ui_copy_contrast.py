"""E3 UI fixes, fake data only, 390 and 320 px, Chromium (default) or PAWDAYS_BROWSER=webkit:
 1 done text such as 「今天都記了 ✅」 stays readable on dark cards (3 surfaces x 5 accents) and unchanged in light;
 2 the account sheets show no developer wording and only the header's version (owner decision 12/14); the build name stays in data-app-build;
 3 English mode shows no leftover Chinese on the tabs, main sheets, memorial mode, an empty pet and the cloud account;
 4 the account page names the text-size setting and opens it with one tap (R44).
PAWDAYS_ROOT can point at another copy of the app; PAWDAYS_SHOTS saves screenshots there."""
from pathlib import Path
import os, re, shutil, sys
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1]);SHOTS=os.environ.get('PAWDAYS_SHOTS')
fails=[]
def ok(c,msg):
    print(('PASS ' if c else 'FAIL ')+msg,flush=True)
    if not c:fails.append(msg)
BOOT="""()=>{window.PAWDAYS_CONFIG=window.__cfg||{};window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>{window.__store[k]=String(v)},removeItem:k=>{delete window.__store[k]},key:i=>Object.keys(window.__store)[i]??null,get length(){return Object.keys(window.__store).length}}});window.open=()=>null;window.confirm=()=>false;window.prompt=()=>null;window.alert=()=>{}}"""
SEED="""()=>{const u=(c,i)=>c.repeat(8)+'-0000-4000-8000-'+String(i).padStart(12,'0');
 const p1={id:u('1',1),name:'Mochi',species:'cat',breed:'Mixed',sex:'female',birthday:'2018-03-01',joined_on:'2018-05-01',fund_target_minor:1000000,allergies:'Chicken',care_notes:'Shy',chip_number:'900111222333444',profile_details:{color:'#416b54',memo:'Likes boxes'},created_at:'2024-01-01T00:00:00Z'};
 const p2={id:u('2',2),name:'Biscuit',species:'dog',joined_on:'2020-01-01',fund_target_minor:500000,created_at:'2024-01-02T00:00:00Z'};
 const s=meta.state;s.pets=[p1,p2];const d=n=>{const x=new Date();x.setDate(x.getDate()-n);return localDate(x)};
 for(let i=0;i<8;i++)s.diary_entries.push({id:u('d',i),pet_id:p1.id,occurred_on:d(i*3),mood:['happy','calm','tired','sick'][i%4],note:'Test note '+i,created_at:d(i*3)+'T03:00:00Z'});
 ['weight','vet','weight','vaccine','weight','symptom','weight','vet'].forEach((k,i)=>s.health_records.push({id:u('a',i),pet_id:p1.id,kind:k,occurred_on:d(i*10+1),value:k==='weight'?4.2+i/10:null,note:'Health '+i,created_at:d(i*10+1)+'T03:00:00Z'}));
 s.medications.push({id:u('b',1),pet_id:p1.id,name:'Vitamin',instructions:'After meal',reminder_time:'08:00',active:true,created_at:d(30)+'T00:00:00Z'});
 s.fund_transactions.push({id:u('f',1),pet_id:p1.id,kind:'deposit',amount_minor:300000,occurred_on:d(2),note:'Savings',created_at:d(2)+'T03:00:00Z'},{id:u('f',2),pet_id:p1.id,kind:'expense',amount_minor:80000,occurred_on:d(1),category:'醫療',note:'Visit',created_at:d(1)+'T03:00:00Z'});
 s.walk_sessions.push({id:u('c',1),pet_id:p1.id,started_at:d(1)+'T01:00:00Z',ended_at:d(1)+'T01:30:00Z',duration_seconds:1800,activity_type:'walk',created_at:d(1)+'T01:30:00Z'});
 
 s.health_records.forEach((h,i)=>{if(h.kind==='weight'){h.weight_kg=4+i/10;delete h.value}else if(['vet','symptom'].includes(h.kind))h.kind='visit'});
 for(let i=0;i<26;i++)s.walk_sessions.push({id:u('e',i),pet_id:p1.id,started_at:d(i%7)+'T0'+(i%9)+':00:00Z',ended_at:d(i%7)+'T0'+(i%9)+':20:00Z',duration_seconds:1200,activity_type:['walk','play','other'][i%3],entry_mode:i%2?'manual':'timer',note:'',created_at:d(i%7)+'T10:00:00Z'});
 let q=0;for(const [k,o] of Object.entries(OBSERVATIONS)){(o.choices.map(c=>c[0])).forEach((x,i)=>{const v=x;s.health_observations.push({id:u('7',q++),pet_id:p1.id,kind:k,status:v,occurred_at:d(i%5)+'T0'+(i%6)+':10:00.000Z',occurred_on:d(i%5),utc_offset_minutes:480,amount:o.unit&&i<2?50:null,unit:o.unit&&i<2?o.unit:null,event_count:o.count&&i<3?i+1:null,food_type:'',note:i%2?'':'Obs note',revision:1,created_at:d(i%5)+'T03:00:00Z'})})}
 s.care_routines=s.care_routines||[];['bath','deworm','brush','nail','vaccine','rabies','heartworm','flea','checkup','dental'].forEach((k,i)=>s.care_routines.push({id:u('8',i),pet_id:p1.id,kind:k,title:ROUTINE_KINDS[k][1],repeat_unit:ROUTINE_KINDS[k][3],repeat_every:ROUTINE_KINDS[k][2],reminder_time:i%2?'09:00':null,next_due_on:d([5,0,-1,-3,-20,40,1,2,-2,0][i]),paused:i===5,repeat_times:1,created_at:d(60)+'T00:00:00Z'}));
 s.medications.push({id:u('b',2),pet_id:p1.id,name:'Oldmed',instructions:'',reminder_time:'09:00',active:false,start_on:d(40),end_on:d(20),created_at:d(40)+'T00:00:00Z'},{id:u('b',3),pet_id:p1.id,name:'Cyclemed',instructions:'',reminder_time:'23:50',active:true,interval_days:3,start_on:d(3),created_at:d(4)+'T00:00:00Z'});
 saveGuest();meta.currentPet=p1.id;meta.tab='home';render()}"""
EN="()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');applyChrome();render()}"
THEME="([m,a,s])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:m,accent:a,surface:s}));applyAppearance()}"
ALL_LOGGED="""()=>{const now=new Date().toISOString();for(const p of meta.state.pets)for(const r of pdQlRows())meta.state.health_observations.push({id:crypto.randomUUID?.()||String(Math.random()),pet_id:p.id,kind:r.kind,status:OBSERVATIONS[r.kind].choices[0][0],occurred_at:now,occurred_on:localDate(),utc_offset_minutes:480,amount:null,unit:null,event_count:null,food_type:r.food||'',note:'',revision:1,created_at:now});meta.state.care_routines=[];meta.state.medications=[];saveGuest();render()}"""
# worst WCAG ratio of the real text colour (or a dot's fill) over the real composited background
CONTRAST="""([sel,pseudo])=>{const P=c=>{const m=c.match(/[\\d.]+/g).map(Number);if(/^color\\(srgb/.test(c))return [m[0]*255,m[1]*255,m[2]*255,m[3]??1];return [m[0],m[1],m[2],m[3]??1]},over=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])).concat(1),L=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]},R=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const e=[...document.querySelectorAll(sel)].find(x=>x.getClientRects().length);if(!e)return null;const layers=[];let op=1;for(let n=e;n;n=n.parentElement){const s=getComputedStyle(n);op*=Number(s.opacity);if(!(n===e&&pseudo==='dot')){if(s.backgroundImage.includes('gradient')){const cs=s.backgroundImage.match(/(rgba?|color)\\([^)]*\\)/g).map(P);layers.push(cs);if(cs.every(c=>c[3]===1))break}const b=P(s.backgroundColor);if(b[3]>0){layers.push([b]);if(b[3]===1)break}}}
 let bgs=[[255,255,255,1]];for(const l of layers.reverse())bgs=l.flatMap(c=>bgs.map(b=>over(c,b)));const s=getComputedStyle(e),fc=P(pseudo==='dot'?s.backgroundColor:s.color);fc[3]*=op;return {r:Math.min(...bgs.map(b=>R(over(fc,b),b))),fg:s.color,bg:bgs[0].map(Math.round).slice(0,3).join(),t:e.textContent.trim().slice(0,24)}}"""
CJK=r"""()=>{const C=/[\u3040-\u30fa\u3400-\u9fff]/,o=[];for(const r of [document.querySelector('.phone'),document.querySelector('#overlay'),document.querySelector('#toast')]){if(!r)continue;const w=document.createTreeWalker(r,5);let n;
 while(n=w.nextNode()){if(n.nodeType===3){const p=n.parentElement;if(C.test(n.nodeValue)&&!p.closest('script,style,.locale-choices')&&(p.getClientRects().length||p.closest('option,details')))o.push(n.nodeValue.trim().slice(0,60))}
  else if(!n.closest('.locale-choices')){for(const a of ['aria-label','placeholder','title','alt'])if(C.test(n.getAttribute(a)||''))o.push(a+'='+n.getAttribute(a).slice(0,60));if(n.matches('textarea,input:not([type=hidden]):not([type=radio]):not([type=checkbox])')&&C.test(n.value))o.push('value='+n.value.split('\\n').find(l=>C.test(l)).slice(0,60))}}}return [...new Set(o)]}"""
DEV=re.compile(r'Supabase|SMTP|OTP|RLS|Google Cloud|Provider|bucket|開發|-dev|憑證|金鑰|實機|資料庫|待核准|\bv\d{2}\b|V2\.\d',re.I)
CLOUD="()=>{meta.mode='cloud';meta.user={id:'99999999-9999-4999-8999-999999999999',email:'a@example.com'};render()}"
OPEN="([a,i])=>{try{close()}catch{};return Promise.resolve(handleAction(a,i||undefined)).then(()=>null,e=>String(e&&e.message))}"
UNFOLD="document.querySelectorAll('.modal details,#screen details').forEach(d=>d.open=true)"
SHEET="document.querySelector('.modal')?.innerText||''"
def boot(b,w,config=None):
    pg=b.new_context(viewport={'width':w,'height':844},timezone_id='Asia/Taipei').new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.set_content((ROOT/'index.html').read_text());pg.add_style_tag(content=(ROOT/'style.css').read_text())
    if config:pg.evaluate("c=>{window.__cfg=c}",config)
    pg.evaluate(BOOT)
    for f in ('backup.js','app.js'):pg.add_script_tag(content=(ROOT/f).read_text())
    pg.evaluate(SEED);pg.wait_for_timeout(250);return pg,errs
def shot(pg,name):
    if SHOTS:pg.screenshot(path=str(Path(SHOTS)/f'{name}.png'))
def fits(pg):return pg.evaluate("document.documentElement.scrollWidth<=innerWidth&&(()=>{const m=document.querySelector('.modal');return !m||m.scrollWidth<=m.clientWidth+1})()")
COLOR="s=>{const e=document.querySelector(s);return e&&getComputedStyle(e).color}"
def contrast(b,w):
    # one pet done, the other not: the two states never share a colour, and both stay readable
    pg,errs=boot(b,w);pg.evaluate(ALL_LOGGED);pg.evaluate("()=>{const p=meta.state.pets[0].id;meta.state.health_observations=meta.state.health_observations.filter(o=>o.pet_id!==p);saveGuest();render()}")
    same=[]
    for mode,surfaces in (('light',['soft']),('dark',['soft','black','warm'])):
        for s in surfaces:
            for a in ('forest','blue','plum','clay','tide'):
                pg.evaluate("()=>{try{close()}catch{}}");pg.evaluate(THEME,[mode,a,s]);pg.evaluate("pdFabSheet()");pg.wait_for_timeout(250)
                D,N='.modal .pd-ql-left.done','.modal .pd-ql-left:not(.done)';d,n=pg.evaluate(COLOR,D),pg.evaluate(COLOR,N);c=[pg.evaluate(CONTRAST,[q,'']) for q in (D,N)]
                if not d or not n or d==n or any(not x or x['r']<4.5 for x in c):same.append((mode,s,a,d,n,[x and round(x['r'],2) for x in c]))
    ok(not same,f'{w} 1 done and not-done pets differ in colour, both at least 4.5:1, 20 themes {same[:4]}')
    pg,errs=boot(b,w);pg.evaluate(ALL_LOGGED);pg.wait_for_timeout(300);low=[];light=[];wide=[]
    for mode,surfaces in (('light',['soft']),('dark',['soft','black','warm'])):
        for s in surfaces:
            for a in ('forest','blue','plum','clay','tide'):
                pg.evaluate("()=>{try{close()}catch{};meta.tab='home';render()}");pg.evaluate(THEME,[mode,a,s]);pg.wait_for_timeout(350)
                got=[('home',4.5,pg.evaluate(CONTRAST,['.pd-home-ql.done .pd-home-ql-t','']))]
                if not fits(pg):wide.append((mode,s,a,'home'))
                if mode=='dark' and a=='forest':
                    pg.evaluate("document.querySelector('.pd-home-ql')?.scrollIntoView({block:'center'})");shot(pg,f'contrast-{s}-{w}')
                pg.evaluate("pdFabSheet()");pg.wait_for_timeout(300)
                got+=[(n,m,pg.evaluate(CONTRAST,[q,k])) for n,m,q,k in (('this pet',4.5,'.pd-ql-pet.on .pd-ql-left.done',''),('other pet',4.5,'.pd-ql-pet:not(.on) .pd-ql-left.done',''),('7-day dot',3,'.pd-ql-d.ok','dot'))]
                if not fits(pg):wide.append((mode,s,a,'sheet'))
                for n,m,x in got:
                    if not x or x['r']<m:(low if mode=='dark' else light).append((s,a,n,x and round(x['r'],2)))
    ok(not low,f'{w} 1 dark: done text at least 4.5:1, dots 3:1, 15 themes {low[:4]}{" +"+str(len(low)-4) if len(low)>4 else ""}')
    ok(not light,f'{w} 1 light: done text at least 4.5:1 {light[:3]}');ok(not wide,f'{w} 1 no sideways scroll {wide[:2]}');ok(not errs,f'{w} 1 no page errors {errs[:2]}')
def account(b,w):
    cfg={'supabaseUrl':'https://example.supabase.co','supabasePublishableKey':'sb_publishable_fake'}
    for name,config,js in (('guest',None,None),('sign-in ready',cfg,None),('cloud',None,CLOUD)):
        pg,errs=boot(b,w,config)
        if js:pg.evaluate(js)
        pg.evaluate(OPEN,['account','']);pg.wait_for_timeout(250);pg.evaluate(UNFOLD);t=re.sub(r'(?m)^版本 V2\.6\.2 開發版$','',pg.evaluate(SHEET))  # the one version line the owner chose
        ok('帳號與資料安全' in t and not DEV.search(t),f'{w} 2 {name}: no developer wording {[l[:50] for l in t.splitlines() if DEV.search(l)][:4]}')
        v=pg.evaluate("()=>{const e=document.querySelector('[data-app-version]');return [e.innerText,e.dataset.appBuild,appVersion(),document.querySelector('.topbar small').textContent.match(/V[\\d.]+/)[0]]}")
        ok(v[0].strip()=='版本 '+v[3]+' 開發版' and v[1]==v[2],f'{w} 2 {name}: only the header version shown, build name kept for support {v}')
        pg.evaluate("document.querySelector('[data-app-version]').scrollIntoView({block:'center'})");shot(pg,f'account-{name.replace(" ","-")}-{w}')
        ok(fits(pg),f'{w} 2 {name}: no sideways scroll')
        ok(not errs,f'{w} 2 {name}: no page errors {errs[:2]}')
def english(b,w):
    sheets=[(a,'') for a in ('account','pets','addDiary','addHealth','addMedication','addActivity','addRoutine','fundDeposit','fundExpense','fundGoal','activityPeriod','visitOverview','medReminders','emergencySheet','careHandoff','vetSummary','todayTasks','restoreGuest','dailyReminder','appearance','r29Sheet','r26Cal')]
    rid='88888888-0000-4000-8000-000000000001'
    pid='11111111-0000-4000-8000-000000000001';sheets+=[('petProfile',pid),('routineBackfill',rid)]
    variants=(('pet with records',None,sheets),('no records',"()=>{for(const k of ['diary_entries','health_records','health_observations','medications','care_routines','fund_transactions','walk_sessions'])meta.state[k]=[];render()}",[x for x in sheets if x[0] not in ('routineBackfill','medReminders')]),
     ('memorial',"()=>{meta.state.pets[0].profile_details.stopped_on='2025-10-01';render()}",[('memorialShare',''),('petProfile',pid)]),
     ('no pet',"()=>{meta.state={...meta.state};for(const k in meta.state)if(Array.isArray(meta.state[k]))meta.state[k]=[];meta.currentPet=null;render()}",[('account',''),('retentionSettings','')]),
     ('cloud',CLOUD,[('account',''),('pets',''),('emergencySheet','')]))
    for name,js,todo in variants:
        pg,errs=boot(b,w)
        if js:pg.evaluate(js)
        pg.evaluate(EN);pg.wait_for_timeout(300);left={};wide=[];missed=[]
        for tab in ('home','diary','health','walk','fund','gallery','calendar'):
            pg.evaluate("t=>{try{close()}catch{};meta.tab=t;render()}",tab);pg.evaluate(UNFOLD);pg.wait_for_timeout(150)
            for x in pg.evaluate(CJK):left.setdefault(x,tab)
            if not fits(pg):wide.append(tab)
            if name=='memorial' and tab=='home':shot(pg,f'english-memorial-{w}')
        for a,i in todo:
            pg.evaluate(OPEN,[a,i]);pg.wait_for_timeout(150);pg.evaluate(UNFOLD);pg.wait_for_timeout(60)
            if not pg.evaluate("!!document.querySelector('.modal')"):missed.append(a);continue
            for x in pg.evaluate(CJK):left.setdefault(x,a)
            if not fits(pg):wide.append(a)
            if name=='pet with records' and a in('visitOverview','account'):shot(pg,f'english-{a}-{w}')
        ok(not left,f'{w} 3 {name}: no Chinese left in English mode ({len(left)} found) {[(v,k) for k,v in left.items()][:6]}')
        ok(not missed,f'{w} 3 {name}: every sheet opened {missed}');ok(not wide,f'{w} 3 {name}: no sideways scroll {wide}');ok(not errs,f'{w} 3 {name}: no page errors {errs[:2]}')
    pg,errs=boot(b,w);pg.evaluate("()=>{meta.state.pets[1].profile_details={stopped_on:'2025-10-01'};render()}");pg.evaluate(EN);pg.evaluate(OPEN,['pets','']);pg.wait_for_timeout(300)
    lines=pg.evaluate("[...document.querySelectorAll('.modal .pet-meta small')].map(n=>n.textContent)");ok(any(re.fullmatch(r'🌈 In memory · [\d,]+ days? together',x) for x in lines),f'{w} 3 a pet in memory reads "In memory · N days together" in the pet list {lines}')
    pg,errs=boot(b,w);pg.evaluate(EN);pg.evaluate(OPEN,['addDiary','']);pg.wait_for_timeout(150)
    pg.locator('.modal form[data-form=diary] [name=note]').fill('Unsaved words');pg.locator('.modal .close').click();pg.wait_for_timeout(200)
    ok('Keep editing' in pg.evaluate(SHEET) and not pg.evaluate(CJK),f'{w} 3 unsaved-changes prompt is in English')
def text_size(b,w):
    for lang,word,title in (('zh','文字大小','文字大小'),('en','Text size','Text size')):
        pg,errs=boot(b,w)
        if lang=='en':pg.evaluate(EN)
        pg.evaluate("close()");pg.evaluate(OPEN,['account','']);pg.wait_for_timeout(300);btn=pg.locator('.modal [data-action=r29Sheet]')
        ok(btn.count()==1 and word in btn.inner_text(),f'{w} 4 {lang}: the account page entry says {word}: {btn.inner_text()!r}')
        pg.evaluate("document.querySelector('.modal [data-action=r29Sheet]').scrollIntoView({block:'center'})");shot(pg,f'textsize-{lang}-{w}');ok(fits(pg),f'{w} 4 {lang}: entry fits')
        cut=btn.evaluate("e=>e.scrollWidth>e.clientWidth+1");ok(not cut,f'{w} 4 {lang}: entry text not clipped')
        btn.click();pg.wait_for_timeout(250)
        got=pg.evaluate("()=>{const r=document.querySelector('.modal form[data-form=r29Prefs] input[name=size]');if(!r)return null;const b=r.closest('fieldset').getBoundingClientRect();return [document.querySelector('.modal h3').innerText,b.top<innerHeight]}")
        ok(bool(got) and title in got[0] and got[1],f'{w} 4 {lang}: one tap reaches the size choices {got}');shot(pg,f'textsize-sheet-{lang}-{w}')
        ok(not errs,f'{w} 4 {lang}: no page errors {errs[:2]}')
with sync_playwright() as pw:
    engine=os.environ.get('PAWDAYS_BROWSER','chromium');browser=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
    for width in (390,320):
        for part in (contrast,account,english,text_size):
            try:part(browser,width)
            except Exception as e:ok(False,f'{width} {part.__name__} stopped: {str(e)[:300]}')
    browser.close()
print('E3 UI fixes',engine+':','FAIL '+str(len(fails)) if fails else 'PASS');sys.exit(1 if fails else 0)
