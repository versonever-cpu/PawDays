"""Regression: ZIP ownership, guest photo read races, and immutable backup snapshot.

Only in-memory fake pets/files are used. No Supabase calls or user data.
"""
from pathlib import Path
import shutil
import os
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
TEST_JS=r"""
window.__runIntegrityTests=async()=>{
 const enc=new TextEncoder(),archive=rows=>new Map([['records.json',enc.encode(JSON.stringify({
  schema:'pawdays-v2-full-backup',version:1,mode:'guest',tables:rows,photos:[]
 }))]]);
 const base=fresh();
 base.pets=[
  {id:'p1',name:'小白',species:'cat',joined_on:'2026-01-01'},
  {id:'p2',name:'小黑',species:'dog',joined_on:'2026-01-01'}
 ];
 base.medications=[{id:'med1',pet_id:'p1',name:'test'}];
 base.medication_logs=[{id:'log1',pet_id:'p2',medication_id:'med1',dose_on:'2026-01-01',status:'taken'}];
 let medicationRejected=false;
 try{inspectGuestArchive(archive(base))}catch(e){medicationRejected=/關聯/.test(e.message)}
 if(!medicationRejected)throw Error('Cross-pet medication was accepted');
 base.medication_logs[0].pet_id='p1';
 if(inspectGuestArchive(archive(base)).data.medication_logs.length!==1)throw Error('Legitimate medication rejected');
 base.medication_logs[0].dose_time={invalid:true};
 let badDoseRejected=false;
 try{inspectGuestArchive(archive(base))}catch(e){badDoseRejected=/打卡/.test(e.message)}
 if(!badDoseRejected)throw Error('Invalid dose time was accepted');
 base.medication_logs[0].dose_time='08:00';
 base.medication_logs.push({...base.medication_logs[0],id:'log2'});
 let duplicateDoseRejected=false;
 try{inspectGuestArchive(archive(base))}catch(e){duplicateDoseRejected=/重複打卡/.test(e.message)}
 if(!duplicateDoseRejected)throw Error('Duplicate dose was accepted');
 base.medication_logs[1].dose_time='20:00';
 if(inspectGuestArchive(archive(base)).data.medication_logs.length!==2)throw Error('Separate dose times rejected');
 base.medication_logs.pop();delete base.medication_logs[0].dose_time;

 base.diary_entries=[{id:'d1',pet_id:'p1',occurred_on:'2026-01-01',mood:'happy',note:'diary'}];
 base.media_assets=[{id:'img1',pet_id:'p2',diary_id:'d1',object_path:'local:img1',mime_type:'image/jpeg',size_bytes:4}];
 const bytes=new Uint8Array([255,216,255,217]);
 const withPhoto=()=>{
  const map=archive(base);
  const manifest=JSON.parse(new TextDecoder().decode(map.get('records.json')));
  manifest.photos=[{media_id:'img1',file:'photos/img1.jpg',mime_type:'image/jpeg',size_bytes:4}];
  map.set('records.json',enc.encode(JSON.stringify(manifest)));
  map.set('photos/img1.jpg',bytes);
  return map;
 };
 let crossPhotoRejected=false;
 try{inspectGuestArchive(withPhoto())}catch(e){crossPhotoRejected=/毛孩/.test(e.message)}
 if(!crossPhotoRejected)throw Error('Cross-pet photo was accepted');
 base.media_assets[0].pet_id='p1';
 if(inspectGuestArchive(withPhoto()).restorePhotos.length!==1)throw Error('Legitimate photo rejected');

 let releasePhoto;
 const photoWait=new Promise(resolve=>releasePhoto=resolve);
 idbGet=async()=>await photoWait;
 meta.mode='guest';meta.user=null;meta.state=fresh();
 meta.state.pets=[base.pets[0]];meta.state.media_assets=[base.media_assets[0]];
 meta.currentPet='p1';meta.tab='gallery';meta.photoUrls={};
 const pending=renderLocalPhotos();
 enterCloudUser({id:'owner-new',email:'test@example.invalid'});
 releasePhoto(new Blob([bytes],{type:'image/jpeg'}));
 await pending;
 if(meta.mode!=='cloud'||Object.keys(meta.photoUrls).length)throw Error('Stale local image crossed into new account');

 meta.mode='guest';meta.user=null;meta.state=fresh();meta.photoUrls={};
 meta.state.pets=[base.pets[0]];
 meta.state.diary_entries=[{id:'d1',pet_id:'p1',note:'BEFORE',mood:'happy',occurred_on:'2026-01-01'}];
 meta.state.media_assets=[{id:'img1',pet_id:'p1',diary_id:'d1',object_path:'local:img1',mime_type:'image/jpeg',size_bytes:4}];
 let releaseExport,manifestBefore=null;
 const exportWait=new Promise(resolve=>releaseExport=resolve);
 idbGet=async()=>await exportWait;
 window.PawDaysBackup={zip:(entries)=>{
  manifestBefore=JSON.parse(new TextDecoder().decode(entries.find(x=>x.name==='records.json').data));
  return new Blob(['fake ZIP'],{type:'application/zip'});
 }};
 const exporting=exportPhotosAndRecords();
 meta.state.diary_entries[0].note='AFTER';
 releaseExport(new Blob([bytes],{type:'image/jpeg'}));
 await exporting;
 if(manifestBefore.tables.diary_entries[0].note!=='BEFORE')throw Error('ZIP manifest changed while photo loaded');
 if(meta.preparedBackup?.mode!=='guest')throw Error('Guest backup not prepared');
 discardPreparedBackup();

 let releaseSecond;
 const secondWait=new Promise(resolve=>releaseSecond=resolve);
 idbGet=async()=>await secondWait;
 const interrupted=exportPhotosAndRecords().then(()=>false,e=>/切換|改變/.test(e.message));
 enterCloudUser({id:'another-account',email:'another@example.invalid'});
 releaseSecond(new Blob([bytes],{type:'image/jpeg'}));
 if(!await interrupted)throw Error('Backup did not stop after account switch');
 if(meta.preparedBackup)throw Error('Backup remained available after account switch');
 modal('私人照片','<img src="https://example.invalid/temporary-signed-photo">');
 if(!document.querySelector('#overlay img'))throw Error('Private viewer was not displayed');
 enterCloudUser({id:'third-account',email:'third@example.invalid'});
 if(document.querySelector('#overlay img')||document.querySelector('#overlay .modal'))throw Error('Old private viewer remained after account change');
 modal('私人照片','<img src="https://example.invalid/temporary-signed-photo">');
 returnToGuest();
 if(meta.mode!=='guest'||meta.user!==null||document.querySelector('#overlay .modal'))throw Error('Sign-out failed to clear private viewer');
 if(Object.keys(meta.photoUrls).length||meta.cloudStatus!=='idle')throw Error('Sign-out retained private data');

 // Image decoding and service-worker readiness can finish after an account switch.
 meta.state=fresh();meta.state.pets=[base.pets[0]];meta.currentPet='p1';
 let releaseAvatar,photoSaves=0;
 avatarSource=()=>new Promise(resolve=>releaseAvatar=resolve);
 savePhoto=async()=>{photoSaves++;return 'unexpected'};
 const avatarForm=document.createElement('form');avatarForm.dataset.form='avatarUpload';
 avatarForm.innerHTML='<input name="petId" value="p1"><input name="photo" type="file">';
 const avatarPending=handleSubmit(avatarForm);
 enterCloudUser({id:'avatar-other',email:'avatar@example.invalid'});
 releaseAvatar(new File([bytes],'avatar.jpg',{type:'image/jpeg'}));
 await avatarPending;if(photoSaves!==0||meta.avatarCrop||document.querySelector('#avatar-crop-canvas'))throw Error('Avatar decoding crossed an account boundary');

 meta.mode='guest';meta.user=null;meta.state=fresh();meta.state.pets=[base.pets[0]];meta.currentPet='p1';
 meta.state.medications=[{id:'med1',pet_id:'p1',name:'private-med',active:true,reminder_time:'08:00'}];
 let releaseCalendar;
 calendarRouteReady=()=>new Promise(resolve=>releaseCalendar=resolve);
 const calendarPending=openCalendarConfirm('med','med1');
 enterCloudUser({id:'calendar-other',email:'calendar@example.invalid'});
 releaseCalendar(false);await calendarPending;
 if(meta.modal||document.querySelector('#overlay .modal'))throw Error('Stale calendar revealed private medication');
 return {medicationRejected,crossPhotoRejected,guestRaceSafe:true,snapshotSafe:true,backupSwitchRejected:true,viewerIsolation:true,signoutIsolation:true};
};
"""
with sync_playwright() as pw:
 browser=(pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox']))
 page=browser.new_page()
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate("""() => {
  window.PAWDAYS_CONFIG={};
  window.__store={};
  Object.defineProperty(window,'localStorage',{value:{
   getItem:key=>window.__store[key]??null,
   setItem:(key,value)=>{window.__store[key]=value},
   removeItem:key=>{delete window.__store[key]}
  }});
 }""")
 page.evaluate((ROOT/'app.js').read_text()+TEST_JS)
 result=page.evaluate('window.__runIntegrityTests()')
 assert all(result.values()),result
 assert not errors,errors
 browser.close()
print('PASS: reject cross-pet ZIP associations; isolate stale photo reads and snapshot ZIP across account changes')

