"""PD-15: fund ledger paging is account/pet-scoped; totals use every row.
Uses synthetic guest data only. Run with Chromium or PAWDAYS_BROWSER=webkit.
"""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=(pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else
             pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox']))
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-30T10:00:00+08:00')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""() => {
      window.__store={};
      Object.defineProperty(window,'localStorage',{value:{
        getItem:k=>window.__store[k]??null,
        setItem:(k,v)=>window.__store[k]=v,
        removeItem:k=>delete window.__store[k]
      }});
      window.PAWDAYS_CONFIG={};
    }""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click()
    page.locator('[name=name]').fill('基金主帳')
    page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""() => {
      const a=currentPet();
      meta.state.pets.push({...a,id:'fund-other-pet',name:'第二隻',fund_target_minor:0});
      for(let i=0;i<57;i++)meta.state.fund_transactions.push({
        id:'fund-row-'+String(i).padStart(3,'0'),pet_id:a.id,
        kind:'deposit',amount_minor:100,occurred_on:'2026-10-30',
        created_at:'2026-10-30T10:00:00Z',note:'合成流水 '+i
      });
      meta.state.fund_transactions.push({
        id:'fund-second',pet_id:'fund-other-pet',kind:'deposit',
        amount_minor:99900,occurred_on:'2026-10-30',note:'另一隻秘密'
      });
      meta.tab='fund';render();
    }""")
    entries=page.locator('#screen [data-action=editFund]')
    # Owner 11/24: the ledger shows only the latest five; each tap reveals 20 more.
    assert entries.count()==5, entries.count()
    assert page.locator('#screen [data-action=fundMore]').count()==1
    txt=page.locator('#screen').inner_text()
    assert '共 57 筆，顯示 5 筆' in txt and 'NT$57' in txt,txt
    assert '另一隻秘密' not in txt
    page.locator('#screen [data-action=fundMore]').click()
    assert entries.count()==25
    page.locator('#screen [data-action=fundMore]').click()
    assert entries.count()==45
    page.locator('#screen [data-action=fundMore]').click()
    assert entries.count()==57
    assert page.locator('#screen [data-action=fundMore]').count()==0
    assert 'NT$57' in page.locator('#screen').inner_text()
    # Existing ledger data untouched: paging is presentation state only.
    assert len(page.evaluate('meta.state.fund_transactions'))==58
    # A pet/account boundary must never inherit the previous page.
    page.evaluate("""() => { meta.currentPet='fund-other-pet';render(); }""")
    assert entries.count()==1
    assert '另一隻秘密' in page.locator('#screen').inner_text()
    assert page.evaluate('meta.fundPageLimit')==5
    page.evaluate("""() => { meta.currentPet=meta.state.pets[0].id;render(); }""")
    assert entries.count()==5
    assert page.evaluate('meta.fundPageLimit')==5
    assert 'NT$57' in page.locator('#screen').inner_text()
    assert not errors,errors
    browser.close()
print('PASS: 57-item fund paging, full totals, pet isolation, stable scope reset')
