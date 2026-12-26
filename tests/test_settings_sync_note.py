"""Signed in, English: opening Settings froze the whole page. The "Last synced" line wrote 19:22, the English layer showed
7:22 PM, and the line was written again for ever. Settings must open, settle, and still follow a new sync time or an error.
390/320, Chinese/English. Fake account and fake data only; nothing is sent anywhere."""
from pathlib import Path
import os,shutil,sys
from playwright.sync_api import sync_playwright
ROOT=Path(os.environ.get('PAWDAYS_ROOT') or Path(__file__).resolve().parents[1])
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
# The guard turns an endless rewrite into a failed check: a frozen page would otherwise hang the test itself.
SETUP="""()=>{
 window.__writes=0;window.__runaway=false;
 new MutationObserver(rs=>{for(const r of rs){const e=r.target.nodeType===3?r.target.parentElement:r.target;if(e?.closest?.('[data-pd-sync]'))__writes++}
  if(__writes>200&&!__runaway){__runaway=true;pdSyncNote=()=>{}}}).observe(document.body,{subtree:true,childList:true,characterData:true});
 getClient=async()=>({auth:{signOut:async()=>({error:null})}});
 window.__at=(days,h,m)=>{const d=new Date();d.setDate(d.getDate()-days);d.setHours(h,m,0,0);return d.getTime()};
 window.__sync=(at,err='')=>{PD_SYNC={uid:'acct-a',at,err}};
}"""
bad=[];n=0
def ok(c,label,got=''):
 global n;n+=1;bad.append(label) if not c else None;print(('ok   ' if c else 'FAIL ')+label+('' if c else f': {got}'),flush=True)
class Frozen(Exception):pass
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
 for width in (390,320):
  for locale in ('zh-TW','en'):
   en=locale=='en';W=f'{width} {locale}';c=b.new_context(viewport={'width':width,'height':844});p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   p.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<!doctype html><title>t</title>') if r.request.is_navigation_request() else r.fulfill(content_type='text/javascript',headers={'access-control-allow-origin':'*'},body=''))
   p.goto('http://pawdays.test/');p.set_content(HTML);p.add_style_tag(content=CSS)
   p.evaluate("()=>{window.PAWDAYS_CONFIG={}}");p.add_script_tag(content=JS);p.evaluate(SETUP)
   p.evaluate("""l=>{enterCloudUser({id:'acct-a',email:'fake@example.invalid'});meta.state.pets=[{id:'p1',name:'Fake Dog',species:'dog',joined_on:'2025-01-01',profile_details:{}}];meta.currentPet='p1';meta.cloudStatus='ready';
    localStorage.setItem('pawdays-locale:'+appearanceScope(),l);render()}""",locale)
   note=p.locator('.modal [data-pd-sync]')
   def opened(js):
    p.evaluate("()=>{close();__writes=0}");p.evaluate(js);p.evaluate("()=>{handleAction('account')}");note.wait_for();p.wait_for_timeout(700)
    return p.evaluate("()=>[__runaway,__writes]")
   def settled(label,r):
    ok(not r[0] and r[1]<=20,f'{W}: {label}: Settings opens and settles',r)
    if r[0]:raise Frozen
   say=lambda:note.inner_text().replace('\u202f',' ').strip()
   try:
    settled('evening',opened("()=>__sync(__at(0,19,22))"));t=say();ok(('Last synced' in t and '7:22 PM' in t) if en else t=='最後同步：今天 19:22',f'{W}: evening time',t)
    ok(p.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"),f'{W}: no sideways scroll')
    settled('morning',opened("()=>__sync(__at(0,8,5))"));t=say();ok(('8:05 AM' in t) if en else t=='最後同步：今天 08:05',f'{W}: morning time',t)
    settled('two days ago',opened("()=>__sync(__at(2,19,22))"));t=say();ok(('Last synced' in t) if en else t.startswith('最後同步：20') and t.endswith('19:22'),f'{W}: earlier day',t)
    # still open when a new sync finishes, then when one fails
    def later(js):p.evaluate("()=>{__writes=0}");p.evaluate(js);p.evaluate("()=>{const x=document.createElement('i');document.body.append(x);x.remove()}");p.wait_for_timeout(700);return p.evaluate("()=>[__runaway,__writes]")
    settled('new sync while open',later("()=>__sync(__at(0,21,40))"));t=say();ok(('9:40 PM' if en else '21:40') in t,f'{W}: shows the new time',t)
    settled('failed sync while open',later("()=>__sync(__at(0,21,40),'offline')"));t=say();ok(('last refresh failed' in t and '9:40 PM' in t) if en else ('上次讀取沒有成功' in t and '21:40' in t),f'{W}: shows the failure and the last success',t)
    ok('pd-sync-err' in note.get_attribute('class'),f'{W}: failure keeps its style')
    settled('works again',later("()=>__sync(__at(0,21,55))"));t=say();ok(('9:55 PM' if en else '21:55') in t and 'pd-sync-err' not in note.get_attribute('class'),f'{W}: back to the normal line',t)
    p.locator('.modal [data-action=close]').first.click();p.wait_for_function("()=>!document.querySelector('.modal')");ok(True,f'{W}: Settings closes')
   except Frozen:pass  # already counted as a failure; the rest of this page cannot be judged
   ok(not errors,f'{W}: no page errors',errors);c.close()
 b.close()
print(f'settings sync note ({os.environ.get("PAWDAYS_BROWSER") or "chromium"}): {n-len(bad)} passed, {len(bad)} failed');sys.exit(bool(bad))
