"""English at 100% and 125%, 390 and 320 wide: no word is split across two lines, no text runs under a button, nothing is wider than the screen, no app text is left in Chinese, 日記 is always Journal, spelling is American.
Opens every page and every sheet reachable from its buttons (local guest, made-up data). Not covered: signed-in pages, sheets opened from inside a sheet."""
import collections, os, re, sys, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
TABS = ('home', 'health', 'diary', 'gallery', 'calendar', 'fund', 'walk', 'account')
FAKE = ('假動物醫院', '假回診一', '假回診二', '假回診三', '假媽媽', '假藥一號', '半顆', '彩虹假貓咪咪')   # typed by the made-up user: stays as typed
UK = r"\b(?:cancell(?:ed|ing)|colour\w*|favourit\w*|judgement|centred|centre|(?:un)?recognised|uncategorised|summarised|greyed|catalogue|authorisation|practis\w+|totalling|organise\w*|neighbour\w*|behaviour|normalised|defence|diarrhoea|mum)\b"
def british(js):   # words in the shipped strings, also on sheets this test never opens; bare codes such as 'cancelled' or unrecognised_currency are data
    js = re.sub(r'(?<![\w\x27"])/\*.*?\*/|^\s*//[^\n]*', '', js, flags=re.S | re.M)
    return [js[max(0, m.start() - 30):m.end() + 15] for m in re.finditer(r'(?i)(?<![.$_\w-])' + UK + r'(?![_(:=\w])', js)
            if (js[m.start() - 1] in "'\"" and js[m.end()] in "'\"" and m[0][0].isupper() and not m[0].isupper()) or js[m.start() - 1] in ' “(🎓⭐' and not re.match(r'\s*[=;)&|]', js[m.end():]) and not re.search(r'(?:const|let|throw|function) $', js[:m.start()][-9:]) or js[m.start() - 1] in "'\"" and js[m.end()] == ' ']
SKIP = re.compile('close|delete|remove|logout|toggle|walkSave|export|download|print|share|png', re.I)
READ = r"""([root,fake,uk])=>{const el=document.querySelector(root);if(!el)return null;const o={split:[],zh:[],over:[],diary:[],uk:[],wide:el.scrollWidth>el.clientWidth+1};
 const lift=e=>{for(;e&&e!==el;e=e.parentElement)if(['sticky','fixed'].includes(getComputedStyle(e).position))return true;return false},unseen=e=>{for(;e&&e!==el;e=e.parentElement)if(getComputedStyle(e).clipPath!=='none')return true;return false}; // save bars float over a sheet on purpose; clipped text is for screen readers only
 const btn=[...el.querySelectorAll('button,summary,a[href],input:not([type=checkbox],[type=radio]),select')].filter(e=>e.checkVisibility()&&!e.closest('#pd-fab,.tabbar,.toast,[role=status]')&&!lift(e)).map(e=>[e,e.getBoundingClientRect()]);
 const w=document.createTreeWalker(el,4),g=document.createRange();let n;
 while(n=w.nextNode()){const e=n.parentElement;if(!n.nodeValue.trim()||e.closest('script,style,textarea,pre')||!e.checkVisibility({visibilityProperty:true}))continue;
  if(!e.closest('#pd-fab,.tabbar,.toast,[role=status],.sr-only,.topbar,.pd-ic,.modal-top')&&!lift(e)&&!unseen(e)){g.selectNodeContents(n);for(const r of g.getClientRects())for(const [b,q] of btn)if(!b.contains(e)&&!e.contains(b)&&e.getBoundingClientRect().width>2&&Math.min(r.right,q.right)-Math.max(r.left,q.left)>3&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>5)o.over.push(n.nodeValue.trim().slice(0,30)+' x '+(b.dataset.action||b.name||b.className||b.tagName))}
  let t=n.nodeValue;for(const f of fake)t=t.replaceAll(f,'');if(/[\u4e00-\u9fff]/.test(t))o.zh.push(t.trim().slice(0,50));
  if(/\bdiar(y|ies)\b/i.test(t))o.diary.push(t.trim().slice(0,50)); // one name for one thing: Journal
  if(new RegExp(uk,'i').test(t))o.uk.push(t.trim().slice(0,50));
  for(const m of n.nodeValue.matchAll(/[A-Za-z’']{4,}/g)){g.setStart(n,m.index);g.setEnd(n,m.index+m[0].length);const q=[...g.getClientRects()].filter(r=>r.width>1);
   if(q.length>1&&Math.abs(q[0].top-q[q.length-1].top)>4)o.split.push(m[0]+' in '+n.nodeValue.trim().slice(0,40))}}
 return o}"""

def cell(job):
    width, pct, tab = job; src = (ROOT / 'tests/c100_handoff.py').read_text(); m = types.ModuleType('h'); m.__file__ = str(ROOT / 'tests/c100_handoff.py'); exec(src[:src.index('PIX=')], m.__dict__)
    out = []; seen = set()
    with sync_playwright() as pw:
        b, p, errs = m.boot(pw, False)
        p.evaluate("n=>{currentPet().birthday='2025-02-10';currentPet().name='Buddy';saveGuest();if(n!==100){r29Write({...r29Now(),size:'custom',sizePct:n});r29Apply()}localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()}", pct)
        p.set_viewport_size({'width': width, 'height': 760})
        def go():
            p.evaluate("t=>{document.querySelector('.modal')&&close();meta.tab=t;render();document.querySelectorAll('#screen details').forEach(d=>d.open=true)}", tab); p.wait_for_timeout(180)
        go(); assert p.evaluate("()=>document.documentElement.lang.startsWith('en')"); out.append((width, pct, tab, '', p.evaluate(READ, ['.phone', FAKE, UK])))
        for a in p.evaluate("()=>[...new Set([...document.querySelectorAll('#screen [data-action],#pd-fab')].filter(e=>e.checkVisibility()).map(e=>e.id==='pd-fab'?'#pd-fab':'#screen [data-action=\"'+e.dataset.action+'\"]'))]"):
            if a in seen or SKIP.search(a.split('=')[-1]): continue
            seen.add(a); p.evaluate("a=>[...document.querySelectorAll(a)].find(e=>e.checkVisibility())?.click()", a); p.wait_for_timeout(160)
            if p.evaluate("()=>{document.querySelectorAll('.modal details').forEach(d=>d.open=true);return !!document.querySelector('.modal')}"): out.append((width, pct, tab, a, p.evaluate(READ, ['.modal', FAKE, UK])))
            go()
        b.close()
    return out, errs

if __name__ == '__main__':
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 4))) as ex: res = list(ex.map(cell, [(w, z, t) for z in (125, 100) for w in (320, 390) for t in TABS]))
    views = [v for r, _ in res for v in r]; errs = [e for _, x in res for e in x]; bad = collections.OrderedDict()
    for x in british((ROOT / 'app.js').read_text()): bad.setdefault(('British spelling', x), []).append('app.js')
    for w, z, t, a, o in views:
        for k in ('split', 'zh', 'over', 'diary', 'uk'):
            for x in o[k]: bad.setdefault((k, x), []).append(f'{w}/{z}% {t} {a}')
        if o['wide']: bad.setdefault(('wide', t + ' ' + a), []).append(f'{w}/{z}%')
    for (k, x), at in bad.items(): print('FAIL', k, repr(x), len(at), at[0])
    print(f'views {len(views)} | sheets {sum(bool(v[3]) for v in views)} | failed kinds {len(bad)} | page errors {len(errs)} {errs[:2]}')
    sys.exit(bool(bad or errs or len(views) < 200))
