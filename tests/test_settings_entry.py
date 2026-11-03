"""PD-12-05: the settings sheet has at most eight labelled categories, every control sits under one,
and the essential entries (backup, restore, export, appearance, offline, sign-in/sign-out) are still reachable."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
GROUPS_JS="""()=>{const m=document.querySelector('.modal');const heads=[...m.querySelectorAll('[data-settings-group]')];
 const controls=[...m.querySelectorAll('button[data-action],a[data-action]')].filter(b=>b.dataset.action!=='close'&&!b.closest('header'));
 const orphan=controls.filter(b=>!heads.some(h=>h.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING)).map(b=>b.dataset.action);
 return {heads:heads.map(h=>h.innerText.trim()),actions:controls.map(b=>b.dataset.action),orphan}}"""
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text())
    page.locator('#account-btn').click()
    g=page.evaluate(GROUPS_JS)
    assert 1<len(g['heads'])<=8 and len(set(g['heads']))==len(g['heads']),g['heads']
    assert not g['orphan'],g['orphan']
    for need in ['export','csvExport','exportFull','verifyBackup','restoreGuest','appearance','language','offlineCheck','installHelp']:
        assert need in g['actions'],need
    # each essential entry opens its own sheet from here
    for act in ['appearance','offlineCheck','verifyBackup']:
        page.locator(f'.modal [data-action={act}]').first.click();page.wait_for_timeout(100)
        assert page.locator('.modal').count()==1,act
        page.evaluate('close()');page.locator('#account-btn').click()
    page.evaluate('close()')
    # signed-in layout (render only, no network): same cap, sign-out lives in the account group
    page.evaluate("meta.mode='cloud';meta.user={id:'u',email:'owner@example.test'};handleAction('account')")
    g=page.evaluate(GROUPS_JS)
    assert 1<len(g['heads'])<=8 and not g['orphan'],g
    heads=page.evaluate("""()=>{const m=document.querySelector('.modal'),out=b=>{const hs=[...m.querySelectorAll('[data-settings-group]')].filter(h=>h.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING);return hs.at(-1)?.innerText.trim()};return {logout:out(m.querySelector('[data-action=logout]')),backup:out(m.querySelector('[data-action=exportFull]'))}}""")
    assert heads=={'logout':'登入與帳號','backup':'資料備份與匯出'},heads
    page.evaluate("close();meta.mode='guest';meta.user=null")
    assert not errors,errors
    browser.close()
print('PASS: settings sheet shows at most eight categories, every control is categorised, essential entries reachable in guest and signed-in layouts')
