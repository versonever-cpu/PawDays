"""C200 batch 44 (127): when the owner has saved 「想問獸醫的事」, the English vet pack used to stay almost entirely in Chinese
(the questions and the closing line changed the text box's value but not its text node, so the line translator skipped it).
Now it is English, the owner's own questions are kept word for word, and toggling a share part keeps it English.
Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
T="document.querySelector('#care-handoff-text').value"
with sync_playwright() as pw:
  for dark in (False,True):
    b,p,errs=h.boot(pw,dark);L='dark' if dark else 'light'
    p.evaluate("localStorage.setItem(vqKey(currentPet()),JSON.stringify(['假問題：最近常抓耳朵要擦藥嗎','假問題二']))")
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(700);z=p.evaluate(T)
    ok('【想問獸醫的問題】\n• 假問題：最近常抓耳朵要擦藥嗎\n• 假問題二\n' in z,f'{L} zh questions listed')
    h.close(p)
    p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    p.evaluate("handleAction('vetSummary')");p.wait_for_timeout(800);t=p.evaluate(T)
    ok(t.startswith('— Vet visit prep —') and '【' not in t,f'{L} 127 English headings')
    ok('— Questions for the vet —\n• 假問題：最近常抓耳朵要擦藥嗎\n• 假問題二\n• Do we need a follow-up visit? When?' in t,f'{L} 127 owner questions kept, rest English')
    ok('This summary was' in t and '此摘要' not in t,f'{L} 127 closing line English')
    p.evaluate("(()=>{const d=document.querySelector('.modal details.share-options');if(d)d.open=true;document.querySelector('.modal [data-share-part=chip]').click()})()");p.wait_for_timeout(400)
    t2=p.evaluate(T);ok('【' not in t2 and 'Microchip' not in t2 and '假問題二' in t2,f'{L} 127 toggle keeps English')
    h.close(p);ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 44:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
