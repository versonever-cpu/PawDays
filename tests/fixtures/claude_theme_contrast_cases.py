"""Claude (2026-11-17, owner direction): every tool Claude added in rounds 17-19 must stay readable in all 20 themes
(5 accents x light, 5 accents x 3 dark surfaces) and must not use heavy dark blocks in the light theme.
Checks text contrast (4.5:1, or 3:1 for large text) on the page panels, every tool sheet and every edit form, with fake data.
Chromium only unless PAWDAYS_BROWSER=webkit."""
import sys,json,shutil,tempfile,os
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
    # round 2: 健康小工具 shows 3 tools; 「更多工具（N）」 reveals the rest
    tier=pg.locator('#screen [data-pd-tier]')
    if tier.count() and tier.first.get_attribute('aria-expanded')=='false': tier.first.click()
ROOT=Path(__file__).resolve().parents[2]
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
t=Path(tempfile.mkdtemp())
for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
(t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
(t/'icons').mkdir()
for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Q,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
AUDIT="""(scopeSel)=>{
 const rgb=c=>{const m=c.match(/[\\d.]+(?:e-?\\d+)?/g).map(Number),k=c.startsWith('color(')?255:1;return {r:m[0]*k,g:m[1]*k,b:m[2]*k,a:m.length>3?m[3]:1}};
 const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b)};
 const over=(top,under)=>({r:top.r*top.a+under.r*(1-top.a),g:top.g*top.a+under.g*(1-top.a),b:top.b*top.a+under.b*(1-top.a),a:1});
 const bgOf=e=>{let stack=[];for(let n=e;n&&n.nodeType===1;n=n.parentElement){const s=getComputedStyle(n);if(s.backgroundImage&&s.backgroundImage!=='none')return null;const c=rgb(s.backgroundColor);if(c.a>0){stack.push(c);if(c.a>=1)break}}
  let base={r:255,g:255,b:255,a:1};for(const c of stack.reverse())base=over(c,base);return base};
 const out=[];
 for(const root of document.querySelectorAll(scopeSel))for(const e of root.querySelectorAll('*')){
  if(!e.offsetParent||e.disabled||e.closest('[disabled],[hidden]'))continue;
  const txt=[...e.childNodes].filter(n=>n.nodeType===3&&n.nodeValue.trim()).map(n=>n.nodeValue.trim()).join(' ');if(!txt||!/[\\p{L}\\p{N}]/u.test(txt))continue;
  const s=getComputedStyle(e);if(Number(s.opacity)<1)continue;const bg=bgOf(e);if(!bg)continue;const fg=over(rgb(s.color),bg),a=lum(fg),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05),size=parseFloat(s.fontSize),big=size>=24||(size>=18.66&&Number(s.fontWeight)>=700);
  if(ratio<(big?3:4.5))out.push([(e.className&&String(e.className).split(' ')[0])||e.tagName.toLowerCase(),txt.slice(0,14),Math.round(ratio*10)/10])}
 return out}"""
HEAVY="""(scopeSel)=>{const out=[];for(const root of document.querySelectorAll(scopeSel))for(const e of [root,...root.querySelectorAll('*')]){if(!e.offsetParent)continue;const s=getComputedStyle(e),m=s.backgroundColor.match(/[\\d.]+(?:e-?\\d+)?/g).map(Number),k=s.backgroundColor.startsWith('color(')?255:1;if((m.length>3?m[3]:1)<.5)continue;const f=v=>{v=v*k/255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4},l=.2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2]),r=e.getBoundingClientRect();if(l<.3&&r.width>=120&&r.height>=30&&!e.matches('.button:not(.outline),.on,.r17-chip input:checked+span'))out.push([(e.className&&String(e.className))||e.tagName,e.textContent.trim().slice(0,12),Math.round(r.width)+'x'+Math.round(r.height)])}return out}"""
SCOPE='[data-r17-sheet],[data-r18-sheet],[data-r18-panel],[data-r17-home],[data-r17-goal],[data-r17-target]'
issues={};heavy=set();checked=0;expense_checked=0
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=b.new_context(viewport={'width':390,'height':844}).new_page()
    errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
    page.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
    page.add_script_tag(path=str(ROOT/'tests/fixtures/control_accessibility_audit.js'))
    page.locator('[data-action=addPet]').click();page.locator('.modal [name=name]').fill('假資料麻糬');page.locator('.modal form[data-form=pet] button[type=submit]').click()
    page.wait_for_function("meta.state.pets.length===1")
    page.evaluate("""async()=>{const P=meta.state.pets[0],A=P.id,t=localDate();
      await write('diary_entries',{pet_id:A,occurred_on:t,mood:'playful',note:'假資料：今天玩球'});
      await write('diary_entries',{pet_id:A,occurred_on:t,mood:'calm',note:'🏅 里程碑｜第一次洗澡'});
      await write('health_records',{pet_id:A,type:'other',occurred_on:t,note:'🫁 呼吸次數｜24 次／分鐘｜睡著'});
      await write('health_records',{pet_id:A,type:'other',occurred_on:t,note:'🌸 生理週期｜開始'});
      await write('fund_transactions',{pet_id:A,kind:'deposit',amount_minor:120000,note:'假資料存入',occurred_on:t});
      await write('fund_transactions',{pet_id:A,kind:'expense',amount_minor:35000,note:'假資料飼料',occurred_on:t});
      const s=new Date(Date.now()-3600000),e=new Date(s.getTime()+2700000);
      await write('walk_sessions',{pet_id:A,started_at:s.toISOString(),ended_at:e.toISOString(),duration_seconds:2700});
      const d=r17Read(),pd=r17PetData(d,P);pd.pins=[{id:'a',text:'不能吃雞肉'},{id:'b',text:'怕打雷'}];pd.goalMin=120;pd.targetKg=5;pd.tricks=[{id:'t',name:'坐下',status:'done',count:3,last:t},{id:'u',name:'握手',status:'learning',count:1,last:t}];pd.trip=[{id:'x',text:'牽繩',done:true},{id:'y',text:'水壺',done:false}];
      d.contacts=[{id:'c',kind:'動物醫院',name:'假資料醫院',phone:'02-1234-5678',address:'假資料路 1 號',note:'',h24:true,star:true}];r17Save(d);
      const n=r18Read(),q=r18PetData(n,P);q.notes=[{id:'n',title:'假資料記事',body:'內容',at:t}];q.wish=[{id:'w',name:'假資料飲水機',price:120000,shop:'店',bought:null},{id:'w2',name:'假資料項圈',price:null,shop:'',bought:t}];q.likes=[{id:'l',text:'雞肉乾',tag:'喜歡'}];q.sizes=[{id:'s',part:'頸圍',v:32.5,unit:'cm',on:t}];q.places=[{id:'p',item:'疫苗本',where:'書櫃'}];q.pals=[{id:'pa',name:'布丁',owner:'王小姐',note:'',count:2,last:t}];
      q.exps=[{id:'e1',name:'搭車',on:t,feel:'緊張'},{id:'e2',name:'電梯',on:null,feel:''}];q.ideas=[{id:'i',text:'丟球',count:1,last:t}];q.costs=[{id:'co',name:'飼料甲',price:80000,days:60}];q.timers=[{id:'ti',name:'擦腳',min:4}];r18Save(n);close();render()}""")
    tools=['r17Breath','r17Episode','r17Heat','r17Miles','r17Hold','r17OnDay','r17Recap','r17Moods','r17Contacts','r17Trip','r17Tricks','r17Pins','r17Goal','r17Target','r17Tools','r18Notes','r18Wish','r18Likes','r18Sizes','r18Places','r18Pals','r18Exps','r18Ideas','r18Timer','r18Costs','r18Units','r18Days','r18Search','r18Port']
    edits=['notes:n','wish:w','likes:l','sizes:s','places:p','pals:pa','exps:e1','ideas:i','costs:co','timers:ti']
    themes=[('light','','%s'%a) for a in ['forest','blue','plum','clay','tide']]+[('dark',s,a) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
    only=sys.argv[1:] 
    for mode,surface,accent in themes:
        name=f'{mode}/{surface or "-"}/{accent}'
        page.evaluate("([m,s,a])=>{const d=document.documentElement;d.dataset.theme=m;d.dataset.accent=a;if(s)d.dataset.surface=s;d.style.colorScheme=m}",[mode,surface,accent])
        def rec(where):
            global checked
            checked+=1
            for cls,txt,r in page.evaluate(AUDIT,SCOPE): issues.setdefault((where,cls,txt),[]).append((name,r))
            if mode=='light' and accent=='forest':
                for cls,txt,r in page.evaluate(HEAVY,SCOPE): heavy.add((where,cls,txt,r))
        for tab in ['home','health','walk','diary','fund']:
            page.evaluate("close()");pd_nav(page,tab)
            page.evaluate("([m,s,a])=>{const d=document.documentElement;d.dataset.theme=m;d.dataset.accent=a;if(s)d.dataset.surface=s;d.style.colorScheme=m}",[mode,surface,accent]);rec('page:'+tab)
        # Check the shared expense color against both ledger and claim picker backgrounds.
        def rec_expenses(where,scope):
            global expense_checked
            page.locator(scope).locator('span.money-neg').filter(visible=True).first.wait_for()
            flags=page.evaluate("""selector=>PawDaysControlAudit.inspect({scope:document.querySelector(selector)}).issues
                .filter(issue=>issue.kind==='text-contrast'&&issue.element.includes('money-neg'))""",scope)
            for flag in flags:
                issues.setdefault((where,flag['element'],flag['text']),[]).append((name,flag['ratio']))
            expense_checked+=1
        rec_expenses('fund:expense','#screen')
        page.locator('#screen [data-action=r22Claims]').filter(visible=True).first.click()
        page.locator('.modal [data-action=r22FromFund]').click()
        rec_expenses('claims:import','.modal')
        page.evaluate('close()')
        for a in tools:
            page.evaluate(f"handleAction('{a}')");page.wait_for_timeout(20)
            page.evaluate("([m,s,a])=>{const d=document.documentElement;d.dataset.theme=m;d.dataset.accent=a;if(s)d.dataset.surface=s;d.style.colorScheme=m}",[mode,surface,accent]);rec(a)
        for ref in edits:
            page.evaluate(f"handleAction('r18ItemEdit','{ref}')");rec('edit:'+ref.split(':')[0])
        page.evaluate("handleAction('r17ContactEdit','c')");rec('edit:contact')
    b.close()
srv.shutdown()
assert not errs,'page errors: '+'; '.join(errs)[:300]
assert len(themes)==20
assert expense_checked==40
bad=[f"{where} | {cls} | {txt} | {len(v)} themes, worst {min(r for _,r in v)} e.g. {v[0][0]}" for (where,cls,txt),v in sorted(issues.items())]
assert not bad,'low-contrast text:\n'+'\n'.join(bad[:40])
assert not heavy,'heavy dark blocks in the light theme:\n'+'\n'.join(map(str,sorted(heavy)))
print(f'PASS claude theme contrast: {checked} page/sheet checks across 20 themes, no low-contrast text, no heavy dark blocks in light theme')
print(f'PASS expense text contrast: {expense_checked} ledger and claim picker checks across 20 themes')
