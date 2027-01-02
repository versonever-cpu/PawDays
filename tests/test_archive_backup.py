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
 window.__rpc='missing';window.__retentionEnabled=false;window.__snapTables=null;window.__snapOwner=null;
 const q=(table)=>{const st={orders:[]};const api={select:()=>api,eq:()=>api,order:(col)=>{st.orders.push(col);return api},limit:async()=>(table==='completed_record_retention'?{data:window.__retentionEnabled?[{pet_id:'p1'}]:[],error:null}:{data:[],error:null}),
  range:async(a,b)=>{ if(table!=='record_archive')return {data:[],error:null};
   window.__archiveCalls.push({orders:[...st.orders],a,b});
   if(window.__archiveError)return {data:null,error:window.__archiveError};
   return {data:window.__archive.slice(a,b+1),error:null}}};return api};
 const rpc=async(name)=>{
  if(name!=='pawdays_backup_snapshot')return {data:null,error:{message:'unexpected rpc'}};
  if(window.__rpc==='missing')return {data:null,error:{code:'PGRST202',message:'Could not find the function'}};
  if(window.__rpc==='too_large')return {data:null,error:{code:'54000',message:'SNAPSHOT_TOO_LARGE'}};
  const tables=window.__snapTables||Object.fromEntries(TABLES.map(t=>[t,meta.state[t]]));
  return {data:{format:'pawdays-backup-snapshot',version:1,owner_id:window.__snapOwner||meta.user.id,pet_id:null,taken_at:'2026-10-30T00:00:00Z',tables,missing_tables:[],archive:{status:'included',rows:window.__archive},counts:{},bytes:1},error:null}};
 getClient=async()=>({from:q,rpc,storage:{from:()=>({download:async()=>({data:null,error:{message:'no photos expected'}})})}});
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
 ev("()=>{window.__rpc='snapshot';window.__snapTables={...Object.fromEntries(['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'].map(t=>[t,[]])),pets:[{id:'p1',owner_id:'%A%',name:'雲端狗',species:'dog',joined_on:'2025-01-01'}],medication_logs:[{id:'live-log',owner_id:'%A%',pet_id:'p1',medication_id:'m1',dose_on:'2026-10-01',status:'taken'}],diary_entries:[{id:'only-in-snapshot',owner_id:'%A%',pet_id:'p1',occurred_on:'2026-10-30',mood:'happy',note:'快照才有'}]}}".replace('%A%',A))
 r=ev('() => __export()')
 assert r['err'] is None and r['manifest'],r
 m=r['manifest']
 assert [d['id'] for d in m['tables']['diary_entries']]==['only-in-snapshot'],'main tables must come from the consistent snapshot, not stale meta.state'
 assert ev('__archiveCalls')==[],'snapshot path must not page the archive separately'
 assert m['version']==5 and m['archive']['status']=='included' and len(m['archive']['rows'])==520,(m['version'],m.get('archive',{}).get('status'))
 assert m['archive']['rows'][1]['purge_after'] and m['archive']['rows'][0]['restored_at'],'purge/restore markers kept'
 assert '520' in r['note'],r['note']
 assert m['tables']['medication_logs'][0]['id']=='live-log'
 print('ok   consistent snapshot: main tables + 520 archive rows from one server read (v5)')

 # 1b. Snapshot errors and owner mismatch fail closed.
 ev("()=>{window.__rpc='too_large'}");r=ev('() => __export()')
 assert r['manifest'] is None and '2 MB' in (r['err'] or r['toast'] or ''),r
 ev("()=>{window.__rpc='snapshot';window.__snapOwner='someone-else'}");r=ev('() => __export()')
 assert r['manifest'] is None and '快照格式不正確' in (r['err'] or r['toast'] or ''),r
 ev("()=>{window.__snapOwner=null;window.__snapTables={...window.__snapTables,walk_sessions:[{id:'w-x',owner_id:'intruder',pet_id:'p1'}]}}");r=ev('() => __export()')
 assert r['manifest'] is None and '快照資料不正確' in (r['err'] or r['toast'] or ''),r
 print('ok   snapshot size error, owner mismatch and foreign rows stop the backup')

 # 1c. Server without the snapshot function: archive rows present -> refuse rather than risk gaps.
 ev("()=>{window.__rpc='missing';window.__snapTables=null;window.__archiveCalls=[]}");r=ev('() => __export()')
 assert r['manifest'] is None and '尚未提供一致備份功能' in (r['err'] or r['toast'] or ''),r
 print('ok   legacy fallback refuses when archive rows exist')

 # 2. v29 not installed: explicit label, old manifest version.
 ev("()=>{window.__archiveCalls=[];window.__archive=[];window.__archiveError={code:'PGRST205',message:'relation not found'}}")
 r=ev('() => __export()');m=r['manifest']
 assert r['err'] is None and m['archive']=={'status':'not_installed','rows':[]} and m['version'] in (3,4),r
 assert '尚未啟用' in r['note'];print('ok   archive table missing is labelled, not silently ignored')

 # 3. Installed but empty: status included, version unchanged.
 ev("()=>{window.__archiveError=null;window.__archive=[]}")
 r=ev('() => __export()');m=r['manifest'];assert m['archive']=={'status':'included','rows':[]} and m['version'] in (3,4),m['version']
 print('ok   empty archive keeps backward-compatible version (legacy fallback allowed: nothing can move)')
 ev("()=>{window.__retentionEnabled=true}");r=ev('() => __export()')
 assert r['manifest'] is None and '尚未提供一致備份功能' in (r['err'] or r['toast'] or ''),r
 ev("()=>{window.__retentionEnabled=false}")
 print('ok   legacy fallback refuses once any pet has retention enabled')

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
 r=ev('() => __export()');assert r['manifest'] is None and any(x in (r['err'] or r['toast'] or '') for x in ('重新讀取雲端','尚未提供一致備份功能')),r
 print('ok   stale main data overlapping archive is refused')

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
