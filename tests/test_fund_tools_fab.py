"""The floating 「＋記一筆」 never covers a Fund tool tile (願望清單、保險理賠…), wherever the page is scrolled (fake data, guest mode).
The same for 最大筆支出, 自訂快捷金額 and 新增常用或固定支出 on that page.
Before: at 390 it took the right edge of those tiles, and at 320 the middle of 願望清單. PAWDAYS_BROWSER=chromium|webkit."""
from pathlib import Path
import os,re,shutil,sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML,CSS,JS=[(ROOT/f).read_text() for f in ('index.html','style.css','app.js')]
engine='webkit' if os.environ.get('PAWDAYS_BROWSER')=='webkit' else 'chromium';bad=0
TILES="[...document.querySelectorAll('#screen [data-pd-group=fund-tools] button')].filter(b=>b.getBoundingClientRect().width)"
CARDS="[...document.querySelectorAll('#screen .fi-panel[data-cl-tools=fund] button,#screen .fund-recurring>[data-action=ftManage]')].filter(b=>b.getBoundingClientRect().width)"
# every scroll position in 4px steps with 「＋」 showing: which tiles does it overlap, and at how many of 9 points is it on top?
PROBE="""()=>{const s=document.getElementById('screen'),f=document.getElementById('pd-fab'),end=s.scrollHeight-s.clientHeight,hit={};let level=0;
 for(let y=0;;y=Math.min(y+4,end)){s.scrollTop=y;const q=f.getBoundingClientRect();
  for(const b of TILES){const r=b.getBoundingClientRect();if(r.bottom<=q.top||r.top>=q.bottom)continue;level++;if(r.right<=q.left||r.left>=q.right)continue;
   let c=0;for(const i of [.1,.5,.9])for(const j of [.1,.5,.9]){const t=document.elementFromPoint(r.left+r.width*i,r.top+r.height*j);if(t&&f.contains(t))c++}hit[b.dataset.action]=Math.max(hit[b.dataset.action]||0,c)}
  if(y>=end)return {hit,level,fab:!f.hidden&&q.width}}}""".replace('TILES',TILES)
# 「＋」 slides away while scrolling down (0.2s); hold it in place so every position is judged with it fully showing
SHOWN='html body .phone #pd-fab.pd-fab{transition:none!important;transform:none!important;opacity:1!important;visibility:visible!important;pointer-events:auto!important}'
LAYOUT="()=>{const s=document.getElementById('screen');return {n:TILES.map(b=>b.dataset.action),small:TILES.map(b=>[b.dataset.action,b.getBoundingClientRect(),b.scrollWidth-b.clientWidth]).filter(([,r,o])=>r.height<44||r.width<44||r.left<0||r.right>innerWidth||o>1).map(([a,r,o])=>[a,r.width,r.height,o]),wide:s.scrollWidth-s.clientWidth}}".replace('TILES',TILES)
PROBE2,LAYOUT2=PROBE.replace(TILES,CARDS),LAYOUT.replace(TILES,CARDS)
COLUMN="()=>{const f=document.getElementById('pd-fab').getBoundingClientRect().left;return CARDS.map(b=>[b.dataset.action,Math.round(f-b.getBoundingClientRect().right)]).filter(([,g])=>g<4)}".replace('CARDS',CARDS)
# put a tile level with 「＋」, the position that used to be covered, and return the point near its right edge
LEVEL="""a=>{const s=document.getElementById('screen'),f=document.getElementById('pd-fab'),b=document.querySelector('#screen [data-action='+a+']');b.scrollIntoView({block:'center'});const c=e=>{const r=e.getBoundingClientRect();return r.top+r.height/2};s.scrollTop+=c(b)-c(f);
 const r=b.getBoundingClientRect(),t=document.elementFromPoint(r.right-6,c(b));return {level:Math.abs(c(b)-c(f))<30&&getComputedStyle(f).transform==='none',own:b.contains(t)}}"""
def check(ok,msg,got=''):
    global bad
    bad+=not ok;print(('PASS ' if ok else 'FAIL ')+msg+('' if ok else f' {got}'[:300]),flush=True)
with sync_playwright() as pw:
    b=pw.webkit.launch() if engine=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    for w,h in ((390,844),(375,667),(320,568)):
        for loc in ('zh-TW','en'):
            L=f'{engine} {w} {loc}:';p=b.new_page(viewport={'width':w,'height':h});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            p.set_content(HTML);p.add_style_tag(content=CSS+SHOWN)
            p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>{__store[k]=String(v)},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
            p.add_script_tag(content=JS)
            p.evaluate("""l=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);meta.state.pets=[{id:'p1',name:'假犬甲',species:'dog',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();meta.tab='fund';render()}""",loc);p.wait_for_timeout(900)
            a=p.evaluate(LAYOUT);check({'r18Wish','r22Claims'}<=set(a['n']) and len(a['n'])>=6,f'{L} the Fund tools are all there',a['n'])
            check(not a['small'],f'{L} tiles are at least 44px, on screen, and their text fits',a['small']);check(a['wide']<=1,f'{L} no sideways scroll',a['wide'])
            r=p.evaluate(PROBE);check(r['fab'] and r['level']>20 and not r['hit'],f'{L} 「＋」 covers no tile at any scroll position',r)
            for act,title in (('r18Wish','願望清單|[Ww]ishlist'),('r22Claims','保險理賠|[Ii]nsurance claims')):
                p.evaluate("()=>close()");q=p.evaluate(LEVEL,act);check(q['level'] and q['own'],f'{L} {act} level with 「＋」: its right edge is still its own',q)
                p.locator(f'#screen [data-action={act}]').click();p.wait_for_timeout(300)
                got=p.locator('.modal h3').first.text_content() if p.locator('.modal h3').count() else '';check(re.search(title,got),f'{L} {act} opens on a tap',got)
            # the cards on the same page: 花費洞察 tiles and the recurring-expense button
            p.evaluate("()=>close()");a=p.evaluate(LAYOUT2);check({'insightFundTop','quickAmounts','ftManage'}<=set(a['n']),f'{L} the card buttons are all there',a['n'])
            check(not a['small'],f'{L} card buttons are at least 44px, on screen, and their text fits',a['small'])
            g=p.evaluate(COLUMN);check(not g,f'{L} card buttons end before the column 「＋」 floats in, however long the page is',g)
            r=p.evaluate(PROBE2);check(not r['hit'],f'{L} 「＋」 covers no card button at any scroll position',r)
            for act,title in (('insightFundTop','最大|[Ll]argest'),('quickAmounts','快捷金額|quick amount'),('ftManage','常用|[Ss]aved')):
                p.evaluate("()=>close()");p.locator(f'#screen [data-action={act}]').click();p.wait_for_timeout(300)
                got=p.locator('.modal h3').first.text_content() if p.locator('.modal h3').count() else '';check(re.search(title,got),f'{L} {act} opens on a tap',got)
            p.evaluate("()=>close()");check(not errors,f'{L} no page errors',errors);p.close()
    b.close()
print('fund tools and FAB',engine,f'FAIL {bad}' if bad else 'PASS');sys.exit(bool(bad))
