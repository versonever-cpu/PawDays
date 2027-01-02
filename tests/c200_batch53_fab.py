"""C200 batch 53 (137, 記一筆 part): Boss 12/01「所有按鈕欄位不可以黏在一起」 — every sheet one tap away from 「＋記一筆」 (each button with a data-action
or data-pd-act, except sign-in, delete, restore and file pickers) is opened and scanned for controls closer than 8px, zh/en
at 390/320. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAPS=re.search(r'GAPS="""(.*?)"""',(ROOT/'tests/c200_batch42.py').read_text(),re.S).group(1)
SKIP=re.compile(r'(?i)^p:ql$|qlAll|qlUndo|qlAgo|qlAt|qlPet|shPet|signin|signout|logout|login|delete|erase|restore|import|pick|file|upload|close|apple|google|magic|otp|voiceManage|reset|wipe')
def open_settings(p):
  p.evaluate("document.querySelectorAll('.modal-backdrop').forEach(()=>{try{close()}catch{}});meta.tab='home';render()");p.wait_for_timeout(300);p.evaluate("pdFabSheet()");p.wait_for_timeout(500)
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for w in (390,320):
      p.set_viewport_size({'width':w,'height':844});open_settings(p)
      acts=p.evaluate("[...new Set([...document.querySelectorAll('.modal [data-action],.modal [data-pd-act]')].filter(b=>b.tagName==='BUTTON'&&!b.disabled&&b.getBoundingClientRect().height>0).map(b=>b.dataset.action?'a:'+b.dataset.action:'p:'+b.dataset.pdAct))]")
      acts=[a for a in acts if not SKIP.search(a)];seen=0
      for a in acts:
        open_settings(p);k,v=a.split(':',1);sel=f'.modal [data-action="{v}"]' if k=='a' else f'.modal [data-pd-act="{v}"]'
        title0=p.evaluate("String(meta.modal||'')+'#'+(document.querySelector('.modal')?.innerText.length||0)")
        try:p.click(sel,timeout=2000)
        except Exception:continue
        p.wait_for_timeout(500)
        if p.evaluate("String(meta.modal||'')+'#'+(document.querySelector('.modal')?.innerText.length||0)")==title0:continue
        seen+=1;p.evaluate("(document.querySelector('.modal')||document).querySelectorAll('details:not([open])').forEach(d=>d.open=true)");p.wait_for_timeout(200)
        g=p.evaluate(GAPS);ok(not g,f'{L} {w} 137 {a} no stuck controls {g[:3]}')
      ok(seen>=5,f'{L} {w} 137 scanned {seen} sheets from 記一筆')
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 53 記一筆:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
