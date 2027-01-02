"""「＋記一筆」 at rest must not cover text or take taps meant for another control. Fake data, local server only.
usage: PAWDAYS=<product folder> python3 test_fab_clear.py [--shots DIR] [--drop-rule] [--big-en | --en125 | --en]
Each cell = theme x size x tab x (top | bottom of page). Recorded separately per cell:
 text   words really under the button     near   words closer than 4px, not touching
 taps   a tool tile or medicine button partly under it, or any control whose middle is under it (checked with elementFromPoint)
 column a tool tile or medicine button that shares the button's column, so it would be covered at some scroll position
        (cannot happen, and is not counted, when the page ends above the button)
 edge   only the right end of a full-width button is under it
 miss   a real touch on the right end of a control beside the button (8px in, on its middle line) was taken by something else
An emoji pushed outside its icon box (the drawing is shown instead), words hidden for screen readers only (clip-path inset 50%) and words in a closed section are not on screen and are not counted;
neither is the part of a line that the page's own bottom edge cuts off.
--drop-rule removes the new CSS rules from the page: the test must then fail (exit 1).
--en125 runs the same cells in English at 125% text size, --big-en at 135%, --en at standard size.
Text larger than standard also has to give the button its own row: the page ends above it, and it stays while the page scrolls down.
exit 0 only if every cell shows the button, has no text/near/taps/column/edge/miss, no sideways scroll, no cut label and no page error."""
import json, os, subprocess, sys, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(os.environ.get('PAWDAYS') or Path(__file__).resolve().parents[1]).resolve()
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
PCT = 135 if '--big-en' in sys.argv else 125 if '--en125' in sys.argv else 0
EN = PCT or '--en' in sys.argv
BAD = ('text', 'near', 'taps', 'column', 'edge', 'miss', 'cut', 'wide', 'row')
DROP = '--drop-rule' in sys.argv
VIEWS = [(390, 599), (390, 664), (390, 700), (390, 844), (320, 568), (320, 640)]
SCAN = """()=>{const f=document.getElementById('pd-fab');if(!f||f.hidden||getComputedStyle(f).visibility==='hidden')return {fab:false};
 const r=f.getBoundingClientRect(),sc=document.getElementById('screen'),sr=sc.getBoundingClientRect(),text=[],near=[],taps=[],edge=[],column=[],cut=[];
 const over=(q,m)=>q.left<r.right+m&&q.right>r.left-m&&q.top<r.bottom+m&&q.bottom>r.top-m;
 const shown=e=>{const c=getComputedStyle(e);return e.checkVisibility()&&c.visibility!=='hidden'&&c.opacity!=='0'&&c.clipPath!=='inset(50%)'};
 const w=document.createTreeWalker(sc,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const t=n.nodeValue.trim(),e=n.parentElement;if(!t||!e||e.closest('#pd-fab,.pd-snack,[hidden]')||!shown(e))continue;const ic=e.closest('.pd-ic')?.getBoundingClientRect();
  const g=document.createRange();g.selectNodeContents(n);const qs=[...g.getClientRects()].filter(q=>q.width>=1&&q.height>=1&&q.bottom>=sr.top&&q.top<sr.bottom&&!(ic&&(q.left>=ic.right||q.top>=ic.bottom))).map(q=>({left:q.left,right:q.right,top:q.top,bottom:Math.min(q.bottom,sr.bottom)}));
  if(qs.some(q=>over(q,0)))text.push(t.slice(0,24));else if(qs.some(q=>over(q,4)))near.push(t.slice(0,24))}
 for(const b of sc.querySelectorAll('button,a[href],summary,input,select,textarea')){if(!shown(b)||b.closest('.pd-snack'))continue;const q=b.getBoundingClientRect();if(q.width<1||q.height<1)continue;
  if(b.matches('.cl-tile')&&(b.scrollWidth>b.clientWidth+1||b.scrollHeight>b.clientHeight+1))cut.push(b.textContent.trim().slice(0,24));
  const own=b.matches('.cl-tile,.dose-check');if(own&&sr.bottom>r.top&&q.left<r.right+4&&q.right>r.left-4)column.push(b.textContent.trim().slice(0,24));
  const L=Math.max(q.left,r.left),R=Math.min(q.right,r.right),T=Math.max(q.top,r.top,sr.top),B=Math.min(q.bottom,r.bottom,sr.bottom);if(R-L<1||B-T<1)continue;
  if(document.elementFromPoint((L+R)/2,(T+B)/2)?.closest('#pd-fab'))(own||over({left:(q.left+q.right)/2,right:(q.left+q.right)/2,top:(q.top+q.bottom)/2,bottom:(q.top+q.bottom)/2},0)?taps:edge).push(b.textContent.trim().slice(0,24)||b.className)}
 return {fab:true,text,near,taps,column,cut,edge,wide:sc.scrollWidth>sc.clientWidth||document.documentElement.scrollWidth>innerWidth}}"""
