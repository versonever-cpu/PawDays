"""C200 batch 55 (R7 補測「健康｜全部」): the 體重趨勢 range 7 天／30 天／全部 with 0, 1 and 5 weights (spanning 70 days), zh/en at
390/320: the pressed state follows the tap, 全部 shows every weight while 30 天 hides the older ones, nothing is blank or clipped,
no page errors. Also 「健康｜記第一筆體重」: tap it with no weights, type 5.2 kg, save → the card shows 5.2 and the empty
note is gone. Verification only (no code change). Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAPS=re.search(r'GAPS="""(.*?)"""',(ROOT/'tests/c200_batch42.py').read_text(),re.S).group(1)
SETW="rows=>{const d=currentPet();meta.state.health_records=meta.state.health_records.filter(r=>!(r.pet_id===d.id&&Number(r.weight_kg)>0));rows.forEach(([on,kg],i)=>meta.state.health_records.push({id:'wx'+i,pet_id:d.id,kind:'weight',occurred_on:on,note:'',weight_kg:kg,created_at:'2026-11-01T03:00:00.000Z'}));saveGuest();render()}"
CARD="(()=>{const c=document.querySelector('#screen .weight-trend');return [[...c.querySelectorAll('[data-action=weightRange]')].map(b=>b.getAttribute('aria-pressed')).join(','),c.innerText,c.getBoundingClientRect().height]})()"
SETS={0:[],1:[['2026-11-29',5.2]],5:[['2026-09-21',4.6],['2026-10-12',4.8],['2026-11-02',5.0],['2026-11-20',5.1],['2026-11-29',5.2]]}
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for n,rows in SETS.items():
      p.evaluate(SETW,rows);p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
      for w in (390,320):
        p.set_viewport_size({'width':w,'height':844});p.wait_for_timeout(150)
        for i,lab in enumerate(('7','30','all')):
          p.locator('#screen .weight-trend [data-action=weightRange]').nth(i).click();p.wait_for_timeout(300)
          pr,txt,hgt=p.evaluate(CARD)
          ok(pr.split(',')[i]=='true' and pr.count('true')==1,f'{L} {w} n={n} {lab} pressed {pr}')
          ok(hgt>120 and len(txt.strip())>10,f'{L} {w} n={n} {lab} not blank ({hgt:.0f}px)')
          if n==5:
            has_old=('4.6' in txt) or bool(p.evaluate("[...document.querySelectorAll('#screen .weight-trend svg [aria-label],#screen .weight-trend svg title')].some(e=>/4\\.6/.test(e.getAttribute('aria-label')||e.textContent))"))
            if lab=='all':ok(has_old,f'{L} {w} 全部 includes the 9/21 weight')
            if lab=='30':ok(not has_old,f'{L} {w} 30 天 leaves out the 9/21 weight')
          g=p.evaluate(GAPS.replace("document.querySelector('.modal')||",''));ok(not g,f'{L} {w} n={n} {lab} no stuck controls {g[:3]}')
        h.layout(p,f'{L} {w} weight n={n}')
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});p.evaluate(SETW,[]);p.evaluate("meta.tab='health';render()");p.wait_for_timeout(300)
      first='Record the first weight' if en else '記第一筆體重'
      p.click(f'#screen .weight-trend button:has-text("{first}")');p.wait_for_timeout(400)
      ok(p.evaluate("meta.modal")==('快速記體重') or p.evaluate("!!document.querySelector('.modal [name=weight_value]')"),f'{L} {w} first weight opens the weight form')
      h.layout(p,f'{L} {w} first weight form')
      p.fill('.modal [name=weight_value]','5.2');p.click('.modal button[type=submit]');p.wait_for_timeout(600)
      pr,txt,hgt=p.evaluate(CARD)
      ok('5.2' in txt and first not in txt,f'{L} {w} after saving the card shows 5.2 and the empty note is gone')
      ok(p.evaluate("meta.state.health_records.filter(r=>r.pet_id===currentPet().id&&Number(r.weight_kg)===5.2).length")==1,f'{L} {w} exactly one 5.2 kg record saved')
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 55:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
