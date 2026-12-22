"""PD-22-03: errors linked to the form and the invalid field, decorative tab icons hidden, current tab announced,
dialogs move and return focus, reduced-motion respected, and 200% zoom (195 CSS px) without horizontal scrolling."""
from pathlib import Path
import os, shutil, subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
# Keep the standalone colour-contract test exercised by the existing Chromium CI entry.
if shutil.which('node'):
    subprocess.run(['node','tests/test_control_accessibility_audit.cjs'],check=True,cwd=ROOT)
else:
    print('Node-only colour-contract check runs in Chromium CI; WebKit container continues browser audit')
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce')
    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    # tab icons are decorative; selected tab is announced as the current page
    assert page.evaluate("[...document.querySelectorAll('.tabbar [data-tab] span')].every(s=>s.getAttribute('aria-hidden')==='true')")
    assert page.locator('.tabbar [aria-current=page]').count()==1
    # dialog focus: opening moves focus inside, the page behind is inert, closing returns focus
    opener=page.locator('[data-action=addPet]').first;opener.focus();opener.click()
    assert page.evaluate("document.querySelector('.modal').contains(document.activeElement)||document.activeElement===document.querySelector('.modal')")
    assert page.evaluate("document.querySelector('.app-layout').inert===true")
    page.keyboard.press('Escape')
    assert page.locator('.modal').count()==0 and page.evaluate("document.activeElement?.dataset?.action==='addPet'")
    # error linking: submit an empty required name
    page.locator('[data-action=addPet]').first.click()
    page.evaluate("document.querySelector('form[data-form=pet]').noValidate=true")
    page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_timeout(150)
    err=page.locator('[data-form-error]')
    if err.count():
        eid=err.get_attribute('id');assert eid and err.get_attribute('role')=='alert'
        assert eid in (page.locator('form[data-form=pet]').get_attribute('aria-describedby') or '')
        name=page.locator('form[data-form=pet] [name=name]')
        assert name.get_attribute('aria-invalid')=='true' and eid in (name.get_attribute('aria-describedby') or '')
        # a corrected retry clears the stale links
        name.fill('無障礙');page.locator('form[data-form=pet] button[type=submit]').click();page.wait_for_function('meta.state.pets.length===1')
    else:
        raise AssertionError('empty pet name should show an inline error')
    # reduced motion: transitions and animations are effectively off
    dur=page.evaluate("getComputedStyle(document.getElementById('toast')).transitionDuration")
    assert all(float(x.strip().rstrip('s') or 0)==0 for x in dur.split(',')),dur
    # 200% zoom equivalent: no horizontal page scroll on the main tabs or common sheets
    page.set_viewport_size({'width':195,'height':422})
    for tab in ['home','diary','health','walk','fund','gallery','calendar']:
        page.evaluate(f"meta.tab='{tab}';render()")
        sw=page.evaluate("[document.querySelector('.body-area').scrollWidth,document.querySelector('.body-area').clientWidth]")
        assert sw[0]<=sw[1]+1,(tab,sw)
    page.evaluate("meta.state.medications.push({id:'m',pet_id:currentPet().id,name:'藥',dose:'',instructions:'',active:true,repeat_kind:'daily',repeat_interval:1,dose_times:['08:00'],alarm_offsets:[0],created_at:new Date().toISOString()});saveGuest()")
    for action,arg in [('addHealth',None),('addMedication',None),('addDiary',None),('editPet','currentPet().id'),('medDoseHistory',"'m'")]:
        page.evaluate(f"handleAction('{action}'{','+arg if arg else ''})")
        over=page.evaluate("(()=>{const m=document.querySelector('.modal');return [m.scrollWidth,m.clientWidth]})()")
        assert over[0]<=over[1]+1,(action,over)
        page.evaluate('close()')
    # Text-only actions should look like controls without relying on theme hue.
    page.evaluate("meta.tab='health';render()")
    link=page.locator('#screen button.mini-link').first
    assert link.count()>0
    decoration=link.evaluate("n=>getComputedStyle(n).textDecorationLine")
    assert 'underline' in decoration,decoration
    # Extra development-only UI inventory. This is report-first: the strict 3:1
    # rule can flag decorative/translucent controls which need human review.
    # Do not delete duplicate-labelled per-record buttons based on a heuristic.
    page.set_viewport_size({'width':390,'height':844})
    page.add_script_tag(content=(ROOT/'tests'/'fixtures'/'control_accessibility_audit.js').read_text())
    combos=[('light',a,'soft') for a in ('forest','blue','plum','clay','tide')]
    combos += [('dark',a,s) for s in ('soft','black','warm') for a in ('forest','blue','plum','clay','tide')]
    issue_counts={}
    issue_examples={}
    audit_scans=0
    for mode,accent,surface in combos:
        page.evaluate("""([m,a,s])=>{
          localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode:m,accent:a,surface:s}));
          applyAppearance();
        }""",[mode,accent,surface])
        for tab in ('home','diary','health','walk','fund'):
            result=page.evaluate("""tab=>{
              if(document.querySelector('.modal'))close();
              meta.tab=tab;render();
              return PawDaysControlAudit.inspect({scope:document.querySelector('#screen')});
            }""",tab)
            audit_scans+=1
            undersized=page.locator('#screen button.button:visible, #screen button.mini-button:visible, #screen button.mini-link:visible').evaluate_all(
                "ns=>ns.filter(n=>n.getBoundingClientRect().height<44).map(n=>({text:n.textContent.trim().slice(0,40),height:n.getBoundingClientRect().height}))")
            assert not undersized,(mode,accent,surface,tab,undersized[:5])
            for issue in result['issues']:
                key=issue['kind'];issue_counts[key]=issue_counts.get(key,0)+1
                examples=issue_examples.setdefault(key,{})
                detail=(issue['element'],issue.get('text',''),issue.get('name',''),issue.get('ratio'),issue.get('width'),issue.get('height'))
                examples.setdefault(str(detail),f'{mode}/{accent}/{surface}')
        for action in ('addDiary','addHealth','fundExpense','petProfile','fundDeposit','addMedication','addActivity','appearance','vetSummary','careHandoff'):
            result=page.evaluate("""action=>{
              if(document.querySelector('.modal'))close();
              handleAction(action,action==='petProfile'?currentPet().id:undefined);
              return PawDaysControlAudit.inspect({scope:document.querySelector('.modal')||document.body});
            }""",action)
            audit_scans+=1
            for issue in result['issues']:
                key=issue['kind'];issue_counts[key]=issue_counts.get(key,0)+1
                examples=issue_examples.setdefault(key,{})
                detail=(issue['element'],issue.get('text',''),issue.get('name',''),issue.get('ratio'),issue.get('width'),issue.get('height'))
                examples.setdefault(str(detail),f'{mode}/{accent}/{surface}/{action}')
            page.evaluate('close()')
        # Appearance boundaries must remain distinguishable by at least 3:1.
        # Verify the actual computed border colours, not a presumed token value.
        page.evaluate("meta.tab='fund';render()")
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
        page.evaluate('close()')
        page.evaluate("meta.tab='health';render()")
        inline=page.locator('#screen button.mini-link').first
        if inline.count():
            decoration=inline.evaluate("n=>getComputedStyle(n).textDecorationLine")
            assert 'underline' in decoration,(mode,accent,surface,decoration)
        page.evaluate("meta.tab='home';render()")
        persistent=page.evaluate("""()=>PawDaysControlAudit.inspect({scope:document.querySelector('#screen')}).issues
          .filter(i=>i.kind==='nontext-contrast'&&/pet-switch|panel-button|reminder-button/.test(i.element))""")
        assert not persistent,(mode,accent,surface,persistent[:5])
        outer=page.evaluate("""()=>{
          const m=PawDaysControlAudit.metrics,b=document.querySelector('#account-btn');
          /* 11/24 D: 我的帳號 is now the 設定 tab in the tab bar, so its label is checked against the bar */
          const bg=[b,b.closest('.tabbar')].map(n=>getComputedStyle(n).backgroundColor).find(c=>c!=='rgba(0, 0, 0, 0)');
          return m.contrast(m.toRgb(getComputedStyle(b).color),m.toRgb(bg));
        }""")
        assert outer>=4.5,(mode,accent,surface,'settings tab label',outer)
        page.evaluate("handleAction('appearance')")
        close_ratio=page.evaluate("""()=>{
          const m=PawDaysControlAudit.metrics,b=document.querySelector('.modal .close');
          return m.contrast(m.toRgb(getComputedStyle(b).borderTopColor),
            m.toRgb(getComputedStyle(b.closest('.modal')).backgroundColor));
        }""")
        assert close_ratio>=3,(mode,accent,surface,'close edge',close_ratio)
        page.evaluate('close()')
    assert audit_scans==300,audit_scans
    print('AUDIT 20 themes x (5 tabs + 10 forms) =',audit_scans,
          'report-only findings (not yet validated defects):',sorted(issue_counts.items()))
    for kind in sorted(issue_examples):
        print('AUDIT EXAMPLES',kind, list(issue_examples[kind].items())[:12])
    assert not errors,errors
    browser.close()
print('PASS: error links, hidden decorative icons, current tab, dialog focus, reduced motion and 200% zoom layout')
