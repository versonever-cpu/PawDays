/* PD-24-01 pet-group rules. Fake ids only. No database and no family-sharing API. */
const fs=require('node:fs');
const path=require('node:path');
const PG=require('../features/pet-groups.js');
const source=fs.readFileSync(path.join(__dirname,'../features/pet-groups.js'),'utf8');
const pets=['p1','p2','p3'];
function fail(message){console.error(message);process.exit(1)}
if(PG.GUEST_KEY!=='pawdays-pet-groups-v1:guest')fail('guest storage key changed');
if(PG.separateFromFamily!==true)fail('groups must stay separate from family sharing');
for(const word of ['pet_members','pet_invites','caregiver','familyInvite','pawdays_accept_invite'])if(source.includes(word))fail('family-sharing term leaked into pet groups: '+word);
if(PG.LOCALES.join()!=='zh-TW,zh-CN,yue,en,ja,ko')fail('six-locale skeleton missing');
for(const locale of PG.LOCALES)for(const key of ['filter.label','filter.all','filter.empty','filter.note','search.group','search.outside'])if(!PG.text(locale,key)||PG.text(locale,key)===key)fail(locale+' missing '+key);
if(PG.text('zz','filter.all')!==PG.text('zh-TW','filter.all'))fail('unknown locale should use Traditional Chinese');

const live=PG.readLive({version:1,groups:[
 {id:'g1',name:'  家裡的貓  ',members:['p2','p1','p1','gone']},
 {id:'g2',name:'',members:['p1','p2']},
 {id:'g3',name:'狗',members:['p3']}
],batches:['b1',2,'b2']},pets);
if(live.groups.length!==2||live.groups[0].name!=='家裡的貓'||live.groups[0].members.join()!=='p2,p1')fail('live read did not trim, drop unknown pets, or skip a blank name: '+JSON.stringify(live));
if(live.groups[0].members.includes('gone'))fail('unknown pet stayed in the group');
if(live.batches.join()!=='b1,b2')fail('batch ledger was not cleaned');
const capped=PG.readLive({groups:Array.from({length:25},(_,i)=>({id:'g'+i,name:'群'+i,members:['p1','p2']}))},pets);
if(capped.groups.length!==20)fail('group cap is not 20');
const many=PG.readLive({groups:[{id:'g',name:'多',members:Array.from({length:12},(_,i)=>'p'+i)}]},Array.from({length:12},(_,i)=>'p'+i));
if(many.groups[0].members.length!==10)fail('member cap is not 10');

const set=new Set(pets);
const ok=PG.validateBackup([{id:'g1',name:'家裡的貓',members:['p1','p2']}],set);
if(ok[0].members.join()!=='p1,p2')fail('backup members were reordered');
const bad=[
 null,[],[{id:'g',name:'家',members:['p1']}],
 [{id:'g',name:'家',members:['p1','p1']}],
 [{id:'../x',name:'家',members:['p1','p2']}],
 [{id:'g',name:' 家 ',members:['p1','p2']}],
 [{id:'g',name:'家',members:['p1','p9']}],
 [{id:'g',name:'家',members:['p1','p2'],owner_id:'u1'}]
];
for(const raw of bad){let threw=false;try{PG.validateBackup(raw,set)}catch(e){threw=true;if(!e.message.startsWith('備份的寵物群組'))fail('unexpected message '+e.message)}if(!threw)fail('accepted bad backup '+JSON.stringify(raw))}

const petsObj=[{id:'p1',name:'大橘'},{id:'p2',name:'小黑'},{id:'p3',name:'阿白'}];
const filtered=PG.filterPets(petsObj,live.groups,'g1').map(p=>p.id);
if(filtered.join()!=='p1,p2')fail('filter should keep the pet-list order, got '+filtered);
if(PG.filterPets(petsObj,live.groups,'').length!==3)fail('empty filter should show every pet');
if(PG.filterPets(petsObj,live.groups,'missing').length!==3)fail('unknown group should not hide pets');
console.log('PASS pet group contract');
