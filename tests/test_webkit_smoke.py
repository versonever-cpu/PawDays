"""WebKit approximation of iPhone Safari basic pet-journal workflows (not iOS hardware)."""
from pathlib import Path
from playwright.sync_api import sync_playwright


def pd_nav(pg,t):
    """11/24 D: 回憶 and 活動 share the 回憶·活動 tab; its 「回憶｜活動」 switch picks the side, and 「更多工具」 opens the tool tiles"""
    if t in('diary','walk'):
        pg.locator('.tabbar [data-tab=diary]').first.click();pg.locator(f'#screen [data-pd-side={t}]').click()
    elif t in('gallery','calendar'):
        pd_nav(pg,'diary');pg.locator(f'#screen .memory-nav [data-tab={t}]').click()
    else: pg.locator(f'.tabbar [data-tab={t}]').first.click()
    m=pg.locator('#screen details[data-pd-more]')
    if m.count() and not m.first.evaluate('d=>d.open'): m.first.locator('summary').click()
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text()
CSS=(ROOT/'style.css').read_text()
BACKUP=(ROOT/'backup.js').read_text()
JS=(ROOT/'app.js').read_text()
BOOT="""() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{
 getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v
 }});
}"""
with sync_playwright() as pw:
 browser=pw.webkit.launch()
 ctx=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=3,accept_downloads=True,timezone_id='Asia/Taipei')
 page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(HTML);page.add_style_tag(content=CSS);page.evaluate(BOOT);page.evaluate(BACKUP);page.evaluate(JS)
 page.locator('[data-action=addPet]').click()
 page.locator('form[data-form=pet] [name=name]').fill('Safari 測試')
 page.locator('form[data-form=pet] button:not([type=button])').click()
 assert page.locator('.hero h2').inner_text()=='Safari 測試'
 pd_nav(page,'diary')
 page.locator('[data-action=addDiary]').click()
 page.locator('form[data-form=diary] [name=note]').fill('WebKit 日記')
 page.locator('form[data-form=diary] button:not([type=button])').click()
 page.locator('[data-action=editDiary]').click()
 page.locator('form[data-form=diaryEdit] [name=note]').fill('WebKit 日記更新')
 page.locator('form[data-form=diaryEdit] button:not([type=button])').click()
 assert page.get_by_text('WebKit 日記更新',exact=True).count()==1
 page.locator('.tabbar [data-tab=fund]').click()
 page.locator('[data-action=fundDeposit]').click()
 page.locator('form[data-form=fund] [name=amount]').fill('120')
 page.locator('form[data-form=fund] [name=note]').fill('醫療基金')
 page.locator('form[data-form=fund] button.button.wide').click()
 assert 'NT$120' in page.locator('.figure').inner_text()
 page.locator('#account-btn').click()
 page.locator('[data-action=exportFull]').click()
 page.locator('.backup-save-link').wait_for()
 with page.expect_download(timeout=15000) as download:
  page.locator('.backup-save-link').click()
 assert download.value.suggested_filename.endswith('.zip')
 # Test the same strict UI inventory in a real WebKit layout, using fake local records.
 page.evaluate("close()")
 page.add_script_tag(content=(ROOT/'tests'/'fixtures'/'control_accessibility_audit.js').read_text())
 audited=0;findings={};examples={}
 for mode,accent,surface in ([('light',a,'soft') for a in ('forest','blue','plum','clay','tide')]
                             +[('dark',a,s) for s in ('soft','black','warm') for a in ('forest','blue','plum','clay','tide')]):
  page.evaluate("""([m,a,s])=>{
    localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:m,accent:a,surface:s}));
    applyAppearance();
  }""",[mode,accent,surface])
  for tab in ('home','diary','health','walk','fund'):
   pd_nav(page,tab)
   # Theme/tab changes can leave WebKit between layout frames under concurrent tests.
   # Wait for paint; the original 44px assertion below remains strict.
   page.evaluate("async()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
   data=page.evaluate("""()=>PawDaysControlAudit.inspect({scope:document.querySelector('#screen')})""")
   audited+=1
   undersized=page.locator('#screen button.button:visible, #screen button.mini-button:visible, #screen button.mini-link:visible').evaluate_all(
     "ns=>ns.filter(n=>n.getBoundingClientRect().height<44).map(n=>({text:n.textContent.trim().slice(0,40),height:n.getBoundingClientRect().height}))")
   assert not undersized,(mode,accent,surface,tab,undersized[:5])
   assert data['statistics']['controls']>=0,data
   for issue in data['issues']:
    kind=issue['kind'];findings[kind]=findings.get(kind,0)+1
    key=(issue['element'],issue.get('text',''),issue.get('name',''),issue.get('ratio'),issue.get('width'),issue.get('height'))
    examples.setdefault(kind,{}).setdefault(str(key),f'{mode}/{accent}/{surface}')
  for action in ('addDiary','addHealth','fundExpense','petProfile','fundDeposit','addMedication','addActivity','appearance','vetSummary','careHandoff'):
   data=page.evaluate("""action=>{
     if(document.querySelector('.modal'))close();
     handleAction(action,action==='petProfile'?currentPet().id:undefined);
     return PawDaysControlAudit.inspect({scope:document.querySelector('.modal')||document.body});
   }""",action)
   audited+=1
   for issue in data['issues']:
    kind=issue['kind'];findings[kind]=findings.get(kind,0)+1
    key=(issue['element'],issue.get('name',''),issue.get('ratio'),issue.get('width'),issue.get('height'))
    examples.setdefault(kind,{}).setdefault(str(key),f'{mode}/{accent}/{surface}')
   page.evaluate("close()")
  # Same computed border check in WebKit; status colours remain untouched.
  page.locator('.tabbar [data-tab=fund]').click()
  ratios=page.evaluate("""()=>{
    const m=PawDaysControlAudit.metrics;
    const ref=document.createElement('div');ref.style.backgroundColor='var(--paper)';
    document.body.append(ref);const paper=m.toRgb(getComputedStyle(ref).backgroundColor);ref.remove();
    return [...document.querySelectorAll('#screen .button.secondary,#screen .button.outline')]
      .map(el=>({selector:el.className,ratio:m.contrast(m.toRgb(getComputedStyle(el).borderTopColor),paper)}));
  }""")
  assert ratios and all(x['ratio']>=3 for x in ratios),(mode,accent,surface,ratios)
  page.evaluate("handleAction('fundExpense')")
  input_ratio=page.evaluate("""()=>{
    const m=PawDaysControlAudit.metrics;
    const input=document.querySelector('.modal input.input[name=amount]');
    const paper=getComputedStyle(document.querySelector('.modal')).backgroundColor;
    return m.contrast(m.toRgb(getComputedStyle(input).borderTopColor),m.toRgb(paper));
  }""")
  assert input_ratio>=3,(mode,accent,surface,input_ratio)
  page.evaluate("close()")
  page.locator('.tabbar [data-tab=home]').click()
  persistent=page.evaluate("""()=>PawDaysControlAudit.inspect({scope:document.querySelector('#screen')}).issues
    .filter(i=>i.kind==='nontext-contrast'&&/pet-switch|panel-button|reminder-button/.test(i.element))""")
  assert not persistent,(mode,accent,surface,persistent[:5])
  settings=page.evaluate("""()=>{
    const m=PawDaysControlAudit.metrics,b=document.querySelector('#account-btn');
    const bg=m.composite(m.toRgb(getComputedStyle(b).backgroundColor),
      m.toRgb(getComputedStyle(b.closest('.tabbar')).backgroundColor));
    const label=m.toRgb(getComputedStyle(b.querySelector('small')).color);
    return {ratio:m.contrast(m.composite(label,bg),bg),height:b.getBoundingClientRect().height};
  }""")
  assert settings['ratio']>=4.5 and settings['height']>=44,(mode,accent,surface,'settings tab',settings)
  page.evaluate("handleAction('appearance')")
  close_ratio=page.evaluate("""()=>{
    const m=PawDaysControlAudit.metrics,b=document.querySelector('.modal .close');
    return m.contrast(m.toRgb(getComputedStyle(b).borderTopColor),
      m.toRgb(getComputedStyle(b.closest('.modal')).backgroundColor));
  }""")
  assert close_ratio>=3,(mode,accent,surface,'close edge',close_ratio)
  page.evaluate("close()")
 assert audited==300,audited
 print('WEBKIT UI AUDIT',audited,'report-only possible issues:',sorted(findings.items()))
 for kind in sorted(examples):print('WEBKIT EXAMPLES',kind,list(examples[kind].items())[:12])
 assert not errs,errs
 browser.close()
print('PASS: WebKit narrow-screen pet, diary edit, fund and ZIP export')