# 設定 → 閱讀輔助: choosing 特大 and saving gives the button its row at once; restoring 標準 takes it away again
def saved_size():
    src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py'); exec(src[:src.index('PIX=')], m.__dict__); got = []
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, False); p.evaluate("()=>{meta.tab='home';render()}")
        for size in ('xl', 'std'):
            p.evaluate("()=>handleAction('r29Sheet')"); p.wait_for_timeout(200); f = p.locator('.modal form[data-form=r29Prefs]')
            f.locator(f'input[name=size][value={size}]').evaluate("e=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}"); f.locator('button[type=submit]').click(); p.wait_for_timeout(400)
            got.append(p.evaluate("()=>document.getElementById('screen').getBoundingClientRect().bottom<=document.getElementById('pd-fab').getBoundingClientRect().top"))
        b.close()
    return got == [True, False] and not errs, got

# a slow finger moves the page a few pixels at a time: the button still has to step aside on the way down and come back on the way up
def slow_scroll():
    src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py'); exec(src[:src.index('PIX=')], m.__dict__); got = {}
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, False); p.evaluate("()=>{meta.tab='walk';render()}"); p.set_viewport_size({'width': 390, 'height': 599}); p.wait_for_timeout(300)
        hidden = "()=>document.documentElement.hasAttribute('data-pd-fab-tuck')"
        start = "()=>{const s=document.getElementById('screen');s.scrollTop=200;pdFabY=200;pdFabTabT=0;pdFabTuck(false)}"  # the test clock stands still, so the short wait after a tab change is ended here
        step = "async d=>{const s=document.getElementById('screen');for(let i=0;i<8;i++){s.scrollTop+=d;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}}"
        p.evaluate(start); p.wait_for_timeout(100); p.evaluate(step, 3); got['down 3px a step'] = p.evaluate(hidden)
        p.evaluate(step, -3); got['up 3px a step'] = not p.evaluate(hidden)
        p.evaluate(start); p.wait_for_timeout(100); p.evaluate("async()=>{const s=document.getElementById('screen');for(let i=0;i<12;i++){s.scrollTop+=i%2?-3:3;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}}"); got['stays through a 3px tremble'] = not p.evaluate(hidden)
        if b.browser_type.name == 'chromium':
            p.evaluate(start); p.wait_for_timeout(100); cdp = p.context.new_cdp_session(p); pt = lambda k: [{'x': 150, 'y': 450 - 3 * k}]
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt(0)})
            for k in range(1, 30): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pt(k)}); p.wait_for_timeout(16)
            got['down with a real slow finger'] = p.evaluate(hidden); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        b.close()
    return all(got.values()) and not errs, got

