"""Photos must not land in the wrong account when auth changes mid-upload."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
MOCK="""() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});
}"""
SCRIPT=r"""
const png=Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='),c=>c.charCodeAt(0));
const file=new File([png],'test.png',{type:'image/png'});
window.__checkPhotoRace=async()=>{
 let releaseUpload,announceUpload;
 const pending=new Promise(resolve=>{releaseUpload=resolve});
 const uploadReady=new Promise(resolve=>{announceUpload=resolve});
 let inserted=0,removed=0;
 const client={
  storage:{from:()=>({
   upload:async()=>{announceUpload();await pending;return {error:null}},
   remove:async()=>{removed++;return {error:null}}
  })},
  from:()=>({insert:async()=>{inserted++;return {error:null}}})
 };
 getClient=async()=>client;
 enterCloudUser({id:'alice',email:'alice@example.invalid'});
 const promise=savePhoto(file,'diary-id','pet-id').then(()=>null,error=>error.message);
 await Promise.race([uploadReady,new Promise((_,reject)=>setTimeout(()=>reject(Error('Cloud upload never reached')),2500))]);
 enterCloudUser({id:'bob',email:'bob@example.invalid'});
 releaseUpload();
 const error=await promise;
 return {error,inserted,removed,user:meta.user?.id,media:meta.state.media_assets.length};
};
window.__checkGuestPhotoRace=async()=>{
 let releasePut,announcePut,removed=0;
 const putReady=new Promise(resolve=>{announcePut=resolve});
 idbPut=async()=>new Promise(resolve=>{releasePut=resolve;announcePut()});
 idbDelete=async()=>{removed++};
 meta.mode='guest';meta.user=null;meta.state=fresh();
 const promise=savePhoto(file,'diary-id','pet-id').then(()=>null,error=>error.message);
 await Promise.race([putReady,new Promise((_,reject)=>setTimeout(()=>reject(Error('Guest photo write never reached')),2500))]);
 enterCloudUser({id:'bob',email:'bob@example.invalid'});
 releasePut();
 const error=await promise;
 return {error,removed,media:meta.state.media_assets.length,mode:meta.mode};
};
"""
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page()
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((R/'index.html').read_text())
 page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate(MOCK)
 page.evaluate((R/'app.js').read_text()+SCRIPT)
 cloud=page.evaluate('window.__checkPhotoRace()')
 assert cloud['user']=='bob' and cloud['media']==0 and cloud['inserted']==0,cloud
 assert cloud['removed']==1 and '登入帳號已變更' in cloud['error'],cloud
 guest=page.evaluate('window.__checkGuestPhotoRace()')
 assert guest['media']==0 and guest['removed']==1 and guest['mode']=='cloud',guest
 assert '切換登入帳號' in guest['error'],guest
 assert not errors,errors
 browser.close()
print('PASS: login switches stop both cloud and guest in-flight photo writes')
