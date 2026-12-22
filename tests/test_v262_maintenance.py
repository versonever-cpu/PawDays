"""V2.6.2 maintenance audit: date boundaries, scoped UI and safe activity recovery.
All data is disposable and isolated in the browser; no cloud credentials or writes.
"""
from pathlib import Path
import os, shutil, re
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
def setup(browser):
 p=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei')
 p.clock.set_fixed_time('2026-10-29T23:59:00+08:00');p.set_default_timeout(5000)
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text())
 p.evaluate("""()=>{meta.state.pets=[{id:'audit-pet',name:'自驗毛孩',species:'dog',joined_on:'2025-01-01'}];meta.currentPet='audit-pet';saveGuest();render()}""")
 return p

def midnight_medicine(p):
 p.evaluate("""()=>{meta.state.medications=[{id:'med',pet_id:currentPet().id,name:'測試藥',active:true,repeat_kind:'daily',dose_times:['23:50']}];meta.state.medication_logs=[{id:'old',pet_id:currentPet().id,medication_id:'med',dose_on:localDate(),dose_time:'23:50',status:'taken'}];todayTasksModal()}""")
 p.locator('.modal [data-completed] summary').click()
 p.clock.set_fixed_time('2026-10-30T00:01:00+08:00')
 p.locator('.modal [data-action=dose]').evaluate('(n)=>n.click()')
 expect(p.locator('#toast')).to_contain_text('日期已改變')
 assert p.evaluate("meta.state.medication_logs.map(r=>r.dose_on)")==['2026-10-29']
 assert p.locator('.modal [data-action=dose]').get_attribute('aria-pressed')=='false'
 assert '10/30（五）' in p.locator('.modal').inner_text()  # C200 batch 24: the 今日待辦 subtitle reads M/D（週）, not ISO

def midnight_care(p):
 p.evaluate("""async()=>{meta.state.care_routines=[{id:'care',pet_id:currentPet().id,title:'梳毛',kind:'brush',repeat_unit:'day',repeat_every:1,repeat_times:1,next_due_on:localDate(),last_done_on:null,reminder_time:'09:00',anchor:'after_done',paused:false,note:''}];await handleAction('routineDone','care','0');todayTasksModal()}""")
 p.locator('.modal [data-completed] summary').click()
 p.clock.set_fixed_time('2026-10-30T00:01:00+08:00')
 p.locator('.modal [data-action=routineDone]').evaluate('(n)=>n.click()')
 expect(p.locator('#toast')).to_contain_text('日期已改變')
 assert p.evaluate('meta.state.health_records.length')==1
 assert p.evaluate('meta.state.care_routines[0].next_due_on')=='2026-10-30'
 assert p.locator('.modal [data-action=routineDone]').get_attribute('aria-pressed')=='false'

def disclosure_scope(p):
 p.evaluate("""()=>{meta.state.pets.push({id:'second',name:'第二隻',species:'cat',joined_on:localDate()});for(const [i,pet] of meta.state.pets.entries()){meta.state.medications.push({id:'m'+i,pet_id:pet.id,name:pet.name+'用藥',active:true,repeat_kind:'daily',dose_times:['08:00']});meta.state.medication_logs.push({id:'l'+i,pet_id:pet.id,medication_id:'m'+i,dose_on:localDate(),dose_time:'08:00',status:'taken'})}saveGuest();render()}""")
 p.locator('[data-completed] summary').click();p.evaluate('render()')
 assert p.locator('[data-completed]').get_attribute('open') is not None
 p.evaluate("changePet('second')")
 assert p.locator('[data-completed]').get_attribute('open') is None,'Another pet inherited the expanded completed list'


def distant_course(p):
 p.evaluate("""()=>{meta.state.medications=[{id:'future',pet_id:currentPet().id,name:'未來安排',active:true,repeat_kind:'once',start_on:addDays(localDate(),500),dose_times:['08:00']}];meta.tab='health';render()}""")
 assert p.evaluate('medNextDue(meta.state.medications[0],localDate())')==p.evaluate('addDays(localDate(),500)')
 assert p.locator('[data-action=medFinish]').count()==0
 assert p.locator('[data-action=medReminderEdit]').is_visible()