# stopping part-way on the way up: the button steps aside only where it would cover something, comes back when the page goes on up,
# does not flicker, and can still be reached with the keyboard
def rest_clear(size=(390, 599)):
    src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py'); exec(src[:src.index('PIX=')], m.__dict__); got = {}; n = {'stops': 0, 'covering': [], 'hidden': 0, 'needless': []}
    hidden = "()=>document.documentElement.hasAttribute('data-pd-fab-tuck')"
    go = "async d=>{const s=document.getElementById('screen');for(let i=0;i<Math.abs(d);i+=4){s.scrollTop+=Math.sign(d)*Math.min(4,Math.abs(d)-i);await new Promise(r=>requestAnimationFrame(r))}return [s.scrollTop,s.scrollHeight-s.clientHeight]}"
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, False); p.evaluate("()=>{currentPet().birthday='2025-02-10';saveGuest();meta.tab='home';render()}"); p.set_viewport_size({'width': size[0], 'height': size[1]}); p.wait_for_timeout(300)
        if EN: p.evaluate("()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}"); p.wait_for_timeout(300)
        spot = None
        for tab in p.evaluate("[...document.querySelectorAll('.tabbar [data-id],.tabbar [data-tab]')].map(e=>e.dataset.id||e.dataset.tab)"):
            p.evaluate("t=>{meta.tab=t;render();const s=document.getElementById('screen');s.scrollTop=s.scrollHeight}", tab); p.wait_for_timeout(300); p.evaluate("()=>{pdFabTabT=0}")
            while True:
                y, end = p.evaluate(go, -40)
                if y < 8: break
                p.wait_for_timeout(650); n['stops'] += 1; off = p.evaluate(hidden)
                # measure with the button put back, whatever the page decided
                c = p.evaluate("()=>document.documentElement.removeAttribute('data-pd-fab-tuck')") or p.wait_for_timeout(230) or p.evaluate(SETTLED) or p.evaluate(SCAN); over = [*c['text'], *c['taps'], *c['edge']]
                if off: p.evaluate("()=>document.documentElement.setAttribute('data-pd-fab-tuck','')"); n['hidden'] += 1
                if over and not off: n['covering'].append([tab, y, over[:3]])
                if off and not over: n['needless'].append([tab, y])
                if over and 120 < y < end - 120 and not spot: spot = (tab, y)
        got['no stop covers anything'] = n['stops'] > 40 and not n['covering']; got['stays where nothing is under it'] = not n['needless'] and n['hidden'] < n['stops']
        # a control that reaches exactly 1px under the button counts for the app as it does for the check above
        got['1px under it counts'] = p.evaluate("""()=>{meta.tab='health';render();const s=document.getElementById('screen'),f=document.getElementById('pd-fab').getBoundingClientRect(),c=document.createElement('button');document.documentElement.removeAttribute('data-pd-fab-tuck');
         c.textContent=' ';c.style.cssText='position:fixed;z-index:0;margin:0;padding:0;min-height:0;height:40px;width:200px;left:'+(f.right-200)+'px;top:'+(f.top-39)+'px';const old=[...s.children];old.forEach(e=>{if(e.id!=='pd-fab')e.style.display='none'});s.append(c);
         const q=c.getBoundingClientRect(),at=pdFabCovers(s,document.getElementById('pd-fab'));c.style.top=f.top-40+'px';const beside=pdFabCovers(s,document.getElementById('pd-fab'));c.remove();old.forEach(e=>e.style.display='');return Math.abs(q.bottom-f.top-1)<.01&&at&&!beside}""")
        tab, y = spot
        def stop():  # arrive at the covering place from below
            p.evaluate("t=>{meta.tab=t;render()}", tab); p.wait_for_timeout(300)
            for _ in range(4): p.evaluate("y=>{document.getElementById('screen').scrollTop=y+40}", y); p.wait_for_timeout(150)  # the page corrects its own height as parts of it are first drawn
            p.evaluate("()=>{pdFabTabT=0;pdFabTuck(false)}"); p.evaluate(go, -40); p.wait_for_timeout(650)
        stop(); got['steps aside at a stop'] = p.evaluate(hidden)
        p.evaluate(go, -2); p.wait_for_timeout(60); got['a 2px tremble does not bring it back'] = p.evaluate(hidden)
        p.evaluate(go, -16); got['going on up brings it back'] = not p.evaluate(hidden)
        stop(); p.evaluate("()=>{document.getElementById('screen').scrollTop=0}"); p.wait_for_timeout(650); got['back at the top it is there'] = not p.evaluate(hidden)
        p.evaluate("()=>{window._flips=0;new MutationObserver(l=>window._flips+=l.length).observe(document.documentElement,{attributes:true,attributeFilter:['data-pd-fab-tuck']})}")
        stop(); p.evaluate("()=>{window._flips=0}"); p.wait_for_timeout(1500); got['no flicker while the page rests'] = p.evaluate("()=>window._flips") == 0
        # keyboard: Tab from the control before the button in the page's order reaches it although it is out of sight, shows it, and it stays while it has focus
        stop(); p.evaluate("()=>{const f=document.getElementById('pd-fab'),all=[...document.querySelectorAll('.phone button,.phone a[href],.phone input,.phone select,.phone summary')].filter(e=>e!==f&&e.checkVisibility()&&!e.disabled&&f.compareDocumentPosition(e)&Node.DOCUMENT_POSITION_PRECEDING);all.at(-1).focus({preventScroll:true})}")
        key = 'Alt+Tab' if b.browser_type.name == 'webkit' else 'Tab'  # Safari moves through buttons with Option+Tab unless the setting is on
        p.keyboard.press(key); at = "()=>document.activeElement?.id==='pd-fab'&&!document.documentElement.hasAttribute('data-pd-fab-tuck')"; got['Tab reaches it and shows it'] = p.evaluate(at)
        p.evaluate(go, -12); p.wait_for_timeout(650); got['it keeps the focus and stays'] = p.evaluate(at)
        p.keyboard.press('Enter'); p.wait_for_timeout(300); got['Enter opens the sheet'] = p.evaluate("()=>!!document.querySelector('.modal .pd-fab-list')")
        b.close()
    n['covering'] = [len(n['covering']), *n['covering'][:3]]; n['needless'] = [len(n['needless']), *n['needless'][:3]]
    return all(got.values()) and not errs, {**got, **n, 'errors': [str(e) for e in errs][:2]}

