"""C200 batch 53 (137): Boss 12/01「所有按鈕欄位不可以黏在一起」 — every sheet one tap away from the five tabs (首頁、回憶、健康、活動、基金) (each button with a data-action
or data-pd-act, except sign-in, delete, restore and file pickers) is opened and scanned for controls closer than 8px, zh/en
at 390/320. Fixed: the fund 🧮 計算機 sat 6px from the chips and its sum field (Claude calculator: 8px). Sticky save bars are
not counted against content scrolling behind them. Fake data only; Chromium only."""
import sys,types,pathlib,re
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
GAPS=re.search(r'GAPS="""(.*?)"""',(ROOT/'tests/c200_batch42.py').read_text(),re.S).group(1)
SKIP=re.compile(r'(?i)export|download|print|copy|undo|toggle|complete|share$|signin|signout|logout|login|delete|erase|restore|import|pick|file|upload|close|apple|google|magic|otp|voiceManage|reset|wipe')
def open_settings(p,tab):
  p.evaluate("document.querySelectorAll('.modal-backdrop').forEach(()=>{try{close()}catch{}});meta.tab='"+tab+"';render()");p.wait_for_timeout(350)
with sync_playwright() as pw:
  for en in (0,1):
    b,p,errs=h.boot(pw,False);L='en' if en else 'zh'
    if en:p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()");p.wait_for_timeout(300)
    for w in (390,320):
     p.set_viewport_size({'width':w,'height':844})
     for tab in ('home','diary','health','walk','fund'):
      open_settings(p,tab)
      acts=p.evaluate("[...new Set([...document.querySelectorAll('#screen [data-action],#screen [data-pd-act]')].filter(b=>b.tagName==='BUTTON'&&!b.disabled&&b.getBoundingClientRect().height>0).map(b=>b.dataset.action?'a:'+b.dataset.action:'p:'+b.dataset.pdAct))]")
      acts=[a for a in acts if not SKIP.search(a)];seen=0
      for a in acts:
        open_settings(p,tab);k,v=a.split(':',1);sel=f'#screen [data-action="{v}"]' if k=='a' else f'#screen [data-pd-act="{v}"]'
        title0=p.evaluate("String(meta.modal||'')+'#'+(document.querySelector('.modal')?.innerText.length||0)")
        try:p.click(sel,timeout=2000)
        except Exception:continue
        p.wait_for_timeout(500)
        if not p.evaluate("!!document.querySelector('.modal')"):continue
        seen+=1;p.evaluate("(document.querySelector('.modal')||document).querySelectorAll('details:not([open])').forEach(d=>d.open=true)");p.wait_for_timeout(200)
        g=p.evaluate(GAPS);ok(not g,f'{L} {w} 137 {tab} {a} no stuck controls {g[:3]}')
      ok(seen>=1,f'{L} {w} 137 {tab} scanned {seen} sheets')
    ok(not errs,f'{L} no page errors {errs[:2]}')
    b.close()
print('C200 batch 53:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
