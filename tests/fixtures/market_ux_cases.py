"""Focused regression for controls found by the full real-input twenty-theme walker."""
import re
from pathlib import Path
from playwright.sync_api import expect
from fixtures.document_browser_cases import document_test_page
from fixtures.care_workbench_cases import seed


def run_market_ux_cases(pw,root):
    root=Path(root)
    with document_test_page(pw,root) as (p,_):
        errors=[];p.on('pageerror',lambda e:errors.append(str(e)));seed(p)
        p.evaluate("meta.state.health_records=[{id:'ux-weight',pet_id:'wb-a',kind:'weight',weight_kg:4.2,occurred_on:'2026-11-08',note:'Original synthetic weight'}];saveGuest();window.__uxOriginal=JSON.stringify(meta.state)")
        p.add_script_tag(content=(root/'tests/fixtures/control_accessibility_audit.js').read_text())
        themes=[('light',a,'soft') for a in ['forest','blue','plum','clay','tide']]+[('dark',a,s) for s in ['soft','black','warm'] for a in ['forest','blue','plum','clay','tide']]
        scenes=[('home',''),('health',''),('fund',''),('walk',''),('calendar',''),('home','petProfile'),('home','editProfileColor'),('home','addRoutine'),('home','addMedication'),('home','homeLayout'),('home','lostPoster'),('health','editHealth'),('fund','fundExpense'),('health','careProfile'),('health','supplyAdd'),('fund','ftManage')]
        for tab,action in scenes:
            p.evaluate("""async([tab,action])=>{document.querySelectorAll('dialog[open]').forEach(d=>{d.close();d.remove()});close();meta.tab=tab;render();if(action==='editProfileColor')await handleAction('editPet',currentPet().id);if(action==='lostPoster')await handleAction('emergencySheet');if(action)await handleAction(action,action==='petProfile'?currentPet().id:action==='editHealth'?'ux-weight':undefined)}""",[tab,action])
            if action=='fundExpense':
                p.locator('.calc-box summary').click()
                expect(p.locator('.calc-ops button[type=button]')).to_have_count(18)
                expect(p.locator('.calc-ops [data-quick-step]')).to_have_count(0)
            if action=='ftManage':
                form=p.locator('form[data-form=ftAdd]')
                form.locator('[name=name]').fill('Synthetic monthly expense')
                form.locator('[name=amount]').fill('12')
                form.locator('label:has([name=repeat][value=month])').click()
                form.locator('[name=start]').fill('2026-12-01')
                form.locator('button[type=submit]').click()
                expect(p.get_by_role('switch')).to_have_attribute('aria-checked','false')
            for mode,accent,surface in themes:
                p.evaluate("([mode,accent,surface])=>{localStorage.setItem('pawdays-appearance:'+appearanceScope(),JSON.stringify({mode,accent,surface}));applyAppearance()}",[mode,accent,surface])
                reports=p.evaluate("""()=>{const active=document.querySelector('dialog[open]')||document.querySelector('.modal');const scopes=active?[active]:['#screen','.topbar','.tabbar'].map(s=>document.querySelector(s)).filter(Boolean);return scopes.map(scope=>PawDaysControlAudit.inspect({scope}))}""")
                problems=[issue for report in reports for issue in report['issues'] if issue['kind']!='possible-duplicate-action']
                assert not problems,(tab,action,(mode,accent,surface),problems)
            if tab=='health' and not action:
                observation_filter=p.locator('#observation-filter')
                observation_filter.select_option('water')
                expect(observation_filter).to_have_value('water')
                observation_filter.select_option('')
                expect(observation_filter).to_have_value('')
            if action=='careProfile':
                disclosure=p.locator('details.cp-sec').first
                summary=disclosure.locator('summary')
                was_open=disclosure.evaluate('n=>n.open')
                summary.press('Enter')
                assert disclosure.evaluate('n=>n.open')!=was_open
            if action=='supplyAdd':
                form=p.locator('form[data-form=supply]')
                form.locator('[data-sup-preset="0"]').click()
                expect(form.locator('[name=kind]')).to_have_value('food')
                form.locator('[data-sup-days="7"]').click()
                expect(form.locator('[name=days]')).to_have_value('7')
            if action=='ftManage':
                switch=p.get_by_role('switch')
                p.once('dialog',lambda dialog:dialog.accept())
                switch.click();p.wait_for_timeout(200)
                if switch.get_attribute('aria-checked')=='true':
                    switch.click()
                    expect(switch).to_have_attribute('aria-checked','false')
                else:  # since CC4 (11/17) guest auto-recording for legacy templates is paused and says so
                    assert re.search('暫停|paused',(p.evaluate("document.getElementById('toast')?.textContent||''")+p.evaluate("[...document.querySelectorAll('.modal [data-form-error],.modal .card-note')].map(n=>n.textContent).join(' ')"))),'auto switch neither turned on nor explained: '+p.evaluate("document.getElementById('toast')?.textContent||''")+'|'+str(switch.get_attribute('aria-checked'))
            if action=='fundExpense':
                expression=p.locator('[data-calc-expr]')
                expression.fill('120')
                plus=p.locator('.calc-ops').get_by_role('button',name='Plus',exact=True)
                plus.focus()
                plus.press('Enter')
                expect(expression).to_have_value('120+')
                expression.fill('120+85')
                p.locator('.calc-eq').click()
                amount=p.locator('form[data-form=fund] [name=amount]')
                expect(amount).to_have_value('-205')
                for invalid in ('Infinity','1e2','1/0','1000000000'):
                    if not expression.is_visible(): p.locator('.calc-box summary').click()
                    expression.fill(invalid)
                    p.locator('.calc-eq').click()
                    expect(amount).to_have_value('-205')
                expression.fill('1/2')
                p.locator('.calc-eq').click()
                expect(amount).to_have_value('-0.50')
            if action=='homeLayout':
                checkbox=p.locator('.modal input[type=checkbox]').first
                assert checkbox.is_visible() and checkbox.locator('xpath=..').evaluate('n=>n.getBoundingClientRect().height>=44')
                original=checkbox.is_checked();checkbox.focus();p.keyboard.press('Space');assert checkbox.is_checked()!=original
                p.keyboard.press('Space');assert checkbox.is_checked()==original
                assert checkbox.evaluate('n=>parseFloat(getComputedStyle(n).outlineWidth)>=3')
            if action=='editProfileColor':
                expect(p.locator('dialog[open]')).to_be_visible()
                p.locator('[data-action=profileColorPreset][data-id="#ca6900"]').click()
                expect(p.locator('#profile-color-hex')).to_have_value('#ca6900')
                p.locator('#profile-color-hex').fill('#416b54')
                p.locator('dialog[open] [data-action=cancelProfileEditor]').last.click()
                expect(p.locator('dialog[open]')).to_have_count(0)
            active=p.locator('dialog[open],.modal').first
            for width in [320,390,430]:
                p.set_viewport_size({'width':width,'height':844})
                target=active if active.count() else p.locator('.phone')
                assert target.evaluate('n=>n.scrollWidth<=n.clientWidth+1'),(tab,action,width)
            p.set_viewport_size({'width':390,'height':844})
        p.evaluate("close();meta.currentPet='wb-b';render();handleAction('fundExpense')")
        p.locator('.calc-box summary').click()
        amount=p.locator('form[data-form=fund] [name=amount]')
        amount.fill('-205')
        p.locator('[data-calc-expr]').fill('1/2')
        p.locator('.calc-eq').click()
        expect(amount).to_have_value('-205')
        assert p.evaluate('JSON.stringify(meta.state)===__uxOriginal')
        assert not errors,errors
        print('PASS market UX: 16 states × 20 themes, observation filter, calculator, care profile, supplies and recurring expenses, keyboard/focus, 320/390/430 and unchanged synthetic records',flush=True)
