"""Insurance claims in cloud mode when the database refuses the save (fake client, fake data, no network):
nothing says "saved", the form and what was typed stay, the claim list is unchanged, the reason is shown;
with the v51 rule in place the same form saves. Runs at 390 and 320, zh and en."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
UID='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
n=0
def check(name,ok,detail=''):
    global n
    assert ok,f'FAIL {name}: {detail}'
    n+=1
with sync_playwright() as pw:
    browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
    for width in (390,320):
        for lang in ('zh','en'):
            tag=f'{width} {lang}: '
            page=browser.new_page(viewport={'width':width,'height':844},timezone_id='Asia/Taipei')
            page.clock.set_fixed_time('2026-12-23T09:00:00+08:00')
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.set_content((R/'index.html').read_text());page.add_style_tag(content=(R/'style.css').read_text())
            page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
            page.add_script_tag(content=(R/'app.js').read_text()+"""
            window.__sent=[];window.__refuse=true;window.__toasts=[];
            {const base=toast;toast=function(m,...a){__toasts.push(String(m));return base(m,...a)}}
            window.__pet={id:'p1',name:'假橘',species:'cat',owner_id:'%s',joined_on:'2025-01-01',profile_details:{memo:'假資料'}};
            const chain=name=>{let patch=null;const q={select(){return q},eq(){return q},is(){return q},order(){return q},limit(){return q},range(){return q},in(){return q},single(){return q},maybeSingle(){return q},
              update(v){patch=v;return q},insert(v){patch=v;return q},delete(){return q},
              then(res,rej){let r={data:[],error:null};
                if(name==='pets'&&patch){__sent.push(JSON.parse(JSON.stringify(patch)));
                  if(__refuse)r={data:null,error:{code:'23514',message:'new row for relation "pets" violates check constraint "pets_profile_details_shape"'}};
                  else{Object.assign(__pet,JSON.parse(JSON.stringify(patch)));r={data:{...__pet},error:null}}}
                return Promise.resolve(r).then(res,rej)}};return q};
            window.__client={from:chain,rpc:async()=>({data:null,error:null}),auth:{signOut:async()=>({error:null})}};
            getClient=async()=>window.__client;
            loadCloud=async()=>{meta.state.pets=[JSON.parse(JSON.stringify(__pet))];render()};
            window.__cloud=()=>{meta.mode='cloud';meta.user={id:__pet.owner_id,email:'fake@example.invalid'};meta.cloudStatus='ready';
              meta.state.pets=[JSON.parse(JSON.stringify(__pet))];meta.currentPet='p1';render()};
            """%UID)
            ev=page.evaluate
            if lang=='en':ev("()=>{currentLocale=()=>'en'}")
            ev("__cloud()");ev("handleAction('r22New')")
            form=page.locator('form[data-form=r22Claim]');form.wait_for()
            form.locator('[name=title]').fill('假看診');form.locator('[name=amount]').fill('1200')
            before=ev("JSON.stringify(meta.state.pets)")
            form.locator('button[type=submit]').first.click();page.wait_for_function('__sent.length===1');page.wait_for_function('!meta.busy');page.wait_for_timeout(250)
            check(tag+'the save really went out with the claim',ev("__sent[0].profile_details.claims.length")==1)
            said=ev("__toasts.join('|')");text=page.locator('body').inner_text()
            check(tag+'no message says it was added','已新增理賠' not in said+text and 'Added claim' not in said+text,said)
            check(tag+'the reason is shown',('這次沒有保存' if lang=='zh' else 'nothing was saved') in said+text,said)
            check(tag+'the form is still open with what was typed',form.count()==1 and form.locator('[name=title]').input_value()=='假看診' and form.locator('[name=amount]').input_value()=='1200')
            check(tag+'the pet on screen is unchanged',ev("JSON.stringify(meta.state.pets)")==before)
            check(tag+'nothing is left busy',ev("meta.busy")is False)
            # same form after the rule allows claims
            ev("__refuse=false");form.locator('button[type=submit]').first.click();page.wait_for_function('__sent.length===2');page.wait_for_function("document.querySelector('[data-r22-sheet]')")
            check(tag+'pressing save again stores one claim, not two',ev("__pet.profile_details.claims.length")==1)
            check(tag+'the other profile data is kept',ev("__pet.profile_details.memo")=='假資料')
            check(tag+'now it says so and lists it','假看診' in page.locator('[data-r22-sheet]').inner_text() and ('已新增理賠' if lang=='zh' else 'Added claim') in ev("__toasts.join('|')"))
            check(tag+'no page errors',not errors,errors)
            page.close()
    browser.close()
print(f'PASS claims refused by the cloud: {n} checks')