# the right end of every control whose middle line is level with the button, and what a finger there really touches
ENDS = """()=>{const r=document.getElementById('pd-fab').getBoundingClientRect(),sr=document.getElementById('screen').getBoundingClientRect();
 return [...document.querySelectorAll('#screen :is(button,a[href],summary,select)')].map((b,i)=>{const q=b.getBoundingClientRect(),y=(q.top+q.bottom)/2;b.dataset.fabEnd=i;
  return b.checkVisibility()&&!b.disabled&&!b.closest('.pd-snack')&&q.width>=60&&y>=r.top&&y<=r.bottom&&y<sr.bottom&&{i,x:q.right-8,y,t:b.textContent.trim().slice(0,24)}}).filter(Boolean)}"""
WATCH = "()=>{if(window._fabWatch)return;window._fabWatch=1;for(const k of ['pointerdown','pointerup','touchstart','touchend','click'])window.addEventListener(k,e=>{if(!window._fabOn)return;if(k==='touchstart')window._fabHit=e.target.closest('#pd-fab')?'fab':e.target.closest('[data-fab-end]')?.dataset.fabEnd??'';e.stopImmediatePropagation();if(e.cancelable)e.preventDefault()},{capture:true,passive:false})}"
ROW = """async()=>{const s=document.getElementById('screen'),f=document.getElementById('pd-fab'),bad=[];if(s.getBoundingClientRect().bottom>f.getBoundingClientRect().top)bad.push('page under the button');
 for(let i=0;i<4;i++){s.scrollTop+=40;await new Promise(r=>setTimeout(r,170))}if(getComputedStyle(f).visibility==='hidden')bad.push('hidden while scrolling');s.scrollTop=0;await new Promise(r=>setTimeout(r,60));return bad}"""

# its slide back takes about 0.2 s, longer on a busy machine: measure only once it is really in place
SETTLED = "()=>Promise.all(document.getElementById('pd-fab').getAnimations().map(a=>a.finished.catch(()=>{}))).then(()=>null)"

def touch_ends(p, tap):
    p.evaluate(WATCH); miss = []; ends = p.evaluate(ENDS)
    for e in ends:
        p.evaluate("()=>{window._fabOn=1;window._fabHit=null}")
        tap(e['x'], e['y']); p.wait_for_timeout(30)
        hit = p.evaluate("()=>{window._fabOn=0;return window._fabHit}")
        if hit != str(e['i']): miss.append(f"{e['t']} -> {hit}")
    return len(ends), miss

# what counts as covered, checked with real touches on made-up controls placed at a known spot under the button
def judged():
    src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py'); got = {}
    src = src.replace('new_page(', 'new_page(has_touch=True,', 1) if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else src
    exec(src[:src.index('PIX=')], m.__dict__)
    PUT = """([kind,dx,dy])=>{document.getElementById('probe')?.remove();const s=document.getElementById('screen'),f=document.getElementById('pd-fab').getBoundingClientRect(),sr=s.getBoundingClientRect(),e=document.createElement(kind==='button'?'button':'span');
      e.id='probe';e.style.cssText='all:initial;position:absolute;z-index:1;width:40px;height:40px;font:16px/20px sans-serif;left:'+(f.left+dx-40-sr.left)+'px;top:'+(f.top+dy-40-sr.top+s.scrollTop)+'px';
      if(kind==='icon'){e.className='pd-ic';e.style.overflow='hidden';e.style.textIndent='40px';e.style.whiteSpace='nowrap'}e.textContent=kind==='icon'?'🧳':'字字';for(const c of [...s.children])if(c.id!=='probe')c.style.visibility='hidden';s.style.position='relative';s.append(e);const q=e.getBoundingClientRect();return [(Math.max(q.left,f.left)+Math.min(q.right,f.right))/2,(Math.max(q.top,f.top)+Math.min(q.bottom,f.bottom))/2]}"""
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, False); p.set_viewport_size({'width': 390, 'height': 599}); p.evaluate("()=>{meta.tab='walk';render()}"); p.wait_for_timeout(300); p.evaluate(WATCH)
        if b.browser_type.name == 'chromium':
            cdp = p.context.new_cdp_session(p)
            def tap(x, y): cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]}); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        else: tap = p.touchscreen.tap
        # the control's bottom right corner sits (dx, dy) inside the button's 56px box; the circle starts about 8px in from the corner
        for name, kind, at, covered, taken in (('control on the corner outside the circle', 'button', (10, 10), False, False), ('control reaching into the circle', 'button', (28, 28), True, True), ('words in the circle', 'words', (40, 40), True, True), ('emoji pushed out of an icon box that ends beside the button', 'icon', (-2, 40), False, None), ('the icon box itself under the button', 'icon', (28, 40), True, None)):
            x, y = p.evaluate(PUT, [kind, *at]); p.wait_for_timeout(60); mine = p.evaluate("()=>pdFabCovers(document.getElementById('screen'),document.getElementById('pd-fab'))")
            p.evaluate("()=>{window._fabOn=1;window._fabHit=null}"); tap(x, y); p.wait_for_timeout(40); hit = p.evaluate("()=>{window._fabOn=0;return window._fabHit}")
            got[name] = mine is covered and (taken is None or (hit == 'fab') is taken)
            if not got[name]: got[name] = [mine, hit]
        b.close()
    return all(v is True for v in got.values()) and not errs, got

