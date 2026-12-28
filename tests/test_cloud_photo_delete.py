"""Cloud photo deletion against a fake backend that follows v33 (row delete queues the path, Storage remove, server-side confirm).
Two taps, failure never reads as deleted, lost replies are re-checked, unconfirmed files are reported and retried, family photos and
profile photos are refused, account switches do nothing. Fake data only; no network."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
FAKE="""
 window.U='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';window.F='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
 window.__reset=()=>{
  window.log=[];window.fail={};window.queue=[];
  const m=(id,pet,by,own=U)=>({id,pet_id:pet,owner_id:own,diary_id:null,object_path:by+'/'+pet+'/'+id+'.png',mime_type:'image/png',size_bytes:9,created_at:'2026-11-01T00:00:00Z'});
  window.db=[m('m1','p1',U),m('m2','p1',U),m('fam','p1',F),m('ava','p1',U),m('shr','p2',U,F)];window.files=new Set(db.map(x=>x.object_path));
  close();meta.mode='cloud';meta.user={id:U,email:'fake@example.invalid'};meta.cloudStatus='ready';meta.busy=false;
  meta.state.pets=[{id:'p1',name:'假貓',species:'cat',owner_id:U,joined_on:'2025-01-01',avatar_media_id:'ava'},{id:'p2',name:'家人的狗',species:'dog',owner_id:F,joined_on:'2025-01-01'}];
  meta.sharing={available:true,rows:[{pet_id:'p2',owner_id:F,member_id:U,can_diary:true}]};
  meta.state.media_assets=db.map(x=>({...x}));meta.currentPet='p1';meta.tab='gallery';meta.photoLinksExpiresAt=Date.now()+6e5;
  meta.photoUrls=Object.fromEntries(db.map(x=>[x.id,'data:image/png;base64,iVBORw0KGgo=']));render();document.getElementById('toast').textContent=''};
 const kill=id=>{const row=db.find(x=>x.id===id);if(!row)return null;db=db.filter(x=>x.id!==id);queue.push({object_path:row.object_path,bucket_id:'pawdays-private',owner_id:U});return row};
 window.__client={
  from:t=>({
   delete:()=>({eq:(k,id)=>({select:()=>({single:async()=>{log.push('row:'+id);if(window.gate)await window.gate;
     if(fail.row==='server')return {data:null,error:{message:'boom'}};
     if(fail.row==='lost'){kill(id);throw TypeError('Failed to fetch')}
     if(fail.row==='net')throw TypeError('Failed to fetch');
     const r=kill(id);return r?{data:r,error:null}:{data:null,error:{code:'PGRST116',message:'0 rows'}}}})})}),
   select:()=>({eq:(k,v)=>{
     if(t==='media_assets'){log.push('check:'+v);return fail.check?Promise.reject(TypeError('Failed to fetch')):Promise.resolve({data:db.filter(x=>x.id===v).map(x=>({id:x.id})),error:null})}
     return {limit:async()=>({data:queue.filter(x=>x.owner_id===v),error:null})}}})}),
  storage:{from:()=>({remove:async p=>{log.push('files:'+p.length);if(fail.file==='error')return {data:null,error:{message:'x'}};
    if(fail.file==='blocked')return {data:[],error:null};p.forEach(x=>files.delete(x));return {data:p.map(name=>({name})),error:null}}})},
  rpc:async(n,a)=>{log.push(n);if(fail.confirm)return {data:null,error:{message:'x'}};
    const mine=a.p_paths.filter(p=>queue.some(q=>q.object_path===p)),removed=mine.filter(p=>!files.has(p));queue=queue.filter(q=>!removed.includes(q.object_path));
    return {data:{removed,still_present:mine.filter(p=>files.has(p)),ignored:a.p_paths.filter(p=>!mine.includes(p))},error:null}}};
 getClient=async()=>window.__client;
