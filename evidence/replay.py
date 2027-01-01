"""Author's evidence, fake data, local server only: every tab of the given folder at 390 and 320 wide, zh and en, 100% text.
Per screen: page wider than the window, text cut off without an ellipsis, words under the + button (listed, not counted), page errors. Top and bottom of each page; screenshots to OUT."""
import json, os, sys, types
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
TABS = ('home', 'health', 'diary', 'gallery', 'calendar', 'fund', 'walk', 'account')
M = """()=>{const o={wide:document.documentElement.scrollWidth-innerWidth,out:[],cut:[],fab:[],text:0},f=document.querySelector('#pd-fab'),q=f&&f.checkVisibility()?f.getBoundingClientRect():null,g=document.createRange();
 for(const e of document.querySelectorAll('.phone *')){if(!e.checkVisibility({visibilityProperty:true}))continue;const own=[...e.childNodes].filter(n=>n.nodeType===3&&/[\p{L}\p{N}]/u.test(n.nodeValue));if(!own.length||e.closest('.toast,[role=status]'))continue;o.text++;
  if(getComputedStyle(e).clipPath!=='none')continue;const r=e.getBoundingClientRect();let s=false;for(let p=e.parentElement;p;p=p.parentElement){if(/auto|scroll/.test(getComputedStyle(p).overflowX)&&p.scrollWidth>p.clientWidth+1)s=true}
  if(!s&&r.width>1&&(r.right>innerWidth+1||r.left<-1))o.out.push(e.textContent.trim().slice(0,40));
  if(q&&!f.contains(e)&&!e.closest('.tabbar'))for(const n of own){g.selectNodeContents(n);if([...g.getClientRects()].some(t=>t.right>q.left&&t.left<q.right&&t.bottom>q.top&&t.top<q.bottom))o.fab.push(e.textContent.trim().slice(0,30))}
  const c=getComputedStyle(e);if(e.scrollWidth>e.clientWidth+1&&c.overflowX==='hidden'&&c.textOverflow!=='ellipsis'&&e.clientWidth>1)o.cut.push(e.textContent.trim().slice(0,40))}
 return o}"""
src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py'); exec(src[:src.index('PIX=')], m.__dict__)
rows, bad = [], 0
with sync_playwright() as pw:
    b, p, errs = m.boot(pw, False)
    p.wait_for_function("![...document.querySelectorAll('.toast')].some(e=>e.checkVisibility({opacityProperty:true}))", timeout=15000) if p.evaluate("!!document.querySelector('.toast')") else None
    for lang in ('zh-TW', 'en'):
        p.evaluate("l=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);render()}", lang)
        for w, h in ((390, 844), (320, 568)):
            p.set_viewport_size({'width': w, 'height': h})
            for tab in TABS:
                p.evaluate("t=>{document.querySelector('.modal')&&close();meta.tab=t;render();scrollTo(0,0)}", tab); p.wait_for_timeout(350)
                for end in ('top', 'bottom'):
                    if end == 'bottom': p.evaluate("()=>{for(const e of [document.scrollingElement,...document.querySelectorAll('.phone,.phone *')])if(e.scrollHeight>e.clientHeight+40&&/auto|scroll/.test(getComputedStyle(e).overflowY)||e===document.scrollingElement)e.scrollTop=1e6}"); p.wait_for_timeout(350)
                    r = p.evaluate(M); inner = p.evaluate("innerWidth"); n = len(errs)
                    p.screenshot(path=OUT / f'{lang}-{w}-{tab}-{end}.png')
                    ok = inner == w and r['wide'] <= 0 and not r['out'] and not r['cut'] and r['text'] > 5 and not n; bad += not ok
                    rows.append(dict(lang=lang, width=inner, tab=tab, end=end, ok=ok, errors=n, **r)); print('PASS' if ok else 'FAIL', json.dumps(rows[-1], ensure_ascii=False))
    b.close()
(OUT / 'measures.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1)); print(f'{len(rows)} screens, {bad} failed, screens with words under the + button (listed only; PR #274 is the change about this) {sum(bool(r['fab']) for r in rows)}, page errors {errs}'); sys.exit(bool(bad) or len(rows) != 64)
