"""Review PR 9/10 on current develop with isolated data, not production sessions."""
from pathlib import Path
import os,shutil,re
from playwright.sync_api import sync_playwright,expect
R=Path(__file__).resolve().parents[1]
def contrast(fg,bg):
 def lum(rgb):
  c=[int(v)/255 for v in re.findall(r'\d+',rgb)[:3]];c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c];return sum(a*b for a,b in zip(c,[.2126,.7152,.0722]))
 a,b=sorted([lum(fg),lum(bg)]);return (b+.05)/(a+.05)
def setup(b):
 p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei');p.set_default_timeout(4000);p.clock.set_fixed_time('2026-10-29T15:00:00+08:00')
 p.set_content((R/'index.html').read_text());p.add_style_tag(content=(R/'style.css').read_text());p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""");p.add_script_tag(content=(R/'app.js').read_text());p.evaluate("""()=>{meta.state.pets=[{id:'p',name:'自驗毛孩',species:'dog',joined_on:'2025-01-01'}];meta.currentPet='p';saveGuest();render()}""");return p

def exact_unit_conversion(p):
 p.evaluate("handleAction('quickWeight')");f=p.locator('form[data-form=quickWeight]');f.locator('[name=weight_value]').fill('4.2499');f.locator('[data-weight-unit]').select_option('g')
 assert f.locator('[name=weight_value]').input_value()=='4249.9','Unit switch rounded an invalid weight into a different, valid weight'
 f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('10 g');assert p.evaluate('meta.state.health_records.length')==0
 f.locator('[data-weight-unit]').select_option('kg');assert f.locator('[name=weight_value]').input_value()=='4.2499'
 for value in ('4.2500000001','4.2499999999'):
  assert p.evaluate("v=>{try{parseWeight(v);return false}catch{return true}}",value),value
 assert p.evaluate("convertWeightUnit('4.2500000001',true)")=='4250.0000001'

def keypad_caret(p):
 p.evaluate("handleAction('quickWeight')");i=p.locator('[name=weight_value]');i.fill('4.25');i.evaluate('(n)=>{n.focus();n.setSelectionRange(0,n.value.length)}');p.locator('[data-numkey="3"]').click();assert i.input_value()=='3','Selected value was not replaced'
 i.fill('4.25');i.evaluate('(n)=>{n.focus();n.setSelectionRange(2,3)}');p.locator('[data-numkey="9"]').click();assert i.input_value()=='4.95'
 i.evaluate('(n)=>n.setSelectionRange(2,3)');p.locator('[data-numkey=back]').click();assert i.input_value()=='4.5'
 p.locator('[data-numkey=done]').click();assert p.locator('.numpad').is_hidden();i.click();assert p.locator('.numpad').is_visible()
 p.locator('[data-numkey=clear]').click();assert i.input_value()==''

def retention_reset(p):
 p.evaluate('retentionModal()');f=p.locator('form[data-form=retention]');assert f.locator('[name=days]').input_value()=='180'
 f.locator('[data-retention-review]').click();p.evaluate('retentionModal()');f=p.locator('form[data-form=retention]');assert f.locator('[name=days]').input_value()=='180','Saving off reset the default to 90'
 assert p.evaluate('JSON.parse(retentionRaw()).enabled') is False
 f.locator('[name=method]').select_option('delete');f.locator('[data-retention-review]').click();expect(f.locator('.retention-review')).to_contain_text('保留 30 天供還原')

def numeric_bounds(p):
 p.evaluate("handleAction('addActivity')");f=p.locator('form[data-form=activityManual]');f.locator('[name=minutes]').fill('0.5');f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_be_visible();assert p.evaluate('meta.state.walk_sessions.length')==0
 p.evaluate('close();weightAxisModal()');f=p.locator('form[data-form=weightAxis]');f.locator('[name=axis_mode]').select_option('custom');f.locator('[name=axis_low]').fill('0.001');f.locator('[name=axis_high]').fill('2');f.locator('button[type=submit]').click();expect(f.locator('[data-form-error]')).to_contain_text('0.01')

def hidden_pad(p):
 p.evaluate('weightAxisModal()');assert p.locator('.numpad').is_hidden(),'No editable numeric field is visible, but keypad is still shown'
 p.locator('[name=axis_mode]').select_option('custom');p.locator('[name=axis_low]').click();assert p.locator('.numpad').is_visible();p.locator('[data-numkey="1"]').click();assert p.locator('[name=axis_low]').input_value()=='1'
 p.locator('[name=axis_mode]').select_option('auto');assert p.locator('.numpad').is_hidden()

def task_theme_roundtrip(p):
 p.evaluate("""()=>{meta.state.medications=[{id:'m',pet_id:'p',name:'自驗用藥',active:true,repeat_kind:'daily',dose_times:['08:00','20:00']}];meta.state.care_routines=[{id:'r',pet_id:'p',title:'梳毛',kind:'brush',repeat_unit:'day',repeat_every:1,repeat_times:1,next_due_on:localDate(),last_done_on:null,reminder_time:'09:00',anchor:'after_done',paused:false,note:''}]}""")
 for mode,surface in [('light','soft'),('dark','soft'),('dark','black'),('dark','warm')]:
  for accent in ['forest','blue','plum','clay','tide']:
   p.evaluate("v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));meta.tab='home';render()}",{'mode':mode,'accent':accent,'surface':surface})
   assert p.evaluate("todayTasks().filter(t=>t.state!=='done').length")==3
   p.locator('.task-entry [data-action=dose]').first.click();assert p.evaluate("todayTasks().filter(t=>t.state==='done').length")==1
   closed=p.locator('#screen [data-completed]');assert closed.get_attribute('open') is None
   closed.locator('summary').click();green=closed.locator('[data-action=dose]');assert green.get_attribute('aria-pressed')=='true'
   assert green.evaluate('(n)=>getComputedStyle(n).backgroundColor')=='rgb(208, 245, 172)'
   green.click();assert p.evaluate("todayTasks().filter(t=>t.state!=='done').length")==3
   p.locator('.task-entry [data-action=routineDone]').click();assert p.evaluate('meta.state.health_records.length')==1
   closed=p.locator('#screen [data-completed]');closed.locator('summary').click();closed.locator('[data-action=routineDone]').click()
   assert p.evaluate('meta.state.health_records.length')==0 and p.evaluate("todayTasks().filter(t=>t.state!=='done').length")==3
   for width in (320,430):
    p.set_viewport_size({'width':width,'height':844});assert p.locator('#screen').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1')
   p.set_viewport_size({'width':390,'height':844})

def six_language_layout(p):
 before=p.evaluate('JSON.stringify(meta.state)')
 for locale in ['zh-TW','zh-CN','yue-Hant','en','ja','ko']:
  for width in [320,390,430]:
   p.set_viewport_size({'width':width,'height':844});p.evaluate("id=>{close();localStorage.setItem('pawdays-locale:'+appearanceScope(),id);render();quickWeightForm()}",locale)
   assert p.locator('.modal h3').inner_text()==p.evaluate("t('weight.title')")
   for key in ['4','.','2','5']:p.locator('[data-numkey="'+key+'"]').click()
   expect(p.locator('[data-weight-preview]')).to_contain_text('4250 g')
   assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),(locale,width)
   assert min(p.locator('.numpad-key').evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().height)'))>=56
   p.locator('[data-numkey=done]').click();assert p.locator('.numpad').is_hidden()
   assert p.evaluate('JSON.stringify(meta.state)')==before

with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 failed=[]
 for test in [exact_unit_conversion,keypad_caret,retention_reset,numeric_bounds,hidden_pad,task_theme_roundtrip,six_language_layout]:
  p=setup(b)
  try:test(p);print('PASS',test.__name__,flush=True)
  except Exception as e:failed.append(test.__name__);print('FAIL',test.__name__,str(e).split('Call log:')[0][:500],flush=True)
  finally:p.close()
 b.close();assert not failed,failed
print('PASS handoff regression: exact units, cursor editing, 180-day reset, numeric constraints and only-visible keypad targets')
