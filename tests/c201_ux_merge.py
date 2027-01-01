"""C201 UX consolidation (Boss 12/01): fewer cards, nothing removed. Health 照護跟進 stays (GPT entry points);
fund 帳本工具 joins 基金小工具 (7 tiles, 原幣別帳本 gets an icon); the legacy-template notice shows only when old templates
exist; 花費洞察 joins the 本月統計 card; every moved button still opens its sheet.
Fake data only; Chromium only (WebKit 未驗證)."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAP="""()=>{const v=[...document.querySelectorAll(SEL)].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());let bad=[];
 for(let i=0;i<v.length;i++)for(let j=i+1;j<v.length;j++){const a=v[i],b=v[j];const ov=Math.min(a.right,b.right)-Math.max(a.left,b.left)>0&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>0;if(ov)bad.push([i,j])}return bad}"""
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
    for W in (390,320):
      p.set_viewport_size({'width':W,'height':844})
      p.evaluate("meta.tab='health';render()");p.wait_for_timeout(400)
      r=p.evaluate("(()=>{const s=document.getElementById('screen');return ['rpOpen','visitAgendaOpen','temporaryCareOpen'].map(a=>!!s.querySelector('[data-action='+a+']')?.offsetParent)})()")
      ok(all(r),f'{L} {W} U1 not done: 照護跟進 entries stay visible on the health page {r}')
      h.layout(p,f'{L} {W} health')
      p.evaluate("meta.tab='fund';render()");p.wait_for_timeout(400)
      f=p.evaluate("""()=>{const s=document.getElementById('screen'),g=s.querySelector('[data-pd-group=fund-tools]');const bs=[...g.querySelectorAll('.pd-grid button')].filter(b=>b.offsetParent);
        const rows={};bs.forEach(b=>{const r=b.getBoundingClientRect();(rows[Math.round(r.top)]=rows[Math.round(r.top)]||[]).push(r)});const gl=g.querySelector('.pd-grid').getBoundingClientRect();
        return {more:!!s.querySelector('[data-pd-group=fund-more]'),n:bs.length,acts:bs.map(b=>b.dataset.action),icon:!!s.querySelector('[data-action=fcOpen] .pd-chip .pd-ic'),
        edge:Object.values(rows).every(r=>Math.abs(Math.max(...r.map(x=>x.right))-gl.right)<=2),minH:Math.min(...bs.map(b=>b.getBoundingClientRect().height)),
        note:s.querySelector('[data-fc-template-paused]')?.hidden}}""")
      ok(not f['more'] and f['n']==7 and 'fcOpen' in f['acts'] and 'rpOpen' in f['acts'] and f['icon'] and f['edge'] and f['minH']>=44,f'{L} {W} U2 one fund tools card, 7 tiles, rows reach the edge {f}')
      u=p.evaluate("(()=>{const s=document.getElementById('screen'),sum=s.querySelector('[data-fund-summary]');return {inside:!!s.querySelector(':scope>[data-pd-ux-card=fund-month]>[data-fund-summary]+[data-insight-panel=fund]'),alone:!!s.querySelector(':scope>[data-insight-panel=fund]'),h3:sum?sum.querySelectorAll('h3').length:0,cap:s.querySelector(':scope>[data-pd-group=fund-tools]')?.nextElementSibling?.classList.contains('fc-entry')}})()")
      ok(u['inside'] and not u['alone'] and u['cap'] and u['h3']==1,f'{L} {W} U6/U7 花費洞察 inside 本月統計; currency caption under the tools card {u}')
      ok(f['note'] in (True,None),f'{L} {W} U3 no legacy templates: paused-template notice hidden')
      p.click('#screen [data-action=fcOpen]');p.wait_for_timeout(400);ok(p.locator('.modal').count()==1,f'{L} {W} U2 原幣別帳本 still opens');p.evaluate("close()");p.wait_for_timeout(200)
      h.layout(p,f'{L} {W} fund')
      p.evaluate("meta.tab='walk';render()");p.wait_for_timeout(400)
      w=p.evaluate("""()=>{const s=document.getElementById('screen'),d=s.querySelector('.empty [data-action=emptyAdd][data-id=addActivity]'),t=s.querySelector(':scope>.button.wide[data-action=addActivity]');
        const st=s.querySelector('.pd-stats'),tt=st?.querySelector('.cl-panel-title')?.getBoundingClientRect(),h3=st?.querySelector('.insight-title')?.getBoundingClientRect();return {dup:!!d?.offsetParent,top:!!t?.offsetParent,gap:h3&&tt?Math.round(h3.top-tt.bottom):null}}""")
      ok(w['dup'] and w['top'],f'{L} {W} U4 empty walk history keeps its nearby 補記活動 shortcut (same as the fund ledger) {w}')
      ok(w['gap'] is not None and 8<=w['gap']<=28,f'{L} {W} U5 活動統計 heading gap tightened {w}')
      p.click('#screen>.button.wide[data-action=addActivity]');p.wait_for_timeout(400);ok(p.locator('.modal').count()==1,f'{L} {W} U4 補登一筆 opens the sheet');p.evaluate("close()");p.wait_for_timeout(200)
      h.layout(p,f'{L} {W} walk')
    # legacy template exists → notice shown
    p.evaluate("localStorage.setItem(ftKey(),JSON.stringify([{id:'t1',name:'假飼料',amount:'500',repeat:'none'}]));meta.tab='fund';render()");p.wait_for_timeout(400)
    ok(p.evaluate("(()=>{const n=document.querySelector('#screen [data-fc-template-paused]');return !!n&&!n.hidden&&!!n.offsetParent})()"),f'{L} U3 legacy template present: notice shown')
    p.evaluate("localStorage.removeItem(ftKey());render()");p.wait_for_timeout(300)
    # once a walk is saved the empty state is gone and nothing else changes
    p.evaluate("meta.tab='walk';render()");p.wait_for_timeout(300)
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C201 UX merge:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
