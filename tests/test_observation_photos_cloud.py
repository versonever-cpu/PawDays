"""Cloud observation photos after v37: schema probe gating, upload carries observation_id,
detach clears only the link, 3-photo trigger error stops further uploads, family members
without the diary/photo permission never see the picker. Fake client only."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
BOOT="""() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});
}"""
PNG='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((R/'index.html').read_text())
 page.add_style_tag(content=(R/'style.css').read_text())
 page.evaluate(BOOT)
 page.evaluate((R/'app.js').read_text()+"""
 window.__log=[];window.__limitAfter=99;
 const png=()=>{const b=atob('"""+PNG+"""');const u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new File([u],'poop.png',{type:'image/png'})};
 window.__png=png;
 const q=(table)=>{const chain={_t:table,insert(v){window.__log.push(['insert',table,v]);const inserted=window.__log.filter(x=>x[0]==='insert'&&x[1]==='media_assets').length;
   const err=table==='media_assets'&&inserted>window.__limitAfter?{message:'observation photo limit reached',code:'23514'}:null;
   const res={data:{...v},error:err};return Object.assign(Promise.resolve(res),{select:()=>({single:async()=>res})})},
  update(v){return {eq:(k,id)=>{window.__log.push(['update',table,id,v]);return {select:()=>({single:async()=>({data:{id,...v},error:null})})}}}}};return chain};
 window.__client={from:q,storage:{from:()=>({upload:async(path)=>{window.__log.push(['upload',path]);return {data:{path},error:null}},remove:async(p)=>{window.__log.push(['remove',p]);return {error:null}},createSignedUrl:async()=>({data:{signedUrl:'data:image/png;base64,"""+PNG+"""'},error:null})})}};
 getClient=async()=>window.__client;
 window.__setup=(schema,shared=false,diary=true)=>{
  meta.mode='cloud';meta.user={id:shared?'member-b':'owner-a',email:'x@example.invalid'};meta.cloudStatus='ready';meta.obsPhotoSchema=schema;
  meta.state=fresh();meta.state.pets=[{id:'p1',name:'雲端貓',species:'cat',owner_id:'owner-a',joined_on:'2025-01-01'}];
  meta.state.health_observations=[{id:'o1',pet_id:'p1',kind:'stool',status:'abnormal',occurred_on:'2026-11-01',occurred_at:'2026-11-01T02:00:00Z',utc_offset_minutes:480,revision:1}];
  meta.state.media_assets=[{id:'m1',pet_id:'p1',owner_id:'owner-a',observation_id:'o1',object_path:'owner-a/p1/m1.png',created_at:'2026-11-01T02:00:00Z'}];
  meta.sharing=shared?{available:true,rows:[{pet_id:'p1',member_id:'member-b',can_diary:diary,can_observe:true}]}:{available:true,rows:[]};
  meta.currentPet='p1';render();
 };
 window.__ev=(src)=>eval(src);
 """)
 ev=lambda code:page.evaluate("c=>window.__ev(c)",code)
 # 1. old database (no observation_id column): no picker in cloud
 ev("__setup(false)")
 assert ev("observationPhotoFields(meta.state.health_observations[0])")=='', 'picker must hide without v37'
 assert ev("observationPhotosReady('p1')") is False
 # 2. v37 present: picker shows cloud wording and the existing thumbnail
 ev("__setup(true)")
 html=ev("observationPhotoFields(meta.state.health_observations[0])")
 assert 'obs_photos' in html and '私人雲端相簿' in html and 'data-obs-thumb="m1"' in html, html
 # 3. upload one + detach existing
 r=ev("""(async()=>{window.__log=[];const c={mode:'cloud',owner:'owner-a',petId:'p1',id:'o1',original:meta.state.health_observations[0]};
   const w=await applyObservationPhotos(c,{id:'o1'},{files:[__png()],detach:['m1']});return {w,log:window.__log}})()""")
 ins=[x for x in r['log'] if x[0]=='insert']
 upd=[x for x in r['log'] if x[0]=='update']
 assert r['w']=='', r
 assert len(ins)==1 and ins[0][2]['observation_id']=='o1' and ins[0][2]['diary_id'] is None and ins[0][2]['pet_id']=='p1', ins
 assert len(upd)==1 and upd[0][2]=='m1' and upd[0][3]=={'observation_id':None}, upd
 assert any(x[0]=='upload' and x[1].startswith('owner-a/p1/') for x in r['log'])
 # 4. trigger limit: second insert rejected -> storage file removed, loop stops, warning returned
 r=ev("""(async()=>{window.__log=[];window.__limitAfter=1;const c={mode:'cloud',owner:'owner-a',petId:'p1',id:'o1',original:null};
   const w=await applyObservationPhotos(c,{id:'o1'},{files:[__png(),__png(),__png()],detach:[]});window.__limitAfter=99;return {w,log:window.__log}})()""")
 ups=[x for x in r['log'] if x[0]=='upload'];rem=[x for x in r['log'] if x[0]=='remove']
 assert len(ups)==2 and len(rem)==1 and '未完成' in r['w'], r
 # 5. plan enforces 3 max in cloud too
 msg=ev("""(()=>{const f=document.createElement('form');f.innerHTML='<input type=file name=obs_photos multiple>';const dt=new DataTransfer();for(let i=0;i<3;i++)dt.items.add(__png());f.elements.obs_photos.files=dt.files;f._obsDetach=new Set();
   try{observationPhotoPlan(f,{mode:'cloud',petId:'p1',original:meta.state.health_observations[0]});return 'no-error'}catch(e){return e.message}})()""")
 assert '最多 3 張' in msg, msg
 # 6. family member without diary/photo permission: no picker; with permission: picker
 ev("__setup(true,true,false)")
 assert ev("observationPhotoFields(null)")=='', 'member without photo permission must not see picker'
 ev("__setup(true,true,true)")
 assert 'obs_photos' in ev("observationPhotoFields(null)")
 # 7. cloud savePhoto with link but old schema refuses before uploading
 r=ev("""(async()=>{__setup(false);window.__log=[];try{await savePhoto(__png(),null,'p1',{observation_id:'o1'});return 'saved'}catch(e){return e.message+'|'+window.__log.length}})()""")
 assert '版本較舊' in r and r.endswith('|0'), r
 # 8. vet pack thumbnails sign cloud links
 ev("__setup(true)")
 url=ev("(async()=>{const u=await photoUrlFor(meta.state.media_assets[0]);return u})()")
 assert url and url.startswith('data:image/png'), url
 assert not errors, errors
 browser.close()
print('PASS: cloud observation photos — schema gate, upload link, detach, 3-photo limit, family permission, vet links')
