"""Batch 3: exact expense categories, private share previews/files, complete themes."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright,expect
from fixtures.share_review_cases import run_share_review_cases
ROOT=Path(__file__).resolve().parents[1]
def contrast(rgb1,rgb2):
 def lum(rgb):
  import re
  cs=[int(x)/255 for x in re.findall(r'\d+',rgb)[:3]]
  cs=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in cs]
  return .2126*cs[0]+.7152*cs[1]+.0722*cs[2]
 a,b=sorted([lum(rgb1),lum(rgb2)]);return (b+.05)/(a+.05)
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei');p.clock.set_fixed_time('2026-10-29T10:00:00+08:00');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('統計狗');p.locator('form[data-form=pet] button:not([type=button])').click()
 ev("""()=>{const id=currentPet().id;meta.state.fund_transactions=[{id:'deposit',pet_id:id,occurred_on:localDate(),kind:'deposit',amount_minor:100000,note:'存入'},{id:'med',pet_id:id,occurred_on:localDate(),kind:'expense',amount_minor:20000,note:'分類：醫療'},{id:'old',pet_id:id,occurred_on:localDate(),kind:'expense',amount_minor:10000,note:'舊紀錄'},{id:'foreign',pet_id:'other',occurred_on:localDate(),kind:'expense',amount_minor:999999,note:'別人的'}];fundPeriodSummary()}""")
 data=ev('fundCategoryData(localDate(),localDate())');assert data['total']==30000 and data['rows']==2 and len(data['groups'])==2
 assert {g['label'] for g in data['groups']}=={'醫療','未分類'}
 assert p.locator('.fund-category-chart svg circle').count()==2 and 'NT$300' in p.locator('.fund-category-chart svg title').first.text_content()
 assert 'NT$700' in p.locator('.fund-period-summary').inner_text()
 assert ev("fundCategoryData('2026-01-01','2026-01-02').total")==0
 ev("meta.state.fund_transactions.find(r=>r.id==='med').amount_minor=20001;fundPeriodSummary()")
 assert 'NT$300.01' in p.locator('.fund-category-chart svg title').first.text_content() and 'NT$200.01' in p.locator('.fund-category-chart table').inner_text()
 ev('close()')
 # Checkboxes filter the preview; hand edits are never silently overwritten.
 ev("shareTextModal('測試照護文件','【基本資料】\\n毛孩：統計狗\\n晶片號碼：900123456789012\\n\\n【用藥】\\n私人藥名\\n\\n【照護】\\n<script>不執行</script>\\n'+('完整長文字\\n'.repeat(200)),'檢查後再分享')")
 p.locator('.share-options summary').click();p.locator('[data-share-part=chip]').uncheck()
 assert '晶片號碼' not in p.locator('#care-handoff-text').input_value()
 p.locator('#care-handoff-text').fill('手動修改，保留這段')
 p.locator('[data-share-part="1"]').uncheck()
 assert p.locator('[data-share-warning]').is_visible() and p.locator('[data-action=shareCareText]').is_disabled()
 assert p.locator('#care-handoff-text').input_value()=='手動修改，保留這段'
 p.locator('[data-action=keepShareEdits]').click();assert p.locator('[data-share-part="1"]').is_checked()
 p.locator('[data-share-part="1"]').uncheck();p.locator('[data-action=applyShareFilter]').click()
 preview=p.locator('#care-handoff-text').input_value();assert '私人藥名' not in preview and '900123456789012' not in preview and preview.count('完整長文字')==200
 p.locator('[data-action=prepareCareDocument]').click()
 link=p.locator('[data-care-document] a[download]');assert link.is_visible()
 html=ev("async()=>await (await fetch(document.querySelector('[data-care-document] a[download]').href)).text()")
 assert '&lt;script&gt;不執行&lt;/script&gt;' in html and '<script>' not in html
 assert '私人藥名' not in html and '900123456789012' not in html and html.count('完整長文字')==200 and '@media print' in html
 with p.expect_download() as got:link.click()
 assert got.value.suggested_filename.endswith('.html')
 # Editing invalidates prepared links and scope checks prevent stale-account sharing.
 p.locator('#care-handoff-text').fill(preview+'\n新增一行');assert p.locator('[data-care-document] a').count()==0
 ev("meta.currentPet='other';meta.state.pets.push({id:'other',name:'另一隻',species:'cat',joined_on:localDate()})")
 err=ev("handleAction('prepareCareDocument').then(()=>'',e=>e.message)");assert '毛孩已切換' in err
 ev('close();meta.currentPet=meta.state.pets[0].id;render()')
 ev("""()=>{const id=currentPet().id;meta.state.care_routines=[{id:'color-care',pet_id:id,kind:'brush',title:'梳毛',repeat_unit:'once',repeat_every:1,repeat_times:1,next_due_on:localDate(),last_done_on:localDate(),paused:true,anchor:'after_done',reminder_time:'09:00'}];meta.state.medications=[{id:'color-med',pet_id:id,name:'顏色測試用藥',active:true,repeat_kind:'daily',dose_times:['08:00']}];meta.state.medication_logs=[{id:'color-log',pet_id:id,medication_id:'color-med',dose_on:localDate(),dose_time:'08:00',status:'taken'}];meta.tab='health';render()}""")
 # Modes, accents and account-scoped persistence; status semantics stay unchanged.
 for mode in ['dark','light']:
  for accent in ['forest','blue','plum']:
   ev("handleAction('appearance')");f=p.locator('form[data-form=appearance]');f.locator('[name=appearance_mode]').select_option(mode);f.locator('[name=appearance_accent][value='+accent+']').check();f.locator('button[type=submit]').click();f.wait_for(state='detached')
   assert p.locator('html').get_attribute('data-theme')==mode and p.locator('html').get_attribute('data-accent')==accent
   colors=ev("(()=>{const s=getComputedStyle(document.body);return [s.color,getComputedStyle(document.documentElement).getPropertyValue('--bg')]})()")
   # CSS tokens are normalized through a temporary rendered element.
   color=ev("(()=>{const n=document.createElement('div');n.style.background='var(--bg)';document.body.append(n);const c=getComputedStyle(n).backgroundColor;n.remove();return c})()")
   assert contrast(colors[0],color)>=4.5,(mode,accent,colors,color)
   status=p.locator('.dose-check.done,.routine-check.done').evaluate_all("ns=>ns.map(n=>({bg:getComputedStyle(n).backgroundColor,fg:getComputedStyle(n).color}))")
   assert len(status)==2 and all(v=={'bg':'rgb(226, 242, 213)','fg':'rgb(35, 74, 43)'} for v in status)
   assert p.locator('.entry.routine.inactive').evaluate('(n)=>getComputedStyle(n).opacity')=='1'
   assert p.locator('[data-action=medCalendar]').evaluate('(n)=>getComputedStyle(n).backgroundColor')=='rgb(255, 240, 211)'

 ev("localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'system',accent:'forest'}));applyAppearance()")
 p.emulate_media(color_scheme='dark');expect(p.locator('html')).to_have_attribute('data-theme','dark')
 p.emulate_media(color_scheme='light');expect(p.locator('html')).to_have_attribute('data-theme','light')
 ev("meta.mode='cloud';meta.user={id:'other-owner'};applyAppearance()");assert ev('appearancePrefs().accent')=='forest'
 ev("meta.mode='guest';meta.user=null;meta.tab='home';render()")
 # Narrow screens across themes, charts, share options, and input sheets.
 for width in (320,390,430):
  p.set_viewport_size({'width':width,'height':844})
  ev("localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'dark',accent:'blue'}));render()")
  for action in ['appearance','fundPeriod','vetSummary','careHandoff']:
   ev('(a)=>handleAction(a)',action);assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),(width,action)
   bad=p.locator('.modal button:visible,.modal summary:visible').evaluate_all('ns=>ns.filter(n=>n.getBoundingClientRect().height<44).map(n=>n.textContent)');assert not bad,(width,action,bad)
   ev('close()')
 assert not errors,errors;b.close()
 run_share_review_cases(pw, ROOT)
print('PASS batch 3: exact category donut, filtered/private printable files, edit protection, scope checks, theme persistence, contrast and 3-width layout')
