"""Claude 2026-11-24: owner request (OWNER_BUG_REPORT_20261121) — wishlist items and insurance claims can be copied or shared
to another app, after an editable preview. Fake pets only, guest mode. navigator.share is stubbed (supported, cancelled,
missing); a real iPhone share sheet, WebKit and cloud mode are NOT covered here."""
from pathlib import Path
import json, os, re, shutil, tempfile
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
passed=0
SHOTS=os.environ.get('PAWDAYS_SHARE_SHOTS')
def ok(cond,label):
    global passed
    assert cond,'FAIL '+label
    passed+=1
STUB="""window.__clip=[];window.__shared=[];window.__shareMode=%s;
Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__clip.push(t)}}});
if(window.__shareMode!=='none')Object.defineProperty(navigator,'share',{configurable:true,value:async d=>{if(window.__shareMode==='cancel'){const e=new Error('cancelled');e.name='AbortError';throw e}window.__shared.push(d)}});"""
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    for f in ['style.css','app.js','backup.js','sw.js','manifest.webmanifest']: shutil.copy(ROOT/f,t/f)
    (t/'index.html').write_text((ROOT/'index.html').read_text().replace('<script type="module" src="app.js"></script>','<script src="app.js"></script>'))
    shutil.copytree(ROOT/'icons',t/'icons');(t/'config.js').write_text('window.PAWDAYS_CONFIG={};\n')
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(t)));Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/index.html'
    try:
        with sync_playwright() as pw:
            browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome'),args=['--no-sandbox'])
            def run(mode,width):
                ctx=browser.new_context(viewport={'width':width,'height':844},is_mobile=True,has_touch=True);ctx.add_init_script(STUB%json.dumps(mode))
                page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url);M=page.locator('.modal')
                act=lambda a,i=None: page.locator(f'.modal [data-action={a}]'+(f'[data-id="{i}"]' if i is not None else '')).first.tap()
                state=lambda e: page.evaluate(e)
                page.locator('[data-action=addPet]').first.tap();page.locator('.modal [name=name]').fill('假資料麻糬')
                page.locator('.modal form[data-form=pet] button[type=submit]').tap();page.wait_for_function("meta.state.pets.length===1")
                fits=lambda: state("(()=>{const m=document.querySelector('.modal');return m.scrollWidth<=m.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth})()")
                # Wishlist: add an item, give it a price and a note through the normal edit form.
                state("close()");page.locator('[data-tab=fund]').first.tap();page.locator('#screen [data-r18-panel] [data-action=r18Wish]').tap()
                f=M.locator('form[data-r18-add=wish]');f.locator('[name=text]').fill('假資料飲水機');f.locator('button[type=submit]').tap()
                wid=state("r18PetView(currentPet()).wish.find(x=>x.name==='假資料飲水機').id")
                act('r18ItemEdit','wish:'+wid);M.locator('form[data-form=r18Item] [name=price]').fill('1200');M.locator('form[data-form=r18Item] [name=shop]').fill('假資料寵物店')
                M.locator('form[data-form=r18Item] button[type=submit]').tap();page.wait_for_selector('.modal [data-r18-row=wish]')
                b=M.locator(f'[data-action=r18WishShare][data-id="{wid}"]')
                ok(b.count()==1,f'[{mode} {width}] each wishlist item has its own copy/share button')
                box=b.bounding_box();ok(box['width']>=44 and box['height']>=44,f'[{mode} {width}] share button is at least 44px')
                ok(fits(),f'[{mode} {width}] wishlist row with the extra button has no sideways scroll')
                SHOTS and page.screenshot(path=f'{SHOTS}/wish_{mode}_{width}.png')
                b.tap();page.wait_for_selector('.modal [data-r18-share]')
                SHOTS and page.screenshot(path=f'{SHOTS}/sheet_{mode}_{width}.png')
                text=M.locator('[data-r18-share-text]').input_value()
                ok('假資料麻糬 的願望清單：假資料飲水機' in text and re.search(r'1,200',text) and '假資料寵物店' in text and '還沒買' in text,f'[{mode} {width}] preview shows name, price in the pet currency, note and status')
                ok(wid not in text and 'id' not in text.lower(),f'[{mode} {width}] preview has no internal id')
                ok(fits(),f'[{mode} {width}] share sheet has no sideways scroll')
                M.locator('[data-r18-share-text]').fill(text+'\n假資料：幫我留意特價');act('r18ShareCopy')
                page.wait_for_function("window.__clip.length>0");ok(state("window.__clip.at(-1)").endswith('假資料：幫我留意特價'),f'[{mode} {width}] copy uses the edited preview text')
                send=M.locator('[data-action=r18ShareSend]')
                if mode=='ok':
                    send.tap();page.wait_for_function("window.__shared.length===1")
                    d=state("window.__shared[0]");ok(d['text'].endswith('假資料：幫我留意特價') and '願望清單' in d['title'],f'[{mode} {width}] share sends the edited text to the system share sheet')
                elif mode=='cancel':
                    n=state("window.__clip.length");send.tap();page.wait_for_timeout(200)
                    ok(state("window.__clip.length")==n and not state("window.__shared.length"),f'[{mode} {width}] cancelling the share sheet does nothing else')
                else:
                    ok(send.count()==0 and M.locator('[data-r18-share-none]').count()==1,f'[{mode} {width}] without system sharing only Copy is offered, with a hint')
                M.locator('[data-r18-share-text]').fill('   ');act('r18ShareCopy');page.wait_for_timeout(100)
                ok('內容是空的' in page.locator('#toast').text_content(),f'[{mode} {width}] empty preview is refused with a message')
                act('r18Wish');ok(M.locator('[data-r18-list=wish]').count()==1,f'[{mode} {width}] back returns to the wishlist')
                # Insurance claim: create one, then share from its card.
                state("close()");page.locator('#screen [data-r18-panel=fund] [data-action=r22Claims]').tap();page.wait_for_selector('.modal [data-r22-sheet]')
                act('r22New');cf=lambda n: M.locator(f'form[data-form=r22Claim] [name={n}]')
                cf('title').fill('假資料腸胃炎門診');cf('amount').fill('3500');M.locator('.r17-chip:has(input[name=insurer][value="__custom"]) span').first.tap();cf('insurer_custom').fill('假資料保險')
                page.locator('.modal form[data-form=r22Claim] button[type=submit]').last.tap();page.wait_for_selector('.modal .r22-item')
                cid=state("r22List(currentPet())[0].id");cb=M.locator(f'.r22-item [data-action=r22Share][data-id="{cid}"]')
                ok(cb.count()==1 and cb.bounding_box()['height']>=44,f'[{mode} {width}] each claim card has a copy/share button')
                ok(fits(),f'[{mode} {width}] claim card actions have no sideways scroll')
                SHOTS and page.screenshot(path=f'{SHOTS}/claim_{mode}_{width}.png')
                cb.tap();page.wait_for_selector('.modal [data-r18-share]');text=M.locator('[data-r18-share-text]').input_value()
                ok('假資料腸胃炎門診' in text and '3,500' in text and '假資料保險' in text and cid not in text,f'[{mode} {width}] claim preview shows title, amount and insurer, no id')
                if mode=='ok':
                    act('r18ShareSend');page.wait_for_function("window.__shared.length===2");ok('理賠' in state("window.__shared[1].title"),f'[{mode} {width}] claim shared')
                act('r22Back');ok(M.locator('.r22-item').count()==1,f'[{mode} {width}] back returns to the claim list')
                ok(not errors,f'[{mode} {width}] no page errors: '+'; '.join(errors))
                ctx.close()
            run('ok',390);run('cancel',390);run('none',320)
            browser.close()
    finally:
        srv.shutdown()
print(f'PASS claude share-records cases ({passed} checks)')
