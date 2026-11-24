"""Claude button & layout system v1 (2026-11-09 owner screenshots). Fake data only.
See docs/CLAUDE_BUTTON_SYSTEM_20261109.md. Checks in all 20 light/dark x accent x surface combinations:
no control carries both a frame and an underline, text links keep their underline, segmented switches are fully filled
with equal columns, the tab bar has no frames, each tool group is one panel with a >=3:1 accent frame and unframed cells, and tiles still open their sheets."""
from pathlib import Path
import os, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
_start='/* BEGIN GENERATED CLAUDE INSIGHTS — edit features/claude-insights.js */';_end='/* END GENERATED CLAUDE INSIGHTS */'
_app=(ROOT/'app.js').read_text();_src=(ROOT/'features'/'claude-insights.js').read_text().rstrip()
assert _app[_app.index(_start):_app.index(_end)+len(_end)]==_start+'\n'+_src+'\n'+_end,'Run node scripts/sync_claude_insights.cjs before testing'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
WEBKIT=os.environ.get('PAWDAYS_BROWSER')=='webkit'
PROBE="""()=>{
 const lum=c=>{const srgb=String(c).startsWith('color(');const m=String(c).replace(/^color\\(srgb/,'').match(/[\\d.]+/g);if(!m)return null;const v=m.slice(0,3).map(Number).map(x=>{x=srgb?x:x/255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
 const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const bg=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;if(c&&!/rgba\\(\\d+, \\d+, \\d+, 0\\)|transparent/.test(c))return c}return 'rgb(255,255,255)'};
 const out={both:[],linkNoUnderline:[],segment:[],tab:[],tileEdge:[]};
 for(const e of document.querySelectorAll('#screen button,#screen [role=button]')){if(!e.offsetParent)continue;const c=getComputedStyle(e);
  if(parseFloat(c.borderTopWidth)>0&&c.textDecorationLine.includes('underline'))out.both.push(e.textContent.trim().slice(0,20))}
 for(const e of document.querySelectorAll('#screen .mini-link:not(.reminder-button)')){if(!e.offsetParent)continue;const c=getComputedStyle(e);if(!c.textDecorationLine.includes('underline')||parseFloat(c.borderTopWidth)>0)out.linkNoUnderline.push(e.textContent.trim())}
 for(const g of document.querySelectorAll('#screen .segmented')){const bs=[...g.querySelectorAll('button')].filter(b=>b.offsetParent);if(!bs.length)continue;const cols=getComputedStyle(g).gridTemplateColumns.split(' ').filter(Boolean).length;
  const tops=new Set(bs.map(b=>Math.round(b.getBoundingClientRect().top))),hs=new Set(bs.map(b=>Math.round(b.getBoundingClientRect().height)));
  const on=bs.find(b=>b.classList.contains('on')||b.getAttribute('aria-checked')==='true'||b.getAttribute('aria-pressed')==='true');/* 11/24 D: the 回憶｜活動 switch marks its side with aria-pressed */const oc=on&&getComputedStyle(on);
  if(cols!==bs.length||tops.size!==1||hs.size!==1||!on||oc.boxShadow!=='none'||parseFloat(oc.borderTopWidth)>0||ratio(oc.backgroundColor,bg(g))<3)out.segment.push([bs.map(b=>b.textContent.trim()).join('/'),cols,[...tops],[...hs],oc&&oc.boxShadow])}
 for(const e of document.querySelectorAll('.tabbar button')){if(parseFloat(getComputedStyle(e).borderTopWidth)>0)out.tab.push(e.textContent.trim())}
 for(const p of document.querySelectorAll('#screen .cl-panel')){const c=getComputedStyle(p);const r=ratio(c.borderTopColor,bg(p.parentElement));if(r<3||parseFloat(c.borderTopWidth)<1)out.tileEdge.push(['panel',p.dataset.clTools,+r.toFixed(2),c.borderTopWidth])}
 for(const e of document.querySelectorAll('#screen .cl-tile,#screen .cl-row')){if(!e.getClientRects().length)continue;/* owner 11/24: tools moved off a page stay in the DOM unseen */const c=getComputedStyle(e);if(parseFloat(c.borderTopWidth)>0||e.getBoundingClientRect().height<44||ratio(c.color,c.backgroundColor)<4.5)out.tileEdge.push([e.textContent.trim(),c.borderTopWidth,+ratio(c.color,c.backgroundColor).toFixed(2)])}
 return out}"""
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    (t/'icons').mkdir()
    for f in ['icon-192.png','icon-512.png','apple-touch-icon.png']: shutil.copy(ROOT/'icons'/f,t/'icons'/f)
    (t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if WEBKIT else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
            page=browser.new_page(viewport={'width':390,'height':844})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url);ev=page.evaluate;modal=lambda: page.locator('.modal')
            ev("handleAction('addPet')");modal().locator('[name=name]').fill('假資料小麥');modal().locator('form[data-form=pet] button[type=submit]').click()
            page.wait_for_function("meta.state.pets.length===1")
            # fake medication through the real form
            ev("meta.tab='health';render()");ev("handleAction('addMedication')");f=modal().locator('form').first
            f.locator('[name=name]').fill('假資料保健品');f.locator('button[type=submit]').last.click();page.wait_for_function("meta.state.medications.length===1")
            if modal().count():ev("close()")
            ev("meta.tab='health';render()")
            # tiles: two groups of 5, three columns, icons on their own line, names unchanged for screen readers
            top=page.locator('#screen [data-cl-tools=top] .cl-tile');obs=page.locator('#screen [data-cl-tools=obs] .cl-tile')
            assert top.count()==9 and obs.count()==3,(top.count(),obs.count())  # ❓ vet questions (batch 24) + 5 vet tools + 📋 care profile (23g) + 🛒 supplies (batch 22) + 🧪 lab reports (GPT R07, 11/18)
            assert len(ev("getComputedStyle(document.querySelector('[data-cl-tools=top] .cl-tools')).gridTemplateColumns").split())==3
            # one framed panel per group: small title, the 'add record' row inside the observation panel, no frame per cell
            assert ev("document.querySelector('[data-cl-tools=obs] .cl-panel-title').textContent")=='觀察工具'
            assert ev("!!document.querySelector('[data-cl-tools=obs] > [data-action=recordRecommendations].cl-row')")
            assert ev("document.querySelectorAll('#screen :is([data-cl-tools=top],[data-cl-tools=obs])').length")==2 and ev("document.querySelectorAll('#screen [data-cl-tools=health] .cl-tile').length")==3
            assert page.locator('#screen [data-cl-tools=top] [data-action=vetSummary] .cl-ic').inner_text().strip()=='🩺'
            assert page.locator('#screen [data-cl-tools=obs] [data-action=trackerSettings]').inner_text().endswith('管理追蹤')
            assert page.locator('#screen [data-cl-tools=obs] :is([data-action=customTrackers],[data-action=observationTemplateManage])').count()==0
            assert page.locator('#screen .two-buttons:empty').count()==0
            # renamed dose link: plain underlined text link
            link=page.locator('#screen [data-action=medDoseHistory]');assert link.inner_text()=='看吃藥紀錄 ›'
            link.click();page.wait_for_selector('.modal');assert '用藥紀錄明細' in modal().inner_text() or '假資料保健品' in modal().inner_text();ev("close()")
            ev("meta.tab='health';render()")
            page.locator('#screen [data-cl-tools=top] [data-action=vetSummary]').click();page.wait_for_selector('#care-handoff-text');ev("close()")
            ev("meta.tab='health';render()")
            page.locator('#screen [data-cl-tools=obs] [data-action=observationTrends]').click();page.wait_for_selector('.modal');ev("close()")
            combos=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
            bad=[]
            for (m,a,s) in combos:
                ev("([m,a,s])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:m,accent:a,surface:s}));applyAppearance()}",[m,a,s])
                for tab in ['health','walk','home','diary','fund']:
                    ev(f"if(document.querySelector('.modal'))close();meta.tab='{tab}';render()");page.wait_for_timeout(30)
                    r=ev(PROBE)
                    for k,v in r.items():
                        if v:bad.append((m,a,s,tab,k,v[:3]))
            assert not bad,bad[:8]
            # activity switch: tap 玩耍, both segments aligned and the chosen one filled
            ev("meta.tab='walk';render()");page.locator('#screen [data-action=activityType][data-id=play]').click()
            seg=ev("""[...document.querySelectorAll('#screen [data-action=activityType]')].map(b=>{const r=b.getBoundingClientRect(),c=getComputedStyle(b);return [Math.round(r.top),Math.round(r.height),c.boxShadow,b.classList.contains('on')]})""")
            assert seg[0][0]==seg[1][0] and seg[0][1]==seg[1][1] and seg[1][3] and seg[1][2]=='none',seg
            for tab in ['health','walk']:
                ev(f"meta.tab='{tab}';render()");assert ev("document.documentElement.scrollWidth<=innerWidth+1"),tab
            assert not errors,errors
            print('claude button system cases ok')
            browser.close()
    finally:
        srv.shutdown()
