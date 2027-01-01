"""C200 batch 11 (059-062): 「✓ 其餘都照常」 in 快記 logs the usual choice for every row not yet logged, each with its own Undo.
Fake data only. 390/320px, light/dark, Chinese and English. Simulated in Chromium; not a device test."""
import sys,types,pathlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=(ROOT/'tests/c100_handoff.py').read_text()
h=types.ModuleType('h');h.__file__=str(ROOT/'tests/c100_handoff.py');exec(src[:src.index('PIX=')],h.__dict__)
ok=h.ok
NEW="(n=>meta.state.health_observations.slice(n).map(o=>o.kind+':'+o.status+(o.food_type?':'+o.food_type:'')))"
TOAST="document.getElementById('toast').textContent"
with sync_playwright() as pw:
  for dark in (False,True):
    for W in (390,320):
      tag=('dark' if dark else 'light')+f' {W}'
      b,p,errs=h.boot(pw,dark);p.set_viewport_size({'width':W,'height':844});p.evaluate("(()=>{meta.state.health_observations=meta.state.health_observations.filter(o=>o.id!=='o1');saveGuest();render()})()");  # batch 36: start with nothing logged today
      p.click('#pd-fab');p.wait_for_timeout(200)
      ok(p.locator('.modal .pd-ql-all').count()==1,f'{tag} 059 button shown')
      h.layout(p,f'{tag} 059 header with button')
      n0=p.evaluate("meta.state.health_observations.length")
      p.click('.modal .pd-ql-all');p.wait_for_timeout(500)
      new=p.evaluate(NEW+f"({n0})")
      ok(new==['water:usual','appetite:finished:乾糧','stool:formed','urine:usual'],f'{tag} 060 four usual entries {new}')
      t=p.evaluate(TOAST);ok('4 項照常' in t and '喝水' in t,f'{tag} 060 one summary toast: {t}')
      ok(p.locator('.modal [data-pd-act=qlUndo]').count()==4 and p.locator('.modal .pd-ql-all').count()==0,f'{tag} 060 each row has Undo, button gone')
      p.click('.modal [data-pd-ql-row=stool] [data-pd-act=qlUndo]');p.wait_for_timeout(300)
      ok(p.evaluate(NEW+f"({n0})")==['water:usual','appetite:finished:乾糧','urine:usual'],f'{tag} 060 one row undone on its own')
      ok(p.locator('.modal .pd-ql-all').count()==0,f'{tag} 059 one open row: no button (just tap the row)')
      h.close(p)
      # 061 only rows not yet logged; a logged "less" stays
      b.close();b,p,errs2=h.boot(pw,dark);errs+=errs2;p.set_viewport_size({'width':W,'height':844});p.evaluate("(()=>{meta.state.health_observations=meta.state.health_observations.filter(o=>o.id!=='o1');saveGuest();render()})()");  # batch 36: start with nothing logged today
      p.click('#pd-fab');p.wait_for_timeout(200);n0=p.evaluate("meta.state.health_observations.length")
      p.click('.modal [data-pd-id="water:less"]');p.wait_for_timeout(300)
      p.click('.modal [data-pd-act=qlAgo][data-pd-id="30"]');p.click('.modal .pd-ql-all');p.wait_for_timeout(500)
      new=p.evaluate(NEW+f"({n0})")
      ok(new==['water:less','appetite:finished:乾糧','stool:formed','urine:usual'],f'{tag} 061 skips the row already logged {new}')
      ok('3 項照常' in p.evaluate(TOAST),f'{tag} 061 toast counts 3')
      ok(p.evaluate("new Date(meta.state.health_observations.at(-1).occurred_at).getHours()+':'+new Date(meta.state.health_observations.at(-1).occurred_at).getMinutes()")=='18:30',f'{tag} 061 uses the chosen time row')
      h.close(p)
      # 061 a failure mid-way keeps earlier rows and names the rest
      b.close();b,p,errs2=h.boot(pw,dark);errs+=errs2;p.set_viewport_size({'width':W,'height':844});p.evaluate("(()=>{meta.state.health_observations=meta.state.health_observations.filter(o=>o.id!=='o1');saveGuest();render()})()");  # batch 36: start with nothing logged today
      p.evaluate("(()=>{const base=writeObservation;let n=0;writeObservation=async(...a)=>{if(a[2]==='insert'&&++n===3)throw Error('模擬失敗');return base(...a)}})()")
      p.click('#pd-fab');p.wait_for_timeout(200);n0=p.evaluate("meta.state.health_observations.length")
      p.click('.modal .pd-ql-all');p.wait_for_timeout(500)
      ok(p.evaluate(NEW+f"({n0})")==['water:usual','appetite:finished:乾糧'],f'{tag} 061 first two kept')
      t=p.evaluate(TOAST);ok('已記 2 項' in t and '沒記到：便便、尿尿' in t,f'{tag} 061 error names what was not logged: {t}')
      ok(p.locator('.modal [data-pd-act=qlUndo]').count()==2 and p.locator('.modal .pd-ql-all').count()==1,f'{tag} 061 two Undo, button back for the rest')
      p.click('.modal .pd-ql-all');p.wait_for_timeout(500)
      ok(p.evaluate(NEW+f"({n0})")==['water:usual','appetite:finished:乾糧','stool:formed','urine:usual'],f'{tag} 061 retry logs the rest, no duplicates')
      h.close(p)
      # 062 English, memorial none
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      b.close();b,p,errs2=h.boot(pw,dark);errs+=errs2;p.set_viewport_size({'width':W,'height':844});p.evaluate("(()=>{meta.state.health_observations=meta.state.health_observations.filter(o=>o.id!=='o1');saveGuest();render()})()");  # batch 36: start with nothing logged today
      p.evaluate("localStorage.setItem('pawdays-locale:'+appearanceScope(),'en');render()")
      p.click('#pd-fab');p.wait_for_timeout(200)
      ok(p.inner_text('.modal .pd-ql-all').strip()=='✓ Rest as usual',f'{tag} 062 English label')
      h.layout(p,f'{tag} 062 English header')
      p.click('.modal .pd-ql-all');p.wait_for_timeout(500)
      t=p.evaluate(TOAST);ok('Logged 4 as usual for 假犬阿福: Drinking, Dry food, Poop, Pee' in t,f'{tag} 062 English toast {t}')
      h.close(p)
      ok(not errs,f'{tag} no page errors {errs[:2]}')
      b.close()
print('C200 batch 11:',('FAIL '+str(len(h.fails))) if h.fails else 'PASS')
sys.exit(1 if h.fails else 0)