def draft_not_overwritten(p):
 p.evaluate("meta.tab='walk';render()")
 p.locator('[data-action=walkToggle]').click();p.clock.set_fixed_time('2026-10-30T00:01:00+08:00')
 original=p.evaluate("(()=>{checkpointWalk();const d=readWalkDraft();meta.activeWalk=null;meta.walkSeconds=0;meta.walkScope=null;render();return d.id})()")
 p.evaluate("handleAction('walkToggle').catch(e=>window.auditError=e.message)")
 assert p.evaluate('readWalkDraft().id')==original,'Starting again replaced the unfinished activity draft'
 assert p.evaluate('meta.activeWalk') is None
 p.locator('[data-action=resumeWalkDraft]').first.click()
 assert p.evaluate('walkElapsed()')==120 and p.evaluate('meta.walkScope.id')==original
 assert p.locator('[data-action=walkSave]').is_enabled()


def contrast(fg,bg):
 def luminance(rgb):
  c=[int(x)/255 for x in re.findall(r'\d+',rgb)[:3]]
  c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
  return sum(a*b for a,b in zip(c,[.2126,.7152,.0722]))
 a,b=sorted([luminance(fg),luminance(bg)]);return (b+.05)/(a+.05)

def fund_theme_readability(p):
 p.evaluate("""()=>{meta.state.fund_transactions=[{id:'dep',pet_id:currentPet().id,kind:'deposit',amount_minor:50000,occurred_on:localDate(),note:'測試存入'},{id:'exp',pet_id:currentPet().id,kind:'expense',amount_minor:15000,occurred_on:localDate(),note:'分類：用品'}];meta.tab='fund'}""")
 for mode in ['light','dark']:
  for accent in ['forest','blue','plum']:
   p.evaluate("v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));render()}",{'mode':mode,'accent':accent})
   nodes=p.locator('.entry-end>span').evaluate_all('ns=>ns.map(n=>({fg:getComputedStyle(n).color,bg:getComputedStyle(n.closest(".entry")).backgroundColor,text:n.textContent}))')
   assert len(nodes)==2
   assert all(contrast(n['fg'],n['bg'])>=4.5 for n in nodes),(mode,accent,nodes)
   for width in [320,390,430]:
    p.set_viewport_size({'width':width,'height':844})
    assert p.locator('#screen').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1')

def dark_sheet_contrast(p):
 p.evaluate("meta.tab='home'")
 for accent in ['forest','blue','plum']:
  p.evaluate("v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'dark',accent:v}));render()}",accent)
  # Gradient text must pass at both endpoints, including small pet-profile text.
  hero=p.locator('.hero p').evaluate('(n)=>({fg:getComputedStyle(n).color,bgs:getComputedStyle(n.closest(".hero")).backgroundImage.match(/rgba?\\([^)]+\\)/g)})')
  assert len(hero['bgs'])==2
  assert all(contrast(hero['fg'],bg)>=4.5 for bg in hero['bgs']),(accent,hero)
  for action in ['appearance','retentionSettings']:
   p.evaluate('(a)=>handleAction(a)',action)
   if action=='retentionSettings':
    p.locator('[name=method]').select_option('archive');p.locator('[data-retention-review]').click()
   colors=p.locator('.modal .caption,.modal .smallprint,.modal .field,.modal .card-note,.modal .retention-check,.modal .button,.modal .close').evaluate_all("""ns=>ns.filter(n=>n.getClientRects().length).map(n=>{let a=n;while(a&&getComputedStyle(a).backgroundColor==='rgba(0, 0, 0, 0)')a=a.parentElement;return {fg:getComputedStyle(n).color,bg:getComputedStyle(a).backgroundColor,text:n.textContent.slice(0,50)}})""")
   assert all(contrast(n['fg'],n['bg'])>=4.5 for n in colors),(accent,action,colors)
   p.evaluate('close()')

with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 failed=[]
 for test in [midnight_medicine,midnight_care,disclosure_scope,distant_course,draft_not_overwritten,fund_theme_readability,dark_sheet_contrast]:
  p=setup(b);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  try:test(p);assert not errors,errors;print('PASS',test.__name__,flush=True)
  except Exception as e:failed.append(test.__name__);print('FAIL',test.__name__,str(e),flush=True)
  finally:p.close()
 b.close()
 assert not failed,failed
print('PASS V2.6.2 maintenance: midnight safety, pet disclosure isolation, future courses, draft protection, fund and dark-sheet contrast')
