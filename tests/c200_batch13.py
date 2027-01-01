"""C200 batch 13 (065-068): the sitter handoff card's 【今天】 section lists today's recorded daily observations
(time, item, status, oldest first, at most 8);
068 the English card keeps the chip number, clinic phone and backup contact the Chinese tidy adds. Fake data only. Chinese and English, light/dark. Simulated in Chromium."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
CARD="(async()=>{await handleAction('careHandoff');await new Promise(r=>setTimeout(r,300));return document.querySelector('.modal textarea')?.value||document.querySelector('.modal').innerText})()"
def today(t):
  a=t.index('【今天') if '【今天' in t else t.index('— Today');return t[a:t.index('\n\n',a)]
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);tag='dark' if dark else 'light'
    t=p.evaluate(CARD);sec=today(t);h.close(p)
    ok('• 11:00 喝水：正常' in sec and '今天的觀察：' in sec,f'{tag} 065 existing 11:00 entry listed:\n{sec}')
    p.click('#pd-fab');p.wait_for_timeout(200)
    p.click('.modal [data-pd-act=qlAgo][data-pd-id="60"]');p.click('.modal [data-pd-id="stool:soft"]');p.wait_for_timeout(300)
    p.click('.modal [data-pd-act=qlAgo][data-pd-id="0"]');p.click('.modal [data-pd-id="dry:left"]');p.wait_for_timeout(300);h.close(p)
    sec=today(p.evaluate(CARD))
    lines=[l for l in sec.split('\n') if l.startswith('• ') and '假藥' not in l and '還沒記' not in l]
    ok(lines==['• 11:00 喝水：正常','• 18:00 便便：偏軟','• 19:00 乾糧：剩一些'],f'{tag} 065 oldest first with times {lines}')
    ok(sec.index('今天的觀察') > sec.index('假藥一號') and sec.rstrip().endswith('實際時間）'),f'{tag} 065 after meds, before the note')
    h.close(p)
    # 066 more than 8: capped with a count; unobserved entries left out
    p.evaluate("""(()=>{const pet=currentPet();for(let i=0;i<9;i++){const d=new Date(2026,10,30,9+i,5);meta.state.health_observations.push({id:'c200-o'+i,pet_id:pet.id,owner_id:pet.owner_id,kind:'vomit',status:'happened',occurred_at:d.toISOString(),occurred_on:'2026-11-30',utc_offset_minutes:480,event_count:i===0?2:1,note:'',revision:1,created_at:d.toISOString()})}
     meta.state.health_observations.push({id:'c200-un',pet_id:pet.id,owner_id:pet.owner_id,kind:'energy',status:'unobserved',occurred_at:new Date(2026,10,30,8).toISOString(),occurred_on:'2026-11-30',utc_offset_minutes:480,note:'',revision:1});saveGuest();render()})()""")
    sec=today(p.evaluate(CARD));obs=[l for l in sec.split('\n') if l.startswith('• ') and '假藥' not in l and '還沒記' not in l]
    ok(len(obs)==8 and '（還有 4 筆，見 App）' in sec,f'{tag} 066 capped at 8 with count ({len(obs)})\n{sec}')
    ok('精神' not in sec,f'{tag} 066 未觀察 left out')
    ok('09:05 嘔吐：有嘔吐 2 次' in sec,f'{tag} 066 count shown')
    h.close(p);b.close()
    # 067 English, and a pet with nothing today keeps the old text
    b,p,errs2=h.boot(pw,dark);errs+=errs2
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
    p.click('#pd-fab');p.wait_for_timeout(200);p.click('.modal [data-pd-id="urine:more"]');p.wait_for_timeout(300);h.close(p)
    t=p.evaluate(CARD);h.close(p)
    ok('Observations today:' in t and '• 7:00 PM Pee: More' in t and '• 11:00 AM Drinking: Usual' in t and '• 8:00 AM 假藥一號: not logged yet' in t,f'{tag} 067 English lines\n{t}')
    ok('Microchip number: 900000000000001' in t and '假動物醫院 02-0000-0000' in t and 'Backup contact: 假媽媽 0900-000-000' in t,f'{tag} 068 English card keeps chip, clinic phone and backup contact')
    ok(t.count('Made:')==1 and t.count('— Today')==1,f'{tag} 068 made line and Today once')
    p.evaluate("meta.state.health_observations=meta.state.health_observations.filter(o=>o.occurred_on!=='2026-11-30');saveGuest();render()")
    t=p.evaluate(CARD);h.close(p)
    ok('Observations today:\n• Not logged yet: Drinking, Dry food, Poop, Pee' in t,f'{tag} 067/142 nothing today: only the not-logged line')
    ok(not errs,f'{tag} no page errors {errs[:2]}')
    b.close()
print('C200 batch 13:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
