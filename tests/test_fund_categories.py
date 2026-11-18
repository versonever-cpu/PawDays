"""Fund expense categories (PetnotePlus parity, done simpler): category chips, monthly breakdown, month-over-month, clean display, edit keeps category."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('記帳貓');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.locator('.tabbar [data-tab=fund]').click()
    def expense(amount,cat,note='',date=None):
        page.locator('#screen [data-action=fundExpense]').click();f=page.locator('form[data-form=fund]')
        f.locator('[name=amount]').fill(str(amount))
        if cat:f.locator('.fund-cats label:has([value="'+cat+'"])').click()
        if note:f.locator('[name=note]').fill(note)
        if date:f.locator('[name=occurred_on]').fill(date)
        f.locator('button:not([type=button])').first.click();f.wait_for(state='detached')
    assert page.locator('.fund-month').count()==0
    # Empty ledger offers a nearby first-deposit shortcut; it must use the existing
    # deposit form and disappear once a transaction exists (no redundant action).
    quick=page.locator('#screen .empty [data-action=emptyAdd][data-id=fundDeposit]')
    assert page.locator('#screen [data-action=fundDeposit]').count()==1,'main deposit action must remain unique'
    assert quick.count()==1 and '第一筆' in quick.inner_text()
    bounds=quick.bounding_box()
    assert bounds and bounds['height']>=44 and bounds['width']>=44,bounds
    quick.click()
    assert page.locator('form[data-form=fund]').count()==1
    assert page.locator('form[data-form=fund] .fund-cats').count()==0
    page.evaluate('close()')
    assert page.evaluate('meta.state.fund_transactions.length')==0
    expense(3000,'醫療','回診')
    assert page.locator('#screen .empty [data-action=emptyAdd][data-id=fundDeposit]').count()==0
    expense(1000,'飼料零食')
    expense(500,'醫療',date='2026-09-15')
    rows=page.evaluate('meta.state.fund_transactions')
    assert sorted(r['note'] for r in rows)==['分類：醫療','分類：醫療\n回診','分類：飼料零食'],rows
    m=page.locator('[data-fund-summary]').inner_text()
    assert 'NT$4,000' in m and '較上月 +NT$3,500' in m and '醫療' in m and '飼料零食' in m, m
    screen=page.locator('#screen').inner_text();assert '分類：' not in screen and '醫療 · 回診' in screen
    # edit keeps category and allows changing it
    rid=[r for r in rows if r['note']=='分類：飼料零食'][0]['id']
    page.locator('[data-action=editFund][data-id="'+rid+'"]').click()
    assert page.locator('.fund-cats input[value=飼料零食]').is_checked()
    page.locator('.fund-cats label:has([value=用品])').click();page.locator('form[data-form=fundEdit] button[type=submit]').click();page.wait_for_timeout(150)
    assert [r for r in page.evaluate('meta.state.fund_transactions') if r['id']==rid][0]['note']=='分類：用品'
    # deposits never carry a category
    page.locator('#screen [data-action=fundDeposit]').click();assert page.locator('.fund-cats').count()==0
    page.locator('form[data-form=fund] [name=amount]').fill('2000');page.locator('form[data-form=fund] button:not([type=button])').first.click();page.wait_for_timeout(150)
    assert page.evaluate("meta.state.fund_transactions.find(r=>r.kind==='deposit').note")=='存入'
    # Deposit notes are user text, even when their first line looks like an expense category.
    page.evaluate("""() => {
      const pet=currentPet();
      meta.state.fund_transactions.push({id:'literal-deposit-memo',pet_id:pet.id,
        kind:'deposit',amount_minor:700,record_currency:'TWD',occurred_on:'2026-10-29',
        note:'分類：旅行\\n家人存入'});
      render();
    }""")
    parts=page.evaluate("fundParts(meta.state.fund_transactions.find(r=>r.id==='literal-deposit-memo'))")
    assert parts['cat']=='' and parts['note'].splitlines()==['分類：旅行','家人存入'],parts
    assert '分類：旅行' in page.locator('#screen').inner_text()
    # memories calendar shows clean text
    assert any('醫療 · 回診'==e['title'] for e in page.evaluate("memoryEvents('2026-10-29')"))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    browser.close()
print('PASS: expense categories, monthly breakdown and comparison, clean display, edit/deposit rules')
