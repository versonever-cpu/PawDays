"""Core locale drafts, gram keypad, and optional dark colors. Not a full-site translation."""
from pathlib import Path
import os, re, shutil
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
def contrast(fg,bg):
 def lum(rgb):
  c=[int(x)/255 for x in re.findall(r'\d+',rgb)[:3]]
  c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
  return .2126*c[0]+.7152*c[1]+.0722*c[2]
 a,b=sorted([lum(fg),lum(bg)]);return (b+.05)/(a+.05)
with sync_playwright() as pw:
 b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
 p.evaluate("""()=>{window.__store={};window.PAWDAYS_CONFIG={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}})}""")
 p.add_script_tag(content=(ROOT/'app.js').read_text());ev=p.evaluate
 assert ev('document.documentElement.lang')=='zh-Hant' and ev('currentLocale()')=='zh-TW'
 assert p.locator('.tabbar [data-tab=home] small').inner_text()=='首頁'
 packs=ev('Object.fromEntries(Object.entries(LOCALES).map(([id,pack])=>[id,{review:pack.review,html:pack.html,keys:Object.keys(pack.strings).length}]))')
 assert packs['zh-TW']['review']=='source' and packs['zh-TW']['html']=='zh-Hant'
 for loc in ['zh-CN','yue-Hant','en','ja','ko']:
  assert packs[loc]['review']=='needs-native-review',loc
  assert packs[loc]['keys']==packs['zh-TW']['keys']
 assert set(packs)=={'zh-TW','zh-CN','yue-Hant','en','ja','ko'}
 for invalid in ('__proto__','constructor','toString','xx-invalid'):
  ev("id=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),id);render()}",invalid)
  assert ev('currentLocale()')=='zh-TW' and ev('document.documentElement.lang')=='zh-Hant'
 ev("localStorage.removeItem('pawdays-locale:'+appearanceScope());render()")
 schemas=ev("Object.fromEntries(Object.entries(LOCALES).map(([id,p])=>[id,Object.fromEntries(Object.entries(p.strings).map(([k,v])=>[k,(v.match(/\\{[a-z]+\\}/g)||[]).sort()]))]))")
 assert all(v==schemas['zh-TW'] for v in schemas.values()),'Locale keys or interpolation placeholders diverged'
 p.locator('#account-btn').click();p.locator('[data-action=language]').click()
 assert '繁體字口語' in p.locator('.modal').inner_text()
 assert p.locator('[name=locale_id]').count()==6
 assert '部分界面' in p.locator('label:has([value=zh-CN])').inner_text()
 assert 'Partial translation' in p.locator('label:has([value=en])').inner_text()
 assert '部分介面' in p.locator('label:has([value=yue-Hant])').inner_text()
 for width in (320,390):
  p.set_viewport_size({'width':width,'height':844})
  assert p.locator('.modal').evaluate('(n)=>n.scrollWidth<=n.clientWidth+1'),width
 p.locator('[name=locale_id][value=en]').check();p.locator('form[data-form=locale] button[type=submit]').click()
 expect(p.locator('.tabbar [data-tab=home] small')).to_have_text('Home')
 assert ev('document.documentElement.lang')=='en' and ev('document.documentElement.dataset.locale')=='en'
 p.locator('[data-action=addPet]').click();p.locator('[name=name]').fill('豆豆');p.locator('form[data-form=pet] button:not([type=button])').click()
 before=ev('JSON.stringify(meta.state)')
 ev("handleAction('language')");p.locator('[name=locale_id][value=ja]').check();p.locator('form[data-form=locale] button[type=submit]').click()
 assert ev('JSON.stringify(meta.state)')==before and p.locator('.hero h2').inner_text()=='豆豆'
 expect(p.locator('.tabbar [data-tab=home] small')).to_have_text('ホーム')
 ev("handleAction('quickWeight')")
 assert p.locator('[data-weight-unit] option').nth(1).inner_text()=='g グラム'
 assert p.locator('.numpad').count()==0 and p.locator('[name=weight_value]').get_attribute('inputmode')=='decimal'
 assert p.locator('[name=weight_value]').get_attribute('enterkeyhint')=='done'
 assert p.locator('[name=weight_value]').evaluate("n=>n.enterKeyHint==='done'")
 p.locator('[data-action=close]').click()
 ev("handleAction('language')");p.locator('[name=locale_id][value=zh-TW]').check();p.locator('form[data-form=locale] button[type=submit]').click()
 expect(p.locator('.tabbar [data-tab=health] small')).to_have_text('健康')
 ev("handleAction('language')");p.locator('[name=locale_id][value=en]').check();p.locator('form[data-form=locale] button[type=submit]').click()
 p.locator('.tabbar [data-tab=health]').click()
 assert 'Weight trend' in p.locator('#screen').inner_text() and p.locator('.tabbar [data-tab=health] small').inner_text()=='Health'
 ev("localStorage.setItem('pawdays-locale:'+appearanceScope(),'zh-TW');meta.mode='cloud';meta.user={id:'other'};applyChrome()")
 assert ev('currentLocale()')=='zh-TW'
 ev("meta.mode='guest';meta.user=null;applyChrome();meta.tab='home';render()")
 # Food grams accept two decimal places from the same pad. Counts stay whole numbers.
 ev("handleAction('observation','appetite')");p.locator('[name=status][value=finished]').check();p.locator('[name=amount]').click()
 assert p.locator('[name=amount]').get_attribute('inputmode')=='decimal'
 assert p.locator('[name=amount]').get_attribute('enterkeyhint')=='done'
 assert p.locator('[name=amount]').evaluate("n=>n.enterKeyHint==='done'")
 p.keyboard.type('80.25')
 assert p.locator('[name=amount]').input_value()=='80.25'
 p.locator('form[data-form=observation] button[type=submit]').click()
 assert ev('meta.state.health_observations.at(-1).amount')==80.25 and ev("meta.state.health_observations.at(-1).unit")=='g'
 ev("handleAction('observation','stool')");p.locator('[name=event_count]').click()
 assert p.locator('[name=event_count]').get_attribute('inputmode')=='numeric' and p.locator('.numpad').count()==0
 assert p.locator('[name=event_count]').get_attribute('enterkeyhint')=='done'
 assert p.locator('[name=event_count]').evaluate("n=>n.enterKeyHint==='done'")
 before_enter=ev('meta.state.health_observations.length')
 p.keyboard.press('Enter')
 assert ev("document.activeElement?.name!=='event_count'") and ev('meta.state.health_observations.length')==before_enter
 p.locator('[data-action=close]').click()
 # Optional dark backgrounds and accents keep text, buttons, options and the pad readable.
 ev("""()=>{const id=currentPet().id;meta.state.medications=[{id:'med-theme',pet_id:id,name:'顏色藥',active:true,dose_times:['08:00'],repeat_kind:'daily'}];meta.tab='home'}""")
 def readable(label):
  nodes=p.locator('.modal .button,.modal .mini-button,.modal .numpad-key:enabled,.modal .input,.modal select.input,.modal .locale-choices label,.modal .appearance-accents label,.modal .smallprint,.modal .caption,.modal .field,.task-entry.pending .entry-text,.task-entry.overdue .entry-text').evaluate_all("""ns=>ns.filter(n=>n.getClientRects().length).map(n=>{let a=n;while(a&&getComputedStyle(a).backgroundColor==='rgba(0, 0, 0, 0)')a=a.parentElement;return {fg:getComputedStyle(n).color,bg:getComputedStyle(a).backgroundColor,text:(n.innerText||n.value||'').slice(0,24)}})""")
  bad=[n for n in nodes if contrast(n['fg'],n['bg'])<4.5]
  assert not bad,(label,bad[:4])
  frames=p.locator('.task-entry.pending,.task-entry.overdue').evaluate_all('ns=>ns.map(n=>({border:getComputedStyle(n).borderTopColor,left:getComputedStyle(n).borderLeftColor,bg:getComputedStyle(n).backgroundColor}))')
  assert frames and all(f['border']!=f['bg'] or f['left']!=f['bg'] for f in frames),label
 for mode,surface,accent in [('light','soft','clay'),('light','soft','tide'),('dark','black','forest'),('dark','black','clay'),('dark','warm','tide'),('dark','soft','plum')]:
  ev("""v=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify(v));render()}""",{'mode':mode,'accent':accent,'surface':surface})
  assert ev('document.documentElement.dataset.theme')==mode and ev('document.documentElement.dataset.accent')==accent and ev('document.documentElement.dataset.surface')==surface
  body=ev("(()=>{const s=getComputedStyle(document.body);const n=document.createElement('div');n.style.background='var(--bg)';document.body.append(n);const bg=getComputedStyle(n).backgroundColor;n.remove();return [s.color,bg]})()")
  assert contrast(body[0],body[1])>=4.5,(mode,surface,accent,body)
  ev("handleAction('appearance')");readable((mode,surface,accent,'appearance'))
  p.locator('[data-action=close]').click()
  ev("handleAction('quickWeight')");readable((mode,surface,accent,'weight'));assert p.locator('[name=weight_value]').bounding_box()['height']>=44 and p.locator('.numpad').count()==0
  p.locator('[data-action=close]').click()
 ev("localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:'system',accent:'forest',surface:'black'}));applyAppearance()")
 p.emulate_media(color_scheme='dark');expect(p.locator('html')).to_have_attribute('data-theme','dark')
 assert ev('document.documentElement.dataset.surface')=='black'
 p.emulate_media(color_scheme='light');expect(p.locator('html')).to_have_attribute('data-theme','light')
 done=p.locator('.dose-check.done,.routine-check.done')
 if done.count():
  assert all(v=={'bg':'rgb(226, 242, 213)','fg':'rgb(35, 74, 43)'} for v in done.evaluate_all('ns=>ns.map(n=>({bg:getComputedStyle(n).backgroundColor,fg:getComputedStyle(n).color}))'))
 assert not errors,errors
 b.close()
print('PASS locale drafts, yue-Hant, native gram input, black and warm surfaces, contrast')
