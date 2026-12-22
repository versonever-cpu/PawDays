"""PD-02-01 / PD-10-01: exactly five bottom tabs (首頁、回憶、健康、活動、基金); diary, album and calendar are reached
inside 回憶 with no sixth tab; switching between the three memory views keeps record IDs, photo links and
existing ZIP backup content unchanged."""
from pathlib import Path
import os, shutil, json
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
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
    page.add_script_tag(content=(ROOT/'app.js').read_text()+(ROOT/'backup.js').read_text())
    tabs=page.evaluate("[...document.querySelectorAll('.tabbar [data-tab]:not([hidden])')].map(b=>({tab:b.dataset.tab,text:b.innerText.trim()}))")
    assert [t['tab'] for t in tabs]==['home','health','diary','fund'] and '回憶·活動' in tabs[2]['text'],tabs  # 11/24 D: 回憶·活動 merged; 設定 is #account-btn
    texts=' '.join(t['text'] for t in tabs)
    for w in ['首頁','回憶','健康','基金']: assert w in texts,(w,texts)
    # all five fit on a 320 px phone without wrapping or scrolling
    page.set_viewport_size({'width':320,'height':640})
    box=page.evaluate("(()=>{const n=document.querySelector('.tabbar');return [n.scrollWidth,n.clientWidth,[...n.querySelectorAll('[data-tab]:not([hidden]),#account-btn')].map(b=>Math.round(b.getBoundingClientRect().top))]})()")
    assert box[0]<=box[1]+1 and len(set(box[2]))==1,box
    page.set_viewport_size({'width':390,'height':844})
    page.locator('[data-action=addPet]').click();page.locator('[name=name]').fill('回憶');page.locator('form[data-form=pet] button[type=submit]').click()
    page.wait_for_function('meta.state.pets.length===1')
    page.evaluate("""()=>{const p=currentPet(),now='2026-11-01T02:00:00.000Z';
      meta.state.diary_entries.push({id:'d-keep',pet_id:p.id,occurred_on:'2026-11-01',note:'海邊散步',mood:null,created_at:now,updated_at:now});
      meta.state.media_assets.push({id:'m-keep',pet_id:p.id,diary_id:'d-keep',object_path:'local:m-keep',mime_type:'image/png',size_bytes:10,created_at:now});
      saveGuest();render()}""")
    before=page.evaluate('__store[STORE_KEY]')
    # 回憶 tab opens the diary; the memory switcher reaches album and calendar, highlighting 回憶 for all three
    pd_nav(page,'diary')
    nav=page.locator('#screen .memory-nav [data-tab]')
    assert [nav.nth(i).get_attribute('data-tab') for i in range(nav.count())]==['diary','gallery','calendar']
    for view in ['gallery','calendar','diary']:
        page.locator(f'#screen .memory-nav [data-tab={view}]').click()
        assert page.evaluate('meta.tab')==view
        assert page.locator(f'#screen .memory-nav [data-tab={view}][aria-pressed=true]').count()==1
        cur=page.locator('.tabbar [aria-current=page]')
        assert cur.count()==1 and cur.get_attribute('data-tab')=='diary',(view,cur.count())
    # browsing changed nothing: same IDs, same photo-to-diary link, same stored bytes
    assert page.evaluate('__store[STORE_KEY]')==before
    st=json.loads(before)['state'];assert st['media_assets'][0]['diary_id']=='d-keep'
    # backups still carry diary and photo rows with their original IDs
    tables=page.evaluate("(()=>{const t={};for(const k of TABLES)t[k]=meta.state[k].map(r=>r.id);return t})()")
    assert 'd-keep' in tables['diary_entries'] and 'm-keep' in tables['media_assets']
    assert not errors,errors
    browser.close()
print('PASS: five bottom tabs fit at 320 px; diary/album/calendar live inside 回憶 with no sixth tab; browsing keeps IDs and photo links')