"""
with sync_playwright() as pw:
 browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':320,'height':800})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((R/'index.html').read_text());page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate("()=>{window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=v,removeItem:k=>delete __store[k]}});window.PAWDAYS_CONFIG={}}")
 page.add_script_tag(content=(R/'app.js').read_text()+FAKE)
 btn=page.locator('.modal [data-action=photoDelete]')
 toast=lambda: page.evaluate("document.getElementById('toast').textContent")
 has=lambda i: page.evaluate("i=>meta.state.media_assets.some(x=>x.id===i)",i)
 def open_(i,fail='{}',reset=True):
  if reset: page.evaluate("__reset()")
  page.evaluate("f=>{window.fail=f}",__import__('json').loads(fail));page.evaluate("i=>handleAction('viewPhoto',i)",i)
 def delete():
  btn.click();page.wait_for_function("document.querySelector('.modal [data-action=photoDelete]').dataset.confirm==='1'")
  assert '再按一次' in btn.inner_text();page.evaluate("document.getElementById('toast').textContent=''")
  btn.click();page.wait_for_function("document.getElementById('toast').textContent!==''")
 # one tap changes nothing
 open_('m1');assert '無法復原' in page.locator('.modal').inner_text();box=btn.bounding_box();assert box['height']>=44 and box['x']+box['width']<=320,box
 btn.click();page.wait_for_function("document.querySelector('.modal [data-action=photoDelete]').dataset.confirm==='1'");assert page.evaluate("log.length")==0 and has('m1')
 # success: row, file and queue are all gone, other photos stay
 open_('m1');delete();assert '已刪除照片' in toast() and '確認清除' not in toast(),toast()
 assert not has('m1') and has('m2') and page.evaluate("queue.length===0&&files.size===4&&db.length===4"),page.evaluate("log")
 assert page.locator('.modal').count()==0
 # server refuses / no network: photo stays, message says not deleted, no file touched
 for f in ('server','net'):
  open_('m1','{"row":"%s"}'%f);delete();t=toast();assert '沒有刪除' in t and '已刪除' not in t,t
  assert has('m1') and page.evaluate("files.size===5&&!log.some(x=>x.startsWith('files'))"),f
 # offline: nothing is sent
 open_('m1');page.evaluate("Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>false})");delete()
 assert '沒有刪除' in toast() and has('m1') and page.evaluate("log.length")==0,toast()
 page.evaluate("Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>true})")
 # reply lost after the database deleted the row: re-check, then finish the clean-up
 open_('m1','{"row":"lost"}');delete();assert '已刪除照片' in toast() and not has('m1') and page.evaluate("queue.length===0&&files.size===4"),toast()
 # reply lost and the check fails too: say it is unknown, claim neither
 open_('m1','{"row":"lost","check":true}');delete();t=toast();assert '無法確認' in t and '已刪除照片' not in t and '都還在' not in t and has('m1'),t
 # file clean-up not confirmed (error, silently blocked by Storage rules, confirm RPC down): warn; the next delete clears the backlog
 for f in ('{"file":"error"}','{"file":"blocked"}','{"confirm":true}'):
  open_('m1',f);delete();t=toast();assert '還沒確認清除' in t and not has('m1') and page.evaluate("queue.length")==1,(f,t)
  open_('m2',reset=False);delete();assert '確認清除' not in toast() and page.evaluate("queue.length===0&&files.size===3"),(f,toast())
 # backlog paths still used by a photo, or whose pet is gone, are not sent
 open_('m1');page.evaluate("queue.push({object_path:U+'/p1/m2.png',bucket_id:'pawdays-private',owner_id:U},{object_path:U+'/gone/z.png',bucket_id:'pawdays-private',owner_id:U})");delete()
 assert 'files:1' in page.evaluate("log") and page.evaluate("files.has(U+'/p1/m2.png')")
 # family photo, profile photo, shared pet: no button, plain reason, and the action itself refuses
 for i,pet,why in (('fam','p1','家人上傳'),('ava','p1','大頭照'),('shr','p2','家人共享')):
  page.evaluate("__reset()");page.evaluate("p=>{meta.currentPet=p;render()}",pet);open_(i,reset=False)
  assert btn.count()==0 and why in page.locator('.modal').inner_text(),i
  r=page.evaluate("i=>handleAction('photoDelete',i).then(()=>'ok',e=>e.message)",i);assert why in r and page.evaluate("log.length")==0,(i,r)
 # double call while pending sends one delete; switching account mid-way changes nothing on screen and touches no file
 open_('m1');page.evaluate("()=>{window.gate=new Promise(r=>window.go=r);window.p1=deleteCloudPhoto('m1').then(()=>'ok',e=>e.message)}");page.wait_for_function("log.length===1")
 assert '正在刪除' in page.evaluate("deleteCloudPhoto('m1').then(()=>'ok',e=>e.message)")
 page.evaluate("()=>{meta.user={id:F,email:'other@example.invalid'};go();gate=null}")
 r=page.evaluate('p1');assert '帳號已變更' in r and page.evaluate("log.length")==1 and has('m1'),(r,page.evaluate("log"))
 assert not errors,errors
 browser.close()
print('PASS cloud photo delete: confirm, success, failures keep the photo, lost reply, clean-up retry, refusals, account switch')
