"""Monthly spending chart: bars stay the default; the pie chart is optional, remembered per device, adds up to 100%,
merges categories past 7, labels every slice in text (not colour alone), and still works when storage is blocked."""
from pathlib import Path
import os, shutil, re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def boot(page,blocked=False):
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    if blocked:
        page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>k==='pawdays-fund-chart'?(()=>{throw Error('blocked')})():__store[k]??null,setItem:(k,v)=>{if(k==='pawdays-fund-chart')throw Error('blocked');__store[k]=v},removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    else:
        page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('記帳貓');page.locator('form[data-form=pet] button:not([type=button])').click()
    page.evaluate("""()=>{const p=currentPet();const add=(id,amt,cat,date='2026-10-10')=>meta.state.fund_transactions.push({id,pet_id:p.id,kind:'expense',amount_minor:amt,note:'分類：'+cat,occurred_on:date,created_at:'2026-10-10T00:00:00Z'});
      add('a',3000,'醫療');add('b',1000,'飼料零食');add('c',1000,'用品');saveGuest();meta.tab='fund';render()}""")
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    page.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    boot(page)
    m=page.locator('.fund-month')
    assert m.locator('.fund-bar').count()==3 and m.locator('.fund-pie').count()==0,'bars by default'
    assert m.locator('[data-action=fundChart][data-id=bar]').get_attribute('aria-pressed')=='true'
    m.locator('[data-action=fundChart][data-id=pie]').click()
    m=page.locator('.fund-month')
    assert m.locator('.fund-pie svg path').count()==3 and m.locator('.fund-bar').count()==0
    legend=m.locator('.fund-pie-legend').inner_text()
    assert '醫療' in legend and '60%' in legend and '20%' in legend and 'NT$30' in legend,legend
    pct=sum(float(x) for x in re.findall(r'([\d.]+)%',legend));assert abs(pct-100)<0.5,pct
    assert page.evaluate("localStorage.getItem('pawdays-fund-chart')")=='pie'
    print('ok   pie optional, labelled in text, adds up to 100%')
    # remembered after re-render; switching back to bars
    page.evaluate("meta.tab='home';render();meta.tab='fund';render()")
    assert page.locator('.fund-pie').count()==1
    page.locator('[data-action=fundChart][data-id=bar]').click();assert page.locator('.fund-bar').count()==3
    page.locator('[data-action=fundChart][data-id=pie]').click()
    # single category -> full circle; >7 categories merged
    page.evaluate("""()=>{const p=currentPet();meta.state.fund_transactions=[{id:'x',pet_id:p.id,kind:'expense',amount_minor:500,note:'分類：醫療',occurred_on:'2026-10-02'}];render()}""")
    assert page.locator('.fund-pie svg circle').count()==2 and page.locator('.fund-pie svg path').count()==0
    page.evaluate("""()=>{const p=currentPet();meta.state.fund_transactions=Array.from({length:10},(_,i)=>({id:'k'+i,pet_id:p.id,kind:'expense',amount_minor:100*(i+1),note:'分類：類別'+i,occurred_on:'2026-10-02'}));render()}""")
    assert page.locator('.fund-pie-legend li').count()==8 and '其他（合併）' in page.locator('.fund-pie-legend').inner_text()
    # no horizontal overflow at phone width
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    print('ok   full-circle and merged-category cases; no horizontal scroll')
    # bad id refused
    assert 'Error' in page.evaluate("handleAction('fundChart','donut').then(()=>'ok',e=>'Error '+e.message)")
    page.close()
    # storage blocked: still bars by default, toggle still switches for this view without crashing
    page=browser.new_page(viewport={'width':320,'height':700},timezone_id='Asia/Taipei');page.clock.set_fixed_time('2026-10-29T10:00:00+08:00')
    page.on('pageerror',lambda e:errors.append(str(e)))
    boot(page,blocked=True)
    assert page.locator('.fund-bar').count()==3
    page.locator('[data-action=fundChart][data-id=pie]').click()
    assert '無法記住' in page.locator('#toast').inner_text() and page.locator('.fund-pie').count()==1
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    print('ok   blocked storage falls back to bars with a notice')
    assert not errors,errors
    browser.close()
print('PASS fund pie chart: optional, remembered per device, bars stay default')
