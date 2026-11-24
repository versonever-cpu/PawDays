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
import subprocess
GRID="""()=>[...document.querySelectorAll('[data-pd-group]')].map(g=>{const grid=g.querySelector('.pd-grid')||g;const gr=grid.getBoundingClientRect();
 const ts=[...g.querySelectorAll('.pd-tile')].filter(t=>t.offsetParent).map(t=>t.getBoundingClientRect());const rows={};ts.forEach(r=>{const k=Math.round(r.top);(rows[k]=rows[k]||[]).push(r)});
 return {key:g.dataset.pdGroup,n:ts.length,minH:Math.min(...ts.map(r=>r.height)),gaps:Object.values(rows).map(rs=>Math.round(gr.right-Math.max(...rs.map(r=>r.right)))),
 clip:[...g.querySelectorAll('.pd-tile')].some(t=>t.scrollWidth>t.clientWidth+1)}})"""
ok(subprocess.run(['node','scripts/sync_claude_round30.cjs','--check'],cwd=ROOT).returncode==0,'polish block in sync with app.js')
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
        want={'home':'home-today','health':'health-more','fund':'fund-more'}
        for tab in ['home','diary','health','walk','fund']:
            p.evaluate(f"meta.tab='{tab}';render()");p.wait_for_timeout(500)
            ok(p.evaluate('document.documentElement.scrollWidth')<=W,f'{W} {tab}: no sideways scroll')
            ic=p.evaluate("""()=>{const a=[...document.querySelectorAll('#screen .pd-ic')];return {n:a.length,hidden:a.every(i=>i.getAttribute('aria-hidden')==='true'),kept:a.every(i=>i.textContent.trim().length>0)}}""")
            ok(ic['n']>0 and ic['hidden'] and ic['kept'],f'{W} {tab}: line icons drawn, decorative, original text kept {ic}')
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
                pr=p.evaluate("(()=>{const r=document.querySelector('.pd-pair');const bs=[...r.children].filter(c=>c.offsetParent).map(c=>c.getBoundingClientRect());return {n:bs.length,w:bs.map(b=>Math.round(b.width)),top:new Set(bs.map(b=>Math.round(b.top))).size}})()")
                ok(pr['n']==2 and pr['top']==1 and abs(pr['w'][0]-pr['w'][1])<=2,f'{W}: diary add/search pair is two equal columns {pr}')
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
        p.evaluate("meta.tab='home';render()");p.wait_for_timeout(400)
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
        ok(not errs,f'{W}: no page errors {errs}')
        ctx.close()
    b.close()
srv.shutdown()
print(f'claude polish cases passed ({engine}):',passed)
