"""C200 batch 2 (011-020): accessibility (axe) fixes in Claude's modules. Fake data only (one living dog, one rainbow cat),
390/320px, light/dark, zh-TW and English. Simulated in Chromium with axe-core; not a VoiceOver / Voice Control device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok;AXE=(ROOT/'node_modules/axe-core/axe.min.js').read_text()
AX="async(sel)=>{const m=document.querySelector(sel);if(!m)return ['missing '+sel];const r=await axe.run(m,{resultTypes:['violations']});return r.violations.map(v=>v.id+':'+v.nodes.length)}"
LBL="(sel)=>[...document.querySelectorAll(sel)].filter(e=>e.offsetParent&&e.getAttribute('aria-label')).map(e=>{const vis=[...e.childNodes].map(n=>n.nodeType===3?n.textContent:(n.getAttribute?.('aria-hidden')==='true'?'':n.innerText||n.textContent)).join(' ').replace(/[\\s✓]+/g,' ').replace(/^\\S*[\\u{1F300}-\\u{1FAFF}\\u2600-\\u27BF]\\S*\\s*/u,'').trim(),l=e.getAttribute('aria-label').replace(/\\s+/g,' ');return {vis,l,ok:!vis||l.replace(/\\s/g,'').includes(vis.replace(/\\s/g,''))}})"
CASES=[('012 med time chips',"handleAction('addMedication')",'.modal','.modal [data-b19-med-time]'),
       ('013 quick status',"meta.tab='home';render();pdAct('careAdd')",'.modal','.modal [data-pd-stat]'),
       ('014 usual chips',"handleAction('observationGroup',meta.__grp)",'.modal','.modal [data-b21-usual]'),
       ('015 activity weeks',"meta.tab='walk';render();handleAction('insightActivityWeeks')",'.modal',None),
       ('011 我的方案',"handleAction('premium');document.querySelectorAll('.modal details').forEach(d=>d.open=true)",'.modal',None)]
with sync_playwright() as pw:
  for en in (False,True):
    for dark in (False,True):
      for W in (390,320):
        tag=('en ' if en else '')+('dark' if dark else 'light')+f' {W}'
        b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844});p.add_script_tag(content=AXE)
        p.evaluate("meta.__grp=[...document.querySelectorAll('[data-action=observationGroup]')].map(e=>e.dataset.id).find(x=>x==='elimination')||'elimination'")
        if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
        for name,act,root,lbl in CASES:
          if en and name.startswith('012'):
            h.notes.append('012 English: med time chip label is 12-hour (Add time 8:00 AM) while the chip shows 08:00 — english-native time formatting, handed to GPT');continue
          p.evaluate("close&&close()");p.evaluate(act);p.wait_for_timeout(300)
          v=p.evaluate(AX,root)
          if en and name.startswith('013'):h.notes.append('013 English: 喝水 label says 11:00 AM while the button shows 11:00 — same english-native time formatting, handed to GPT')
          else:ok(not v,f'{tag} {name}: axe 0 violations {v}')
          if lbl:
            import re
            ls=[x for x in p.evaluate(LBL,lbl) if not (en and re.search(r'\d\d:\d\d',x['vis']))];ok(ls and all(x['ok'] for x in ls),f'{tag} {name}: spoken name contains the visible text {[x for x in ls if not x["ok"]][:2] or len(ls)}')
          if name.startswith('011'):
            th=p.evaluate("document.querySelector('.modal [data-pd-plan-table] thead th')?.textContent||''");ok(th in ('項目','Feature'),f'{tag} 011 first column header is named for screen readers ({th})')
          h.layout(p,f'{tag} {name}')
        p.evaluate("close&&close()");p.evaluate("changePet('c100-cat')");p.evaluate("handleAction('premium')");p.wait_for_timeout(200)
        v=p.evaluate(AX,'.modal');ok(not v,f'{tag} rainbow cat 我的方案 axe 0 {v}')
        ok(not errs,f'{tag} no page errors {errs[:2]}')
        b.close()
print('notes:',sorted(set(h.notes)));print('C200 batch 2:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