def run(job):
    dark, (w, h) = job; src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py')
    src = src.replace('new_page(', 'new_page(has_touch=True,', 1) if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else src
    exec(src[:src.index('PIX=')], m.__dict__); out = []
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, dark); engine = b.browser_type.name + ' ' + b.version
        p.evaluate("()=>{currentPet().birthday='2025-02-10';saveGuest();meta.tab='home';render()}"); p.set_viewport_size({'width': w, 'height': h}); p.wait_for_timeout(300)
        if engine.startswith('chromium'):
            cdp = p.context.new_cdp_session(p)
            def tap(x, y): cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]}); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        else: tap = p.touchscreen.tap  # touch events made by the engine itself; a real iPhone is still a separate check
        if PCT: p.evaluate("n=>{r29Write({...r29Now(),size:'custom',sizePct:n});r29Apply()}", PCT)
        if EN: p.evaluate("()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}"); p.wait_for_timeout(300); assert p.evaluate("document.documentElement.lang").startswith('en')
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
                c['touched'], c['miss'] = (0, []) if at == 'bottom' else touch_ends(p, tap)
                if at == 'top' and PCT: c['row'] = p.evaluate(ROW)
                c['ok'] = bool(c['fab']) and not any(c.get(k) for k in BAD); out.append(c)
                if SHOTS: p.screenshot(path=f"{SHOTS}/{c['theme']}-{c['size']}-{tab}-{at}.png")
        errs = [str(e) for e in errs]; b.close()
    return out, errs, engine

if __name__ == '__main__':
    if SHOTS: Path(SHOTS).mkdir(parents=True, exist_ok=True)
    git = lambda a: subprocess.run(['git', '-C', str(ROOT), 'rev-parse', a], capture_output=True, text=True).stdout.strip() or 'unknown'
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(run, [(d, v) for d in (False, True) for v in VIEWS]))
    cells = [c for r in res for c in r[0]]; errs = [e for r in res for e in r[1]]
    saved, got = saved_size(); print('ok  ' if saved else 'FAIL', 'own row after saving 特大, then 標準:', got)
    slow, got = slow_scroll(); print('ok  ' if slow else 'FAIL', 'slow scrolling:', got)
    rest = True
    for size in [] if PCT else [(390, 599), (320, 568)]:  # larger text has its own row, so nothing to step aside from
        one, got = rest_clear(size); rest = rest and one; print('ok  ' if one else 'FAIL', 'stopping part-way', size, got)
    sure, got = judged(); print('ok  ' if sure else 'FAIL', 'what counts as covered:', got)
    print('head', git('HEAD'), 'tree', git('HEAD^{tree}'), 'changed files', subprocess.run(['git', '-C', str(ROOT), 'status', '--short'], capture_output=True, text=True).stdout.split(), '|', res[0][2])
    for c in cells: print('ok  ' if c['ok'] else 'FAIL', json.dumps(c, ensure_ascii=False))
    n = lambda k: sum(bool(c.get(k)) for c in cells); bad = sum(not c['ok'] for c in cells)
    print(f"cells {len(cells)} failed {bad} | text {n('text')} near {n('near')} taps {n('taps')} column {n('column')} cut {n('cut')} wide {n('wide')} edge {n('edge')} miss {n('miss')} row {n('row')} | right ends touched {sum(c['touched'] for c in cells)} | page errors {len(errs)} {errs[:2]}")
    sys.exit(bool(bad or errs or not saved or not slow or not rest or not sure or len(cells) != 120 or (not PCT and not any(c['touched'] for c in cells))))
