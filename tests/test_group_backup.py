"""PD-24-01 + PD-20-04: guest full ZIP carries pet groups (v6) and restores them together with records.
Old v1–v5 backups keep working; damaged/forged group data is rejected with nothing written; group write
failure rolls the whole restore back; batch ledger is never exported. Fake local data only."""
from pathlib import Path
import os,shutil,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SETUP="""()=>{window.PAWDAYS_CONFIG={};window.__store={};window.__failKey=null;Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>{if(window.__failKey===k)throw Error('quota');window.__store[k]=String(v)},removeItem:k=>delete window.__store[k]}})}"""
HELPERS="""
window.__seed=()=>{discardPreparedBackup?.();meta.mode='guest';meta.user=null;meta.state=fresh();
 meta.state.pets.push({id:'p1',name:'大橘',species:'cat',joined_on:'2024-01-01'},{id:'p2',name:'小黑',species:'cat',joined_on:'2024-01-01'});
 meta.state.diary_entries.push({id:'d1',pet_id:'p1',occurred_on:'2026-10-01',mood:'happy',note:'一起'},{id:'d2',pet_id:'p2',occurred_on:'2026-10-01',mood:'happy',note:'一起'});
 meta.currentPet='p1';saveGuest();render()};
window.__export=async()=>{let err=null;try{await exportPhotosAndRecords()}catch(e){err=String(e.message||e)}
 const pb=meta.preparedBackup;if(!pb)return {err};const files=window.PawDaysBackup.readZip(new Uint8Array(await pb.file.arrayBuffer()));
 return {err,manifest:JSON.parse(new TextDecoder().decode(files.get('records.json')))}};
window.__empty=()=>{discardPreparedBackup?.();close();meta.state=fresh();meta.currentPet=null;for(const k of Object.keys(__store))delete __store[k];render()};
window.__zipFile=(manifest)=>new File([window.PawDaysBackup.zip([{name:'records.json',data:new TextEncoder().encode(JSON.stringify(manifest))}])],'pawdays-full-test.zip',{type:'application/zip'});
window.__restore=async(manifest)=>{let err=null;try{await restoreGuestArchive(__zipFile(manifest))}catch(e){err=String(e.message||e)}
 return {err,pets:meta.state.pets.map(p=>p.id),diary:meta.state.diary_entries.length,groups:readPetGroups().groups,raw:__store[PET_GROUP_KEY]??null,stored:__store[STORE_KEY]??null}};
window.__verify=async(manifest)=>{let err=null;try{await readGuestBackupFile(__zipFile(manifest))}catch(e){err=String(e.message||e)}return err};
0;"""
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate(SETUP);p.add_script_tag(content=(ROOT/'backup.js').read_text());p.add_script_tag(content=(ROOT/'app.js').read_text()+HELPERS)
    ev=p.evaluate
    # No groups -> unchanged old format (v3), no groups key.
    ev("()=>__seed()");r=ev("()=>__export()")
    assert r['err'] is None and r['manifest']['version']==3 and 'groups' not in r['manifest'],r
    plain=r['manifest']
    print('ok   without groups the ZIP stays at the previous version (old apps can still read it)')
    ev("()=>{__seed();savePetGroups({groups:[{id:'g1',name:'家裡的貓',members:['p1','p2']},{id:'g0',name:'空群組',members:['p1']}],batches:['b-old']})}")
    r=ev("()=>__export()");m=r['manifest']
    assert r['err'] is None and m['version']==6 and m['groups']==[{'id':'g1','name':'家裡的貓','members':['p1','p2']}],r
    assert 'b-old' not in json.dumps(m,ensure_ascii=False) and 'batches' not in json.dumps(m)
    print('ok   groups exported as v6; under-filled group and batch ledger are not exported')
    # Round trip into an empty guest.
    ev("()=>__empty()");r=ev("(m)=>__restore(m)",m)
    assert r['err'] is None and r['pets']==['p1','p2'] and r['diary']==2 and r['groups']==[{'id':'g1','name':'家裡的貓','members':['p1','p2']}],r
    assert json.loads(r['raw'])['batches']==[]
    print('ok   v6 restores records and groups together into an empty guest')
    # Old backup (no groups) restores fine and leaves no stale group key behind.
    ev("()=>{__empty();__store[PET_GROUP_KEY]=JSON.stringify({version:1,groups:[{id:'orphan',name:'舊',members:['gone1','gone2']}],batches:[]})}")
    r=ev("(m)=>__restore(m)",plain);assert r['err'] is None and r['groups']==[] and r['raw'] is None,r
    for v in [1,2,4]:
        old=dict(plain,version=v);ev("()=>__empty()");r=ev("(m)=>__restore(m)",old)
        assert r['err'] is None and r['pets']==['p1','p2'],(v,r)
    print('ok   v1/v2/v3/v4 backups without groups still restore; orphan group key cleared')
    bad={
     'v6 without groups':dict(m,groups=None) if False else {k:v for k,v in m.items() if k!='groups'},
     'groups in a v5 file':dict(m,version=5),
     'groups in a v4 file':dict(m,version=4),
     'member not in backup':dict(m,groups=[{'id':'g1','name':'家裡的貓','members':['p1','p9']}]),
     'single member':dict(m,groups=[{'id':'g1','name':'家裡的貓','members':['p1']}]),
     'duplicate member':dict(m,groups=[{'id':'g1','name':'家裡的貓','members':['p1','p1']}]),
     'duplicate name':dict(m,groups=[{'id':'g1','name':'家','members':['p1','p2']},{'id':'g2','name':'家','members':['p1','p2']}]),
     'duplicate id':dict(m,groups=[{'id':'g1','name':'甲','members':['p1','p2']},{'id':'g1','name':'乙','members':['p1','p2']}]),
     'empty list':dict(m,groups=[]),
     'not a list':dict(m,groups={'g1':1}),
     'too many groups':dict(m,groups=[{'id':'g%d'%i,'name':'群%d'%i,'members':['p1','p2']} for i in range(21)]),
     'name too long':dict(m,groups=[{'id':'g1','name':'貓'*41,'members':['p1','p2']}]),
     'blank name':dict(m,groups=[{'id':'g1','name':'  ','members':['p1','p2']}]),
     'padded name':dict(m,groups=[{'id':'g1','name':' 家 ','members':['p1','p2']}]),
     'unsafe id':dict(m,groups=[{'id':'../x','name':'家','members':['p1','p2']}]),
     'extra field (owner smuggling)':dict(m,groups=[{'id':'g1','name':'家','members':['p1','p2'],'owner_id':'u1'}]),
     'batch ledger smuggled':dict(m,groups=[{'id':'g1','name':'家','members':['p1','p2'],'batches':['x']}]),
     'non-string member':dict(m,groups=[{'id':'g1','name':'家','members':['p1',2]}]),
    }
    for name,man in bad.items():
        ev("()=>__empty()");r=ev("(m)=>__restore(m)",man)
        assert r['err'] and r['pets']==[] and r['diary']==0 and r['raw'] is None and r['stored'] is None,(name,r)
        assert ev("(m)=>__verify(m)",man),name
    print('ok   %d forged/damaged group variants rejected by restore and by the check-only flow; nothing written'%len(bad))
    # Group key write fails after records were written -> whole restore rolled back.
    ev("()=>{__empty();window.__failKey=PET_GROUP_KEY}");r=ev("(m)=>__restore(m)",m);ev("()=>{window.__failKey=null}")
    assert r['err'] and '整份備份未還原' in r['err'] and r['pets']==[] and r['stored'] is None and r['raw'] is None,r
    r=ev("(m)=>__restore(m)",m);assert r['err'] is None and len(r['groups'])==1,r
    print('ok   group write failure rolls back the records too; retry afterwards succeeds')
    # Restore refuses a non-empty guest (existing protection unchanged).
    r=ev("(m)=>__restore(m)",m);assert r['err'] and '空白' in r['err'],r
    print('ok   restore still refuses to overwrite existing local records')
    # Check-only flow reports the group count.
    ev("()=>{__empty();openModal('verifyBackup')}")
    ev("async(m)=>{const f=document.querySelector('form[data-form=verifyBackup]');const dt=new DataTransfer();dt.items.add(__zipFile(m));f.querySelector('input[type=file]').files=dt.files;f.querySelector('button[type=submit],button:not([type])').click()}",m)
    p.wait_for_timeout(400);txt=p.locator('.modal').inner_text();assert '寵物群組：1 個' in txt,txt
    print('ok   backup check shows the group count without restoring')
    assert not errors,errors
    b.close()
print('PASS group backup')
