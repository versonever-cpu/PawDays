"""Regressions found by Claude's 2026-10-30 full-system crawl (guest mode, fake data only).
1. Numeric fields accepted scientific notation: pasting/typing "1e3" in the fund amount saved NT$1,000.
2. "完成散步/玩耍" was enabled before any timing; tapping it only raised "請先開始計時".
"""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'index.html').read_text();CSS=(ROOT/'style.css').read_text();JS=(ROOT/'app.js').read_text()
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(HTML);p.add_style_tag(content=CSS)
    p.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
    p.add_script_tag(content=JS)
    p.evaluate("()=>{meta.state.pets=[{id:'p1',name:'貓',species:'cat',joined_on:'2024-01-01'}];meta.currentPet='p1';saveGuest();meta.tab='fund';render()}")
    def submit_amount(val, action="fundExpense"):
        p.evaluate("()=>{close&&close();meta.tab='fund';render()}")
        p.locator(f'[data-action={action}]').first.click()
        f=p.locator('.modal form').first
        f.locator('[name=amount]').evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",val)
        before=p.evaluate("()=>meta.state.fund_transactions.length")
        f.locator('button[type=submit],button:not([type])').last.click();p.wait_for_timeout(250)
        return p.evaluate("()=>meta.state.fund_transactions.length")-before
    for bad in ['1e3','1E2','0x10','12.','.5','1 2']:
        assert submit_amount(bad)==0, f'{bad!r} must be rejected'
    assert submit_amount('-3','fundDeposit')==0
    for amount in ('120','-120'):
        assert submit_amount(amount)==1
        record=p.evaluate("meta.state.fund_transactions.at(-1)")
        assert (record['kind'],record['amount_minor'])==('expense',12000)
    print('ok   numeric fields reject scientific/hex/partial notation, plain integers still save')
    p.evaluate("()=>{close&&close();meta.tab='walk';render()}")
    save=p.locator('[data-action=walkSave]').first
    assert save.is_disabled(), 'save must be disabled before timing'
    p.locator('[data-action=walkToggle]').first.click();p.wait_for_timeout(1300)
    p.evaluate("()=>render()")
    assert not p.locator('[data-action=walkSave]').first.is_disabled(), 'save must be enabled while timing'
    print('ok   activity save disabled until a timer has run')
    assert not errors,errors
    b.close()
print('PASS Claude 2026-10-30 crawl regressions')
