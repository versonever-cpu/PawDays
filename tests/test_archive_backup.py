"""PD-20-04/05 + v29: cloud full ZIP carries the record archive, labels a missing archive,
fails closed on archive read errors and stale snapshots, and guest restore refuses to drop archive rows."""
from pathlib import Path
import shutil,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
A='00000000-0000-0000-0000-00000000000a'
with sync_playwright() as pw:
 browser=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate("""() => {window.PAWDAYS_CONFIG={};window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}})}""")
 page.evaluate((ROOT/'backup.js').read_text())
 page.evaluate((ROOT/'app.js').read_text()+"""
 window.__archive=[];window.__archiveError=null;window.__archiveCalls=[];
 const q=(table)=>{const st={orders:[]};const api={select:()=>api,order:(col)=>{st.orders.push(col);return api},limit:async()=>({data:[],error:null}),
  range:async(a,b)=>{ if(table!=='record_archive')return {data:[],error:null};
   window.__archiveCalls.push({orders:[...st.orders],a,b});
   if(window.__archiveError)return {data:null,error:window.__archiveError};
   return {data:window.__archive.slice(a,b+1),error:null}}};return api};
 getClient=async()=>({from:q,storage:{from:()=>({download:async()=>({data:null,error:{message:'no photos expected'}})})}});
 window.__setup=()=>{discardPreparedBackup?.();meta.mode='cloud';meta.user={id:'%A%',email:'a@example.invalid'};meta.cloudStatus='ready';
  meta.state=fresh();meta.state.pets.push({id:'p1',owner_id:'%A%',name:'雲端狗',species:'dog',joined_on:'2025-01-01'});
  meta.state.medication_logs.push({id:'live-log',owner_id:'%A%',pet_id:'p1',medication_id:'m1',dose_on:'2026-10-01',status:'taken'});meta.currentPet='p1';render()};
 window.__row=(id,extra={})=>({source_table:'medication_logs',id,pet_id:'p1',owner_id:'%A%',record_on:'2025-01-01',
  row_data:{id,pet_id:'p1',owner_id:'%A%',medication_id:'m1',dose_on:'2025-01-01',status:'taken'},archived_at:'2026-10-29T00:00:00Z',run_id:'r1',purge_after:null,restored_at:null,...extra});
 window.__export=async()=>{window.__setup();let err=null;try{await exportPhotosAndRecords()}catch(e){err=String(e.message||e)}
  const pb=meta.preparedBackup;let text=null;
  if(pb){const files=window.PawDaysBackup.readZip(new Uint8Array(await pb.file.arrayBuffer()));text=new TextDecoder().decode(files.get('records.json'))}
  return {err,manifest:text&&JSON.parse(text),note:document.querySelector('[data-archive-backup]')?.textContent||null,toast:document.getElementById('toast')?.textContent}};
  0;
 """.replace('%A%',A))
 ev=page.evaluate

 # 1. v29 installed, 520 archive rows (forces 2 pages) incl. a restored tombstone and a pending purge.
 ev("""()=>{window.__archive=Array.from({length:520},(_,i)=>__row('a'+String(i).padStart(4,'0')));
  window.__archive[0]={...__row('a0000'),restored_at:'2026-10-29T01:00:00Z',row_data:{id:'a0000',pet_id:'p1',owner_id:'%A%'}};
  window.__archive[1]={...__row('a0001'),purge_after:'2026-11-28T00:00:00Z'}}""".replace('%A%',A))
 r=ev('() => __export()')
 assert r['err'] is None and r['manifest'],r
 m=r['manifest']
 assert m['version']==5 and m['archive']['status']=='included' and len(m['archive']['rows'])==520,(m['version'],m.get('archive',{}).get('status'))
 assert m['archive']['rows'][1]['purge_after'] and m['archive']['rows'][0]['restored_at'],'purge/restore markers kept'
 assert '520' in r['note'],r['note']
 calls=ev('__archiveCalls');assert len(calls)==2 and calls[0]['orders']==['source_table','id'] and calls[1]['a']==500,calls
 assert m['tables']['medication_logs'][0]['id']=='live-log','main tables unchanged'
 print('ok   cloud ZIP includes all archive rows across pages (v5)')

 # 2. v29 not installed: explicit label, old manifest version.
 ev("()=>{window.__archiveCalls=[];window.__archive=[];window.__archiveError={code:'PGRST205',message:'relation not found'}}")
 r=ev('() => __export()');m=r['manifest']
 assert r['err'] is None and m['archive']=={'status':'not_installed','rows':[]} and m['version'] in (3,4),r
 assert '尚未啟用' in r['note'];print('ok   archive table missing is labelled, not silently ignored')

 # 3. Installed but empty: status included, version unchanged.
 ev("()=>{window.__archiveError=null;window.__archive=[]}")
 r=ev('() => __export()');m=r['manifest'];assert m['archive']=={'status':'included','rows':[]} and m['version'] in (3,4),m['version']
 print('ok   empty archive keeps backward-compatible version')

 # 4. Any other archive error fails closed: no ZIP prepared, no photos fetched.
 ev("()=>{window.__archiveError={code:'500',message:'timeout'}}")
 r=ev('() => __export()');assert r['manifest'] is None and '封存區讀取失敗' in (r['err'] or r['toast'] or ''),r
 print('ok   archive read failure stops the backup')

 # 5. Malformed / foreign rows rejected.
 for bad in ["{...__row('x1'),pet_id:'other-pet',row_data:{id:'x1',pet_id:'other-pet',owner_id:'%A%'}}","{...__row('x2'),source_table:'pets'}","{...__row('x3'),row_data:{id:'zzz',pet_id:'p1',owner_id:'%A%'}}","{...__row('x4'),restored_at:'2026-10-29',purge_after:'2026-11-01'}"]:
  ev("()=>{window.__archiveError=null;window.__archive=["+bad.replace('%A%',A)+"]}")
  r=ev('() => __export()');assert r['manifest'] is None and '封存區資料格式不正確' in (r['err'] or r['toast'] or ''),(bad,r)
 print('ok   malformed or cross-pet archive rows rejected')

 # 6. Stale snapshot: same record in main table and live archive -> ask to resync.
 ev("()=>{window.__archive=[{...__row('live-log'),record_on:'2026-10-01'}]}")
 r=ev('() => __export()');assert r['manifest'] is None and '重新讀取雲端' in (r['err'] or r['toast'] or ''),r
 print('ok   stale snapshot overlapping archive is refused')

 # 7. Guest restore/inspect refuses a ZIP whose archive would be dropped; tolerates not_installed.
 def guest_zip(manifest):
  return ev("""async(m)=>{const enc=new TextEncoder();const blob=window.PawDaysBackup.zip([{name:'records.json',data:enc.encode(JSON.stringify(m))}]);
   try{inspectGuestArchive(window.PawDaysBackup.readZip(new Uint8Array(await blob.arrayBuffer())));return 'accepted'}catch(e){return String(e.message)}}""",manifest)
 base={'schema':'pawdays-v2-full-backup','created_at':'2026-10-29T00:00:00Z','mode':'guest','tables':{**{t:[] for t in ['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines']},'pets':[{'id':'p1','name':'狗','species':'dog','joined_on':'2025-01-01'}]},'photos':[]}
 out=guest_zip({**base,'version':5,'archive':{'status':'included','rows':[{'source_table':'medication_logs','id':'a1'}]}})
 assert '封存紀錄' in out and '不要刪除' in out,out
 out=guest_zip({**base,'version':4,'archive':{'status':'not_installed','rows':[]}});assert out=='accepted',out
 assert '不一致' in guest_zip({**base,'version':5})
 assert '封存區格式' in guest_zip({**base,'version':4,'archive':{'status':'weird','rows':[]}})
 assert guest_zip({**base,'version':4})=='accepted','older backups without archive still accepted'
 print('ok   guest restore never silently drops archive rows')
 assert not errors,errors
 browser.close()
print('PASS archive backup: cloud ZIP includes/labels record_archive, fails closed, guest restore refuses to drop it')
