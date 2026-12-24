"""P1 polish (2026-12-23, fake data, guest mode). Set PAWDAYS_BROWSER=webkit for WebKit; 390x844 and 320x568.
P1-1  While scrolling every tab with a real mouse wheel, 「＋記一筆」 never covers half or more of a control's visible part.
      The health-record ✏️ is PR #95's and is listed apart, not counted. A once-covered ✏️ (fund) is tapped at the FAB's height.
P1-2  The account sheet shows only the header's V2.6.2 (owner decision 12/14, board #1233); the cache name is unchanged and kept in data-app-build, not shown.
P1-3  The fund ledger explains 「−」／「＋」 in Chinese and English.
P1-4  First open with the cloud library unreachable: a plain message in Chinese and English, no technical text, says nothing synced."""
import os,re,sys,json,shutil,threading,functools,http.server
from playwright.sync_api import sync_playwright
ROOT=os.environ.get('PAWDAYS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ENG=os.environ.get('PAWDAYS_BROWSER') or 'chromium'
R=lambda f:open(os.path.join(ROOT,f),encoding='utf8').read()
passed=0;bad=[]
def ok(c,msg):
    global passed
    if c:passed+=1
    else:bad.append(msg);print('FAIL',msg)
SEED="""()=>{const t=localDate(),at=new Date().toISOString();meta.state.pets=[{id:'p1',name:'測試橘',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='p1';
for(let i=0;i<8;i++){const d=addDays(t,-i);
 meta.state.fund_transactions.push({id:'f'+i,pet_id:'p1',occurred_on:d,kind:i%3?'expense':'deposit',amount_minor:500+i*100,record_currency:'TWD',note:i%2?'分類：醫療':'假帳',created_at:at});
 meta.state.health_records.push({id:'h'+i,pet_id:'p1',kind:['checkup','weight','vaccine','symptom'][i%4],weight_kg:i%4===1?4.2:null,note:'假紀錄很長很長的標題看看會不會換行'+i,occurred_on:d,created_at:at});
 meta.state.diary_entries.push({id:'d'+i,pet_id:'p1',occurred_on:d,mood:'happy',note:'假日記'+i,created_at:at});
 meta.state.walk_sessions.push({id:'w'+i,pet_id:'p1',started_at:d+'T00:10:00Z',ended_at:d+'T00:40:00Z',duration_seconds:1800,activity_type:'walk',created_at:at})}
meta.state.medications.push({id:'m1',pet_id:'p1',name:'假藥一號',instructions:'',reminder_time:'08:00',active:true,created_at:at});
saveGuest();render()}"""
COVER="""()=>{const f=document.getElementById('pd-fab');if(!f)return null;const cs=getComputedStyle(f),r=f.getBoundingClientRect();
if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<0.5||!r.width||document.documentElement.hasAttribute('data-pd-fab-tuck'))return null;
const z=document.getElementById('screen').getBoundingClientRect(),out={};
for(const e of document.querySelectorAll('#screen button,#screen a[href],#screen input:not([type=hidden]),#screen select,#screen summary')){
 const b=e.getBoundingClientRect();if(b.width<2||b.height<2)continue;
 // visible part = the element clipped by every scrolling/clipping box around it (a chip scrolled out of a row is not visible)
 let L=b.left,T=b.top,Rr=b.right,B=b.bottom;for(let a=e.parentElement;a&&a!==document.body;a=a.parentElement){const c=getComputedStyle(a);if(c.overflowX!=='visible'||c.overflowY!=='visible'){const q=a.getBoundingClientRect();L=Math.max(L,q.left);T=Math.max(T,q.top);Rr=Math.min(Rr,q.right);B=Math.min(B,q.bottom)}if(a.id==='screen')break}
 if(Rr-L<2||B-T<2)continue;const vis=(Rr-L)*(B-T);if(vis<b.width*b.height*0.6)continue;const vt=T,vb=B;
 const ix=Math.min(Rr,r.right)-Math.max(L,r.left),iy=Math.min(vb,r.bottom)-Math.max(vt,r.top);if(ix<=0||iy<=0)continue;
 const frac=ix*iy/vis;if(frac<0.5)continue;
 const k=(e.getAttribute('data-action')||e.tagName.toLowerCase())+':'+(e.getAttribute('aria-label')||e.textContent||e.value||'').trim().replace(/\\s+/g,' ').slice(0,16);out[k]=Math.max(out[k]||0,Math.round(frac*100))}
return out}"""
STUB="()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/index.html'
REC="""(()=>{window.__seen=[];const grab=()=>{const e=document.getElementById('toast');const t=e&&e.textContent.trim();if(t&&!__seen.includes(t))__seen.push(t)};
document.addEventListener('DOMContentLoaded',()=>{grab();new MutationObserver(grab).observe(document.body,{subtree:true,childList:true,characterData:true})})})()"""
cache=re.search(r"const OFFLINE_SHELL_CACHE='([^']+)'",R('app.js')).group(1)
with sync_playwright() as pw:
    b=pw.webkit.launch() if ENG=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for W,H in ((390,844),(320,568)):
        # ---- P1-4 first open, cloud library unreachable (no Supabase request is made or allowed) ----
        for loc in ('zh','en'):
            c=b.new_context(viewport={'width':W,'height':H});c.add_init_script(REC)
            if loc=='en':c.add_init_script("""localStorage.setItem('pawdays-locale:'+JSON.stringify(['guest',null]),'en')""")
            c.route('https://esm.sh/**',lambda r:r.abort());c.route('https://*.supabase.co/**',lambda r:r.abort())
            p=c.new_page();p.goto(URL);p.wait_for_timeout(4000);seen=p.evaluate('()=>__seen');c.close()
            msg=[s for s in seen if '雲端' in s or 'cloud' in s.lower()]
            ok(len(msg)==1,f'{W} {loc}: one first-open cloud message {seen}')
            m=msg[0] if msg else ''
            ok(not re.search(r'Error|fetch|module|import|esm|supabase|元件|封鎖|blocked|component',m,re.I),f'{W} {loc}: first-open message has no technical words: {m}')
            ok(('還沒有同步' in m and '這支手機' in m) if loc=='zh' else ('not synced' in m and 'this phone' in m),f'{W} {loc}: first-open message says entries are only on this phone and not synced: {m}')
        # ---- seeded guest page ----
        p=b.new_page(viewport={'width':W,'height':H});errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.set_content(R('index.html'));p.add_style_tag(content=R('style.css'));p.evaluate(STUB)
        p.add_script_tag(content=R('app.js'));p.wait_for_timeout(400);p.evaluate(SEED);p.wait_for_timeout(400)
        # ---- P1-1 ----
        for t in ('home','diary','health','walk','fund'):
            p.evaluate(f"()=>{{close();meta.tab='{t}';render();document.getElementById('screen').scrollTop=0}}");p.wait_for_timeout(500)
            seen={};p.mouse.move(W/2,H/2)
            def take():
                for k,v in (p.evaluate(COVER) or {}).items():seen[k]=max(seen.get(k,0),v)
            for i in range(60):
                take();p.mouse.wheel(0,60);p.wait_for_timeout(60)
                if p.evaluate("()=>{const s=document.getElementById('screen');return s.scrollTop+s.clientHeight>=s.scrollHeight-1}"):p.wait_for_timeout(600);take();break
            for i in range(60):
                p.mouse.wheel(0,-60);p.wait_for_timeout(60);take()
                if p.evaluate("()=>document.getElementById('screen').scrollTop<=0"):break
            own95={k:v for k,v in seen.items() if k.startswith('editHealth:')};rest={k:v for k,v in seen.items() if k not in own95}
            ok(not rest,f'{W} {t}: 「＋記一筆」 covers no control while scrolling {rest}')
            if own95:print(f'note {W} {t}: health-record ✏️ is PR #95 scope {own95}')
        # a fund ✏️ level with 「＋記一筆」: a real tap opens that record's editor
        p.evaluate("()=>{close();meta.tab='fund';render();document.getElementById('screen').scrollTop=0}");p.wait_for_timeout(500);p.mouse.move(W/2,H/2)
        lvl="""()=>{const f=document.getElementById('pd-fab').getBoundingClientRect();if(document.documentElement.hasAttribute('data-pd-fab-tuck'))return null;
        for(const e of document.querySelectorAll('#screen [data-action=editFund]')){const q=e.getBoundingClientRect();const y=(q.top+q.bottom)/2;if(y>f.top+8&&y<f.bottom-8)return {x:(q.left+q.right)/2,y,id:e.dataset.id,fab:[f.left,f.right]}}return null}"""
        hit=None
        for i in range(80):
            p.mouse.wheel(0,40);p.wait_for_timeout(80);p.wait_for_timeout(250);hit=p.evaluate(lvl)
            if hit:break
        if not hit:
            for i in range(80):
                p.mouse.wheel(0,-25);p.wait_for_timeout(250);hit=p.evaluate(lvl)
                if hit:break
        ok(bool(hit),f'{W}: a fund ✏️ reached the height of 「＋記一筆」')
        if hit:
            ok(hit['x']+12<hit['fab'][0],f'{W}: that ✏️ sits left of 「＋記一筆」 {hit}')
            p.mouse.click(hit['x'],hit['y']);p.wait_for_timeout(400)
            ok(p.evaluate("()=>document.querySelector('.modal form[data-form=fundEdit] [name=recordId]')?.value")==hit['id'],f'{W}: tapping the ✏️ opens the editor for that fund record')
            p.evaluate("()=>close()")
        # ---- P1-3 ----
        for loc,word in (('zh','支出'),('en','money spent')):
            p.evaluate(f"()=>{{localStorage.setItem('pawdays-locale:'+appearanceScope(),'{'en' if loc=='en' else 'zh-TW'}');close();meta.tab='fund';render()}}");p.wait_for_timeout(400)
            n=p.locator('#screen [data-p1-sign]')
            ok(n.count()==1,f'{W} {loc}: one sign note on the fund page')
            if n.count():
                tx=n.inner_text();ok(word in tx and '−' in tx and '+' in tx.replace('＋','+'),f'{W} {loc}: sign note explains − and + : {tx}')
                ok(p.evaluate("()=>{const n=document.querySelector('[data-p1-sign]'),e=n.nextElementSibling;return !!e&&e.matches('.entry')&&!!e.querySelector('[data-action=editFund]')}"),f'{W} {loc}: note sits right above the ledger rows')
        p.evaluate("()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');meta.state.fund_transactions=meta.state.fund_transactions.map(r=>({...r,kind:'deposit'}));render()}");p.wait_for_timeout(300)
        ok(p.locator('#screen [data-p1-sign]').count()==0,f'{W}: no sign note when nothing is spent')
        # ---- P1-2 ----
        for loc,word in (('zh','版本 V2.6.2 開發版'),('en','Version V2.6.2 preview')):
            p.evaluate(f"()=>{{localStorage.setItem('pawdays-locale:'+appearanceScope(),'{'en' if loc=='en' else 'zh-TW'}');close();render();handleAction('account')}}");p.wait_for_timeout(400)
            v=p.locator('.modal [data-app-version]');tx=v.inner_text() if v.count() else ''
            head=p.locator('.topbar small').inner_text()
            ok(tx.startswith(word),f'{W} {loc}: account sheet shows {word}: {tx}')
            ok(re.search(r'V\d+\.\d+\.\d+',head) and re.search(r'V\d+\.\d+\.\d+',head).group(0) in tx,f'{W} {loc}: header and account sheet show the same version: {head} / {tx}')
            ok(not re.search(r'v\d+\.\d+\.\d+',tx),f'{W} {loc}: no second version number on screen: {tx}')
            ok(tx.strip()==word,f'{W} {loc}: only the version is shown, no build tag: {tx}')
            ok(v.get_attribute('data-app-build')==cache.replace('pawdays-app-shell-',''),f'{W} {loc}: the offline build stays in data-app-build for support')
        # ---- P1-1b medicine row (c200_batch30): name keeps >=130px next to the cleared ✏️, two fake pets, zh/en ----
        p.evaluate("""()=>{const at=new Date().toISOString();if(!meta.state.pets.some(x=>x.id==='p2'))meta.state.pets.push({id:'p2',name:'假二號',species:'cat',joined_on:'2025-01-01',created_at:at});
         meta.state.medications.push({id:'m2',pet_id:'p2',name:'假藥二號',instructions:'',reminder_time:'09:00',active:true,created_at:at});saveGuest()}""")
        for pet in ('p1','p2'):
            for loc in ('zh','en'):
                p.evaluate(f"()=>{{localStorage.setItem('pawdays-locale:'+appearanceScope(),'{'en' if loc=='en' else 'zh-TW'}');meta.currentPet='{pet}';close();meta.tab='health';render()}}");p.wait_for_timeout(400)
                m=p.evaluate("""()=>[...document.querySelectorAll('#screen .entry.medicate')].map(e=>{const t=e.querySelector('.entry-text').getBoundingClientRect(),bs=[...e.querySelectorAll('button.pd-edit,[data-action=dose],[data-action=doseOn],[data-action=medCalendar]')].filter(b=>b.offsetWidth).map(b=>b.getBoundingClientRect());
                  const r=e.getBoundingClientRect();return {tw:Math.round(t.width),minH:Math.round(Math.min(...bs.map(b=>b.height))),inside:bs.every(b=>b.left>=r.left-1&&b.right<=r.right+1),emoji:!!e.querySelector('.entry-emoji')?.offsetWidth,name:e.querySelector('strong')?.textContent}})""")
                own=[x for x in m if ('二號' in (x['name'] or ''))==(pet=='p2')]
                ok(len(m)==1 and own,f'{W} {loc} {pet}: only this pet\'s medicine row {m}')
                ok(all(x['tw']>=130 and x['minH']>=44 and x['inside'] for x in m),f'{W} {loc} {pet}: medicine name >=130px, buttons >=44px inside the row {m}')
                ok(all(x['emoji']==(W>360) for x in m),f'{W} {loc} {pet}: 💊 tile shown only above 360px {m}')
        p.evaluate("()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');meta.currentPet='p1';render()}")
        ok(not errs,f'{W}: no page errors {errs[:2]}')
        p.close()
ok(cache=='pawdays-app-shell-v2.6.8-dev-claude-batch8-20261105' and re.search(r"const SHELL_CACHE='([^']+)'",R('sw.js')).group(1)==cache,'offline cache name unchanged in app.js and sw.js')
print(f'p1 polish ({ENG}): {passed} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)
