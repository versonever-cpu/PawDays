"""「＋記一筆」 at rest must not cover text or take taps meant for another control. Fake data, local server only.
usage: PAWDAYS=<product folder> python3 test_fab_clear.py [--shots DIR] [--drop-rule] [--big-en]
Each cell = theme x size x tab x (top | bottom of page). Recorded separately per cell:
 text   words really under the button     near   words closer than 4px, not touching
 taps   a tool tile or medicine button partly under it, or any control whose middle is under it (checked with elementFromPoint)
 column a tool tile or medicine button that shares the button's column, so it would be covered at some scroll position
 edge   only the right end of a full-width button is under it: reported, does not fail the test
Words hidden for screen readers only (clip-path inset 50%) and words in a closed section are not on screen and are not counted.
--drop-rule removes the new CSS rules from the page: the test must then fail (exit 1).
--big-en runs the same cells in English at 135% text size.
exit 0 only if every cell shows the button, has no text/near/taps/column, no sideways scroll, no cut label and no page error."""
import json, os, subprocess, sys, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(os.environ.get('PAWDAYS') or Path(__file__).resolve().parents[1]).resolve()
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
BIG = '--big-en' in sys.argv
DROP = '--drop-rule' in sys.argv
VIEWS = [(390, 599), (390, 664), (390, 700), (390, 844), (320, 568), (320, 640)]
SCAN = """()=>{const f=document.getElementById('pd-fab');if(!f||f.hidden||getComputedStyle(f).visibility==='hidden')return {fab:false};
 const r=f.getBoundingClientRect(),sc=document.getElementById('screen'),sr=sc.getBoundingClientRect(),text=[],near=[],taps=[],edge=[],column=[],cut=[];
 const over=(q,m)=>q.left<r.right+m&&q.right>r.left-m&&q.top<r.bottom+m&&q.bottom>r.top-m;
 const shown=e=>{const c=getComputedStyle(e);return e.checkVisibility()&&c.visibility!=='hidden'&&c.opacity!=='0'&&c.clipPath!=='inset(50%)'};
 const w=document.createTreeWalker(sc,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const t=n.nodeValue.trim(),e=n.parentElement;if(!t||!e||e.closest('#pd-fab,.pd-snack,[hidden]')||!shown(e))continue;
  const g=document.createRange();g.selectNodeContents(n);const qs=[...g.getClientRects()].filter(q=>q.width>=1&&q.height>=1&&q.bottom>=sr.top&&q.top<=sr.bottom);
  if(qs.some(q=>over(q,0)))text.push(t.slice(0,24));else if(qs.some(q=>over(q,4)))near.push(t.slice(0,24))}
 for(const b of sc.querySelectorAll('button,a[href],summary,input,select,textarea')){if(!shown(b)||b.closest('.pd-snack'))continue;const q=b.getBoundingClientRect();if(q.width<1||q.height<1)continue;
  if(b.matches('.cl-tile')&&(b.scrollWidth>b.clientWidth+1||b.scrollHeight>b.clientHeight+1))cut.push(b.textContent.trim().slice(0,24));
  const own=b.matches('.cl-tile,.dose-check');if(own&&q.left<r.right+4&&q.right>r.left-4)column.push(b.textContent.trim().slice(0,24));
  const L=Math.max(q.left,r.left),R=Math.min(q.right,r.right),T=Math.max(q.top,r.top,sr.top),B=Math.min(q.bottom,r.bottom,sr.bottom);if(R-L<1||B-T<1)continue;
  if(document.elementFromPoint((L+R)/2,(T+B)/2)?.closest('#pd-fab'))(own||over({left:(q.left+q.right)/2,right:(q.left+q.right)/2,top:(q.top+q.bottom)/2,bottom:(q.top+q.bottom)/2},0)?taps:edge).push(b.textContent.trim().slice(0,24)||b.className)}
 return {fab:true,text,near,taps,column,cut,edge,wide:sc.scrollWidth>sc.clientWidth||document.documentElement.scrollWidth>innerWidth}}"""

def run(job):
    dark, (w, h) = job; src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py')
    exec(src[:src.index('PIX=')], m.__dict__); out = []
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, dark); engine = b.browser_type.name + ' ' + b.version
        p.evaluate("()=>{currentPet().birthday='2025-02-10';saveGuest();meta.tab='home';render()}"); p.set_viewport_size({'width': w, 'height': h}); p.wait_for_timeout(300)
        if BIG: p.evaluate("()=>{r29Write({...r29Now(),size:'custom',sizePct:135});r29Apply();localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}"); p.wait_for_timeout(300)
        if DROP: assert p.evaluate("()=>{const s=document.getElementById('pd-fab-clear');s?.remove();return !!s}"), 'the new rules are not on this page'
        for tab in p.evaluate("[...document.querySelectorAll('.tabbar [data-id],.tabbar [data-tab]')].map(e=>e.dataset.id||e.dataset.tab)"):
            p.evaluate("t=>{meta.tab=t;render()}", tab); p.wait_for_timeout(300)
            for at in ('top', 'bottom'):
                p.evaluate("a=>{const s=document.getElementById('screen');s.scrollTop=a==='top'?0:s.scrollHeight}", at); p.wait_for_timeout(350)
                p.evaluate("document.documentElement.removeAttribute('data-pd-fab-tuck')"); p.wait_for_timeout(250)
                c = {'theme': 'dark' if dark else 'light', 'size': f'{w}x{h}', 'tab': tab, 'at': at, **p.evaluate(SCAN)}
                if at == 'bottom':  # the tiles inside a closed section must be clear too once it is opened
                    p.evaluate("()=>document.querySelectorAll('#screen details').forEach(d=>d.open=true)"); p.wait_for_timeout(150); more = p.evaluate(SCAN)
                    for k in ('column', 'cut'): c[k] = sorted({*c.get(k, []), *more.get(k, [])})
                c['ok'] = bool(c['fab']) and not any(c[k] for k in ('text', 'near', 'taps', 'column', 'cut', 'wide')); out.append(c)
                if SHOTS: p.screenshot(path=f"{SHOTS}/{c['theme']}-{c['size']}-{tab}-{at}.png")
        errs = [str(e) for e in errs]; b.close()
    return out, errs, engine

if __name__ == '__main__':
    if SHOTS: Path(SHOTS).mkdir(parents=True, exist_ok=True)
    git = lambda a: subprocess.run(['git', '-C', str(ROOT), 'rev-parse', a], capture_output=True, text=True).stdout.strip() or 'unknown'
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(run, [(d, v) for d in (False, True) for v in VIEWS]))
    cells = [c for r in res for c in r[0]]; errs = [e for r in res for e in r[1]]
    print('head', git('HEAD'), 'tree', git('HEAD^{tree}'), 'changed files', subprocess.run(['git', '-C', str(ROOT), 'status', '--short'], capture_output=True, text=True).stdout.split(), '|', res[0][2])
    for c in cells: print('ok  ' if c['ok'] else 'FAIL', json.dumps(c, ensure_ascii=False))
    n = lambda k: sum(bool(c.get(k)) for c in cells); bad = sum(not c['ok'] for c in cells)
    print(f"cells {len(cells)} failed {bad} | text {n('text')} near {n('near')} taps {n('taps')} column {n('column')} cut {n('cut')} wide {n('wide')} | edge (reported only) {n('edge')} | page errors {len(errs)} {errs[:2]}")
    sys.exit(bool(bad or errs or len(cells) != 120))
