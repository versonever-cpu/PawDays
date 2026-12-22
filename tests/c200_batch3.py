"""C200 batch 3 (021-030, Boss approved B 今日快記少步驟): quick log rows at the top of 「記一筆」.
Fake data only (one living dog, one rainbow cat), 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
def obs(p):return p.evaluate("meta.state.health_observations.map(r=>({pet:r.pet_id,kind:r.kind,status:r.status,food:r.food_type,count:r.event_count}))")
def toast(p):return p.evaluate("[...document.querySelectorAll('.toast,[role=status],[aria-live]')].map(e=>e.innerText).join(' | ')")
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844})
      dog=p.evaluate("currentPet().id");n0=len(obs(p))
      # 021 the FAB sheet opens with the quick log first, for the current pet
      taps=0;p.click('#pd-fab');taps+=1;p.wait_for_timeout(250)
      ok(p.locator('.modal [data-pd-ql]').count()==1,f'{tag} 021 記一筆 sheet has a 快記 section')
      first=p.evaluate("(()=>{const m=document.querySelector('.modal');const q=m.querySelector('[data-pd-ql]'),l=m.querySelector('.pd-fab-list');return !!(q&&l&&(q.compareDocumentPosition(l)&Node.DOCUMENT_POSITION_FOLLOWING))})()")
      ok(first,f'{tag} 021 快記 sits above the normal list')
      name=p.evaluate("currentPet().name")
      ok(name in p.inner_text('.modal [data-pd-ql]'),f'{tag} 022 header names the pet ({name})')
      rows=p.evaluate("[...document.querySelectorAll('.modal [data-pd-ql-row]')].map(r=>r.dataset.pdQlRow)")
      ok(rows==['water','dry','stool','urine'],f'{tag} 022 rows are water/dry/stool/urine: {rows}')
      ok(n0==len(obs(p)),f'{tag} 023 opening the sheet saves nothing')
      # 024 two taps: ＋ then 正常 for water
      p.click('.modal [data-pd-id="water:usual"]');taps+=1;p.wait_for_timeout(300)
      o=obs(p);new=[x for x in o if x['kind']=='water']
      ok(taps==2 and len(o)==n0+1 and new and new[-1]['status']=='usual' and new[-1]['pet']==dog,f'{tag} 024 water usual saved for the dog in {taps} taps')
      ok(p.locator('.modal').count()==1,f'{tag} 024 sheet stays open after saving')
      ok('已記' in toast(p) and '喝水' in toast(p),f'{tag} 024 toast says 已記：喝水')
      ok(p.locator('.modal [data-pd-ql-row=water] [data-pd-act=qlUndo]').count()==1,f'{tag} 025 saved row offers 復原')
      ok(p.locator('.modal [data-pd-ql-row=stool] [data-pd-act=ql]').count()==4,f'{tag} 025 other rows untouched')
      # 026 dry food records appetite with food_type 乾糧, poop count stays null
      p.click('.modal [data-pd-id="dry:left"]');p.wait_for_timeout(250)
      p.click('.modal [data-pd-id="stool:soft"]');p.wait_for_timeout(250)
      o=obs(p)
      ok(any(x['kind']=='appetite' and x['food']=='乾糧' and x['status']=='left' for x in o),f'{tag} 026 dry food → appetite 乾糧 剩一些')
      ok(any(x['kind']=='stool' and x['status']=='soft' and x['count'] is None for x in o),f'{tag} 026 poop soft without a made-up count')
      ok(not any(x['kind']=='urine' for x in o[n0:]),f'{tag} 026 untapped urine is not recorded')
      # 027 undo removes exactly that entry
      p.click('.modal [data-pd-ql-row=water] [data-pd-act=qlUndo]');p.wait_for_timeout(250)
      o=obs(p)
      ok(len(o)==n0+2 and not any(x['kind']=='water' for x in o[n0:]),f'{tag} 027 undo removed only the water entry')
      ok(p.locator('.modal [data-pd-ql-row=water] [data-pd-act=ql]').count()==4,f'{tag} 027 water row is tappable again')
      h.layout(p,f'{tag} 028 quick log sheet')
      # 028 tap targets
      small=p.evaluate("[...document.querySelectorAll('.modal .pd-ql button')].filter(b=>{const r=b.getBoundingClientRect();return r.height<44||r.width<44}).length")
      ok(small==0,f'{tag} 028 all quick log buttons ≥44px ({small} small)')
      h.close(p)
      # 029 reopen: last known shows
      p.click('#pd-fab');p.wait_for_timeout(250)
      last=p.inner_text('.modal [data-pd-ql-row=stool] [data-pd-ql-last]')
      ok('偏軟' in last,f'{tag} 029 stool row shows last entry: {last}')
      # 029 pet switched under an open sheet: nothing saved, clear message
      p.evaluate("meta.state.pets.find(x=>x.id==='c100-cat').profile_details.stopped_on=null");p.evaluate("meta.currentPet='c100-cat'")
      n1=len(obs(p));p.click('.modal [data-pd-id="urine:usual"]');p.wait_for_timeout(250)
      ok(len(obs(p))==n1,f'{tag} 029 switched pet: nothing saved')
      ok('毛孩已切換' in toast(p),f'{tag} 029 switched pet: toast explains')
      h.close(p)
      b.close()
      b,p,errs2=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844});errs+=errs2
      # 030 rainbow cat: no quick log saved for memorial pets
      p.evaluate("changePet('c100-cat')");p.wait_for_timeout(150)
      ql=p.evaluate("pdQlHtml()")
      ok(ql=='',f'{tag} 030 memorial cat gets no quick log')
      # 030 English
      p.evaluate("changePet(meta.state.pets[0].id)")
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.click('#pd-fab');p.wait_for_timeout(250)
      t=p.inner_text('.modal [data-pd-ql]')
      ok('Quick log' in t and 'Drinking' in t and 'Poop' in t and '喝水' not in t,f'{tag} 030 English quick log: {t[:60]!r}')
      p.click('.modal [data-pd-id="urine:more"]');p.wait_for_timeout(250)
      ok('Logged' in toast(p) and 'Pee' in toast(p),f'{tag} 030 English toast')
      h.layout(p,f'{tag} 030 English quick log');h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 3:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
