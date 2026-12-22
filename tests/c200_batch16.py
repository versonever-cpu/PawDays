"""C200 batch 16 (077-078): English vet pack daily-observation lines are fully English — a day line ending in a count
(「週六 11/28（偏軟）1 次」) and the item total (「，共 N 次」) were left in Chinese. Chinese is unchanged. Fake data; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
VET="(async()=>{await handleAction('vetSummary');await new Promise(r=>setTimeout(r,400));const v=document.querySelector('.modal textarea').value;close();return v})()"
SEED="""(()=>{const pet=currentPet();const mk=(id,kind,status,day,hh,cnt)=>{const d=new Date(2026,10,day,hh);meta.state.health_observations.push({id,pet_id:pet.id,owner_id:pet.owner_id,kind,status,occurred_at:d.toISOString(),occurred_on:'2026-11-'+day,utc_offset_minutes:480,event_count:cnt,note:'',revision:1,created_at:d.toISOString()})};
 mk('c200-v1','vomit','happened',27,9,2);mk('c200-v2','vomit','happened',29,9,1);saveGuest();render()})()"""
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    p.evaluate(SEED)
    zh=p.evaluate(VET)
    ok('　週六 11/28（偏軟）1 次' in zh and '共 3 次' in zh,f'{tag} 077 Chinese unchanged\n{zh[:600]}')
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
    en=p.evaluate(VET)
    sec=en[en.index('— Daily observations'):en.index('— Activity')]
    ok('　Sat, Nov 28 (Soft) 1 time' in sec,f'{tag} 077 day line with count in English\n{sec}')
    ok(re.search(r'Vomiting \(2 of 7 days recorded, 3 times\)',sec) is not None,f'{tag} 078 item total in English\n{sec}')
    ok('　Fri, Nov 27 (Vomited) 2 times' in sec,f'{tag} 077 plural count')
    cjk=[l for l in sec.split('\n') if re.search(r'[一-鿿]',l)]
    ok(not cjk,f'{tag} 077 no Chinese left in the section {cjk}')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 16:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
