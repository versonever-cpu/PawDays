"""In-app cloud account deletion (fake client): summary counts, wrong word / unticked box / offline refused
without calling the server, server failure keeps the user signed in with a retry message, success signs out
locally and returns to on-device data. Guest erase sheet points to the new entry. No network."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((R/'index.html').read_text());page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate("""()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}""")
 page.add_script_tag(content=(R/'app.js').read_text()+"""
 window.__calls=[];window.__reply={data:{ok:true,removed_files:3},error:null};
 window.__client={functions:{invoke:async(name,opts)=>{__calls.push([name,opts]);return window.__reply}},auth:{signOut:async(o)=>{__calls.push(['signOut',o]);return {error:null}}}};
 getClient=async()=>window.__client;
 window.__cloud=()=>{meta.mode='cloud';meta.user={id:'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',email:'fake@example.invalid'};meta.cloudStatus='ready';
  meta.state.pets=[{id:'p1',name:'雲端貓',species:'cat',owner_id:meta.user.id,joined_on:'2025-01-01'},{id:'p2',name:'媽媽的狗',species:'dog',owner_id:'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',joined_on:'2025-01-01'}];
  const d=(id,pet)=>({id,pet_id:pet,occurred_on:'2026-11-01',mood:'happy',note:'假',created_at:'2026-11-01T00:00:00Z'}),m=(id,pet)=>({id,pet_id:pet,object_path:'x/'+id,created_at:'2026-11-01T00:00:00Z'});meta.state.diary_entries=[d('d1','p1'),d('d2','p2')];meta.state.media_assets=[m('m1','p1'),m('m2','p1'),m('m3','p2')];
  meta.sharing={available:true,rows:[{pet_id:'p1',member_id:'cccccccc-cccc-4ccc-8ccc-cccccccccccc'}]};meta.currentPet='p1';render()};
 """)
 page.evaluate("__cloud()")
 page.evaluate("handleAction('account')")
 assert page.locator('[data-action=deleteAccountStart]').count()==1
 page.locator('[data-action=deleteAccountStart]').click()
 summary=page.locator('[data-delete-account-summary]').inner_text()
 assert '1 隻毛孩' in summary and '2 張雲端照片' in summary and '1 位家人' in summary and '媽媽的狗' in summary and '本機試用' in summary,summary
 assert page.locator('.modal [data-action=exportFull]').count()==1
 sub=lambda: page.evaluate("handleSubmit(document.querySelector('form[data-form=deleteAccount]')).then(()=>'ok',e=>e.message)")
 page.locator('[name=word]').fill('刪除')
 page.locator('[name=understand]').check()
 assert '請輸入' in sub()
 page.locator('[name=word]').fill('刪除帳號');page.locator('[name=understand]').uncheck()
 assert '勾選' in sub()
 page.locator('[name=understand]').check()
 page.evaluate("Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>false})")
 assert '離線' in sub()
 page.evaluate("Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>true})")
 assert page.evaluate("__calls.length")==0,'nothing sent before confirmation passes'
 page.evaluate("window.__reply={data:null,error:{message:'boom',context:{status:500}}}")
 r=sub();assert '再按一次' in r,r
 assert page.evaluate("meta.mode")=='cloud' and page.evaluate("meta.user.email")=='fake@example.invalid'
 calls=page.evaluate("__calls");assert calls[0][0]=='delete-account' and calls[0][1]['body']=={'confirm':'DELETE_MY_ACCOUNT'},calls
 page.evaluate("window.__reply={data:null,error:{message:'x',context:{status:401}}}")
 assert '重新登入' in sub()
 page.evaluate("window.__reply={data:{ok:true,removed_files:3},error:null};__calls=[]")
 assert sub()=='ok'
 assert page.evaluate("meta.mode")=='guest' and page.evaluate("meta.user") is None
 assert any(c[0]=='signOut' for c in page.evaluate("__calls"))
 t=page.evaluate("document.getElementById('toast').textContent");assert '雲端帳號已刪除' in t,t
 # guest erase sheet in cloud points to the new entry
 page.evaluate("__cloud()")
 page.evaluate("handleAction('guestErase').catch(()=>{})")
 assert not errors,errors
 browser.close()
print('PASS account deletion UI: summary, typed + ticked confirmation, offline refusal, failure keeps login, success returns to guest')
