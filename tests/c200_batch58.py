"""C200 batch 58 (142): the pet sitter card's 「今天的觀察」 ends with 「還沒記：乾糧、尿尿」 ("Not logged yet: Dry food, Pee") — the
quick-log items with nothing today. With nothing logged today the block is just that line; when all are logged it is left out.
A record list, not a judgement. Fake data only; Chromium only."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
def card(p):
  p.evaluate("handleAction('careHandoff')");p.wait_for_timeout(700);t=p.evaluate("document.querySelector('#care-handoff-text').value");p.evaluate("close()");p.wait_for_timeout(200);return t
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,bool(en));L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    H='Observations today:' if en else '今天的觀察：';N='• Not logged yet: ' if en else '• 還沒記：'
    t=card(p);ok((N+('Dry food, Poop, Pee' if en else '乾糧、便便、尿尿')) in t,f'{L} 142 open items listed')
    i=t.splitlines().index(N+('Dry food, Poop, Pee' if en else '乾糧、便便、尿尿'));ok(t.splitlines()[i-1].startswith('• ') and H in t,f'{L} 142 after the logged lines')
    p.evaluate("observationRows('',currentPet(),localDate()).forEach(o=>{meta.state.health_observations=meta.state.health_observations.filter(x=>x.id!==o.id)});saveGuest();render()")
    t=card(p);ls=t.splitlines();ok(H in ls and ls[ls.index(H)+1]==N+('Drinking, Dry food, Poop, Pee' if en else '喝水、乾糧、便便、尿尿'),f'{L} 142 nothing logged today: just the open line')
    p.evaluate("pdFabSheet()");p.wait_for_timeout(300);p.click('.modal .pd-ql-all');p.wait_for_timeout(700);p.evaluate("close()")
    t=card(p);ok(N not in t and H in t,f'{L} 142 all logged: no open line')
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 58:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
