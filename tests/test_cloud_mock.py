"""Simulated cloud pagination, failure recovery, link expiry and account isolation."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
BOOT="""() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});
}"""
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((R/'index.html').read_text())
 page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate(BOOT)
 JS=(R/'app.js').read_text()+"""
 window.__failTable='';window.__signs=0;
 const pet={id:'p1',name:'雲端測試',species:'cat',joined_on:'2025-01-01'};
 const diaryRows=Array.from({length:1201},(_,i)=>({id:'d'+String(i).padStart(5,'0'),pet_id:'p1',occurred_on:'2026-01-01',mood:'calm',note:'日記 '+i}));
 window.__tables={pets:[pet],diary_entries:diaryRows};
 window.__client={
  from:(table)=>({select:()=>({limit:async()=>({data:[],error:null}),order:()=>({range:async(start,end)=>(
   window.__failTable===table?{error:{message:'network down'}}:{data:(window.__tables[table]||[]).slice(start,end+1),error:null}
  )})})}),
  storage:{from:()=>({createSignedUrl:async()=>{
   window.__signs++;return {data:{signedUrl:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='}};
  }})}
 };
 getClient=async()=>window.__client;
 meta.mode='cloud';meta.user={id:'owner-a',email:'owner-a@example.invalid'};
 meta.cloudStatus='ready';render();
 const inspect=()=>({owner:meta.user?.id,status:meta.cloudStatus,pets:meta.state.pets.length,diaries:meta.state.diary_entries.length,photos:Object.keys(meta.photoUrls).length,signs:window.__signs});
 window.__checkCloud=async(kind)=>{
  if(kind==='normal'){await loadCloud();return inspect()}
  if(kind==='failure'){window.__failTable='health_records';try{await loadCloud()}catch(e){}return inspect()}
  window.__failTable='';meta.cloudStatus='ready';meta.tab='gallery';
  meta.state.media_assets=[{id:'img1',pet_id:'p1',object_path:'owner-a/p1/img1.png',created_at:new Date().toISOString()},{id:'img2',pet_id:'p1',object_path:'owner-a/p1/img2.png',created_at:new Date().toISOString()}];
  render();await refreshGalleryPhotos();const first=inspect();
  await refreshGalleryPhotos();const cached=inspect();
  meta.photoLinksExpiresAt=0;await refreshGalleryPhotos();const refreshed=inspect();
  meta.photoLinksExpiresAt=0;await handleAction('viewPhoto','img1');const opened=inspect();const openedModal=meta.modal;close();
  // Force an explicit original-owner precondition before checking cross-account cleanup.
  meta.user={id:'owner-a',email:'owner-a@example.invalid'};
  const beforeOwner=meta.user.id;
  const changed=enterCloudUser({id:'owner-c',email:'owner-c@example.invalid'});
  return {first,cached,refreshed,opened,openedModal,switched:inspect(),beforeOwner,afterOwner:meta.user?.id,changed};
 };
 """
 page.evaluate(JS)
 result=page.evaluate("window.__checkCloud('normal')")
 assert result['status']=='ready' and result['diaries']==1201 and result['pets']==1,result
 failure=page.evaluate("window.__checkCloud('failure')")
 assert failure['status']=='error' and failure['diaries']==1201,failure
 photos=page.evaluate("window.__checkCloud('photos')")
 assert photos['first']['signs']==2 and photos['first']['photos']==2,photos
 assert photos['cached']['signs']==2 and photos['refreshed']['signs']==4,photos
 assert photos['opened']['signs']==6 and photos['openedModal']=='照片回憶',photos
 assert photos['switched']['pets']==0 and photos['switched']['photos']==0,photos
 assert not errors,errors
 browser.close()
print('PASS: fake-cloud sync, failed refresh, photo re-signing and account clearing')
