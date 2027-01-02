"""Claude 2026-11-24: site-wide polish — line icons drawn over interface emoji (text kept for screen readers/tests), lone entry
blocks merged into equal-row groups (home 今天的摘要, health 照護跟進, fund 帳本工具, diary add+search pair), a single thin sheet
close ring, a quiet 必填 marker, and no second 今天／昨天 row under date fields that already have their own chips or look ahead.
Fake data, guest mode. Set PAWDAYS_BROWSER=webkit to run in WebKit."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
def ok(cond,label):
    global passed
    assert cond,'FAIL '+label
    passed+=1
td=Path(tempfile.mkdtemp())
for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest','offline-queue.js']:
    if (ROOT/f).exists(): shutil.copy(ROOT/f,td/f)
(td/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
shutil.copytree(ROOT/'icons',td/'icons'); (td/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(td)));Thread(target=srv.serve_forever,daemon=True).start()


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
GRID="""()=>[...document.querySelectorAll('[data-pd-group]')].map(g=>{const grid=g.querySelector('.pd-grid')||g;const gr=grid.getBoundingClientRect();
 const ts=[...g.querySelectorAll('.pd-tile')].filter(t=>t.offsetParent).map(t=>t.getBoundingClientRect());const rows={};ts.forEach(r=>{const k=Math.round(r.top);(rows[k]=rows[k]||[]).push(r)});
 return {key:g.dataset.pdGroup,n:ts.length,minH:Math.min(...ts.map(r=>r.height)),gaps:Object.values(rows).map(rs=>Math.round(gr.right-Math.max(...rs.map(r=>r.right)))),
 clip:[...g.querySelectorAll('.pd-tile')].some(t=>t.scrollWidth>t.clientWidth+1)}})"""

def localdate_ok(p,txt):
    import re
    return bool(re.search(r'\d{4}-\d{2}-\d{2}',txt)) and 'kg' in txt
CONTRAST="""((el,bg)=>{const rgb=c=>{const m=c.match(/[\\d.]+/g).map(Number);return m.slice(0,3)};const L=c=>{const v=rgb(c).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
 let b=bg;let col=getComputedStyle(b).backgroundColor;while(b&&(/rgba\\(.*,\\s*0\\)$/.test(col)||col==='transparent')){b=b.parentElement;col=b?getComputedStyle(b).backgroundColor:'rgb(255,255,255)'}
 const cs=getComputedStyle(el);let f=cs.fill;if(!f||f==='none')f=cs.color;const op=Number(cs.opacity||1);let fr=rgb(f),br=rgb(col);fr=fr.map((x,i)=>x*op+br[i]*(1-op));
 const a=L('rgb('+fr.join(',')+')'),c=L(col);return Math.round(((Math.max(a,c)+.05)/(Math.min(a,c)+.05))*100)/100})"""
# Compared here instead of through the Node sync script: the WebKit CI image has no Node
def in_sync(app):
    start,end='/* BEGIN GENERATED CLAUDE ROUND 30 — edit features/claude-round30.js */','/* END GENERATED CLAUDE ROUND 30 */'
    src=(ROOT/'features/claude-round30.js').read_text().rstrip()
    return app.count(start)==app.count(end)==1 and start+'\n'+src+'\n'+end+'\n' in app
_app=(ROOT/'app.js').read_text();_s,_e='/* BEGIN GENERATED CLAUDE ROUND 30 — edit features/claude-round30.js */\n','/* END GENERATED CLAUDE ROUND 30 */\n'
_block=_app[_app.index(_s):_app.index(_e)+len(_e)]
ok(in_sync(_app),'polish block in sync with app.js')
# and the check itself refuses every broken shape: a stray marker on either side, a second block, a missing block, an edited block
for _name,_bad in {'stray start before':_s+_app,'stray end before':_e+_app,'stray start after':_app+_s,'stray end after':_app+_e,'two blocks':_app+_block,'no block':_app.replace(_block,''),'edited block':_app.replace(_e,'//x\n'+_e)}.items():
    ok(not in_sync(_bad),f'sync check refuses: {_name}')
with sync_playwright() as pw:
    engine=os.environ.get('PAWDAYS_BROWSER','chromium')
    if engine=='webkit':
        b=pw.webkit.launch()
    else:
        b=pw.chromium.launch(executable_path=shutil.which('chromium') or '/opt/pw-browsers/chromium',args=['--no-sandbox'])
    for W in (390,320):
        ctx=b.new_context(viewport={'width':W,'height':844},is_mobile=True,has_touch=True)
        p=ctx.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{srv.server_port}/index.html');p.wait_for_timeout(700)
        p.locator('[data-action=addPet]').first.tap();p.locator('.modal [name=name]').fill('假資料小花')
        p.locator('.modal form[data-form=pet] button[type=submit]').tap();p.wait_for_timeout(500)
        want={'home':'home-today','health':'health-more','fund':'fund-tools'}  # 12/01 UX merge: 帳本工具 joins 基金小工具
        for tab in ['home','diary','health','walk','fund']:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(500)
            ok(p.evaluate('document.documentElement.scrollWidth')<=W,f'{W} {tab}: no sideways scroll')
            ic=p.evaluate("""()=>{const a=[...document.querySelectorAll('#screen .pd-ic')];return {n:a.length,hidden:a.every(i=>i.getAttribute('aria-hidden')==='true'),kept:a.every(i=>i.textContent.trim().length>0)}}""")
            ok(ic['n']>0 and ic['hidden'] and ic['kept'],f'{W} {tab}: line icons drawn, decorative, original text kept {ic}')
            if tab=='home':p.evaluate("pdHomeShowAll()");p.wait_for_timeout(300)  # 11/24 20:10: 今天的摘要 is off by default; switch every block on as settings would
            if tab in want:
                gs=p.evaluate(GRID);g=[x for x in gs if x['key']==want[tab]]
                ok(len(g)==1 and g[0]['n']>=2,f'{W} {tab}: merged group {want[tab]} present {gs}')
                for x in gs:
                    ok(x['minH']>=44,f'{W} {tab}/{x["key"]}: tiles at least 44px {x}')
                    ok(all(abs(v)<=2 for v in x['gaps']),f'{W} {tab}/{x["key"]}: every row reaches the right edge {x}')
                    ok(not x['clip'],f'{W} {tab}/{x["key"]}: no clipped tile text')
            if tab=='home':
                ok(p.evaluate("[...document.querySelectorAll('#screen .section-row')].filter(r=>r.offsetParent&&r.textContent.includes('今天的摘要')).length")==0,f'{W}: old separate 今天的摘要 heading folded into the group')
            if tab=='diary':
                ok(p.locator('#screen .pd-pair').count()==0 and p.locator('#screen .heading .pd-head-search[data-action=recordSearch]').count()==1 and p.evaluate("(()=>{const r=document.querySelector('#screen .pd-head-search').getBoundingClientRect();return r.width>=44&&r.height>=44&&r.right<=innerWidth})()"),f'{W}: 11/24 D: search left the add/search pair for a 44px header magnifier')
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
        p.locator('[data-action=addHealth]').first.tap();p.wait_for_timeout(400)
        c=p.evaluate("(()=>{const c=document.querySelector('.modal .close'),s=getComputedStyle(c),r=c.getBoundingClientRect();return {w:r.width,h:r.height,sh:s.boxShadow,bw:s.borderTopWidth}})()")
        ok(c['w']>=44 and c['h']>=44 and c['sh']=='none' and c['bw']=='1px',f'{W}: sheet close is one thin 44px ring {c}')
        req=p.evaluate("(()=>{const l=document.querySelector('.modal label[data-b20-req]');if(!l)return null;const s=getComputedStyle(l,'::after');return {bw:s.borderTopWidth,content:s.content}})()")
        ok(req is None or (req['bw']=='0px' and '必填' in req['content']),f'{W}: 必填 marker is quiet text, still says 必填 {req}')
        p.evaluate('close()');p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300)
        p.evaluate("handleAction('addRoutine')");p.wait_for_timeout(500)
        d=p.evaluate("""(()=>{const i=document.querySelector('.modal [name=next_due_on]');if(!i)return null;const out=[];let e=i.nextElementSibling;for(let k=0;k<3&&e;k++,e=e.nextElementSibling)out.push(e.dataset.r29Quick?'r29':(e.dataset.b19For!==undefined?'own':'other'));
          return {sibs:out,today:[...document.querySelectorAll('.modal button')].filter(b=>b.textContent.trim()==='今天'&&(b.closest('[data-r29-quick]')||b.closest('[data-b19-for]'))?.previousElementSibling===i).length}})()""")
        ok(d is not None and 'r29' not in d['sibs'][:2] and d['today']<=1,f'{W}: next-due date shows only its own shortcut row, 今天 once {d}')
        # ---- owner 11/24 (2nd round) ----
        p.evaluate('close()');p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300)
        em=p.evaluate("(()=>{const b=document.querySelector('#screen [data-action=emergencySheet]');if(!b)return null;const m=getComputedStyle(b).color.match(/\\d+/g).map(Number);return m})()")
        ok(em is not None and em[0]>em[1]+40 and em[0]>em[2]+40,f'{W}: 緊急／走失 is drawn in a warning red {em}')
        ch=p.evaluate("[...document.querySelectorAll('#screen .pd-group .pd-chip')].map(c=>c.dataset.tone)")
        ok(len(ch)>=3 and len(set(ch))>=2,f'{W}: tool tiles carry tinted badges of more than one tone {ch}')
        ov=p.evaluate("""[...document.querySelectorAll('#screen button:has(.pd-chip)')].filter(b=>b.offsetParent).some(b=>{const c=b.querySelector('.pd-chip').getBoundingClientRect();const l=[...b.childNodes].map(n=>n.nodeType===3?(()=>{const r=document.createRange();r.selectNodeContents(n);return r.getBoundingClientRect()})():n.contains?.(b.querySelector('.pd-chip'))?null:n.getBoundingClientRect?.()).filter(r=>r&&r.height>0);return l.some(r=>r.top<c.bottom-1&&r.bottom>c.top+1&&r.left<c.right-1&&r.right>c.left+1)})""")
        ok(not ov,f'{W}: no badge overlaps its tile label')
        p.evaluate("groupedObservationMenu('diet')");p.wait_for_timeout(500)
        order=p.evaluate("""(()=>{const f=document.querySelector('.modal form[data-form=observationBatch]');const rep=f.querySelector('[data-action=observationBatchRepeat]'),date=f.querySelector('[name=occurred_on]'),save=f.querySelector('[data-batch-submit]'),last=[...f.querySelectorAll('fieldset.batch-row')].at(-1);
          const between=[...f.querySelectorAll('button')].filter(b=>b!==save&&(last.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)&&!last.contains(b));
          return {repFirst:!!(rep.compareDocumentPosition(date)&Node.DOCUMENT_POSITION_FOLLOWING),between:between.map(b=>b.textContent.trim())}})()""")
        ok(order['repFirst'] and order['between']==[],f'{W}: 帶入上次狀態 sits above the form; nothing between the last choice and 儲存 {order}')
        p.evaluate('close()')
        p.evaluate("(()=>{const pet=currentPet();meta.state.walk_sessions.push({id:'r30-w1',pet_id:pet.id,started_at:new Date(Date.now()-86400000).toISOString(),duration_seconds:25398,activity_type:'play',entry_mode:'manual'},{id:'r30-w2',pet_id:pet.id,started_at:new Date(Date.now()-90000000).toISOString(),duration_seconds:24,activity_type:'walk'});meta.tab='walk';render()})()");p.wait_for_timeout(400)
        hist=p.locator('#screen').inner_text()
        ok('7 小時 3 分' in hist and '不到 1 分' in hist and '423.3 分' not in hist,f'{W}: history durations read 7 小時 3 分 / 不到 1 分')
        al=p.evaluate("(()=>{const e=[...document.querySelectorAll('#screen .entry .entry-end')].find(x=>x.querySelector('button'));const b=e.querySelector('button').getBoundingClientRect(),t=e.firstChild.nodeType===3?(()=>{const r=document.createRange();r.selectNodeContents(e.firstChild);return r.getBoundingClientRect()})():e.firstElementChild.getBoundingClientRect();return Math.abs((b.top+b.bottom)/2-(t.top+t.bottom)/2)})()")
        ok(W<360 or al<=3,f'{W}: duration and edit button share one centre line ({al}px)')
        p.evaluate("(()=>{const pet=currentPet();pet.profile_details={...(pet.profile_details||{}),stopped_on:'2026-10-01'};meta.tab='home';render()})()");p.wait_for_timeout(400)
        mem=p.evaluate("(()=>{const s=document.getElementById('screen'),mc=s.querySelector(':scope>[data-mc-home]'),r=s.querySelector(':scope>[data-r17-home]'),h=s.querySelector(':scope>.pet-overview');return {memorial:!!s.querySelector('.memorial-home'),mcShown:!!(mc&&mc.offsetParent),afterHero:!r||h?.nextElementSibling===r,first:[...s.children].find(c=>c.offsetParent)?.className}})()")
        ok(mem['memorial'] and not mem['mcShown'] and mem['afterHero'] and 'heading' in mem['first'],f'{W}: memorial mode opens with the heading, no daily shortcuts, toolbox after the profile {mem}')
        p.evaluate("(()=>{const pet=currentPet();delete pet.profile_details.stopped_on;render()})()")
        # ---- owner 11/24 (3rd round) checklist ----
        p.evaluate("meta.tab='home';pdHomeShowAll()");p.wait_for_timeout(400)
        hm=p.evaluate("""(()=>{const s=document.getElementById('screen'),vis=a=>[...s.querySelectorAll('[data-action='+a+']')].some(b=>b.offsetParent);
          const g=s.querySelector('[data-pd-group=home-today]');return {layout:vis('homeLayout'),voice:vis('voiceManage'),tc:vis('temporaryCareOpen'),tracker:vis('trackerSettings'),
          overviewInGroup:!!g?.querySelector('[data-action=insightOverview]')?.offsetParent,rec:!!s.querySelector('.daily-shortcuts>[data-action=recordRecommendations]')?.offsetParent,
          tiles:[...(g?.querySelectorAll('button.pd-tile')||[])].map(b=>b.getBoundingClientRect().width)}})()""")
        ok(not hm['layout'] and not hm['voice'] and not hm['tc'] and not hm['tracker'],f'{W}: home drops 首頁排序／聲音／暫時照護／觀察工具 {hm}')
        # An odd number of available pixels can be split differently by each engine.
        ok(hm['overviewInGroup'] and hm['rec'] and len(hm['tiles'])>=4 and abs(hm['tiles'][-1]-hm['tiles'][-2])<=1,f'{W}: 紀錄總覽 joins 今天的摘要, 常用推薦 joins 快速記錄 {hm}')
        p.evaluate("handleAction('account')");p.wait_for_timeout(400)
        ok(p.evaluate("(()=>{const a=document.querySelector('.modal [data-action=appearance]'),n=a?.nextElementSibling;return [n?.dataset.action,n?.nextElementSibling?.dataset.action].includes('homeLayout')})()"),f'{W}: 首頁排序 sits under 外觀 in settings')
        p.evaluate('close()');p.evaluate("handleAction('editPet',currentPet().id)");p.wait_for_timeout(400)
        ok(p.evaluate("!!document.querySelector('.modal [data-pd-voice][data-action=voiceManage]')"),f'{W}: 毛孩的聲音 is in the pet profile')
        p.evaluate('close()');p.evaluate("(()=>{const pet=currentPet();for(let i=0;i<7;i++)meta.state.health_records.push({id:'r30h0000-0000-4000-8000-00000000000'+i,pet_id:pet.id,kind:'vet',occurred_on:'2026-0'+(i+1)+'-15',value:null,note:'假健康 r30-'+i,created_at:'2026-0'+(i+1)+'-15T03:00:00Z'});meta.tab='health';render()})()");p.wait_for_timeout(400)
        hl=p.evaluate("""(()=>{const s=document.getElementById('screen'),rows=[...s.querySelectorAll('.section-row')].find(r=>r.textContent.includes('醫療時間軸'));let n=rows.nextElementSibling,v=0,h=0;while(n&&n.matches('.entry')){n.offsetParent?v++:h++;n=n.nextElementSibling}
          const ax=s.querySelector('[data-action=weightAxis]');return {v,h,fold:!!s.querySelector('[data-r28-fold^="pd:health"]'),tc:!!s.querySelector('[data-action=temporaryCareOpen]')?.offsetParent,axisInHead:!!ax?.closest('.weight-trend>.section-row')}})()""")
        ok(hl['v']==5 and hl['h']>=1 and hl['fold'] and hl['tc'] and hl['axisInHead'],f'{W}: health timeline shows 5 and folds the rest; 暫時照護 stays; 圖表界線 beside the heading {hl}')
        p.click('[data-r28-fold^="pd:health"]');p.wait_for_timeout(200)
        ok(p.evaluate("[...document.querySelectorAll('#screen .entry.r28-folded')].filter(e=>e.querySelector('[data-action=editHealth]')).length")==0,f'{W}: the fold opens the rest')
        p.evaluate("handleAction('addRoutine')");p.wait_for_timeout(400)
        cy=p.evaluate("""(()=>{const f=document.querySelector('.modal form[data-form=routine]'),u=f.elements.repeat_unit;u.value='week';u.dispatchEvent(new Event('change',{bubbles:true}));
          const box=f.querySelector('[data-pd-cycle]');return {pm:!!f.querySelector('[data-quick-for=repeat_every] [data-quick-step]'),chips:[...box.children].map(c=>c.textContent)}})()""")
        ok(not cy['pm'] and cy['chips'][:2]==['每 1 週','每 2 週'],f'{W}: routine cycle offers 每 N 週 choices, no −1／+1 {cy}')
        p.click('.modal [data-pd-cycle] [data-quick-set="2"]');p.wait_for_timeout(100)
        ok(p.evaluate("document.querySelector('.modal [name=repeat_every]').value")=='2' and p.evaluate("document.querySelector('.modal [data-pd-cycle] [data-quick-set=\"2\"]').getAttribute('aria-pressed')")=='true',f'{W}: picking 每 2 週 fills the field')
        p.evaluate('close()');p.evaluate("meta.tab='fund';render()");p.wait_for_timeout(400)
        fd=p.evaluate("""(()=>{const s=document.getElementById('screen'),t=s.querySelector('[data-pd-group=fund-tools]');return {inTools:['fundPeriod','fundCategoryManage','r18Wish','r22Claims'].every(a=>t?.querySelector('[data-action='+a+']')?.offsetParent),fi:document.querySelectorAll('#screen [data-pd-group=fund-tools] .cl-panel-title:not(.pd-merged>*)').length!==1,
          note:!!s.querySelector('[data-fc-legacy-notice]')?.offsetParent,pending:!!s.querySelector('[data-action=fcReview]')}})()""")
        ok(fd['inTools'] and not fd['fi'] and fd['note']==fd['pending'],f'{W}: fund tools in one card; legacy notice only while records wait {fd}')
        p.locator('#screen [data-action=fundExpense]').first.tap()
        categories=p.locator('.modal label:has(>input[name=category])')
        badges=categories.locator('.pd-chip-sm > .pd-ic')
        badges.first.wait_for()
        ok(categories.count()>=6 and badges.count()==categories.count(),f'{W}: every expense category uses a line icon')
        initial=categories.locator('input').evaluate_all('(radios) => radios.find(radio => radio.checked)?.value')
        choice=categories.filter(has=p.locator(f'input:not([value="{initial}"])')).first
        choice.tap()
        ok(choice.locator('input').is_checked(),f'{W}: colored icon preserves normal category selection')
        p.add_script_tag(path=str(ROOT/'tests/fixtures/control_accessibility_audit.js'))
        backgrounds={}
        for mode in ('light','dark'):
            p.emulate_media(color_scheme=mode)
            p.locator(f'html[data-theme={mode}]').wait_for(state='attached')
            colors=badges.evaluate_all("""icons => icons.map(icon => {
              const glyph=getComputedStyle(icon), badge=getComputedStyle(icon.parentElement);
              const {toRgb,contrast}=PawDaysControlAudit.metrics;
              const ink=toRgb(glyph.backgroundColor), background=toRgb(badge.backgroundColor);
              return {
                visible: icon.getBoundingClientRect().width>0 &&
                  [glyph.maskImage,glyph.webkitMaskImage].some(mask => mask && mask!=='none'),
                decorative: icon.getAttribute('aria-hidden')==='true',
                tint: badge.backgroundColor,
                ratio: ink && background && contrast(ink,background),
              };
            })""")
            ok(all(icon['visible'] and icon['decorative'] and icon['ratio'] for icon in colors),f'{W} {mode}: masked icons render as decorative in their category labels')
            backgrounds[mode]=[icon['tint'] for icon in colors]
            print(f'{engine} {W}px {mode}: category glyph contrast minimum {min(icon["ratio"] for icon in colors):.2f}:1')
        ok(backgrounds['light']!=backgrounds['dark'],f'{W}: category badges adopt the actual dark surface')
        p.evaluate('close()')
        # ---- owner 11/24 (4th, iPhone): tile names only; observation cards tidy ----
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(400)
        sub=p.evaluate("[...document.querySelectorAll('#screen [data-r18-panel] .cl-sub')].map(e=>Math.round(e.getBoundingClientRect().height))")
        ok(len(sub)>=1 and max(sub)<=1 and p.evaluate("document.querySelector('#screen [data-r18-panel] .cl-sub').textContent.length")>0,f'{W}: tool tiles show the name only; the description stays for screen readers {sub}')
        p.evaluate("(()=>{const pt=currentPet(),t=localDate(),now=new Date().toISOString();meta.state.health_observations.push({id:'r30-ob1',pet_id:pt.id,kind:'energy',status:'active',occurred_at:new Date(t+'T08:40:00').toISOString(),occurred_on:t,utc_offset_minutes:-new Date().getTimezoneOffset(),amount:null,unit:null,event_count:null,food_type:'',note:'',recorded_by:null,revision:1,created_at:now,updated_at:now});meta.tab='home';render()})()");p.wait_for_timeout(400)
        oc=p.evaluate("""(()=>{const cs=[...document.querySelectorAll('#screen .observation-grid .observation-group')];const tops=cs.map(c=>Math.round(c.querySelector('strong').getBoundingClientRect().top-c.getBoundingClientRect().top));
          const title=cs.every(c=>[...c.querySelectorAll('strong .pd-ob-w')].every(w=>{const r=document.createRange();r.selectNodeContents(w);return r.getClientRects().length===1}));
          const d=document.querySelector('#screen .observation-grid .vomit .desc');const tm=d?.querySelector('.pd-ob-t'),dot=d?.querySelector('.pd-ob-dot');
          const lineStart=tm&&Math.abs(tm.getBoundingClientRect().left-d.getBoundingClientRect().left)<2;
          return {tops,title,text:d?.textContent,time:!!tm,dotLast:!lineStart||!dot||dot.getBoundingClientRect().width<1}})()""")
        ok(len(set(oc['tops']))==1 and oc['title'] and oc['time'] and oc['dotLast'] and '·' in (oc['text'] or ''),f'{W}: observation cards start at the same height, titles break at 「｜」 only, the time keeps its own unit {oc}')
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
        pe=p.evaluate("[...document.querySelectorAll('#screen .pd-edit')].filter(b=>b.getClientRects().length).map(b=>[getComputedStyle(b).display,[...b.children].every(c=>getComputedStyle(c).position==='absolute')])")
        ok(len(pe)>=1 and all(d.endswith('grid') and k for d,k in pe),f'{W}: edit pencils sit alone in their circle, centred (no hidden second row) {pe[:2]}')
        # ---- owner 11/24 (5th): button & spacing system v2 ----
        for tab in ['home','diary','health','walk','fund']:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(350)
            small=p.evaluate("""[...document.querySelectorAll('#screen button,#screen [role=button],#screen summary')].filter(b=>b.getClientRects().length&&!b.closest('[hidden],[data-pd-off]')&&getComputedStyle(b).visibility!=='hidden').map(b=>{const r=b.getBoundingClientRect();return [b.textContent.trim().slice(0,12),Math.round(r.width),Math.round(r.height)]}).filter(x=>x[1]<44||x[2]<44)""")
            ok(not small,f'{W} {tab}: every visible control is at least 44x44 {small[:4]}')
        seg_js="""sel=>{const lum=c=>{const v=c.match(/[\\d.]+/g).slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
          const g=document.querySelector(sel);if(!g)return null;const bs=[...g.querySelectorAll('button')].filter(b=>b.getClientRects().length);const on=bs.find(b=>b.getAttribute('aria-pressed')==='true');const gc=getComputedStyle(g);
          return {n:bs.length,tops:new Set(bs.map(b=>Math.round(b.getBoundingClientRect().top))).size,ws:bs.map(b=>Math.round(b.getBoundingClientRect().width)),hs:new Set(bs.map(b=>Math.round(b.getBoundingClientRect().height))).size,
            frame:parseFloat(gc.borderTopWidth),onRatio:on?+ratio(getComputedStyle(on).backgroundColor,gc.backgroundColor).toFixed(2):0,offClear:bs.filter(b=>b!==on).every(b=>/rgba\\(0, 0, 0, 0\\)|transparent/.test(getComputedStyle(b).backgroundColor)&&getComputedStyle(b).borderTopWidth==='0px')}}"""
        for tab,sel in [('diary','#screen .memory-nav'),('health','#screen .weight-ranges')]:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(350)
            sg=p.evaluate(seg_js,sel)
            ok(sg and sg['n']>=3 and sg['tops']==1 and max(sg['ws'])-min(sg['ws'])<=2 and sg['hs']==1 and sg['frame']>=1 and sg['onRatio']>=3 and sg['offClear'],f'{W} {tab}: {sel} is one v1 track, equal segments, the chosen one filled {sg}')
        p.evaluate("meta.tab='diary';render()");p.wait_for_timeout(350)
        pl=p.evaluate("""[...document.querySelectorAll('#screen [data-action=addDiary].button')].map(b=>{const tw=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let n,t=new Set();while((n=tw.nextNode())){if(!n.data.trim()||n.parentElement.closest('.pd-ic'))continue;const r=document.createRange();r.selectNodeContents(n);for(const x of r.getClientRects())if(x.width>1)t.add(Math.round(x.top/8))}return t.size})""")
        ok(len(pl)==1 and max(pl)==1,f'{W}: 記錄今天的故事 stays on one line (搜尋 moved to the header) {pl}')
        p.evaluate("meta.tab='fund';render()");p.wait_for_timeout(350)
        hd=p.evaluate("(()=>{const b=document.querySelector('#screen .heading .pet-switch');if(!b)return null;const r=document.createRange();r.selectNodeContents(b);return new Set([...r.getClientRects()].map(x=>Math.round(x.top))).size})()")
        ok(hd in (None,1),f'{W}: 切換毛孩 stays on one line ({hd})')
        p.evaluate("meta.tab='home';render()");p.wait_for_timeout(350)
        dl=p.evaluate("(()=>{const b=document.querySelector('#screen .today-tasks>.dose-head>[data-action=addRoutine]');if(!b)return null;const c=getComputedStyle(b);return [c.borderTopWidth,c.textDecorationLine,c.backgroundColor]})()")
        ok(dl is None or (dl[0]=='0px' and 'underline' in dl[1]),f'{W}: 今日待辦 add action is a text link like every other card header {dl}')
        for act in ['quickWeight','addDiary','fundExpense','addRoutine']:
            p.evaluate(f"close();handleAction('{act}')");p.wait_for_timeout(400)
            cta=p.evaluate("""[...document.querySelectorAll('.modal .button')].filter(b=>b.getClientRects().length&&!b.matches('.outline,.secondary,.danger,.cl-tile,.cl-row,.reminder-button,.pd-tile'))
              .map(b=>({t:b.textContent.trim().slice(0,10),fs:parseFloat(getComputedStyle(b).fontSize),h:Math.round(b.getBoundingClientRect().height)}))""")
            ok(len(cta)==1 and cta[0]['fs']>=15 and cta[0]['h']>=48,f'{W} {act}: one filled main action, larger type, at least 48px {cta}')
        p.evaluate("close();handleAction('account')");p.wait_for_timeout(400)
        ac=p.evaluate("""(()=>{const tools=document.querySelector('.modal [data-pd-home-layout]')?.parentElement;const tiles=[...(tools?.children||[])].filter(t=>t.getClientRects().length);
          const cols=new Set(tiles.map(t=>Math.round(t.getBoundingClientRect().left))).size,icons=tiles.every(t=>t.querySelector('.pd-ic,.cl-ic'));
          const rows=['verifyBackup','restoreGuest','storageCheck'].map(a=>document.querySelector('.modal>[data-action='+a+']')).filter(Boolean);
          const joins=rows.slice(1).map((r,i)=>Math.round(r.getBoundingClientRect().top-rows[i].getBoundingClientRect().bottom));
          const chev=rows.every(r=>getComputedStyle(r,'::after').content.includes('›'));return {n:tiles.length,cols,icons,rows:rows.length,joins,chev}})()""")
        ok(ac['n']==4 and ac['cols']==2 and ac['icons'],f'{W}: 帳號與資料安全 settings tiles sit two by two, each with an icon {ac}')
        ok(ac['rows']==3 and all(j<=0 for j in ac['joins']) and ac['chev'],f'{W}: backup actions read as one grouped list with › {ac}')
        p.evaluate('close()')
        # ---- batch 2 (11/24 round 1): home in four layers, 「＋記一筆」, floating save notice, dirty guard after prefill
        p.evaluate("try{localStorage.removeItem('pawdays-pd-home-feed')}catch(e){};meta.tab='home';pdHomeShowAll()");p.wait_for_timeout(400)
        L=p.evaluate("""(()=>{const s=document.getElementById('screen'),kids=[...s.children],ix=sel=>kids.findIndex(c=>c.matches(sel));
          const v=e=>!!e&&(e.checkVisibility?e.checkVisibility():e.getClientRects().length>0);const tb=document.querySelector('.tabbar').getBoundingClientRect();
          const hero=document.querySelector('.pd-compact .hero'),em=document.querySelector('.pd-compact [data-action=emergencySheet]');
          const st=[...document.querySelectorAll('[data-pd-status] .pd-stat')];const grid=document.querySelector('.daily-observations>.observation-grid');
          const cards=[...grid.children].filter(v).map(c=>c.getBoundingClientRect());
          return {order:[ix('.pet-overview.pd-compact'),ix('.today-tasks,.pd-today-card'),ix('.daily-observations'),ix('.pd-feed')],last:kids.filter(v).at(-1).matches('.pd-note,.pd-snack'),
           heroH:Math.round(hero.getBoundingClientRect().height),emergency:v(em)&&em.getBoundingClientRect().bottom<tb.top,emH:Math.round(em.getBoundingClientRect().height),
           stat:st.map(b=>b.querySelector('.pd-stat-k').lastChild.textContent.trim()),statMin:Math.min(...st.map(b=>b.getBoundingClientRect().height)),statLabels:st.every(b=>b.getAttribute('aria-label')),
           cards:cards.length,cols:new Set(cards.map(r=>Math.round(r.left))).size,rows:new Set(cards.map(r=>Math.round(r.top))).size,groom4:grid.lastElementChild.matches('[data-action=groomingMenu]'),statOnPage:!!s.querySelector('[data-pd-status]'),
           hiddenHeads:[...document.querySelectorAll('#screen .section-row')].filter(v).map(r=>r.textContent.trim().slice(0,6)),
           actions:[...new Set([...s.querySelectorAll('[data-action]')].map(b=>b.dataset.action))]}})()""")
        ok(L['order']==sorted(L['order']) and min(L['order'])>=0 and L['last'],f'{W}: home reads pet card → 今日待辦 → 今日快記 → 近期動態 when all are switched on, note last {L["order"]}')
        ok(L['heroH']<=(150 if W>=380 else 190) and L['emergency'] and L['emH']>=44,f'{W}: compact pet card, 緊急／走失 visible on the first screen and at least 44px {L["heroH"]} {L["emergency"]}')
        ok(not L['statOnPage'],f'{W}: 今日待辦 no longer carries the 飲食／喝水／排泄／體重 row')
        p.locator('#screen .today-tasks [data-pd-act=careAdd],#screen .pd-today-card [data-pd-act=careAdd]').first.click();p.wait_for_timeout(300)
        st=p.evaluate("(()=>{const st=[...document.querySelectorAll('.modal [data-pd-status] .pd-stat')];return {k:st.map(b=>b.querySelector('.pd-stat-k').lastChild.textContent.trim()),min:Math.min(...st.map(b=>b.getBoundingClientRect().height)),labels:st.every(b=>b.getAttribute('aria-label')),routine:!!document.querySelector('.modal [data-action=addRoutine]')}})()")
        ok(st['k']==['飲食','喝水','排泄','體重'] and st['min']>=44 and st['labels'] and st['routine'],f'{W}: 新增照護 offers the four quick records with spoken labels, then 例行照護 {st}')
        p.evaluate('close()');p.wait_for_timeout(150)
        ok(L['cards']==4 and L['cols']==2 and L['rows']==2 and L['groom4'],f'{W}: 今日快記 is a 2×2 with 梳理｜美容 fourth {L}')
        ok(L['hiddenHeads']==['快速記錄'],f'{W}: only the 快速記錄 heading shows; 今日快記／今天的摘要 headings stay tidy {L["hiddenHeads"]}')
        need={'avatarMenu','petProfile','emergencySheet','observationGroup','dailyReminder','groomingMenu','quickWeight','addDiary','addActivity','fundExpense','recordRecommendations'}  # 新增照護 (addRoutine) now opens from the chooser above
        ok(need<=set(L['actions']),f'{W}: every home entry still on the page {sorted(need-set(L["actions"]))}')
        ok(p.locator('.daily-shortcuts [data-action=quickWeight]').is_visible() and p.locator('.daily-observations [data-action=groomingMenu]').is_visible(),f'{W}: switched-on blocks show 快速記錄 and 梳理')
        
        p.evaluate('render()');p.wait_for_timeout(300)
        ok(p.locator('#screen>.pd-feed').is_visible() and p.locator('#screen>.daily-shortcuts').is_visible(),f'{W}: switched-on blocks stay after a re-render')
        
        p.locator('.pd-feed [data-pd-feed=memory]').click();p.wait_for_timeout(150)
        fd=p.evaluate("[...document.querySelectorAll('.pd-feed [data-pd-feed]')].map(b=>b.getAttribute('aria-pressed')).join()+'|'+document.querySelector('.pd-feed-body').dataset.view")
        ok(fd=='false,true|memory',f'{W}: 近期動態 switches to 回憶 {fd}')
        p.evaluate('render()');p.wait_for_timeout(300)
        ok(p.evaluate("document.querySelector('.pd-feed-body').dataset.view")=='memory',f'{W}: 近期動態 remembers 回憶')
        p.locator('.pd-feed [data-pd-feed=health]').click()
        # 「＋記一筆」 (measured at rest: at the very end of the page it tucks away by design, C200-134 made home longer)
        p.evaluate("document.getElementById('screen').scrollTop=0");p.wait_for_timeout(250)
        F=p.evaluate("""(()=>{const f=document.getElementById('pd-fab'),r=f.getBoundingClientRect(),tb=document.querySelector('.tabbar').getBoundingClientRect();
          const old=[...document.querySelectorAll('.b19-top')].filter(e=>e.getClientRects().length).length,up=document.getElementById('r29-top'),ur=up&&up.getClientRects().length?up.getBoundingClientRect():null;
          const tops=old+(ur&&ur.bottom>r.top-4?1:0);/* the opt-in 回到頂端 button may show, stacked above 「＋記一筆」 */
          return {vis:!f.hidden&&r.width>0,w:Math.round(r.width),gap:Math.round(tb.top-r.bottom),right:Math.round(innerWidth-r.right),label:f.getAttribute('aria-label'),tops}})()""")
        ok(F['vis'] and F['w']>=56 and 12<=F['gap']<=24 and F['right']>=12 and F['label']=='記一筆' and F['tops']==0,f'{W}: 「＋記一筆」 sits above the tab bar, labelled; the old arrow steps aside and an opt-in 回到頂端 never overlaps it {F}')
        cov=p.evaluate("""(()=>{const s=document.getElementById('screen');s.scrollTop=0;const f=document.getElementById('pd-fab').getBoundingClientRect();return [...document.querySelectorAll('#screen button,#screen a[href],#screen [role=button]')].filter(b=>b.getClientRects().length).map(b=>[b,b.getBoundingClientRect()]).filter(([b,r])=>{const w=Math.min(r.right,f.right)-Math.max(r.left,f.left),h=Math.min(r.bottom,f.bottom)-Math.max(r.top,f.top);return w>1&&h>1&&w*h>0.25*r.width*r.height}).map(([b])=>b.dataset.action||b.textContent.trim().slice(0,8))})()""")
        ok(not cov,f'{W}: 「＋記一筆」 at rest covers no more than a quarter of any home button {cov}')
        p.locator('#pd-fab').click();p.wait_for_timeout(300)
        items=p.evaluate("[...document.querySelectorAll('.modal .pd-fab-item')].map(b=>b.querySelector('.pd-fab-t').firstChild.textContent.trim())")
        ok(items==['異常快記','體重','日記／照片','支出','開始玩耍計時','梳理／美容','用藥打卡'],f'{W}: 記一筆 sheet lists the seven quick entries {items}')
        ok(p.evaluate("document.getElementById('pd-fab').hidden"),f'{W}: 「＋記一筆」 hides while a sheet is open')
        p.locator('.modal [data-pd-act=quickWeight]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal [name=weight_value]').count()==1,f'{W}: 記一筆 → 體重 opens the weight form')
        p.locator('.modal [name=weight_value]').fill('4.2');p.locator('.modal form[data-form=quickWeight] button[type=submit]').click();p.wait_for_timeout(600)
        S=p.evaluate("""(()=>{const n=document.querySelector('.quick-weight-saved'),box=n?.parentElement,b=n?.querySelector('button'),f=document.getElementById('pd-fab').getBoundingClientRect(),tb=document.querySelector('.tabbar').getBoundingClientRect();
          if(!n)return null;const r=n.getBoundingClientRect(),br=b.getBoundingClientRect(),hit=document.elementFromPoint(br.left+br.width/2,br.top+br.height/2);
          const mid=document.elementFromPoint(r.left+8,r.top+r.height/2);
          return {inSnack:box.matches('#screen>.pd-snack'),pos:getComputedStyle(box).position,role:n.getAttribute('role'),aboveTab:r.bottom<=tb.top-8,clearFab:r.right<=f.left-4||r.bottom<=f.top,
           undoHit:b.contains(hit),passThrough:!n.contains(mid),fab:!document.getElementById('pd-fab').hidden,toastDup:document.getElementById('toast').classList.contains('pd-toast-dup')}})()""")
        ok(S and S['inSnack'] and S['pos']=='absolute' and S['role']=='status',f'{W}: saved weight shows a floating status notice, not an in-page banner {S}')
        ok(S['aboveTab'] and S['clearFab'] and S['fab'],f'{W}: the notice floats above the tab bar and never covers 「＋記一筆」 {S}')
        ok(S['undoHit'] and S['passThrough'],f'{W}: only 復原 takes taps; the rest of the notice lets taps through {S}')
        p.evaluate("for(const k of PD_SNACK_SEEN.keys())PD_SNACK_SEEN.set(k,Date.now()-7000);pdSnack()")
        ok(p.evaluate("document.querySelector('.quick-weight-saved').classList.contains('pd-snack-min')") and p.locator('[data-action=weightUndo]').is_visible(),f'{W}: after 6 s the notice shrinks to its 復原 chip, still usable')
        n0=p.evaluate("meta.state.health_records.length");p.locator('[data-action=weightUndo]').click();p.wait_for_timeout(500)
        ok(p.evaluate("meta.state.health_records.length")==n0-1 and p.locator('.quick-weight-saved').count()==0,f'{W}: 復原 removes the weight and the notice')
        # the notice stay follows 提示訊息停留 (here a custom 12 s) instead of a fixed 6 s
        p.evaluate("window.__r29=r29Read;r29Read=()=>({...window.__r29(),toast:'custom',toastSec:12})")
        p.evaluate("document.getElementById('screen').scrollTop=0");p.wait_for_timeout(200)  # 「＋記一筆」 steps aside while scrolling down; back at the top it is there
        p.locator('#pd-fab').click();p.locator('.modal [data-pd-act=quickWeight]').click();p.locator('.modal [name=weight_value]').fill('4.3')
        p.locator('.modal form[data-form=quickWeight] button[type=submit]').click();p.wait_for_timeout(600)
        st=[]
        for ago in (7000,12500):
            p.evaluate(f"for(const k of PD_SNACK_SEEN.keys())PD_SNACK_SEEN.set(k,Date.now()-{ago});pdSnack()")
            st.append(p.evaluate("document.querySelector('.quick-weight-saved').classList.contains('pd-snack-min')"))
        ok(st==[False,True],f'{W}: a 12 s 提示訊息停留 keeps the full notice 12 s, then the 復原 chip {st}')
        p.evaluate("r29Read=window.__r29");p.locator('[data-action=weightUndo]').click();p.wait_for_timeout(400)
        # while a field on the page has focus (keyboard or picker up) 「＋記一筆」 steps aside, and comes back after
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
        sel=p.locator('#screen select[data-observation-filter]').first
        ok(sel.count()==1,f'{W}: health has an on-page field to focus')
        sel.focus();p.wait_for_timeout(50);fh=p.evaluate("[document.getElementById('pd-fab').hidden,document.documentElement.hasAttribute('data-pd-typing')]")
        sel.evaluate('e=>e.blur()');p.wait_for_timeout(80);fb=p.evaluate("document.getElementById('pd-fab').hidden")
        ok(fh==[True,True] and fb is False,f'{W}: 「＋記一筆」 hides while a field has focus and returns after {fh} {fb}')
        p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300)
        # dirty guard: 梳理 and 心情 sheets open prefilled and close without asking; a real change still asks
        for act,arg in (('groomingDiary','洗澡'),('moodDiary',None)):
            p.evaluate(f"handleAction('{act}'{','+repr(arg) if arg else ''})");p.wait_for_timeout(300)
            p.evaluate("requestModalClose()");p.wait_for_timeout(200)
            ok(p.locator('.modal').count()==0,f'{W}: untouched {act} closes without 放棄修改')
            p.evaluate(f"handleAction('{act}'{','+repr(arg) if arg else ''})");p.wait_for_timeout(300)
            note=p.locator('.modal form[data-form=diary] [name=note]');note.fill('假資料：改過了');note.blur();p.evaluate("requestModalClose()");p.wait_for_timeout(200)
            ok(p.locator('.modal [data-draft-warning]').count()==1,f'{W}: edited {act} still asks before discarding')
            p.evaluate('close()')
        ok(not p.evaluate("document.getElementById('pd-fab').hidden"),f'{W}: 「＋記一筆」 returns after the sheet closes')
        # round 1 batch 3 — A: at the end of every tab the last control sits clear of 「＋記一筆」; scrolling down tucks it away, scrolling up brings it back
        LAST="""()=>{const s=document.getElementById('screen');s.scrollTop=s.scrollHeight;return new Promise(r=>setTimeout(()=>{const f=document.getElementById('pd-fab'),fr=f.getBoundingClientRect(),sr=s.getBoundingClientRect();
         const els=[...s.querySelectorAll('button,a[href],input,select,textarea,summary')].filter(e=>{const q=e.getBoundingClientRect();return q.width>0&&q.height>0&&q.top<sr.bottom&&q.bottom>sr.top&&(!e.checkVisibility||e.checkVisibility({contentVisibilityAuto:true,visibilityProperty:true}))});
         const hit=els.filter(e=>{const q=e.getBoundingClientRect();return !(q.right<=fr.left||q.left>=fr.right||q.bottom<=fr.top||q.top>=fr.bottom)}).map(e=>e.textContent.trim().slice(0,12));
         r({hidden:f.hidden,tucked:document.documentElement.hasAttribute('data-pd-fab-tuck'),hit})},160))}"""
        for tab in ['home','diary','health','walk','fund']:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(350)
            m=p.evaluate(LAST)
            ok(not m['hidden'] and not m['tucked'] and not m['hit'],f'{W}: {tab} scrolled to the end keeps every control clear of 「＋記一筆」 {m}')
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(1500)  # a tab's own scroll restore in the first 0.6 s is ignored; a late re-render (seen at 320 under load) settles first
        tk=[]
        for y in (0,420,260):
            p.evaluate(f"document.getElementById('screen').scrollTop={y}");p.wait_for_timeout(160)
            tk.append(p.evaluate("document.documentElement.hasAttribute('data-pd-fab-tuck')"))
        ok(tk==[False,True,False],f'{W}: 「＋記一筆」 tucks away while scrolling down and returns on the way up {tk}')
        p.evaluate("meta.tab='home';render()");p.wait_for_timeout(300)
        ok(not p.evaluate("document.documentElement.hasAttribute('data-pd-fab-tuck')"),f'{W}: changing tab brings 「＋記一筆」 back')
        # B (owner 11/24 20:02): no round ↑ anywhere, it sat on 「＋記一筆」 and the medication card; re-tapping the current tab goes to the top
        for tab in ['home','health']:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(700)
            p.evaluate("(()=>{const s=document.getElementById('screen');s.scrollTop=s.scrollHeight;s.dispatchEvent(new Event('scroll'))})()");p.wait_for_timeout(250)
            up=p.evaluate("[...document.querySelectorAll('#r29-top,.r29-top,.b19-top,[data-b19-top]')].filter(e=>e.getClientRects().length).length")
            ok(up==0,f'{W}: {tab} shows no round ↑ at the bottom ({up})')
            pd_nav(p,tab);p.wait_for_timeout(700)
            ok(p.evaluate("document.getElementById('screen').scrollTop")<5,f'{W}: re-tapping {tab} goes back to the top')
        # C: 看診準備包 gains 近 30 天 and 存成圖片 (PNG made on this phone), with the fixed note; no medical wording
        p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(400)
        r30=p.locator('.modal [data-b20-vet=range][data-value="30"]')
        ok(r30.count()==1,f'{W}: 看診準備包 offers 近 30 天')
        vis=p.evaluate("(()=>{const r=document.querySelector('.modal [data-b20-vet=range][data-value=\"30\"]');r.closest('details')?.setAttribute('open','');r.scrollIntoView({block:'center'});const q=r.getBoundingClientRect(),n=document.querySelector('.modal [data-b20-vet=range][data-value=\"14\"]').getBoundingClientRect();return [Math.round(q.height),Math.abs(q.height-n.height)<1]})()")
        ok(vis[0]>=24 and vis[1],f'{W}: 近 30 天 matches the other range chips {vis}')
        r30.click();p.wait_for_timeout(450)
        ok(p.evaluate("document.querySelector('.modal #vet-from')?.value===addDays(localDate(),-29)&&document.querySelector('.modal #vet-to')?.value===localDate()"),f'{W}: 近 30 天 fills the date range')
        ok(p.locator('.modal [data-pd-act=vetPng]').count()==1 and p.locator('.modal [data-pd-vet-note]').count()==1,f'{W}: 存成圖片 and the note are still there after refreshing the range')
        note=p.evaluate("document.querySelector('.modal [data-pd-vet-note]').textContent")
        ok('不提供醫療判斷' in note and '不會上傳' in note,f'{W}: the note says it gives no medical judgement and nothing is uploaded')
        dims=p.evaluate("(()=>{const c=pdVetPngDraw(document.querySelector('.modal #care-handoff-text').value);return [c.width,c.height,c.toDataURL('image/png').length]})()")
        ok(dims[0]==1080 and dims[1]>600 and dims[2]>8000,f'{W}: the PNG is drawn {dims}')
        dl=p.evaluate("""(async()=>{const was=navigator.canShare;Object.defineProperty(navigator,'canShare',{value:undefined,configurable:true});let got=null;const o=HTMLAnchorElement.prototype.click;
         HTMLAnchorElement.prototype.click=function(){got=this.download;};document.querySelector('.modal [data-pd-act=vetPng]').click();for(let i=0;i<30&&!got;i++)await new Promise(r=>setTimeout(r,50));
         HTMLAnchorElement.prototype.click=o;Object.defineProperty(navigator,'canShare',{value:was,configurable:true});return got})()""")
        ok(bool(dl) and dl.startswith('PawDays-') and dl.endswith('.png'),f'{W}: 存成圖片 downloads a local PNG {dl}')
        txt=p.evaluate("document.querySelector('.modal #care-handoff-text').value+document.querySelector('.modal [data-pd-vet-note]').textContent")
        bad=[w for w in ['診斷','劑量','疑似','可能罹患','治療建議','建議服用','建議用藥'] if w in txt]
        ok(not bad,f'{W}: 看診準備包 has no diagnosis or dosing wording {bad}')
        p.evaluate("Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true})")
        p.locator('.modal [data-action=copyCareHandoff]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal #care-handoff-text').count()==1 and not errs,f'{W}: 複製文字 without a clipboard keeps the sheet and the text {errs}')
        p.evaluate('close()');p.wait_for_timeout(200)
        # ---- round 1 batch 4 (owner 11/24 20:10) — A: three-section home; B: 首頁顯示與排序; C: one weight sheet
        p.evaluate("""(()=>{close();localStorage.removeItem('pawdays-home-show:'+b11Scope());const pet=currentPet(),d=r17Read();r17PetData(d,pet).pins=[{id:'r30pin',text:'假備忘：對雞肉過敏'}];r17Save(d);
          meta.state.health_records.push({id:'r30v0000-0000-4000-8000-000000000001',pet_id:pet.id,kind:'vet',occurred_on:localDate(),next_visit_at:new Date(Date.now()+3*86400000).toISOString(),value:null,note:'假回診',created_at:new Date().toISOString()});saveGuest();
          meta.tab='home';render();document.getElementById('screen').scrollTop=0})()""");p.wait_for_timeout(500)
        HOME="""(()=>{const s=document.getElementById('screen'),v=e=>!!e&&(e.checkVisibility?e.checkVisibility():e.getClientRects().length>0),kids=[...s.children].filter(v);
          const name=c=>c.matches('.heading')?'heading':c.matches('[data-r17-home-pins]')?'pins':c.matches('[data-pd-notes]')?'notes':c.matches('.visit-card')?'visit':c.matches('.pet-overview')?'pet':c.matches('.today-tasks,.pd-today-card')?'tasks':c.matches('.daily-observations')?'quick':c.matches('.pd-feed')?'feed':c.matches('.daily-shortcuts')?'shortcuts':c.matches('[data-pd-group=home-today]')?'summary':c.matches('.pd-note')?'note':c.matches('.section-row')?'row':'other:'+c.className;
          const f=document.getElementById('pd-fab').getBoundingClientRect(),hit=[...s.querySelectorAll('.task-more,[data-action=medReminders],[data-pd-act=careAdd]')].filter(v).filter(b=>{const r=b.getBoundingClientRect();return r.width&&r.right>f.left&&r.left<f.right&&r.bottom>f.top&&r.top<f.bottom}).map(b=>b.textContent.trim().slice(0,8));
          return {order:kids.map(name),status:!!s.querySelector('.today-tasks [data-pd-status],.pd-today-card [data-pd-status]'),hit,care:!!s.querySelector('[data-pd-act=careAdd]')}})()"""
        H=p.evaluate(HOME)
        ok(H['order'][:6]==['pins','notes','visit','heading','pet','tasks'] and set(H['order'][6:])<={'note','other:pd-home-off'},f'{W}: home by default: 釘選備忘＋記事本 row (11/24 D)＋下次回診 (top, as since 11/17) → 名片 → 今日待辦, nothing else {H["order"]}')
        ok(not H['status'] and H['care'],f'{W}: 今日待辦 has no status row; 「＋新增照護」 is there {H}')
        ok(not H['hit'],f'{W}: at rest 用藥提醒 and ＋新增照護 are not under 「＋記一筆」 {H["hit"]}')
        ok(p.evaluate("!!document.querySelector('#screen .pd-home-off .daily-observations') && !!document.querySelector('#screen .pd-home-off [data-pd-group=home-today]')"),f'{W}: hidden blocks are kept, only not shown')
        p.locator('#screen [data-pd-act=careAdd]').first.click();p.wait_for_timeout(300)
        p.locator('.modal [data-pd-stat=weight]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal form[data-form=quickWeight]').count()==1 and p.locator('.modal .pd-wtools [data-action]').count()==3,f'{W}: 新增照護 → 體重 opens the one weight sheet with its tools')
        p.evaluate('close()');p.locator('#screen [data-pd-act=careAdd]').first.click();p.wait_for_timeout(300)
        p.locator('.modal [data-action=addRoutine]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal form[data-form=routine]').count()==1,f'{W}: 新增照護 → 例行照護 opens the routine form')
        p.evaluate('close()');p.wait_for_timeout(150)
        if p.locator('.modal [data-action=discardDraft]').count():p.locator('.modal [data-action=discardDraft]').click()
        # B: settings
        p.evaluate("handleAction('account')");p.wait_for_timeout(300)
        ok(p.evaluate("(()=>{const t=document.querySelector('.modal [data-pd-acct-tools]');return !!t&&['mcNext','mcTodayLog','mcAllPets','r17Tools','insightOverview'].every(a=>t.querySelector('[data-action='+a+']'))})()"),f'{W}: with 今天的摘要 hidden its tools sit in 設定')
        p.locator('.modal [data-pd-home-layout]').click();p.wait_for_timeout(300)
        S=p.evaluate("""(()=>{const li=[...document.querySelectorAll('.modal .pd-home-order>li')];return {rows:li.map(l=>l.dataset.pdHs||'lock'),on:li.filter(l=>l.querySelector('input:checked')).map(l=>l.dataset.pdHs),
          sw:li.every(l=>!l.dataset.pdHs||l.querySelector('input[type=checkbox][role=switch]')),min:Math.min(...[...document.querySelectorAll('.modal .pd-home-order button,.modal .pd-home-order label')].map(b=>b.getBoundingClientRect().height)),
          old:!!document.querySelector('.modal [data-home-order]'),launch:!!document.querySelector('.modal form[data-form=homeLaunch]'),fits:document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1}})()""")
        ok(S['rows']==['pins','lock','tasks','quick','feed','summary','shortcuts'] and S['on']==['pins','tasks'] and S['sw'],f'{W}: 首頁顯示項目與排序: pinned strip, locked pet card, five blocks; defaults on are pins and 今日待辦 {S}')
        ok(S['min']>=44 and not S['old'] and S['launch'] and S['fits'],f'{W}: switches and ↑↓ are at least 44px; the open-app prompt stays {S}')
        p.locator('.modal [data-pd-home-show=quick]').click();p.wait_for_timeout(300)
        p.locator('.modal [data-pd-id="quick|up"]').click();p.wait_for_timeout(300)
        ok(str(p.evaluate("document.activeElement?.dataset.pdId")).startswith('quick|'),f'{W}: focus stays on the moved row')
        p.locator('.modal [data-pd-home-show=pins]').click();p.wait_for_timeout(300)
        H=p.evaluate(HOME)
        ok(H['order'][:4]==['heading','pet','quick','tasks'],f'{W}: 今日快記 switched on and moved above 今日待辦; pins switched off {H["order"]}')
        p.evaluate('close()');p.reload();p.wait_for_timeout(900)
        H=p.evaluate(HOME)
        ok(H['order'][:4]==['heading','pet','quick','tasks'],f'{W}: the home settings survive a reload {H["order"]}')
        ok(p.evaluate("(()=>{const v=JSON.parse(localStorage.getItem('pawdays-home-show:'+b11Scope()));return v.show.quick===true&&v.show.pins===false&&v.order[0]==='quick'})()"),f'{W}: saved per account scope in pawdays-home-show')
        p.evaluate("handleAction('homeLayout')");p.wait_for_timeout(300);p.locator('.modal [data-pd-act=homeReset]').click();p.wait_for_timeout(300)
        H=p.evaluate(HOME)
        ok(H['order'][:6]==['pins','notes','visit','heading','pet','tasks'] and 'quick' not in H['order'],f'{W}: reset brings back the three sections {H["order"]}')
        ok(p.locator('.modal [data-pd-home-show=quick]').is_checked()==False and p.locator('.modal').count()==1,f'{W}: the settings sheet stays open and shows the reset')
        p.evaluate('close()')
        # C: every weight entry opens the same sheet
        p.locator('#pd-fab').click();p.wait_for_timeout(300);p.locator('.modal [data-pd-act=quickWeight]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal form[data-form=quickWeight]').count()==1 and p.locator('.modal .pd-wtools [data-action]').count()==3,f'{W}: 記一筆 → 體重 has the weight tools row')
        p.evaluate("close();meta.tab='health';render()");p.wait_for_timeout(400)
        p.locator('#screen [data-action=r17Hold]').first.click();p.wait_for_timeout(300)
        wt=p.evaluate("[...document.querySelectorAll('.modal .pd-wtools [data-action]')].map(b=>b.dataset.action)")
        ok(p.locator('.modal form[data-form=quickWeight]').count()==1 and wt==['r17Hold','r17Target','weightAxis'],f'{W}: health 體重工具 opens the same weight sheet; tools 抱著秤量／目標／圖表界線 {wt}')
        ok(p.evaluate("(()=>{const r=[...document.querySelectorAll('.modal .pd-wtools .button')].map(b=>b.getBoundingClientRect());return r.every(x=>x.height>=44)&&document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1})()"),f'{W}: tool buttons are 44px and fit')
        p.locator('.modal [name=weight_value]').fill('4.4');p.locator('.modal .pd-wtools [data-action=r17Target]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal [name=weight_value]').input_value()=='4.4',f'{W}: a typed weight is never dropped by opening a tool')
        p.locator('.modal [name=weight_value]').fill('');p.locator('.modal .pd-wtools [data-action=r17Target]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal form[data-form=quickWeight]').count()==0 and p.locator('.modal').count()==1,f'{W}: 目標體重 opens from the weight sheet')
        p.evaluate("close();handleAction('quickWeight')");p.wait_for_timeout(300);p.locator('.modal .pd-wtools [data-action=r17Hold]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal form[data-form=quickWeight]').count()==0 and p.locator('.modal [data-r17-sheet]').count()==1,f'{W}: 抱著秤量 opens from the weight sheet')
        p.evaluate("close();handleAction('quickWeight')");p.wait_for_timeout(300);p.locator('.modal .pd-wtools [data-action=weightAxis]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal form[data-form=quickWeight]').count()==0 and p.locator('.modal').count()==1,f'{W}: 圖表界線 opens from the weight sheet')
        p.evaluate("close();meta.tab='home';render()");p.wait_for_timeout(300)
        # 11/24 D: five tabs, merged 回憶·活動 with side memory, 設定 holds the account screen, moved actions stay reachable
        p.evaluate("close();meta.tab='home';render()");p.wait_for_timeout(300)
        vis=p.evaluate("[...document.querySelectorAll('.tabbar>button')].filter(b=>b.offsetParent).map(b=>b.innerText.replace(/\\s+/g,''))")
        ok(len(vis)==5 and vis[0].endswith('首頁') and vis[1].endswith('健康') and vis[2].endswith('回憶·活動') and vis[3].endswith('基金') and vis[4].endswith('設定'),f'{W}: five tabs 首頁／健康／回憶·活動／基金／設定 {vis}')
        ok(p.locator('.topbar #account-btn').count()==0 and p.locator('.tabbar>#account-btn').count()==1,f'{W}: no account button in the header; 設定 lives in the tab bar')
        ok(p.evaluate("(()=>{const t=document.querySelector('.tabbar');return t.scrollWidth<=t.clientWidth+1&&[...t.children].filter(b=>b.offsetParent).every(b=>b.getBoundingClientRect().height>=44&&b.getBoundingClientRect().right<=innerWidth+1)})()"),f'{W}: tab bar fits without overflow')
        for legacy in ['walk','diary','gallery','calendar']:
            p.evaluate(f"meta.tab='{legacy}';render()");p.wait_for_timeout(200)
            ok(p.locator('.tabbar>[data-tab=diary]').get_attribute('aria-current')=='page' and p.locator('.tabbar [aria-current=page]').count()==1,f'{W}: legacy tab {legacy} lights the merged tab')
        p.evaluate("meta.tab='walk';render()");p.wait_for_timeout(200)
        ok(p.locator('#screen [data-pd-side=walk]').get_attribute('aria-pressed')=='true' and p.locator('#screen [data-pd-side=diary]').get_attribute('aria-pressed')=='false',f'{W}: the 回憶｜活動 switch shows the active side')
        p.locator('.tabbar [data-tab=home]').click();p.locator('.tabbar [data-tab=diary]').click();p.wait_for_timeout(200)
        ok(p.evaluate('meta.tab')=='walk',f'{W}: the merged tab remembers the 活動 side')
        p.locator('#screen [data-pd-side=diary]').click();p.locator('.tabbar [data-tab=home]').click();p.locator('.tabbar [data-tab=diary]').click();p.wait_for_timeout(200)
        ok(p.evaluate('meta.tab')=='diary',f'{W}: the merged tab remembers the 回憶 side')
        ok(p.locator('#screen .heading [data-action=recordSearch]').count()==1,f'{W}: search is a header magnifier')
        more=p.eval_on_selector_all('#screen details[data-pd-more] [data-action]','e=>e.map(x=>x.dataset.action)')
        ok(all(a in more for a in ['r17Miles','r17OnDay','r17Recap']),f'{W}: 回憶 更多工具 holds the moved tiles {more}')
        ok(p.locator('#screen [data-action=r17Moods],#screen [data-action=r18Notes]').count()==0,f'{W}: 心情月曆／記事本 left the 回憶 tiles')
        pd_nav(p,'walk');more=p.eval_on_selector_all('#screen details[data-pd-more] [data-action]','e=>e.map(x=>x.dataset.action)')
        ok(all(a in more for a in ['r17Tricks','r17Trip','r18Pals']) and 'r18Timer' not in more,f'{W}: 活動 更多工具 holds 訓練／出門／玩伴 {more}')
        ok(p.locator('#screen [data-pd-stats] .insight-panel').count()==1 and p.locator('#screen [data-pd-stats] [data-action=activityPeriod]').count()==1,f'{W}: 活動統計 is one card with 期間統計')
        pd_nav(p,'calendar');p.locator('#screen [data-pd-cal-moods] [data-action=r17Moods]').click();p.wait_for_timeout(250)
        ok(p.locator('.modal').count()==1,f'{W}: 心情月曆 opens from 月曆');p.evaluate('close()')
        pd_nav(p,'health');ok(p.locator('#screen [data-r18-panel] [data-action=r17Breath] ~ [data-action=r18Timer]').count()==1,f'{W}: 照護計時 sits next to 呼吸與計時')
        p.locator('.tabbar [data-tab=home]').click();p.locator('#screen [data-pd-notes] [data-action=r18Notes]').click();p.wait_for_timeout(250)
        ok(p.locator('.modal').count()==1,f'{W}: 記事本 opens from the home 備忘 row');p.evaluate('close()')
        p.locator('.tabbar>#account-btn').click();p.wait_for_timeout(250)
        ok(p.locator('.tabbar>#account-btn').get_attribute('aria-current')=='page',f'{W}: 設定 is the current tab while open')
        ok(p.locator('.modal [data-pd-anniv]').count()==1 and p.locator('.modal [data-pd-set-notes][data-action=r18Notes]').count()==1,f'{W}: 設定 holds 紀念日 and 記事本')
        ok(p.evaluate("document.querySelector('.modal').scrollWidth<=document.querySelector('.modal').clientWidth+1"),f'{W}: 設定 fits the width')
        p.evaluate("close();meta.tab='home';render()");p.wait_for_timeout(200)
        # F／#13／#16：口語文案、前往補填、選填標示、欄位旁錯誤
        src=open('app.js',encoding='utf-8').read()
        ok(not any(x in src for x in ['不能自動複製','需要站長核准資料庫更新','尚未設定 Supabase。請先閱讀','本機試用照片存於此瀏覽器的 IndexedDB','尚未填寫晶片、常去醫院']),f'{W}: stiff or internal notices are rewritten')
        p.evaluate("(()=>{const x=currentPet();x.profile_details={...(x.profile_details||{}),emergency:{}};handleAction('emergencySheet')})()");p.wait_for_timeout(300)
        ok('走失或急診時更快派上用場' in p.locator('.modal .card-note').first.inner_text(),f'{W}: empty emergency note is colloquial')
        p.locator('.modal [data-pd-fill=emergency]').click();p.wait_for_timeout(900)
        ok(p.evaluate('document.activeElement?.name')=='em_chip',f'{W}: 前往補填 lands on the 晶片 field')
        ok(p.locator('.modal form[data-form=petEdit] .pd-opt').count()>=1 and p.evaluate("[...document.querySelectorAll('.modal form[data-form=petEdit] label')].every(l=>(l.textContent.match(/可略過|可留空|可留白/g)||[]).length<=1)"),f'{W}: optional fields are marked once')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('addMedication')");p.wait_for_timeout(300)
        p.locator('.modal form button[type=submit]').last.click();p.wait_for_timeout(400)
        fe=p.evaluate("(()=>{const i=document.querySelector('.modal form [name=name]');const e=document.getElementById((i.getAttribute('aria-describedby')||'').split(' ').pop());return e&&!e.hidden?[e.className,e.textContent]:null})()")
        ok(bool(fe) and fe[0]=='pd-ferr' and '藥物名稱' in fe[1],f'{W}: the error sits next to the field {fe}')
        p.locator('.modal form [name=name]').fill('維他命');p.wait_for_timeout(150)
        ok(p.evaluate("document.querySelector('.modal .pd-ferr').hidden"),f'{W}: the field error clears once fixed')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());(()=>{const x=currentPet();meta.state.health_records=meta.state.health_records.filter(r=>!(r.pet_id===x.id&&r.kind==='weight'));meta.state.health_records.push({id:'aaaaaaaa-0000-4000-8000-0000000000aa',pet_id:x.id,kind:'weight',occurred_on:localDate(),note:'體重',weight_kg:4.6,created_at:new Date().toISOString()});meta.tab='health';render()})()");p.wait_for_timeout(500)
        one=p.evaluate("(()=>{const t=document.querySelector('#screen section.weight-trend');const v=t.querySelector('svg.weight-svg');return [getComputedStyle(v).display,t.innerText.includes('再記 1 筆'),t.querySelectorAll('details').length]})()")
        ok(one[0]=='none' and one[1] and one[2]>=1,f'{W}: one weight shows a hint, not a lone dot {one}')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());meta.tab='home';render()");p.wait_for_timeout(200)
        # 第 2 輪第 1 批：#12 健康小工具分層、#18 異常快記、#19 帶入上次、#21 交接卡分享、#22 活動後順手記錄
        p.evaluate("close()");p.wait_for_timeout(200);pd_nav(p,'health');vis=p.eval_on_selector_all('#screen [data-r18-panel] .cl-tools>button','e=>e.filter(b=>b.offsetParent).map(b=>b.dataset.action)')
        ok(sorted(vis)==sorted(['r17Hold','r17Contacts','r17Breath']),f'{W}: 健康小工具 shows its 3 most-used tools {vis}')
        t=p.locator('#screen [data-pd-tier=health]');ok(t.get_attribute('aria-expanded')=='false' and '更多工具' in t.inner_text(),f'{W}: the rest fold behind 更多工具')
        t.click();p.wait_for_timeout(150);n=p.eval_on_selector_all('#screen [data-r18-panel] .cl-tools>button','e=>e.filter(b=>b.offsetParent).length')
        ok(n>=6 and t.get_attribute('aria-expanded')=='true',f'{W}: 更多工具 shows every tool ({n})');t.click();p.wait_for_timeout(100)
        p.evaluate("pdAct('abnormal')");p.wait_for_timeout(250)
        ok(p.locator('.modal [data-pd-act=abnPick]').count()>=6 and '不做判斷' in p.locator('.modal').inner_text(),f'{W}: 異常快記 lists what happened, record only')
        before=p.evaluate("meta.state.health_observations.length")
        p.locator('.modal [data-pd-act=abnPick][data-pd-id=liquid]').click();p.wait_for_timeout(350)
        ok(p.evaluate("document.querySelector('.modal input[name=st_stool][value=liquid]')?.checked===true"),f'{W}: 拉肚子 opens the record with 水狀 ticked')
        ok(p.evaluate("meta.state.health_observations.length")==before,f'{W}: nothing is saved until the owner taps 儲存')
        p.locator('.modal [data-batch-submit]').last.click();p.wait_for_timeout(500)
        ok(p.evaluate("meta.state.health_observations.length")==before+1,f'{W}: saving records the stool observation')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());(()=>{const x=currentPet();meta.state.care_routines=meta.state.care_routines||[];meta.state.care_routines.push({id:'dddddddd-0000-4000-8000-000000000001',pet_id:x.id,kind:'deworm',title:'體內驅蟲（假）',repeat_every:3,repeat_unit:'month',repeat_times:1,anchor:'fixed',reminder_time:'21:30:00',next_due_on:localDate(),created_at:'2026-11-01T00:00:00Z'});handleAction('addRoutine','deworm')})()");p.wait_for_timeout(300)
        p.locator('.modal [data-action=routinePreset][data-id=deworm]').click()
        p.locator('.modal [data-pd-last=routine]').click();p.wait_for_timeout(150)
        rv=p.evaluate("['title','repeat_every','repeat_unit','anchor','reminder_time','next_due_on'].map(n=>document.querySelector('.modal form[data-form=routine]').elements[n].value)")
        ok(rv[:5]==['體內驅蟲（假）','3','month','fixed','21:30'] and rv[5]==p.evaluate('localDate()'),f'{W}: 帶入上次 copies the cycle, not the date {rv}')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('addMedication')");p.wait_for_timeout(300)
        if p.evaluate("(meta.state.medications||[]).some(m=>m.pet_id===currentPet().id)"):
            rc=p.locator('.modal [data-recent-for=name] [data-recent-value]')
            ok(not (rc.count() and p.locator('.modal [data-pd-last=med]:not([hidden])').count()),f'{W}: the medicine sheet shows one row of earlier medicines, not two')
            (rc.first if rc.count() else p.locator('.modal [data-pd-act=medLast]').first).click();p.wait_for_timeout(250)
            ok(p.evaluate("document.querySelector('.modal [name=name]').value.length>0 && document.querySelector('.modal [name=start_on]').value===localDate()"),f'{W}: a medicine used before fills the name and times, the start date stays today')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('careHandoff')");p.wait_for_timeout(300)
        ok(p.locator('.modal [data-action=shareCareText]').count()==1 and p.locator('.modal [data-action=copyCareHandoff]').count()==1,f'{W}: 照護交接卡 can be shared and copied')
        p.evaluate("close()");p.wait_for_timeout(200);pd_nav(p,'walk')
        if p.evaluate("!walkSessionOpen()&&!readWalkDraft()"):
            n0=p.evaluate("meta.state.walk_sessions.length");p.locator('#screen [data-action=walkToggle]').first.click();p.wait_for_timeout(1400)
            p.locator('#screen [data-action=walkSave]').first.click();p.wait_for_timeout(700)
            ok(p.evaluate("meta.state.walk_sessions.length")==n0+1,f'{W}: the walk was saved')
            ok(p.locator('#screen [data-pd-walk-obs]').count()==1,f'{W}: after saving, a strip offers 便便／尿尿')
            o0=p.evaluate("meta.state.health_observations.length");p.locator('#screen [data-pd-walk-obs] [data-pd-act=walkObs]').click();p.wait_for_timeout(300)
            ok(p.locator('.modal form[data-form=observationBatch]').count()==1 and p.evaluate("meta.state.health_observations.length")==o0,f'{W}: it opens the record sheet without saving anything')
            ok(p.locator('#screen [data-pd-walk-obs]').count()==0,f'{W}: the strip goes away once used')
        # round 2 batch 2
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());(()=>{const x=currentPet(),t=Date.now();meta.state.health_observations.push({id:'eeeeeeee-0000-4000-8000-000000000001',pet_id:x.id,kind:'stool',status:'normal',occurred_at:new Date(t-3*3600e3).toISOString(),occurred_on:localDate(),utc_offset_minutes:-new Date().getTimezoneOffset(),created_at:new Date().toISOString()},{id:'eeeeeeee-0000-4000-8000-000000000002',pet_id:x.id,kind:'vomit',status:'happened',occurred_at:new Date(t-3600e3).toISOString(),occurred_on:localDate(),utc_offset_minutes:-new Date().getTimezoneOffset(),created_at:new Date().toISOString()})})();meta.tab='health';render()");p.wait_for_timeout(300)
        st=p.evaluate("document.querySelector('#screen .observation-group.elimination [data-pd-since]')?.textContent||''")
        ok('便便' in st and '前' in st,f'{W}: 排泄 shows how long since the last 便便 ({st})')
        ok(p.locator('#screen>.heading [data-pd-hsearch][data-action=recordSearch]').count()==1,f'{W}: 健康 has a search button in its heading')
        hs=p.evaluate("(()=>{const h=document.querySelector('#screen>.heading');const k=[...h.children].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());let o=0;for(let i=0;i<k.length;i++)for(let j=i+1;j<k.length;j++){const a=k[i],b=k[j];if(a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1)o++}return {o,w:h.scrollWidth<=h.clientWidth+1}})()")
        ok(hs['o']==0 and hs['w'],f'{W}: heading items do not overlap or overflow {hs}')
        vt=p.evaluate("(()=>{const t=[...document.querySelectorAll('#screen [data-action=vetSummary]')].find(e=>e.offsetParent);return t?t.getBoundingClientRect().top+scrollY:9999})()")
        ok(vt<700,f'{W}: 看診準備包 sits near the top of 健康 ({int(vt)})')
        p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(500)
        if p.locator('.modal [data-pd-vdiff] input').count():
            t0=p.evaluate("document.getElementById('care-handoff-text').value")
            p.locator('.modal [data-pd-vdiff] input').check();p.wait_for_timeout(150)
            t1=p.evaluate("document.getElementById('care-handoff-text').value")
            ok('和平常不同的觀察' in t1 and '嘔吐' in t1,f'{W}: 只列和平常不同 lists the vomit with its time')
            p.locator('.modal [data-pd-vdiff] input').uncheck();p.wait_for_timeout(150)
            ok(p.evaluate("document.getElementById('care-handoff-text').value")==t0,f'{W}: unticking restores the full summary')
        else: ok(False,f'{W}: 只列和平常不同 toggle exists')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());(()=>{const x=currentPet();meta.state.care_routines.push({id:'dddddddd-0000-4000-8000-000000000002',pet_id:x.id,kind:'bath',title:'洗澡（假）',repeat_every:1,repeat_unit:'month',repeat_times:1,anchor:'fixed',next_due_on:localDate(),last_done_on:localDate(),created_at:'2026-11-01T00:00:00Z'});handleAction('editRoutine','dddddddd-0000-4000-8000-000000000002')})()");p.wait_for_timeout(300)
        p.evaluate("document.querySelector('.modal label.reminder-toggle').closest('details').open=true");p.wait_for_timeout(100)
        sw=p.evaluate("document.querySelector('.modal label.reminder-toggle [data-pd-sw]')?.textContent")
        p.locator('.modal label.reminder-toggle').click();p.wait_for_timeout(100)
        sw2=p.evaluate("document.querySelector('.modal label.reminder-toggle [data-pd-sw]')?.textContent")
        ok(sw=='提醒中' and sw2=='已暫停',f'{W}: the pause switch says 提醒中／已暫停 like the routine list ({sw}->{sw2})')
        p.locator('.modal label.reminder-toggle').click();p.wait_for_timeout(100)
        np_=p.evaluate("meta.state.pets.filter(x=>!isMemorialPet(x)).length")
        if np_>1:
            ok(p.locator('.modal [data-pd-copy]').count()==1,f'{W}: 編輯例行照護 offers 複製到其他毛孩')
            p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove())");p.evaluate("pdAct('routineCopy','dddddddd-0000-4000-8000-000000000002')");p.wait_for_timeout(300)
            go=p.locator('.modal [data-pd-act=routineCopyGo]')
            ok(go.is_disabled() and '完成紀錄不會複製' in p.locator('.modal').inner_text(),f'{W}: copy shows a preview and waits for a pick')
            n0=p.evaluate("meta.state.care_routines.length");p.locator('.modal input[name=pd_pet]:not([disabled])').first.check();p.wait_for_timeout(100)
            ok('1' in go.inner_text(),f'{W}: the button counts the picks')
            go.click();p.wait_for_timeout(600)
            cp=p.evaluate("meta.state.care_routines.slice(-1)[0]")
            ok(p.evaluate("meta.state.care_routines.length")==n0+1 and cp['title']=='洗澡（假）' and not cp.get('completion_log') and not cp.get('last_done_on') and cp['pet_id']!=p.evaluate('currentPet().id'),f'{W}: one copy for the other pet, without completions')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('account')");p.wait_for_timeout(300)
        ok(p.locator('.modal [data-pd-set-search][data-action=recordSearch]').count()==1,f'{W}: 設定 has 搜尋所有紀錄')
        # A heading with a lifted link may start further down, only as far as needed to keep that link 8px below the button above.
        # How far depends on the font's line height, so it differs between machines (18px on GitHub's runner, 16px elsewhere).
        gp=p.evaluate("""[...document.querySelectorAll('.modal>[data-settings-group]')].slice(1).map(e=>{const l=e.nextElementSibling?.querySelector('.pd-lift>.mini-link'),b=e.previousElementSibling;
          return [parseFloat(getComputedStyle(e).marginTop),l&&b?l.getBoundingClientRect().top-b.getBoundingClientRect().bottom:null]})""")
        ok(len(gp)>=4 and all(abs(m-16)<0.5 or (m>16 and g is not None and 7.5<=g<9.5) for m,g in gp),f'{W}: settings groups start 16px apart, or just enough to keep a lifted link 8px clear {gp}')
        small=p.evaluate("[...document.querySelectorAll('.modal button,.modal [role=button],.modal label.reminder-toggle')].filter(e=>e.offsetParent&&!e.closest('.smallprint,details:not([open])')).filter(e=>{const r=e.getBoundingClientRect();return r.height<43.5}).map(e=>e.textContent.trim().slice(0,12))")
        ok(not small,f'{W}: settings controls are at least 44px tall {small}')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('appearance')");p.wait_for_timeout(300)
        ni=p.locator('.modal input[type=number]')
        if ni.count():
            v0=ni.first.input_value();ni.first.focus();p.keyboard.press('e');p.keyboard.press('+')
            ok(ni.first.input_value()==v0,f'{W}: number fields ignore e and +')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('observationGroup','elimination')");p.wait_for_timeout(300)
        ok(p.locator('.modal input[name=event_time]').count()<=1,f'{W}: the observation sheet has a single time field')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());handleAction('addMedication')");p.wait_for_timeout(300)
        req=p.evaluate("[...document.querySelectorAll('.modal form [required]')].map(e=>e.name)")
        ok('name' in req,f'{W}: 用藥名稱 is marked required {req}')
        ov=p.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('.modal .time-row input')].every(i=>i.scrollWidth<=i.clientWidth+2)")
        ok(ov,f'{W}: medicine time fields are not clipped')
        # 27: switching pets resets per-pet strips
        if p.evaluate("meta.state.pets.length")>1:
            p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());const o=meta.state.pets.find(x=>x.id!==currentPet().id);changePet?changePet(o.id):(meta.petId=o.id);meta.tab='health';render()");p.wait_for_timeout(300)
            st2=p.evaluate("document.querySelector('#screen .observation-group.elimination [data-pd-since]')?.textContent||''")
            ok(st2!=st or st2=='',f'{W}: 排泄 time follows the selected pet ({st2})')
            ok(p.locator('#screen [data-pd-walk-obs]').count()==0,f'{W}: the walk strip does not follow to another pet')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());meta.tab='home';render()");p.wait_for_timeout(200)
        # Round 3 batch 1 (11/27): keyboard, 320 light/dark, 多隻一起記, vet pack vomit detail, timer after reload
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));meta.tab='home';render()");p.wait_for_timeout(200)
        p.locator('#pd-fab').focus();p.keyboard.press('Enter');p.wait_for_timeout(300)
        ok(p.evaluate("!!document.activeElement.closest('.modal')"),f'{W}: Enter on ＋記一筆 opens the sheet and moves focus into it')
        for _ in range(25): p.keyboard.press('Tab')
        ok(p.evaluate("!!document.activeElement.closest('.modal')"),f'{W}: Tab stays inside the open sheet')
        ok(p.locator('.modal [data-pd-act=groupLog]').count()==0,f'{W}: 多隻一起記 is hidden without a group')
        p.keyboard.press('Escape');p.wait_for_timeout(300)
        ok(p.locator('.modal').count()==0 and p.evaluate("document.activeElement?.id")=='pd-fab',f'{W}: Esc closes the sheet and returns focus to ＋記一筆')
        for th in ('light','dark'):
            p.evaluate(f"document.documentElement.dataset.theme='{th}'")
            for t in ('home','health','diary','fund'):
                p.evaluate(f"meta.tab='{t}';render()");p.wait_for_timeout(150)
                bad=p.evaluate("""()=>{const o=document.documentElement.scrollWidth>innerWidth+1;const one=[...document.querySelectorAll('#screen button,#screen label,#screen h2,#screen h3')].filter(e=>e.offsetParent&&/^[\\u4e00-\\u9fff]{3,}$/.test(e.textContent.trim())).filter(e=>{const r=e.getBoundingClientRect();const lh=parseFloat(getComputedStyle(e).lineHeight)||20;return r.height>lh*2.6&&r.width<lh*1.6}).map(e=>e.textContent.trim());return o||one.length?{o,one:one.slice(0,3)}:null}""")
                ok(not bad,f'{W}/{th}/{t}: no sideways scroll or one-character-per-line labels {bad}')
        p.evaluate("delete document.documentElement.dataset.theme;applyAppearance?.()")
        if p.evaluate("meta.mode==='guest'&&meta.state.pets.filter(x=>!isMemorialPet(x)).length>=2"):
            p.evaluate("const ps=meta.state.pets.filter(x=>!isMemorialPet(x)).slice(0,2);if(!ps.some(x=>x.id===currentPet().id))meta.petId=ps[0].id;savePetGroups({groups:[{id:'g-fake-1',name:'假家族',members:ps.map(x=>x.id)}],batches:[]});meta.tab='home';render()");p.wait_for_timeout(200)
            p.evaluate("pdAct('fab')");p.wait_for_timeout(300)
            gl=p.locator('.modal [data-pd-act=groupLog]')
            ok(gl.count()==1 and '假家族' in gl.inner_text() and '2 隻' in gl.inner_text(),f'{W}: ＋記一筆 offers 多隻一起記 for the group')
            n0=p.evaluate("JSON.stringify(meta.state).length");gl.click();p.wait_for_timeout(400)
            ok('一起記錄' in p.locator('.modal').last.inner_text() and p.evaluate("JSON.stringify(meta.state).length")==n0,f'{W}: 多隻一起記 opens the group sheet without writing')
            p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));savePetGroups({groups:[],batches:[]})")
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));meta.tab='health';render();handleAction('observationGroup','vomit')");p.wait_for_timeout(400)
        p.evaluate("""()=>{const f=[...document.querySelectorAll('.modal')].pop().querySelector('form');f.querySelector('[name=st_vomit][value=happened]').click()}""");p.wait_for_timeout(150)
        p.evaluate("""()=>{const m=[...document.querySelectorAll('.modal')].pop();const f=m.querySelector('form');f.elements.cnt_vomit.value='2';const s=f.elements.vomit_appearance_vomit;if(s&&s.options)s.value=[...s.options].find(x=>/黃水/.test(x.text))?.value||s.value;
         [...m.querySelectorAll('button')].find(b=>/^儲存/.test(b.textContent.trim()))?.click()}""");p.wait_for_timeout(1000)
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));handleAction('vetSummary')");p.wait_for_timeout(600)
        vt=p.evaluate("(()=>{const m=[...document.querySelectorAll('.modal')].pop();return (m?.querySelector('textarea')?.value||'')+'\\n'+(m?.innerText||'')})()")
        ok('黃水' in vt and '2 次' in vt,f'{W}: 看診準備包 carries the vomit look and count')
        # Round 3 batch 2 (11/28): labels, choice errors, vet pack announcement, group hints, 320 layout
        CLR="document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'))"
        p.evaluate(CLR+";meta.tab='health';render();handleAction('vetSummary')");p.wait_for_timeout(500)
        ta=p.evaluate("(()=>{const t=document.querySelector('#care-handoff-text');if(!t)return null;const c=getComputedStyle(t);return [c.fontSize,parseFloat(c.lineHeight)/parseFloat(c.fontSize)]})()")
        ok(ta and ta[0]=='16px' and ta[1]>=1.5,f'{W}: 看診準備包 text is 16px with roomy lines {ta}')
        if p.locator('.modal [data-pd-vdiff] input').count():
            p.locator('.modal [data-pd-vdiff] input').check();p.wait_for_timeout(200)
            lv=p.evaluate("document.querySelector('.modal [data-pd-vdiff-live]')?.textContent||''")
            ok('和平常不同' in lv and p.evaluate("document.querySelector('.modal [data-pd-vdiff-live]').getAttribute('role')")=='status',f'{W}: 只列和平常不同 is announced ({lv})')
            p.locator('.modal [data-pd-vdiff] input').uncheck();p.wait_for_timeout(200)
            ok('全部' in p.evaluate("document.querySelector('.modal [data-pd-vdiff-live]').textContent"),f'{W}: turning it off is announced too')
        p.evaluate(CLR+";handleAction('observationGroup','vomit')");p.wait_for_timeout(400)
        p.evaluate("[...document.querySelectorAll('.modal')].pop().querySelector('[name=st_vomit][value=happened]')?.click()");p.wait_for_timeout(150)
        lab=p.evaluate("(()=>{const m=[...document.querySelectorAll('.modal')].pop();return [...m.querySelectorAll('.batch-more select,.batch-more input')].filter(e=>e.type!=='hidden').map(e=>[e.name,(e.labels||[]).length])})()")
        ok(lab and all(n>=1 for _,n in lab),f'{W}: every 嘔吐 detail field has a tappable label {lab}')
        hl=p.evaluate("(()=>{const m=[...document.querySelectorAll('.modal')].pop();const t=m.querySelector('.batch-detail-links>.pd-bdl-t'),bs=[...m.querySelectorAll('.batch-detail-links>button')];if(!t)return null;return [t.getBoundingClientRect().width>=t.parentElement.clientWidth-2,bs.every(b=>b.getBoundingClientRect().top>t.getBoundingClientRect().bottom-1)]})()")
        ok(hl is None or all(hl),f'{W}: the 單項詳細欄位 note spans the row and its buttons sit below {hl}')
        p.evaluate(CLR);fab=p.evaluate("(pdAct('fab'),[...document.querySelectorAll('.modal [data-pd-act] small')].map(s=>[Math.round(s.getBoundingClientRect().height/(parseFloat(getComputedStyle(s).lineHeight)||16)),s.scrollWidth>s.clientWidth+1]))")
        ok(fab and all(l<=2 and not c for l,c in fab),f'{W}: ＋記一筆 notes fit in two lines without clipping {fab}')
        if p.evaluate("meta.mode==='guest'&&meta.state.pets.filter(x=>!isMemorialPet(x)).length<2"):
            cur=p.evaluate("currentPet().id");p.evaluate(CLR+";handleAction('addPet')");p.wait_for_timeout(300);p.locator('.modal [name=name]').fill('假資料阿黃')
            p.locator('.modal form[data-form=pet] button[type=submit]').click();p.wait_for_timeout(500);p.evaluate(f"meta.currentPet='{cur}';render()")
        if p.evaluate("meta.mode==='guest'&&meta.state.pets.filter(x=>!isMemorialPet(x)).length>=2"):
            p.evaluate(CLR+";const ps=meta.state.pets.filter(x=>!isMemorialPet(x));savePetGroups({groups:[{id:'g-r3a',name:'假家族',members:ps.slice(0,2).map(x=>x.id)},{id:'g-r3b',name:'只有一隻的假群組',members:[ps[0].id]}],batches:[]});handleAction('pets')");p.wait_for_timeout(500)
            gh=p.evaluate("[...document.querySelectorAll('.modal [data-pet-group]')].map(c=>[c.dataset.petGroup,c.querySelector('[data-pd-group-hint]')?.textContent||'',c.querySelector('[data-action=petGroupRecord]')?.getAttribute('aria-describedby')||'',c.scrollWidth<=c.clientWidth+1])")
            d=dict((k,(t,a,f)) for k,t,a,f in gh)
            ok(d.get('g-r3b',('',''))[0].startswith('還差 1 隻') and d['g-r3b'][1],f'{W}: a one-pet group says why 一起記錄 is greyed out {gh}')
            ok(d.get('g-r3a',('x',))[0]=='' and all(f for _,_,_,f in gh),f'{W}: full groups have no hint and group rows do not overflow')
            p.evaluate(CLR+";meta.groupObsKind='vomit';handleAction('petGroupObs','g-r3a')");p.wait_for_timeout(400)
            n0=p.evaluate("JSON.stringify(meta.state).length")
            p.evaluate("[...document.querySelectorAll('.modal')].pop().querySelector('form').requestSubmit()");p.wait_for_timeout(300)
            ge=p.evaluate("(()=>{const m=[...document.querySelectorAll('.modal')].pop();const e=m.querySelector('.pd-ferr[data-pd-err-for=status]');return e&&!e.hidden?[e.textContent,e.previousElementSibling?.tagName]:null})()")
            ok(ge and ge[0].startswith('請先選一項') and ge[1]=='FIELDSET' and p.evaluate("JSON.stringify(meta.state).length")==n0,f'{W}: an empty group choice is explained under its own group and nothing is saved {ge}')
            p.evaluate("[...document.querySelectorAll('.modal')].pop().querySelector('[name=status]').click()");p.wait_for_timeout(150)
            ok(p.evaluate("[...document.querySelectorAll('.modal')].pop().querySelector('.pd-ferr[data-pd-err-for=status]').hidden"),f'{W}: picking a choice clears its message')
            # Round 3 batch 3 #27: a group record makes one row per pet with the same content, and each can be removed on its own
            p.evaluate("window.__r3b3=new Set(meta.state.health_observations.map(r=>r.id))")
            p.evaluate("[...document.querySelectorAll('.modal')].pop().querySelector('form').requestSubmit()");p.wait_for_timeout(900)
            gr=p.evaluate(f"(()=>{{const ids=JSON.parse(localStorage.getItem(PET_GROUP_KEY)).groups.find(g=>g.id==='g-r3a').members;return meta.state.health_observations.filter(r=>ids.includes(r.pet_id)&&r.kind==='vomit'&&!window.__r3b3.has(r.id)).map(r=>[r.id,r.pet_id,r.status,r.occurred_at])}})()")
            ok(len(gr)==2 and gr[0][1]!=gr[1][1] and gr[0][2:]==gr[1][2:],f'{W}: 一起記錄 saves one identical row for each pet {gr}')
            if len(gr)==2:
                p.evaluate(CLR+f";meta.currentPet='{gr[0][1]}';render();handleAction('editObservation','{gr[0][0]}')");p.wait_for_timeout(400)
                p.evaluate(f"handleAction('observationDelete','{gr[0][0]}')");p.wait_for_timeout(300)
                p.evaluate("document.querySelector('.modal form[data-form=observationDelete]').requestSubmit()");p.wait_for_timeout(700)
                # 撤回 is a soft withdrawal (withdrawn_at), not deleted_at; only the chosen pet's copy is withdrawn
                left=p.evaluate(f"[!!meta.state.health_observations.find(r=>r.id==='{gr[0][0]}'&&!r.withdrawn_at&&!r.deleted_at),!!meta.state.health_observations.find(r=>r.id==='{gr[1][0]}'&&!r.withdrawn_at&&!r.deleted_at)]")
                ok(left==[False,True],f'{W}: removing one pet\'s copy leaves the other pet\'s row {left}')
                wd=p.evaluate(f"[!!meta.state.health_observations.find(r=>r.id==='{gr[0][0]}')?.withdrawn_at,meta.state.health_observations.find(r=>r.id==='{gr[1][0]}')?.withdrawn_at??null]")
                ok(wd==[True,None],f'{W}: only the removed copy is marked withdrawn and stays restorable {wd}')
                # the other pet still shows its copy on its own health page; restore and a reload keep both rows right
                p.evaluate(CLR+f";meta.currentPet='{gr[1][1]}';meta.tab='health';render()");p.wait_for_timeout(400)
                ok(p.locator(f'#screen [data-action=editObservation][data-id="{gr[1][0]}"]').count()>=1,f'{W}: the other pet still lists its copy on its health page')
                p.evaluate(CLR+f";meta.currentPet='{gr[0][1]}';render();handleAction('observationRestore','{gr[0][0]}')");p.wait_for_timeout(700)
                both=lambda:p.evaluate(f"['{gr[0][0]}','{gr[1][0]}'].map(id=>{{const r=meta.state.health_observations.find(x=>x.id===id);return !!r&&!r.withdrawn_at&&!r.deleted_at}})")
                ok(both()==[True,True],f'{W}: restoring the withdrawn copy brings it back; the other copy is unchanged {both()}')
                p.reload();p.wait_for_selector('#screen');p.wait_for_timeout(500)
                ok(both()==[True,True],f'{W}: both copies are still active after reopening the app {both()}')
                p.evaluate(CLR+f";meta.currentPet='{cur}';render()")
            p.evaluate(CLR+";savePetGroups({groups:[],batches:[]})")
            # Round 3 batch 3 #18／#22: 清耳朵 template fills the form only; a new routine can also be set up for other pets after a preview
            p.evaluate(CLR+";handleAction('addRoutine')");p.wait_for_timeout(500)
            ok(p.evaluate("(()=>{const m=document.querySelector('.modal');return !!m.querySelector('[data-pd-rmulti] input[name=pd_rmulti]')&&m._initial===modalDraftSnapshot(m)})()"),f'{W}: 也幫其他毛孩建立 is offered and the sheet still counts as untouched')
            n0=p.evaluate("meta.state.care_routines.length")
            p.locator('.modal [data-pd-act=earPreset]').click();p.wait_for_timeout(200)
            ef=p.evaluate("(()=>{const f=document.querySelector('.modal form[data-form=routine]');return [f.elements.kind.value,f.elements.title.value,f.elements.repeat_every.value,f.elements.repeat_unit.value]})()")
            ok(ef==['custom','清耳朵','1','week'] and p.evaluate("meta.state.care_routines.length")==n0,f'{W}: 清耳朵 only fills the form {ef}')
            p.locator('.modal input[name=pd_rmulti]').first.check()
            p.locator('.modal form[data-form=routine] button[type=submit]').first.click();p.wait_for_timeout(1200)
            cp=p.evaluate("(()=>{const f=document.querySelector('.modal form[data-form=pdRoutineCopy]');return f?[f.querySelectorAll('input[name=pd_pet]:checked').length,f.querySelector('[data-pd-act=routineCopyGo]').disabled]:null})()")
            ok(cp==[1,False] and p.evaluate("meta.state.care_routines.length")==n0+1,f'{W}: after saving, the copy preview opens with the chosen pet ticked and nothing extra created yet {cp}')
            p.locator('.modal [data-pd-act=routineCopyGo]').click();p.wait_for_timeout(800)
            ok(p.evaluate("meta.state.care_routines.filter(r=>r.title==='清耳朵').map(r=>r.pet_id)").__len__()==2,f'{W}: 清耳朵 now exists for both pets')
            p.evaluate(CLR+";for(const r of meta.state.care_routines.filter(r=>r.title==='清耳朵'))meta.state.care_routines.splice(meta.state.care_routines.indexOf(r),1);saveGuest();render()")
        p.evaluate(CLR+";meta.tab='health';render()");p.wait_for_timeout(300)
        sm=p.evaluate("[...document.querySelectorAll('#screen summary.pd-more-sum')].filter(s=>s.offsetParent).map(s=>{const r=s.getBoundingClientRect(),c=getComputedStyle(s);return [c.alignItems,Math.round(r.height)]})")
        ok(all(a=='center' and h>=44 for a,h in sm),f'{W}: 更多 fold titles are 44px and vertically centred {sm}')
        p.evaluate(CLR+";document.getElementById('account-btn')?.click()")
        p.wait_for_timeout(300)
        gs=p.evaluate("[...document.querySelectorAll('.modal [data-settings-group]')].map(g=>getComputedStyle(g).marginBottom)")
        ok(all(x=='8px' for x in gs),f'{W}: settings group titles use the 8px rhythm {gs}')
        p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));meta.tab='home';render()");p.wait_for_timeout(200)
        # Round 3 batch 3 #19: the vet pack already sums up appetite (和平常不同的天數) and weight change (最新…｜比…); lock it in
        p.evaluate(CLR+";const pid=currentPet().id,t=localDate();meta.state.health_observations.push({id:'r3b3-ap',pet_id:pid,kind:'appetite',status:'left',occurred_on:t,occurred_at:new Date().toISOString(),utc_offset_minutes:-new Date().getTimezoneOffset(),created_at:new Date().toISOString()});meta.state.health_records.push({id:'r3b3-w1',pet_id:pid,record_type:'weight',title:'體重',weight_kg:4.2,occurred_on:addDays(t,-3),created_at:new Date().toISOString()},{id:'r3b3-w2',pet_id:pid,record_type:'weight',title:'體重',weight_kg:4.0,occurred_on:t,created_at:new Date().toISOString()});saveGuest();meta.tab='health';render();handleAction('vetSummary')");p.wait_for_timeout(500)
        pk=p.evaluate("document.querySelector('#care-handoff-text')?.value||''").split('\n')
        ap=[l for l in pk if l.startswith('和平常不同的天數：') and '食慾' in l];wl=[l for l in pk if l.startswith('最新 ') and '｜比 ' in l]
        ok(len(ap)==1 and len(wl)==1,f'{W}: vet pack sums up appetite days that differed and the weight change {ap} {wl}')
        p.evaluate(CLR+";meta.state.health_observations=meta.state.health_observations.filter(r=>r.id!=='r3b3-ap');meta.state.health_records=meta.state.health_records.filter(r=>!String(r.id).startsWith('r3b3-'));saveGuest();render()")
        # pricing (owner 11/28): Free / Subscription, no lifetime plan, nothing for sale yet
        p.evaluate(CLR+";handleAction('premium')");p.wait_for_timeout(300)
        pr=p.evaluate("document.querySelector('.modal')?.innerText||''")
        ok('免費版' in pr and '訂閱版（月費／年費）' in pr and '未開放付費' in pr and '終身' not in pr and '490' not in pr,f'{W}: plan sheet says 免費版／訂閱版 with no lifetime price')
        # 訂閱前端 (owner 11/28): 我的方案 sheet, 邀請好友, archived pet is view-only; billing switch off, nothing for sale
        pl=p.evaluate("(()=>{const m=document.querySelector('.modal');return {now:m.querySelector('[data-pd-plan-now]')?.innerText||'',rows:[...m.querySelectorAll('[data-pd-plan-table] tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ')),soon:!!m.querySelector('[data-pd-plan-soon]'),rules:m.querySelectorAll('[data-pd-plan-rules] li').length,w:document.documentElement.scrollWidth,bill:PD_BILLING_ON,ent:pdEntitlement()}})()")
        ok('免費版' in pl['now'] and pl['soon'] and pl['rules']==8 and not pl['bill'] and pl['ent']['plan']=='free' and pl['ent']['petLimit']==2 and pl['w']<=W,f'{W}: 我的方案 shows 免費版, the coming-soon note and 8 downgrade rules {pl["now"]} {pl["rules"]}')
        ok(any('2 隻' in r and '10 隻' in r for r in pl['rows']) and any('100 張' in r for r in pl['rows']) and any('每隻最多 5 位' in r for r in pl['rows']),f'{W}: plan table compares 2/10 pets, 100 photos, 5 family {pl["rows"]}')
        pz=p.evaluate("(()=>{const m=document.querySelector('.modal');return {price:m.querySelector('[data-pd-plan-price]')?.innerText||'',head:m.querySelector('[data-pd-plan-table] thead')?.innerText||'',txt:m.textContent}})()")
        ok('月費 NT$110' in pz['price'] and 'NT$1,100' in pz['price'] and '年繳省 NT$220' in pz['price'] and '第一次訂閱多送 1 個月' in pz['price'] and 'NT$110' in pz['head'] and 'NT$1,100' in pz['head'] and '金額未定' not in pz['txt'] and '取消後可以用到這期結束' in pz['txt'] and '折價券一次只能用一張' in pz['txt'],f'{W}: 我的方案 shows NT$110 / NT$1,100, first-sub bonus month, cancel and coupon rules {pz["price"]}')
        ok(any('30 份' in r and '分開算' in r for r in pl['rows']) and any('5 GB' in r for r in pl['rows']),f'{W}: plan table lists 30 documents counted apart and 5 GB {pl["rows"]}')
        fp=p.evaluate("(()=>{const d=document.querySelector('.modal [data-pd-plan-family]');if(!d)return null;const closed=!d.open;d.open=true;const r={closed,price:d.querySelector('[data-pd-plan-family-price]')?.innerText||'',n:d.querySelectorAll('li').length,txt:d.innerText,buy:d.querySelectorAll('button,a,input').length,w:document.documentElement.scrollWidth};d.open=false;return r})()")
        ok(fp and fp['closed'] and 'NT$180' in fp['price'] and 'NT$1,890' in fp['price'] and fp['n']==9 and '最多 5 個帳號' in fp['txt'] and '10 GB' in fp['txt'] and '目前不能購買' in fp['txt'] and fp['buy']==0 and fp['w']<=W,f'{W}: 我的方案 has a collapsed 家庭方案（規劃中） with NT$180 / NT$1,890, 9 rules and nothing to buy {fp}')
        p.locator('.modal [data-pd-act=invite]').click();p.wait_for_timeout(300)
        iv=p.evaluate("(()=>{const m=document.querySelector('.modal');return {code:m.querySelector('[data-pd-invite-code]')?.innerText||'',n:m.querySelectorAll('[data-pd-invite-tiers] tbody tr').length,cnt:m.querySelector('[data-pd-invite-count]')?.innerText||'',copy:m.querySelector('[data-pd-invite-code] button')?.disabled,txt:m.innerText}})()")
        ok('上線後才能產生邀請碼' in iv['code'] and iv['copy'] and iv['n']==5 and '0 位' in iv['cnt'] and '需要驗證 Email' in iv['txt'] and '記錄 3 天' in iv['txt'] and '手機' not in iv['txt'] and '不能一起用' in iv['txt'],f'{W}: 邀請好友 shows the placeholder code, 5 reward tiers and the Email / 3-day rule {iv["code"]} {iv["n"]}')
        p.evaluate(CLR+";currentPet().archived_at=new Date().toISOString();meta.tab='home';render()");p.wait_for_timeout(400)
        ar=p.evaluate("(()=>{const n=document.querySelector('#screen>[data-pd-archived-note]'),f=document.getElementById('pd-fab');return {note:n?.innerText||'',top:n?[...n.parentElement.children].indexOf(n)<=1:false,fab:f?getComputedStyle(f).display:'none'}})()")
        p.evaluate("handleAction('addDiary')");p.wait_for_timeout(300)
        ok('已封存・只能看與匯出' in ar['note'] and ar['top'] and ar['fab']=='none' and not p.evaluate("!!document.querySelector('.modal form[data-form]')"),f'{W}: an archived pet says 已封存・只能看與匯出, hides ＋記一筆 and blocks adding {ar}')
        p.evaluate(CLR+";delete currentPet().archived_at;render()");p.wait_for_timeout(300)
        ok(not p.evaluate("!!document.querySelector('#screen>[data-pd-archived-note]')||document.documentElement.hasAttribute('data-pd-archived')"),f'{W}: the archived note goes away when the pet is active again')
        # Round 4 batch 4: cloud writes the server rejects are kept on this phone and offered back next time (guest mode never stores)
        p.evaluate(CLR+";meta.tab='home';render();handleAction('addDiary')");p.wait_for_timeout(400)
        ud=p.evaluate("""(()=>{const f=document.querySelector('.modal form[data-form]');if(!f)return null;const t=f.querySelector('textarea,input[type=text]');t.value='離線時寫的日記';
          const g=pdKeepUnsaved(f);const mode=meta.mode;meta.mode='cloud';const kept=pdKeepUnsaved(f);const d=pdReadUnsaved(f);t.value='';delete f.dataset.pdUnsavedSeen;pdOfferUnsaved(f);
          const note=f.querySelector('[data-pd-unsaved]');note?.querySelector('[data-pd-unsaved=fill]')?.click();const filled=t.value;pdDropUnsaved(f);const gone=!pdReadUnsaved(f);meta.mode=mode;
          return {g,kept,has:!!d,note:!!note,filled,gone,login:PD_UNSAVED_SKIP.test('login')}})()""")
        ok(ud and ud['g'] is False and ud['kept'] and ud['has'] and ud['note'] and ud['filled']=='離線時寫的日記' and ud['gone'] and ud['login'],f'{W}: rejected cloud input is kept on the phone, offered back with 填回, cleared after; guest mode stores nothing {ud}')
        p.evaluate(CLR)
        # Round 4 batch 1 (A): keyboard keeps 儲存 visible, weight chart labels + tap value, empty photo wall in one line, dark chart contrast, sheet fits 320x568
        p.evaluate(CLR+";meta.tab='home';render();handleAction('addDiary')");p.wait_for_timeout(400)
        p.set_viewport_size({'width':W,'height':400});p.wait_for_timeout(200)
        p.locator('.modal form textarea, .modal form input[type=text]').first.focus();p.wait_for_timeout(300)
        kb=p.evaluate("(()=>{const b=document.querySelector('.modal [data-pd-kb-save]'),m=document.querySelector('.modal');if(!b)return null;const r=b.getBoundingClientRect(),mr=m.getBoundingClientRect();return {on:document.documentElement.hasAttribute('data-pd-kb'),bottom:r.bottom,top:r.top,mb:Math.min(mr.bottom,innerHeight)}})()")
        ok(kb and kb['on'] and kb['top']>=0 and kb['bottom']<=kb['mb']+1,f'{W}: with the keyboard open, the form save button stays in view {kb}')
        p.evaluate("document.activeElement?.blur()");p.set_viewport_size({'width':W,'height':844});p.wait_for_timeout(300)
        ok(not p.evaluate("document.documentElement.hasAttribute('data-pd-kb')||!!document.querySelector('[data-pd-kb-save]')"),f'{W}: closing the keyboard puts the save button back')
        p.evaluate(CLR+";const pid=currentPet().id,t=localDate();[3,2,1,0].forEach((d,i)=>meta.state.health_records.push({id:'r4w'+i,pet_id:pid,record_type:'weight',title:'體重',weight_kg:4+i*0.2,occurred_on:addDays(t,-d*5),created_at:new Date().toISOString()}));meta.weightRange='all';saveGuest();meta.tab='health';render()");p.wait_for_timeout(500)
        wt=p.evaluate("(()=>{const s=document.querySelector('#screen svg.weight-svg');if(!s)return null;s.scrollIntoView();const ts=[...s.querySelectorAll('text')].map(x=>x.getBoundingClientRect());let ov=false;for(let i=0;i<ts.length;i++)for(let j=i+1;j<ts.length;j++){const a=ts[i],b=ts[j];if(a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom)ov=true}return {ov,min:Math.min(...ts.map(r=>r.height))}})()")
        ok(wt and not wt['ov'] and wt['min']>=9,f'{W}: weight chart labels are readable and never overlap {wt}')
        p.evaluate("(()=>{const s=document.querySelector('#screen svg.weight-svg'),d=[...s.querySelectorAll('circle.weight-dot')].at(-1).getBoundingClientRect();s.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:d.left+d.width/2,clientY:d.top+d.height/2}))})()");p.wait_for_timeout(200)
        wp=p.evaluate("document.querySelector('#screen [data-pd-wpick]')?.textContent||''")
        ok(localdate_ok(p,wp),f'{W}: tapping the chart shows that point\'s date and weight ({wp})')
        p.evaluate("document.documentElement.dataset.theme='dark'");p.wait_for_timeout(100)
        cr=p.evaluate(CONTRAST+"(document.querySelector('#screen svg.weight-svg text'),document.querySelector('#screen svg.weight-svg').closest('.panel'))")
        ok(cr>=4.5,f'{W}: weight chart labels keep 4.5:1 in dark mode ({cr})')
        p.evaluate("delete document.documentElement.dataset.theme;applyAppearance?.();meta.state.health_records=meta.state.health_records.filter(r=>!String(r.id).startsWith('r4w'));saveGuest()")
        if not p.evaluate("galleryAssets().length"):
            p.evaluate(CLR+";meta.tab='gallery';render()");p.wait_for_timeout(300)
            ge=p.evaluate("(()=>{const e=[...document.querySelectorAll('#screen .empty')].find(x=>x.textContent.includes('還沒有照片'));if(!e)return null;const b=e.querySelector('button');return {h:e.getBoundingClientRect().height,btn:!!b}})()")
            ok(ge and ge['h']<=(130 if W<360 else 90),f'{W}: an empty photo wall is a short note with its button, not a tall box {ge}')
        p.evaluate(CLR+";meta.tab='home';render()");p.wait_for_timeout(200)
        if W==320:
            p.set_viewport_size({'width':320,'height':568});p.evaluate(CLR+";handleAction('addDiary')");p.wait_for_timeout(400)
            sh=p.evaluate("(()=>{const m=document.querySelector('.modal'),h=m.querySelector('.modal-top'),r=m.getBoundingClientRect();return {top:r.top,bottom:r.bottom,ih:innerHeight,head:h?h.getBoundingClientRect().top>=0:false,scroll:m.scrollHeight>m.clientHeight?getComputedStyle(m).overflowY:'fits'}})()")
            ok(sh['top']>=0 and sh['bottom']<=sh['ih']+1 and sh['head'] and sh['scroll'] in('auto','scroll','fits'),f'320x568: a sheet fits on screen with its title visible and scrolls inside {sh}')
            p.set_viewport_size({'width':320,'height':844});p.evaluate(CLR+";meta.tab='home';render()");p.wait_for_timeout(200)
        # 綁定登入方式 (owner 11/28): guest explains, cloud lists Email/Google, Apple only behind its flag; unlink needs 2+ methods and a confirm (auth mocked, no real OAuth)
        p.evaluate(CLR+";window.PAWDAYS_AUTH_APPLE=false;handleAction('account')");p.wait_for_timeout(400)
        lg=p.evaluate("[document.querySelector('.modal [data-pd-link-guest]')?.textContent||'',!!document.querySelector('.modal [data-pd-act=appleSignin]')]")
        ok(lg[0]=='登入雲端帳號後才能綁定' and not lg[1],f'{W}: local trial says 登入雲端帳號後才能綁定 and shows no Apple sign-in {lg}')
        p.evaluate(CLR+";window.PAWDAYS_AUTH_APPLE=true;handleAction('account')");p.wait_for_timeout(400)
        ok(p.locator('.modal [data-pd-act=appleSignin]').count()==1 and p.locator('.modal [data-pd-act=appleSignin]').inner_text()=='用 Apple 登入',f'{W}: 用 Apple 登入 appears on the sign-in sheet only with the flag on')
        p.evaluate(CLR+""";window.PAWDAYS_AUTH_APPLE=false;window._pdSaved={mode:meta.mode,user:meta.user,client:meta.client,nav:mcNavigateGoogle};window._pdCalls=[];window._pdIds=[{provider:'email',id:'i-e'}];
 meta.client={auth:{getUserIdentities:async()=>({data:{identities:window._pdIds},error:null}),linkIdentity:async o=>{_pdCalls.push('link:'+o.provider);return {data:{url:'https://example.test/auth'},error:null}},
  unlinkIdentity:async i=>{_pdCalls.push('unlink:'+i.provider);window._pdIds=window._pdIds.filter(x=>x.provider!==i.provider);return {error:null}},signInWithOAuth:async o=>({data:{url:'https://example.test/x'},error:null})}};
 mcNavigateGoogle=u=>_pdCalls.push('nav:'+u);meta.mode='cloud';meta.user={id:'u-fake',email:'fake@example.test'};handleAction('account')""");p.wait_for_timeout(600)
        rows=p.evaluate("[...document.querySelectorAll('.modal [data-pd-link-row]')].map(r=>[r.dataset.pdLinkRow,!!r.querySelector('.pd-ok'),!!r.querySelector('[data-pd-act=linkAuth],[data-action=mcLinkGoogle]'),!!r.querySelector('[data-pd-act=unlinkAuth]')])")
        ok(rows==[['email',True,False,False],['google',False,True,False]],f'{W}: one method linked → Email 已綁定 (no 解除), Google can be linked, Apple hidden {rows}')
        p.locator('.modal [data-pd-link-row=google] [data-action=mcLinkGoogle]').click();p.wait_for_timeout(300)
        ok(p.evaluate("_pdCalls")==['link:google','nav:https://example.test/auth'],f'{W}: 綁定 Google calls linkIdentity and opens the returned https link')
        p.evaluate(CLR+";_pdIds.push({provider:'google',id:'i-g'});window.PAWDAYS_AUTH_APPLE=true;handleAction('account')");p.wait_for_timeout(600)
        rows=p.evaluate("[...document.querySelectorAll('.modal [data-pd-link-row]')].map(r=>[r.dataset.pdLinkRow,!!r.querySelector('.pd-ok'),!!r.querySelector('[data-pd-act=linkAuth],[data-action=mcLinkGoogle]'),!!r.querySelector('[data-pd-act=unlinkAuth]')])")
        ok(rows==[['email',True,False,True],['google',True,False,True],['apple',False,True,False]],f'{W}: two methods → both can be unlinked; Apple shows with its flag {rows}')
        ok(p.evaluate("[...document.querySelectorAll('.modal [data-pd-link-row] .button')].every(b=>b.getBoundingClientRect().height>=44)") and p.evaluate("document.documentElement.scrollWidth")<=W,f'{W}: link buttons are 44px and nothing scrolls sideways')
        p.once('dialog',lambda d:d.dismiss());p.locator('.modal [data-pd-act=unlinkAuth][data-pd-id=google]').click();p.wait_for_timeout(300)
        ok('unlink:google' not in p.evaluate("_pdCalls"),f'{W}: cancelling the confirm keeps Google linked')
        p.once('dialog',lambda d:d.accept());p.locator('.modal [data-pd-act=unlinkAuth][data-pd-id=google]').click();p.wait_for_timeout(600)
        rows=p.evaluate("[...document.querySelectorAll('.modal [data-pd-link-row]')].map(r=>[r.dataset.pdLinkRow,!!r.querySelector('.pd-ok'),!!r.querySelector('[data-pd-act=unlinkAuth]')])")
        ok('unlink:google' in p.evaluate("_pdCalls") and rows[0]==['email',True,False],f'{W}: confirming unlinks Google and Email (the last one) can no longer be removed {rows}')
        p.evaluate(CLR+";meta.mode=_pdSaved.mode;meta.user=_pdSaved.user;meta.client=_pdSaved.client;mcNavigateGoogle=_pdSaved.nav;window.PAWDAYS_AUTH_APPLE=false;render()");p.wait_for_timeout(300)
        p.evaluate(CLR+";meta.tab='home';render()");p.wait_for_timeout(200)
        # ---- Round 4 batch 3 (11/28): A5 home notes collapse, A3/#18/#27 timeline filter, A4 settings alignment, #12 sync time, #13 login line
        p.evaluate("""(()=>{document.getElementById('overlay').innerHTML='';meta.modal=null;document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));const pet=currentPet(),d=r17Read();r17PetData(d,pet).pins=[];r17Save(d);
          meta.state.health_records=meta.state.health_records.filter(r=>!r.next_visit_at);saveGuest();meta.tab='home';render();document.getElementById('screen').scrollTop=0})()""");p.wait_for_timeout(500)
        ns=p.evaluate("""(()=>{const s=document.getElementById('screen'),row=s.querySelector(':scope>[data-pd-notes]'),b=row?.querySelector('[data-action=r18Notes]'),sw=s.querySelector(':scope>.heading>.pet-switch'),h2=s.querySelector(':scope>.heading h2');if(!b||!sw)return null;
          const r=b.getBoundingClientRect(),w=sw.getBoundingClientRect(),t=h2.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)?.closest('[data-action]')?.dataset.action;
          return {solo:row.classList.contains('pd-notes-solo'),rowH:Math.round(row.getBoundingClientRect().height),size:[Math.round(r.width),Math.round(r.height)],mid:Math.abs((r.top+r.bottom)/2-(w.top+w.bottom)/2)<3,clear:r.right<=w.left-4&&r.left>=t.right-1,hit,name:b.getAttribute('aria-label')||''}})()""")
        ok(ns and ns['solo'] and ns['rowH']==0 and ns['size']==[44,44] and ns['mid'] and ns['clear'] and ns['hit']=='r18Notes' and '記事本' in ns['name'],f'{W}: no pins or visit → 記事本與備忘 is a 44px round button on the greeting row, not a row of its own {ns}')
        p.locator('#screen [data-pd-notes] [data-action=r18Notes]').click();p.wait_for_timeout(300)
        ok(p.locator('.modal').count()==1,f'{W}: the round 記事本 button still opens 記事本與備忘')
        p.evaluate("""(()=>{document.getElementById('overlay').innerHTML='';meta.modal=null;document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));const pet=currentPet(),n=(k,d,note,w)=>({id:crypto.randomUUID(),pet_id:pet.id,kind:k,occurred_on:d,note,weight_kg:w||null,created_at:new Date().toISOString()});
          meta.state.health_records.push(n('visit','2026-11-01','假就醫R4'),n('vaccine','2026-10-01','假疫苗R4'),n('test','2026-09-01','假檢查R4'));saveGuest();PD_HK={pet:'',kind:'all'};meta.tab='health';render()})()""");p.wait_for_timeout(500)
        TL="""(()=>{const h=[...document.querySelectorAll('#screen .section-row')].find(r=>/醫療時間軸/.test(r.textContent));const w=h?.nextElementSibling;if(!w?.matches('[data-pd-hk]'))return null;
          const bs=[...w.querySelectorAll('button')],tops=new Set(bs.map(b=>Math.round(b.getBoundingClientRect().top)));let n=w.nextElementSibling,rows=[];while(n&&!n.matches('.section-row,section,[data-pd-group]')){if(n.matches('.entry'))rows.push(n.querySelector('strong')?.textContent||'');n=n.nextElementSibling}
          return {chips:bs.map(b=>b.dataset.pdId+':'+b.getAttribute('aria-pressed')),oneRow:tops.size===1,minH:Math.min(...bs.map(b=>b.getBoundingClientRect().height)),scroll:document.documentElement.scrollWidth,rows}})()"""
        tl=p.evaluate(TL)
        ok(tl and tl['chips'][0]=='all:true' and {'visit:false','vaccine:false','test:false'}<=set(tl['chips']) and tl['oneRow'] and tl['minH']>=44 and tl['scroll']<=W,f'{W}: 醫療時間軸 has one sideways row of type chips, 44px, no page scroll {tl}')
        p.evaluate("document.querySelector('#screen [data-pd-hk]').scrollIntoView({block:'center'})");p.wait_for_timeout(200)
        p.locator('#screen [data-pd-hk] [data-pd-id=vaccine]').click();p.wait_for_timeout(400)
        tl=p.evaluate(TL)
        ok(tl and 'vaccine:true' in tl['chips'] and tl['rows'] and all(r.startswith('疫苗') for r in tl['rows']) and p.evaluate("document.activeElement?.dataset?.pdId")=='vaccine',f'{W}: 疫苗 shows only vaccine records and keeps focus on the chip {tl}')
        p.evaluate("PD_HK.pet='another-pet';render()");p.wait_for_timeout(300)
        ok(p.evaluate(TL)['chips'][0]=='all:true',f'{W}: switching pet resets the filter to 全部 (#27)')
        p.evaluate("handleAction('account')");p.wait_for_timeout(600)
        st=p.evaluate("""(()=>{const m=document.querySelector('.modal'),bs=[...m.querySelectorAll('button.button.wide.outline,button.button.wide.secondary')].filter(b=>b.offsetParent&&!b.closest('[data-pd-link]'));
          const lefts=new Set(bs.map(b=>{const i=b.querySelector('.pd-ic');return i?Math.round(i.getBoundingClientRect().left-b.getBoundingClientRect().left):-1}));
          const lk=m.querySelector('[data-action=anniversaryToggle]'),hd=m.querySelector('h3[data-pd-anniv-head]');const a=lk?.getBoundingClientRect(),h=hd?.getBoundingClientRect();
          return {lefts:[...lefts],n:bs.length,lift:!!a&&!!h&&Math.abs((a.top+a.bottom)/2-(h.top+h.bottom)/2)<6&&a.left>h.left,hit:a?document.elementFromPoint(a.left+a.width/2,a.top+a.height/2)?.closest('[data-action]')?.dataset.action:null,
            why:m.querySelector('[data-pd-login-why]')?.textContent||'',scroll:document.documentElement.scrollWidth}})()""")
        ok(st['n']>=8 and st['lefts']==[st['lefts'][0]] and st['lefts'][0]>0,f'{W}: every settings row has its icon in the same column {st}')
        ok(st['lift'] and st['hit']=='anniversaryToggle',f'{W}: 隱藏倒數 sits on the 紀念日與記事本 title line and still works {st}')
        ok('本機試用不用帳號' in st['why'] and st['scroll']<=W,f'{W}: the sign-in area says what the local trial and sign-in mean in one line {st}')
        sy=p.evaluate("""(()=>{const keep={mode:meta.mode,user:meta.user,s:PD_SYNC};meta.mode='cloud';meta.user={id:'u-r4'};PD_SYNC={uid:'u-r4',at:Date.now(),err:''};const a=pdSyncText();PD_SYNC.err='network';const b=pdSyncText();PD_SYNC={uid:'other',at:Date.now(),err:''};const c=pdSyncText();meta.mode=keep.mode;meta.user=keep.user;PD_SYNC=keep.s;return [a,b,c,pdSyncText()]})()""")
        ok(sy[0].startswith('最後同步：今天 ') and '上次讀取沒有成功' in sy[1] and '重新讀取' in sy[1] and sy[2]=='' and sy[3]=='',f'{W}: cloud shows 最後同步 time, a failed refresh says so with a retry hint, and another account sees nothing {sy}')
        # ---- Round 5 batch 1 (11/28): #14 one delete-confirm pattern, #25 tab × width × theme matrix
        CLR5="document.getElementById('overlay').innerHTML='';meta.modal=null;document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'))"
        hid=p.evaluate(CLR5+";(()=>{const h=meta.state.health_records.find(r=>r.pet_id===currentPet().id&&r.note==='假就醫R4');return h.id})()")
        ARM="""(()=>{const b=document.querySelector('.modal [data-action=recordDelete]');if(!b)return null;const cs=getComputedStyle(b),r=b.getBoundingClientRect();
          return {armed:b.classList.contains('pd-armed'),confirm:b.dataset.confirm||'',text:b.textContent.trim(),label:b.getAttribute('aria-label')||'',live:document.getElementById('pd-live')?.textContent||'',
            h:Math.round(r.height),inside:r.left>=0&&r.right<=innerWidth,bw:cs.borderTopWidth,scroll:document.documentElement.scrollWidth}})()"""
        for th in ('light','dark'):
            p.evaluate(CLR5+f";document.documentElement.dataset.theme='{th}';handleAction('editHealth','{hid}')");p.wait_for_timeout(400)
            a0=p.evaluate(ARM)
            p.locator('.modal [data-action=recordDelete]').click();p.wait_for_timeout(300)
            a1=p.evaluate(ARM)
            ok(a0 and not a0['armed'] and a1['armed'] and a1['confirm']=='1' and '再按一次確認刪除' in a1['text'] and a1['label']==a1['text'] and '再按一次就會刪除' in a1['live'] and a1['h']>=44 and a1['inside'] and a1['bw']=='2px' and a1['scroll']<=W,f'{W} {th}: first tap arms the delete — danger outline, label says tap again, screen reader hears it {a1}')
            cr=p.evaluate("(()=>{const b=document.querySelector('.modal [data-action=recordDelete]'),cs=getComputedStyle(b),n=c=>c.match(/[\\d.]+/g).slice(0,3).map(Number),L=c=>{const v=n(c).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},a=L(cs.color),z=L(cs.backgroundColor);return Math.round((Math.max(a,z)+.05)/(Math.min(a,z)+.05)*100)/100})()")
            ok(cr>=4.5,f'{W} {th}: armed delete text contrast {cr} ≥ 4.5')
            p.locator('.modal [name=note]').click();p.wait_for_timeout(200)
            a2=p.evaluate(ARM)
            ok(not a2['armed'] and a2['confirm']=='' and a2['text']==a0['text'] and a2['label']==a0['label'] and '取消' in a2['live'],f'{W} {th}: tapping elsewhere cancels and restores the button {a2}')
        p.locator('.modal [data-action=recordDelete]').click();p.wait_for_timeout(200);p.keyboard.press('Escape');p.wait_for_timeout(200)
        a3=p.evaluate(ARM)
        ok(a3 and not a3['armed'] and a3['confirm']=='',f'{W}: Esc cancels an armed delete and keeps the sheet open {a3}')
        p.locator('.modal [data-action=recordDelete]').click();p.wait_for_timeout(5400)
        a4=p.evaluate(ARM)
        ok(a4 and not a4['armed'] and a4['confirm']=='' and a4['text']==a0['text'] and '自動取消' in a4['live'],f'{W}: an armed delete cancels by itself after 5 s {a4}')
        n0=p.evaluate("meta.state.health_records.length")
        p.locator('.modal [data-action=recordDelete]').click();p.wait_for_timeout(200);p.locator('.modal [data-action=recordDelete]').click();p.wait_for_timeout(600)
        ok(p.evaluate("meta.state.health_records.length")==n0-1 and not p.evaluate(f"meta.state.health_records.some(r=>r.id==='{hid}')"),f'{W}: two quick taps still delete the record')
        p.evaluate("document.documentElement.removeAttribute('data-theme')")
        # ---- Round 5 batch 2 (11/28): #14 focus after delete, #3 delete wording, #7 danger variables, #5 anniversary title at 320, #6 keyboard save, #20 今天先略過
        p.wait_for_timeout(100)
        fo=p.evaluate("(()=>{const a=document.activeElement;return {id:a?.id||'',tag:a?.tagName||'',body:a===document.body}})()")
        ok(not fo['body'] and fo['id']=='pd-page-h1',f'{W}: after a confirmed delete, focus moves to the page title instead of being lost {fo}')
        tw=p.evaluate("(()=>{const out=[];for(const m of ['日記已刪除，可在 30 秒內復原','照片已刪除','錄音已刪除；開場設定尚未更新'])out.push((toast(m),document.getElementById('toast').textContent));return out})()")
        ok(all(x.startswith('已刪除') for x in tw) and '已刪除日記' in tw[0] and '已刪除照片' in tw[1] and '已刪除錄音' in tw[2],f'{W}: delete messages all start with 已刪除 {tw}')
        dv=p.evaluate("""(()=>{const r=document.documentElement,o=r.dataset.theme,g=()=>['--pd-danger-bg','--pd-danger-fg','--pd-danger-line'].map(k=>getComputedStyle(r).getPropertyValue(k).trim());r.dataset.theme='light';const L=g();r.dataset.theme='dark';const D=g();o==null?r.removeAttribute('data-theme'):r.dataset.theme=o;return {L,D}})()""")
        ok(dv['L']==['#fbe3da','#8a3f2f','#9a503f'] and dv['D']==['#5b302a','#ffd2bb','#ffb59a'],f'{W}: danger colours live in shared variables, light and dark {dv}')
        if W==320:
            p.evaluate(CLR5+";handleAction('account')");p.wait_for_timeout(600)
            an=p.evaluate("""(()=>{const h=document.querySelector('.modal h3[data-pd-anniv-head]'),l=document.querySelector('.modal [data-action=anniversaryToggle]');if(!h||!l)return null;h.scrollIntoView({block:'center'});const a=h.getBoundingClientRect(),b=l.getBoundingClientRect(),lh=parseFloat(getComputedStyle(h).lineHeight)||a.height;
              return {lines:Math.round(a.height/lh),mid:Math.abs((a.top+a.bottom)/2-(b.top+b.bottom)/2),overlap:(()=>{const g=document.createRange();g.selectNodeContents(h);return g.getBoundingClientRect().right>b.left+1})(),lh:Math.round(b.height),scroll:document.documentElement.scrollWidth}})()""")
            ok(an and an['lines']<=1 and an['mid']<=6 and not an['overlap'] and an['lh']>=44 and an['scroll']<=W,f'320: 紀念日與記事本 stays on one line with 隱藏倒數 centred beside it {an}')
        for act in ('addDiary','quickWeight','addHealth','addRoutine','addMedication'):
            p.evaluate(CLR5+f";meta.tab='home';render();handleAction('{act}')");p.wait_for_timeout(400)
            p.set_viewport_size({'width':W,'height':400});p.wait_for_timeout(200)
            p.locator('.modal form input[type=text], .modal form textarea, .modal form input[type=number], .modal form input:not([type])').first.focus();p.wait_for_timeout(300)
            kv=p.evaluate("""(()=>{const m=document.querySelector('.modal');const b=m.querySelector('[data-pd-kb-save]')||[...m.querySelectorAll('.sheet-savebar button[type=submit],.med-save-actions button[type=submit],.sticky-save button[type=submit],.sheet-savebar button:not([type=button])')].find(x=>x.offsetParent);if(!b)return null;const r=b.getBoundingClientRect();return {t:b.textContent.trim().slice(0,12),top:Math.round(r.top),bottom:Math.round(r.bottom),ih:innerHeight,h:Math.round(r.height)}})()""")
            ok(kv and kv['top']>=0 and kv['bottom']<=kv['ih']+1 and kv['h']>=44,f'{W} {act}: with the keyboard up, the save button is still on screen {kv}')
            p.evaluate("document.activeElement?.blur()");p.set_viewport_size({'width':W,'height':844});p.wait_for_timeout(200)
        RID='dddddddd-0000-4000-8000-0000000000aa'
        p.evaluate(CLR5+";(()=>{const x=currentPet();meta.state.care_routines=meta.state.care_routines||[];if(!meta.state.care_routines.some(r=>r.id==='"+RID+"'))meta.state.care_routines.push({id:'"+RID+"',pet_id:x.id,kind:'custom',title:'刷牙（假）',repeat_every:1,repeat_unit:'day',repeat_times:1,anchor:'fixed',reminder_time:'00:01:00',next_due_on:localDate(),created_at:'2026-11-01T00:00:00Z'});saveGuest();meta.tab='home';render();handleAction('todayTasks')})()");p.wait_for_timeout(500)
        SK="(()=>{const e=document.querySelector('.modal [data-task-id^=\"routine:"+RID+"\"]');if(!e)return null;const b=e.querySelector('[data-action=pdRoutineSkip]'),r=b?.getBoundingClientRect();return {st:e.classList.contains('skipped'),txt:e.innerText,b:b&&b.textContent.trim(),pressed:b?.getAttribute('aria-pressed'),h:r&&Math.round(r.height),inside:r&&r.right<=innerWidth,focus:document.activeElement?.dataset?.action||'',routine:JSON.stringify(routineRows().find(r=>r.id==='"+RID+"')),live:document.getElementById('pd-live')?.textContent||'',scroll:document.documentElement.scrollWidth}})()"
        s0=p.evaluate(SK)
        ok(s0 and not s0['st'] and s0['b']=='今天先略過' and s0['pressed']=='false' and s0['h']>=44 and s0['inside'] and s0['scroll']<=W,f'{W}: a due care routine offers 今天先略過 {s0}')
        p.locator('.modal [data-action=pdRoutineSkip][data-id="'+RID+'"]').click();p.wait_for_timeout(500)
        s1=p.evaluate(SK)
        ok(s1['st'] and '已略過' in s1['txt'] and s1['b']=='取消略過' and s1['pressed']=='true' and s1['focus']=='pdRoutineSkip' and s1['routine']==s0['routine'] and '日期不變' in s1['live'],f'{W}: 今天先略過 marks it skipped on this phone only and leaves the routine untouched {s1}')
        hs=p.evaluate(CLR5+";meta.tab='home';render();(()=>{const b=document.querySelector('#screen [data-task-id^=\"routine:"+RID+"\"] [data-action=pdRoutineSkip]');return b?b.textContent.trim():''})()")
        ok(hs in ('','取消略過'),f'{W}: the home list agrees it was skipped ({hs})')
        p.evaluate("handleAction('todayTasks')");p.wait_for_timeout(400)
        p.locator('.modal [data-action=pdRoutineSkip][data-id="'+RID+'"]').click();p.wait_for_timeout(500)
        s2=p.evaluate(SK)
        ok(not s2['st'] and s2['b']=='今天先略過' and s2['routine']==s0['routine'],f'{W}: 取消略過 brings it back {s2}')
        p.evaluate(CLR5+";meta.state.care_routines=meta.state.care_routines.filter(r=>r.id!=='"+RID+"');saveGuest();render()")
        # ---- Round 5 batch 3 (11/28): #4 supplies two-step delete, #17 5-second undo (local trial), #15 plain cloud delete errors, #22 lead days, #21 補登 prefill, #19 other pets line, #8 big text
        p.evaluate(CLR5+";meta.tab='home';render()");p.wait_for_timeout(200)
        p.evaluate("""(()=>{const x=currentPet(),t=localDate();x.profile_details={...(x.profile_details||{}),supplies:[...((x.profile_details||{}).supplies||[]).filter(s=>s.id!=='r5b3-sup'),{id:'r5b3-sup',name:'假資料乾飼料',kind:'food',opened_on:t,days:30,history:[]}]};saveGuest();handleAction('supplyDelete','r5b3-sup')})()""");p.wait_for_timeout(500)
        dlg=[]
        def _dlg(d): dlg.append(d.message);d.dismiss()
        p.on('dialog',_dlg)
        ok(p.evaluate("!!document.querySelector('.modal form[data-form=supply]')"),f'{W}: the old supply delete call opens the edit sheet (no system confirm)')
        sel='.modal [data-action=r21SupDel][data-id="r5b3-sup"]'
        p.locator(sel).click();p.wait_for_timeout(250)
        sa=p.evaluate("(()=>{const b=document.querySelector('"+sel+"');return b?{c:b.dataset.confirm,arm:b.classList.contains('pd-armed'),t:b.textContent,l:b.getAttribute('aria-label'),h:b.getBoundingClientRect().height,in:b.getBoundingClientRect().right<=innerWidth}:null})()")
        ok(sa and sa['c']=='1' and sa['arm'] and '再按一次' in sa['t'] and sa['l']==sa['t'] and sa['h']>=43.5 and sa['in'] and not dlg,f'{W}: supply delete arms like the other deletes (red frame, label, 44px) {sa} {dlg}')
        p.keyboard.press('Escape');p.wait_for_timeout(200)
        ok(p.evaluate("(()=>{const b=document.querySelector('"+sel+"');return !!b&&b.dataset.confirm!=='1'&&b.textContent.trim()==='刪除這項用品'&&r21Live.confirm===''})()"),f'{W}: Esc puts the supply delete back and one more tap does not delete')
        p.locator(sel).click();p.wait_for_timeout(200);p.locator(sel).click();p.wait_for_timeout(500)
        gone=p.evaluate("[!supList().some(s=>s.id==='r5b3-sup'),!!document.querySelector('#pd-undo .pd-undo-btn'),document.getElementById('toast').textContent]")
        ok(gone[0] and gone[1] and gone[2].startswith('已刪除') and not dlg,f'{W}: second tap deletes the supply and offers 復原 {gone} {dlg}')
        ub=p.evaluate("(()=>{const r=document.querySelector('#pd-undo .pd-undo-btn').getBoundingClientRect();const b=document.querySelector('#pd-undo .pd-undo-btn'),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return [r.height>=44,r.left>=0&&r.right<=innerWidth,!b.closest('[inert]'),b.contains(e)]})()")
        ok(all(ub),f'{W}: 復原 is a full-size, reachable button inside the screen (not under the sheet) {ub}')
        p.wait_for_timeout(5200);ok(p.evaluate("!document.getElementById('pd-undo')&&!supList().some(s=>s.id==='r5b3-sup')"),f'{W}: the 復原 offer goes away after 5 seconds and the delete stays')
        p.evaluate("(()=>{const x=currentPet();x.profile_details.supplies=[...(x.profile_details.supplies||[]),{id:'r5b3-sup',name:'假資料乾飼料',kind:'food',opened_on:localDate(),days:30,history:[]}];saveGuest();handleAction('supplyEdit','r5b3-sup')})()");p.wait_for_timeout(400)
        p.locator(sel).click();p.wait_for_timeout(150);p.locator(sel).click();p.wait_for_timeout(400)
        p.locator('#pd-undo .pd-undo-btn').click();p.wait_for_timeout(500)
        ok(p.evaluate("supList().some(s=>s.id==='r5b3-sup')&&!document.getElementById('pd-undo')&&JSON.parse(localStorage.getItem(STORE_KEY)).state.pets.some(x=>(x.profile_details?.supplies||[]).some(s=>s.id==='r5b3-sup'))"),f'{W}: 復原 brings the supply back and saves it on the phone')
        p.evaluate(CLR5+";handleAction('supplyEdit','r5b3-sup')");p.wait_for_timeout(400)
        p.locator(sel).click();p.wait_for_timeout(150);p.locator(sel).click();p.wait_for_timeout(400)
        p.evaluate("(()=>{const x=currentPet();x.profile_details={...x.profile_details,note_r5b3:'changed'};saveGuest()})()")
        p.locator('#pd-undo .pd-undo-btn').click();p.wait_for_timeout(300)
        ok(p.evaluate("!supList().some(s=>s.id==='r5b3-sup')&&/無法復原/.test(document.getElementById('toast').textContent)"),f'{W}: undo refuses when data changed after the delete')
        p.evaluate("(()=>{const x=currentPet();delete x.profile_details.note_r5b3;saveGuest()})()")
        # #17: cloud mode is never offered undo (needs server support)
        ok(p.evaluate("(()=>{const m=meta.mode;meta.mode='cloud';const r=PD_UNDO_ACTS.has('recordDelete')&&(meta.mode==='guest');meta.mode=m;return r===false})()"),f'{W}: undo only runs in the local trial')
        # #15
        em=p.evaluate("['Failed to fetch','new row violates row-level security policy','JWT expired','裝置目前離線，雲端資料尚未儲存','boom'].map(pdDelErr)")
        ok('連不上雲端' in em[0] and '權限' in em[1] and '登入已經過期' in em[2] and '沒有網路' in em[3] and '內容都還在' in em[4] and all('沒有' in x or '沒' in x for x in em) and not any(c in ''.join(em) for c in ('JWT','row-level','fetch')),f'{W}: cloud delete errors read in plain words {em}')
        # #22
        ex=p.evaluate("""(()=>{const t=localDate(),s=(id,d,r,rd)=>({id,name:'假'+id,kind:'food',opened_on:t,days:60,history:[],expires_on:addDays(t,d),remind:r,remind_days:rd});
          return supReminders({id:'pd-r5b3',name:'假',profile_details:{supplies:[s('a',20,true,30),s('b',5,true,3),s('c',2,true,3),s('d',10,false,14)]}}).map(x=>x.id)})()""")
        ok(ex==['c','a'],f'{W}: supply reminders follow each item’s own lead days (existing; locked) {ex}')
        # #21
        p.evaluate(CLR5+";(()=>{const x=currentPet();meta.state.walk_sessions=meta.state.walk_sessions.filter(r=>!String(r.id).startsWith('r5b3-'));const d=new Date(Date.now()-86400000);meta.state.walk_sessions.push({id:'r5b3-w1',pet_id:x.id,activity_type:'walk',entry_mode:'manual',started_at:new Date(d-3*86400000).toISOString(),ended_at:d.toISOString(),duration_seconds:15*60,note:''},{id:'r5b3-w2',pet_id:x.id,activity_type:'walk',entry_mode:'manual',started_at:d.toISOString(),ended_at:d.toISOString(),duration_seconds:35*60,note:''});saveGuest();handleAction('addActivity')})()");p.wait_for_timeout(400)
        pf=p.evaluate("(()=>{const f=document.querySelector('.modal form[data-form=activityManual]');return f?[f.elements.activity_type.value,f.elements.minutes.value,f.querySelector('[data-pd-prefill]')?.textContent||'',sheetHasUnsavedChanges(f.closest('.modal'))]:null})()")
        ok(pf and (pf[0]!='walk' or (pf[1]=='35' and '35 分鐘' in pf[2])) and pf[3] is False,f'{W}: 補登 starts from the last same-kind entry and is not marked as edited {pf}')
        p.select_option('.modal [name=activity_type]','walk');p.wait_for_timeout(150)
        ok(p.evaluate("document.querySelector('.modal [name=minutes]').value")=='35',f'{W}: picking 散步 fills its last 35 minutes')
        other=p.evaluate("Object.keys(ACTIVITY).find(k=>k!=='walk'&&!meta.state.walk_sessions.some(r=>r.pet_id===currentPet().id&&activityOf(r)===k))")
        if other:
            p.select_option('.modal [name=activity_type]',other);p.wait_for_timeout(150)
            ok(p.evaluate("[document.querySelector('.modal [name=minutes]').value,!document.querySelector('.modal [data-pd-prefill]')]")==['20',True],f'{W}: a kind with no history goes back to 20 minutes')
        p.fill('.modal [name=minutes]','42');p.select_option('.modal [name=activity_type]','walk');p.wait_for_timeout(150)
        ok(p.evaluate("document.querySelector('.modal [name=minutes]').value")=='42',f'{W}: minutes the owner typed are not overwritten')
        p.evaluate(CLR5+";meta.state.walk_sessions=meta.state.walk_sessions.filter(r=>!String(r.id).startsWith('r5b3-'));saveGuest()")
        # #19
        p.evaluate(CLR5+";meta.tab='home';render()");p.wait_for_timeout(400)
        np=p.evaluate("meta.state.pets.filter(x=>!isMemorialPet(x)).length")
        oh=p.evaluate("(()=>{const w=document.querySelector('#screen [data-pd-others]');if(!w)return null;const bs=[...w.querySelectorAll('[data-action=pdOtherPet]')];return {n:bs.length,ids:bs.map(b=>b.dataset.id),cur:currentPet().id,h:Math.min(...bs.map(b=>b.getBoundingClientRect().height)),in:bs.every(b=>b.getBoundingClientRect().right<=innerWidth+0.5),after:w.previousElementSibling?.classList.contains('pet-overview')||false,t:w.textContent}})()")
        if np>=2:
            ok(oh and oh['n']==np-1 and oh['cur'] not in oh['ids'] and oh['h']>=44 and oh['in'] and '其他毛孩' in oh['t'] and ('待辦' in oh['t'] or '逾時' in oh['t'] or '都好了' in oh['t']),f'{W}: home has one line for the other pets {oh}')
            cur=oh['cur'];p.locator('#screen [data-pd-others] [data-action=pdOtherPet]').first.click();p.wait_for_timeout(500)
            ok(p.evaluate("currentPet().id")==oh['ids'][0] and p.evaluate("!!document.querySelector('#screen [data-pd-others] [data-action=pdOtherPet][data-id=\""+cur+"\"]')"),f'{W}: tapping it switches pet and the line now lists the previous one')
            p.evaluate(f"changePet('{cur}')");p.wait_for_timeout(400)
        ok(p.evaluate("(()=>{const ps=meta.state.pets,keep=ps.slice();meta.state.pets=[currentPet()];render();const none=!document.querySelector('#screen [data-pd-others]');meta.state.pets=keep;render();return none})()"),f'{W}: one pet shows no others line')
        # #8: Safari text size 125% on a 390 phone is a 312-wide layout; Home cards must not cut text off
        if W==390:
            p.set_viewport_size({'width':312,'height':844});p.evaluate(CLR5+";meta.tab='home';render();document.getElementById('screen').scrollTop=0");p.wait_for_timeout(500)
            cl=p.evaluate("""(()=>{const out=[];for(const e of document.querySelectorAll('#screen *')){if(!e.offsetParent||e.closest('.pd-ic,.pd-sr'))continue;const cs=getComputedStyle(e),r=e.getBoundingClientRect(),txt=(e.textContent||'').trim();
             if(r.width>0&&r.right>innerWidth+1)out.push(['edge',String(e.className),txt.slice(0,20)]);
             if(txt&&/hidden|clip/.test(cs.overflowX+cs.overflow)&&e.scrollWidth>e.clientWidth+1&&cs.textOverflow!=='ellipsis')out.push(['clip',String(e.className),txt.slice(0,20)])}
             return {sw:document.getElementById('screen').scrollWidth,cw:document.getElementById('screen').clientWidth,out:out.slice(0,8)}})()""")
            ok(cl['sw']<=cl['cw']+1 and not cl['out'],f'{W}: Home at 125% text (312 wide) cuts nothing off {cl}')
            p.set_viewport_size({'width':W,'height':844});p.wait_for_timeout(300)
        p.remove_listener('dialog',_dlg)
        # #25: five tabs × light/dark at this width — no sideways scroll, no control past the edge, screenshots kept for review
        shots=os.environ.get('PAWDAYS_SHOTS')
        for th in ('light','dark'):
            for tab in ('home','health','diary','fund','account'):
                p.evaluate(CLR5+f";document.documentElement.dataset.theme='{th}';"+("handleAction('account')" if tab=='account' else f"meta.tab='{tab}';render();document.getElementById('screen').scrollTop=0"));p.wait_for_timeout(350)
                mx=p.evaluate("""(()=>{const root=document.querySelector('.modal')||document.getElementById('screen');const out=[...root.querySelectorAll('button,a[href],input:not([type=hidden]),select,summary')].filter(e=>{const r=e.getBoundingClientRect();if(!(r.width>0&&(r.right>innerWidth+1||r.left<-1)))return false;for(let a=e.parentElement;a;a=a.parentElement)if(/auto|scroll/.test(getComputedStyle(a).overflowX)&&a.scrollWidth>a.clientWidth)return false;return true}).map(e=>(e.dataset.action||e.tagName)+':'+e.textContent.trim().slice(0,12));return {scroll:document.documentElement.scrollWidth,out}})()""")
                ok(mx['scroll']<=W and not mx['out'],f'{W} {th} {tab}: no sideways scroll or off-edge control {mx}')
                if shots: Path(shots).mkdir(parents=True,exist_ok=True);p.screenshot(path=f'{shots}/{W}-{th}-{tab}.png')
                # 持續改良 1: no positive tabindex; icons unique per panel / settings tools grid; equal tile heights; retention status on its own line
                ok(p.evaluate("[...document.querySelectorAll('[tabindex]')].filter(e=>e.tabIndex>0).length")==0,f'{W} {th} {tab}: no positive tabindex')
                if tab=='health' and th=='light':
                    du=p.evaluate("""[...document.querySelectorAll('#screen .cl-panel')].map(pn=>{const ks=[...pn.querySelectorAll('.cl-tile [data-ic]')].filter(e=>e.offsetWidth).map(e=>e.dataset.ic);return ks.filter((k,i)=>ks.indexOf(k)!==i)}).flat()""")
                    ok(not du,f'{W}: health panel tile icons are unique {du}')
                if tab=='account' and th=='light':
                    ag=p.evaluate("""(()=>{const bs=[...document.querySelectorAll('.modal [data-pd-acct-tools] button')].filter(b=>b.offsetWidth);const ks=bs.map(b=>(b.querySelector('[data-ic]')||{dataset:{}}).dataset.ic);const rows={};bs.forEach(b=>{const r=b.getBoundingClientRect();(rows[Math.round(r.top)]=rows[Math.round(r.top)]||[]).push(Math.round(r.height))});
                     const rb=document.querySelector('.modal [data-action=retentionSettings]'),st=rb&&rb.querySelector('.pd-st'),tn=rb&&[...rb.childNodes].find(n=>n.nodeType===3&&n.nodeValue.trim());let lines=0;if(tn){const rg=document.createRange();rg.selectNodeContents(tn);lines=new Set([...rg.getClientRects()].map(r=>Math.round(r.top))).size}
                     return {n:bs.length,dup:ks.filter((k,i)=>ks.indexOf(k)!==i),uneven:Object.values(rows).filter(h=>Math.max(...h)-Math.min(...h)>1),st:st?st.textContent:null,lines,ric:rb&&(rb.querySelector('[data-ic]')||{dataset:{}}).dataset.ic,toolIc:ks}})()""")
                    ok(ag['n']>=4 and not ag['dup'] and not ag['uneven'],f'{W}: settings tools have unique icons and even rows {ag}')
                    if ag['st'] is not None: ok(ag['st']=='目前關閉' and ag['lines']==1 and ag['ric'] not in ag['toolIc'],f'{W}: retention row title on one line, status below, own icon {ag}')
        p.evaluate(CLR5+";document.documentElement.removeAttribute('data-theme');meta.tab='home';render()");p.wait_for_timeout(300)
        p.evaluate("document.getElementById(\'overlay\').innerHTML=\'\';meta.modal=null;");p.wait_for_timeout(200)
        ok(not errs,f'{W}: no page errors {errs}')
        if not p.evaluate("walkSessionOpen()||!!readWalkDraft()||isMemorialPet(currentPet())"):
            p.evaluate("document.querySelectorAll('.modal').forEach(m=>m.remove());document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));meta.tab='walk';render();handleAction('walkToggle')");p.wait_for_timeout(2300)
            p.reload()
            # Coming back asks about the unfinished walk first; "decide later" keeps it, so Home and the activity page still offer it below
            p.wait_for_function("document.querySelectorAll('.modal [data-walk-unfinished]').length===1",timeout=15000)
            wq=p.evaluate("(()=>{const m=document.querySelector('.modal');return [m.innerText,!!m.querySelector('[data-action=walkContinue]'),!!m.querySelector('[data-action=walkRestart]')]})()")
            ok('上一次的散步尚未結束' in wq[0] and wq[1] and wq[2],f'{W}: reopening asks about the unfinished walk with both choices {wq}')
            p.locator('.modal [data-action=close].wide').click();p.wait_for_timeout(700)
            ok(p.evaluate("!document.querySelector('.modal')&&!!readWalkDraft()"),f'{W}: decide later closes the reminder and keeps the walk')
            p.evaluate("meta.tab='walk';render()");p.wait_for_timeout(1200)
            tm=p.evaluate("(document.querySelector('#screen').innerText.match(/\\d\\d:\\d\\d:\\d\\d/)||[''])[0]")
            ok(tm and tm>='00:00:02',f'{W}: a running timer survives a reload ({tm})')
            # Round 3 batch 3 #20: Home says the timer is still going and leads back to it
            p.evaluate("meta.tab='home';render()");p.wait_for_timeout(500)
            hn=p.evaluate("(()=>{const n=document.querySelector('#screen>[data-pd-walk-pending]');return n?[n.textContent,[...n.parentElement.children].indexOf(n),n.querySelector('[data-pd-act=walkGo]').getBoundingClientRect().height]:null})()")
            ok(hn and '計時還在進行' in hn[0] and hn[1]==0 and hn[2]>=44,f'{W}: Home shows 上次的計時還在進行 at the top {hn}')
            p.locator('#screen [data-pd-act=walkGo]').click();p.wait_for_timeout(500)
            ok(p.evaluate("meta.tab==='walk'&&!!document.querySelector('[data-action=resumeWalkDraft]')"),f'{W}: 回到計時 opens the activity side with 恢復這次活動')
            # #7: after saving, the 順手記錄 strip lines up at this width in light and dark
            p.locator('[data-action=resumeWalkDraft]').click();p.wait_for_timeout(400);p.evaluate("handleAction('walkSave')");p.wait_for_timeout(1500)
            th0=p.evaluate("document.documentElement.getAttribute('data-theme')")
            for th in ('light','dark'):
                p.evaluate(f"document.documentElement.dataset.theme='{th}'");p.wait_for_timeout(150)
                wo=p.evaluate("(()=>{const w=document.querySelector('#screen [data-pd-walk-obs]');if(!w)return null;const R=w.getBoundingClientRect(),c=[...w.children].map(e=>e.getBoundingClientRect());return {pad:[Math.round(c[0].left-R.left),Math.round(R.right-c[2].right)],row:Math.abs(c[1].top-c[2].top)<2,h:Math.min(c[1].height,c[2].height),inside:c.every(r=>r.left>=R.left&&r.right<=R.right+0.5),over:w.scrollWidth>w.clientWidth+1}})()")
                ok(wo and wo['pad'][0]==wo['pad'][1] and wo['row'] and wo['h']>=44 and wo['inside'] and not wo['over'],f'{W} {th}: 順手記錄 strip is aligned {wo}')
            p.evaluate(f"(t=>t==null?document.documentElement.removeAttribute('data-theme'):document.documentElement.setAttribute('data-theme',t))({th0!r})".replace("None","null"))
        # Demo V3 P0 (11/28): routine save bar, weight undo chip life, other-pets wording, archived pets out of batches, diary undo keeps its photo link
        p.evaluate(CLR+";meta.tab='home';render()");p.wait_for_timeout(200)
        p.evaluate("(()=>{if(meta.state.pets.filter(x=>!isMemorialPet(x)).length<2){meta.state.pets.push({...currentPet(),id:'p0-fake-2',name:'假阿黃',archived_at:null});saveGuest()}savePetGroups({groups:[],batches:[]});render()})()")
        p.evaluate(CLR+";meta.tab='health';render();handleAction('addRoutine')");p.wait_for_timeout(500)
        sb=p.evaluate("""(()=>{const f=document.querySelector('.modal form[data-form=routine]');const bar=f.querySelector('.sheet-savebar');const fs=f.querySelector('[data-pd-rmulti]');
          const subs=[...bar.querySelectorAll('button[type=submit]')].map(b=>Math.round(b.getBoundingClientRect().height));const tops=[...bar.querySelectorAll('button[type=submit]')].map(b=>Math.round(b.getBoundingClientRect().top));
          return {subs,tops,bar:Math.round(bar.getBoundingClientRect().height),multiInBar:!!(fs&&bar.contains(fs)),multiAbove:!!(fs&&(fs.compareDocumentPosition(bar)&4))}})()""")
        ok(max(sb['subs'])<=56 and len(set(sb['tops']))==1 and sb['bar']<=80 and not sb['multiInBar'] and sb['multiAbove'],f'{W}: routine save bar stays two slim buttons in one row, the other-pets block sits above it {sb}')
        # multi-pet routine: copy path puts the routine on both pets; cancelling the preview keeps only the current pet's
        for mode in ('copy','cancel'):
            p.evaluate(CLR+";meta.state.care_routines=meta.state.care_routines.filter(r=>r.title!=='P0 刷牙');saveGuest();meta.tab='health';render();handleAction('addRoutine')");p.wait_for_timeout(500)
            p.locator('.modal [name=title]').fill('P0 刷牙');p.locator('.modal [data-action=routinePreset][data-id=custom]').click();p.locator('.modal input[name=pd_rmulti]').first.check()
            p.locator('.modal form[data-form=routine] button[type=submit]').first.click();p.wait_for_timeout(1000)
            if mode=='copy':
                p.locator('.modal [data-pd-act=routineCopyGo]').click();p.wait_for_timeout(800)
            else:
                p.evaluate("document.querySelector('.modal form[data-form=pdRoutineCopy]')?.closest('.modal')?.querySelector('[aria-label],.modal-close,button[data-close]')?.click()");p.wait_for_timeout(400)
                p.evaluate(CLR)
            owners=p.evaluate("meta.state.care_routines.filter(r=>r.title==='P0 刷牙').map(r=>r.pet_id)")
            shown=[]
            for pid in p.evaluate("meta.state.pets.filter(x=>!isMemorialPet(x)).map(x=>x.id)"):
                p.evaluate(f"meta.currentPet='{pid}';meta.tab='health';render()");p.wait_for_timeout(250)
                shown.append(p.evaluate("[...document.querySelectorAll('#screen *')].some(e=>e.children.length==0&&e.offsetParent&&/P0 刷牙/.test(e.textContent))"))
            ok((len(owners)==2 and all(shown)) if mode=='copy' else (len(owners)==1 and shown.count(True)==1),f'{W}: multi-pet routine {mode}: stored for {len(owners)} pet(s) and each list shows its own {shown}')
        p.evaluate(CLR+";meta.state.care_routines=meta.state.care_routines.filter(r=>r.title!=='P0 刷牙');saveGuest()")
        # weight undo chip: shows after the save, goes 30 s later (the weight itself stays)
        p.evaluate(CLR+";meta.currentPet=meta.state.pets.filter(x=>!isMemorialPet(x))[0].id;meta.tab='home';render();handleAction('quickWeight')");p.wait_for_timeout(400)
        p.locator('.modal [name=weight_value]').fill('4.2');p.locator('.modal form[data-form=quickWeight] button[type=submit]').click();p.wait_for_timeout(700)
        wid=p.evaluate("meta.quickWeightUndo?.row?.id")
        ok(wid and p.locator('#screen .pd-snack [data-action=weightUndo]').count()==1,f'{W}: weight undo chip shows after saving')
        p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
        ok(p.locator('#screen .pd-snack [data-action=weightUndo]').count()==1,f'{W}: the chip follows to the next tab only for a short time')
        p.evaluate(f"PD_SNACK_SEEN.set('w:{wid}',Date.now()-31000);pdSnack()")
        ok(p.locator('#screen [data-action=weightUndo]').count()==0 and p.evaluate("meta.quickWeightUndo")is None and p.evaluate(f"meta.state.health_records.some(r=>r.id==='{wid}')"),f'{W}: after 30 s the undo chip is gone and the weight stays')
        # other-pets row wording; archived pets
        p.evaluate(CLR+";meta.tab='home';render()");p.wait_for_timeout(500)
        ot=p.evaluate("document.querySelector('[data-pd-others]')?.innerText||''")
        ok(('今日待辦已完成' in ot or '今天沒有待辦' in ot or '件待辦' in ot or '逾時' in ot) and '都好了' not in ot,f'{W}: other-pets row says what is done, no 「都好了」 green wording {ot!r}')
        p.evaluate("(()=>{const o=meta.state.pets.filter(x=>!isMemorialPet(x)).find(x=>x.id!==currentPet().id);o.archived_at=new Date().toISOString();saveGuest();render()})()");p.wait_for_timeout(500)
        ok('已封存・只能看' in p.evaluate("document.querySelector('[data-pd-others]')?.innerText||''"),f'{W}: an archived pet shows 已封存・只能看 in the other-pets row')
        p.evaluate(CLR+";meta.tab='health';render();handleAction('addRoutine')");p.wait_for_timeout(500)
        ok(p.locator('.modal input[name=pd_rmulti]').count()==0 and p.locator('.modal [data-pd-rmulti]').count()==0,f'{W}: archived pets are not offered as 也幫其他毛孩建立 targets')
        p.evaluate(CLR+";(()=>{const ps=meta.state.pets.filter(x=>!isMemorialPet(x));savePetGroups({groups:[{id:'g-p0',name:'P0 家族',members:ps.slice(0,2).map(x=>x.id)}],batches:[]});render()})()")
        n0=p.evaluate("JSON.stringify(meta.state).length")
        p.evaluate("handleAction('petGroupRecord','g-p0')");p.wait_for_timeout(400)
        ok(p.locator('.modal').count()==0 and p.evaluate("JSON.stringify(meta.state).length")==n0 and '已封存' in p.evaluate("document.getElementById('toast').textContent"),f'{W}: a group with an archived member refuses group entries (nothing written)')
        p.evaluate(CLR+";savePetGroups({groups:[],batches:[]});for(const x of meta.state.pets)x.archived_at=null;saveGuest();render()")
        # diary delete + undo keeps the photo link, and the stored copy matches
        p.evaluate("""(()=>{const pet=currentPet();meta.state.diary_entries.push({id:'p0-d',pet_id:pet.id,entry_date:localDate(),title:'P0 日記',body:'內容',mood:'happy',created_at:new Date().toISOString()});
          meta.state.media_assets.push({id:'p0-m',pet_id:pet.id,diary_id:'p0-d',kind:'photo',path:'x',created_at:new Date().toISOString()});saveGuest();meta.tab='diary';render();handleAction('editDiary','p0-d')})()""");p.wait_for_timeout(400)
        bt=p.locator('.modal [data-action=diaryDelete]').first;bt.click();p.wait_for_timeout(200);bt.click();p.wait_for_timeout(800)
        ok(p.locator('#pd-undo .pd-undo-btn').count()==1 and p.evaluate("meta.state.media_assets.find(m=>m.id==='p0-m').diary_id")is None,f'{W}: diary deleted, its photo stays in the gallery and 復原 is offered')
        p.locator('#pd-undo .pd-undo-btn').click();p.wait_for_timeout(500)
        st=p.evaluate("(()=>{const o=JSON.parse(localStorage.getItem(STORE_KEY)).state;return [o.diary_entries.some(d=>d.id==='p0-d'),o.media_assets.find(m=>m.id==='p0-m')?.diary_id]})()")
        ok(st==[True,'p0-d'] and p.evaluate("meta.state.diary_entries.some(d=>d.id==='p0-d')"),f'{W}: 復原 brings the diary and its photo link back, saved to the phone {st}')
        p.evaluate(CLR+";meta.state.diary_entries=meta.state.diary_entries.filter(d=>d.id!=='p0-d');meta.state.media_assets=meta.state.media_assets.filter(m=>m.id!=='p0-m');saveGuest();meta.tab='home';render()")
        ctx.close()
    b.close()
srv.shutdown()
print(f'claude polish cases passed ({engine}):',passed)
