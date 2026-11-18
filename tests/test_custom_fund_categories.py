"""Fund custom categories: local scope, non-destructive rename/disable and unchanged amounts.
No production cloud or money transfer is involved.
"""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=(pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else
             pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-30T10:30:00+08:00')
    errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_content((ROOT/'index.html').read_text())
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {
      window.__store={};window.PAWDAYS_CONFIG={};
      Object.defineProperty(window,'localStorage',{value:{
        getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,
        removeItem:k=>delete window.__store[k]}});
    }""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('分類貓')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.locator('.tabbar [data-tab=fund]').click()
    page.locator('#screen [data-action=fundCategoryManage]').click()
    frm=page.locator('form[data-form=fundCategoryAdd]')
    frm.locator('[name=category_name]').fill('特別營養')
    frm.locator('button[type=submit]').click()
    assert page.get_by_text('特別營養',exact=True).count()>=1
    assert page.evaluate("customFundCategories()")==[{'name':'特別營養','active':True}]
    page.locator('.modal [data-action=close]').click()
    page.locator('#screen [data-action=fundExpense]').click()
    form=page.locator('form[data-form=fund]')
    assert form.locator('input[value=特別營養]').count()==1
    form.locator('.fund-cats label:has([value="特別營養"])').click()
    form.locator('[name=amount]').fill('300')
    form.locator('[name=note]').fill('家庭購買')
    form.locator('button:not([type=button])').click()
    page.locator('form[data-form=fund]').wait_for(state='detached')
    original=page.evaluate('meta.state.fund_transactions[0]')
    assert original['note']=='分類：特別營養\n家庭購買',original
    assert '特別營養' in page.locator('.fund-month').inner_text()
    page.locator('#screen [data-action=fundCategoryManage]').click()
    page.locator('.modal [data-action=fundCategoryRename]').click()
    ren=page.locator('form[data-form=fundCategoryRename]')
    ren.locator('[name=category_name]').fill('營養補充')
    ren.locator('button[type=submit]').click()
    cats=page.evaluate('customFundCategories()')
    assert cats==[{'name':'特別營養','active':False},{'name':'營養補充','active':True}],cats
    page.locator('.modal [data-action=close]').click()
    assert page.evaluate('meta.state.fund_transactions[0].note')==original['note']
    assert '特別營養' in page.locator('#screen').inner_text()
    assert 'NT$300' in page.locator('#screen').inner_text()
    # Editing an old expense still offers its archived category.
    page.locator('[data-action=editFund][data-id="'+original['id']+'"]').click()
    assert page.locator('.fund-cats input[value=特別營養]').is_checked()
    assert page.locator('.fund-cats input[value=營養補充]').count()==1
    page.locator('.modal [data-action=close]').click()
    page.locator('#screen [data-action=fundCategoryManage]').click()
    page.locator('.modal [data-action=fundCategoryToggle][data-id="1"]').click()
    assert not page.evaluate('customFundCategories()[1].active')
    page.locator('.modal [data-action=close]').click()
    page.locator('#screen [data-action=fundExpense]').click()
    assert page.locator('.fund-cats input[value=營養補充]').count()==0
    page.locator('.modal [data-action=close]').click()
    # Categories are local to the selected pet/account.
    page.evaluate("""() => {
      const a=currentPet();meta.state.pets.push({...a,id:'other-fund-pet',name:'分開的毛孩'});
      meta.currentPet='other-fund-pet';
    }""")
    assert page.evaluate('customFundCategories()')==[]
    page.evaluate("""() => {meta.currentPet=meta.state.pets[0].id}""")
    assert len(page.evaluate('customFundCategories()'))==2
    invalid=page.evaluate("""() => {
      return ['分類：不合法','分類:不合法'].every(name=>{
        try { addFundCategory(name);return false; }
        catch(e) {return e.message.includes('分類名稱');}
      });
    }""")
    assert invalid, 'Structured note prefix cannot be accepted as a category name'
    assert not errors,errors
    browser.close()
print('PASS: custom categories add/rename/archive, historical note and amount retained, pet isolation')
