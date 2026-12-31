"""Opening an invitation (#join=) while a walk is still unfinished: the two sheets come one after the other,
never on top of each other, and neither the invitation nor the walk is lost. 390/320, Chinese/English. Fake data only."""
from pathlib import Path
import os,re,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
CODE='AbCdEfGhIjKlMnOpQrStUvWx1234';KEY='pawdays-activity-draft:'+'["guest",null,"g1"]'
def boot(p,locale):
 p.set_content(HTML);p.add_style_tag(content=CSS);p.evaluate("l=>{window.PAWDAYS_CONFIG={};localStorage.setItem('pawdays-locale:guest',l)}",locale);p.add_script_tag(content=JS)
def sheets(p):return p.evaluate("[document.querySelectorAll('.modal').length,document.querySelectorAll('.modal [data-walk-unfinished]').length,/家人邀請|Family invite/.test(document.querySelector('.modal')?.innerText||'')]")
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
 for width,locale in ((390,'zh-TW'),(320,'en')):
  p=b.new_context(viewport={'width':width,'height':844}).new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<!doctype html><title>t</title>') if r.request.is_navigation_request() else r.abort())
  # a real unfinished walk, left behind by an earlier visit
  p.goto('http://pawdays.test/');boot(p,locale);p.evaluate("()=>openModal('addPet')");p.locator('form[data-form=pet] [name=name]').fill('Fake');p.locator('form[data-form=pet] button[type=submit]').click();p.wait_for_function('meta.state.pets.length===1')
  p.evaluate("close();meta.tab='walk';render()");p.locator('#screen [data-action=walkToggle]').click();p.wait_for_function('!!meta.activeWalk');p.evaluate('checkpointWalk()')
  draft="Object.keys(localStorage).filter(k=>k.startsWith('pawdays-activity-draft:')).length";assert p.evaluate(draft)==1
  # come back through the invitation link
  p.goto('about:blank');p.goto('http://pawdays.test/#join='+CODE);boot(p,locale);assert p.evaluate('location.hash')=='' and p.evaluate('pendingJoinCode()')==CODE
  p.wait_for_selector('.modal');seen=[]
  for _ in range(2):
   p.wait_for_function("document.querySelectorAll('.modal').length===1",timeout=15000);p.wait_for_timeout(1500);n,walk,join=sheets(p)
   assert n==1 and bool(walk)!=join,(n,walk,join);seen.append('walk' if walk else 'join')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   p.locator('.modal .close').click();p.wait_for_function("!document.querySelector('.modal')")
  assert seen==['join','walk'],seen
  assert p.evaluate('pendingJoinCode()')==CODE and p.evaluate(draft)==1,'invitation and walk both kept'
  p.wait_for_timeout(1500);assert not p.locator('.modal').count(),'neither asks again'
  # the same link opened while the app is already open and the walk sheet is showing
  p.evaluate("meta.walkPromptDue=Date.now()+1e6");p.wait_for_selector('.modal [data-walk-unfinished]',timeout=15000);p.evaluate("location.hash='#join=%s'"%CODE);p.wait_for_timeout(500);n,walk,join=sheets(p);assert n==1 and walk==1 and not join and p.evaluate('pendingJoinCode()')==CODE,(n,walk,join)
  assert not errors,errors;print(f'PASS {width} {locale}: invitation first, then the unfinished walk; both kept')
 b.close()
