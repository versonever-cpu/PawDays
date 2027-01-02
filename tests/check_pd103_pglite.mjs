// PD-103 臨時保姆限時授權：25 案＋反例，隔離 PGlite、全假資料，永不連正式庫。
// 時間只在這裡被替換（pawdays_private.sitter_now），產品函式本身沒有任何測試開關。
// PD103_MUTATE=<name> 會先故意改壞 SQL；此時測試必須失敗（見 tests/test_pd103_mutations.mjs）。
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {db,read,patch,id,clock} from './fixtures/pd103_db.mjs';
const schemaDigest=async()=>JSON.stringify((await db.query(`select 'p' k,schemaname||'.'||tablename||'.'||policyname||coalesce(qual,'')||coalesce(with_check,'') v from pg_policies where tablename not like 'pet_sitter%'
 union all select 'c',table_schema||'.'||table_name||'.'||column_name||data_type from information_schema.columns where table_schema in('public','storage') and table_name not like 'pet_sitter%'
 union all select 'f',p.oid::regprocedure::text||md5(p.prosrc) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in('public','pawdays_private') and p.proname not like '%sitter%' order by 1,2`)).rows);
const before=await schemaDigest();
await db.exec(patch);await db.exec(patch); // 可重複執行
assert.equal(await schemaDigest(),before,'既有資料表、政策、函式完全沒變');
const O1=id(1),CO=id(2),S1=id(3),S2=id(4),O2=id(5),X=id(6),P1=id(1,'1'),P2=id(2,'1'),M1=id(1,'2'),M2=id(2,'2');
await db.exec(`insert into auth.users(id) values('${O1}'),('${CO}'),('${S1}'),('${S2}'),('${O2}'),('${X}');
insert into public.pets(id,owner_id,name,species,joined_on,breed,allergies,care_notes,microchip_no,profile_details) values
('${P1}','${O1}','假狗豆豆','dog','2025-01-01','柴犬','雞肉','一天兩餐','900000000000001','{"emergency":{"chip":"CHIP-SECRET","clinic":"假醫院","clinic_phone":"02-0000-0000","contact_name":"假聯絡人","contact_phone":"0900-000-000"},"memo":"MEMO-SECRET"}'),
('${P2}','${O2}','假貓咪咪','cat','2025-01-01','','','',null,'{}');
insert into public.pet_members(pet_id,owner_id,member_id,display_name) values('${P1}','${O1}','${CO}','共同照顧者');
insert into public.medications(id,pet_id,owner_id,name,dose,instructions,dose_times,reminder_time) values('${M1}','${P1}','${O1}','假藥','一顆','飯後','{08:00,20:00}','08:00'),('${M2}','${P2}','${O2}','別家的藥','','','{08:00}','08:00');
insert into public.diary_entries(pet_id,owner_id,note,occurred_on) values('${P1}','${O1}','DIARY-SECRET','2026-12-01');
insert into public.health_records(pet_id,owner_id,kind,note,occurred_on) values('${P1}','${O1}','visit','VISIT-SECRET','2026-12-01');
insert into public.fund_transactions(pet_id,owner_id,kind,amount_minor,occurred_on,note) values('${P1}','${O1}','expense',50000,'2026-12-01','RECEIPT-SECRET');
insert into public.pet_documents(owner_id,pet_id,id,category,title,mime_type,size_bytes,object_path) values('${O1}','${P1}','${id(9,'3')}','insurance','INSURANCE-SECRET','application/pdf',10,'${O1}/${P1}/${id(9,'3')}.pdf');
insert into storage.objects(bucket_id,name,owner) select b.id,'${O1}/${P1}/a.jpg','${O1}' from storage.buckets b;`);
const as=async(u,sql,params)=>{await db.exec(`reset role;set role ${u?'authenticated':'anon'};select set_config('request.jwt.claim.sub','${u||''}',false);`);try{return await db.query(sql,params)}finally{await db.exec('reset role')}};
const one=async(...a)=>Object.values((await as(...a)).rows[0])[0];
const denied=async(p,why)=>{await assert.rejects(p,e=>{assert.equal(e.code,'42501',why+' → '+e.code+' '+e.message);return true},why)};
const rejected=(p,code,why)=>assert.rejects(p,e=>{assert.equal(e.code,code,why+' → '+e.code+' '+e.message);return true},why);
const count=async(t,w='true')=>(await db.query(`select count(*)::int n from ${t} where ${w}`)).rows[0].n;
const hash=c=>createHash('sha256').update(c).digest('hex');
let seq=100;const op=()=>id(++seq,'4');
const invite=(u,pet,days,starts,code)=>one(u,'select public.pawdays_sitter_invite($1,$2,$3,$4,$5)',[pet,hash(code),days,starts,'owner-iphone']);
const accept=(u,code)=>one(u,'select public.pawdays_sitter_accept($1,$2,$3)',[code,'假保姆','sitter-iphone']);
const card=(u,pet)=>one(u,'select public.pawdays_sitter_card($1)',[pet]);
const check=(u,pet,task,extra={})=>one(u,'select public.pawdays_sitter_check($1,$2,$3,$4,$5,$6,$7,$8)',[pet,extra.op||op(),task,extra.device===undefined?'sitter-iphone':extra.device,extra.med??null,extra.day??null,extra.slot??null,extra.confirm??false]);
const revoke=(u,g)=>one(u,'select public.pawdays_sitter_revoke($1,$2)',[g,'owner-iphone']);
const done=[];const C=async(n,title,fn)=>{await fn();done.push(n);console.log(`PASS PD103-${String(n).padStart(2,'0')} ${title}`)};
const T=s=>`2026-12-${s}+08:00`,START=T('28 09:00:00'),END=T('29 09:00:00');
const codes={a:'a'.repeat(28),b:'b'.repeat(28),c:'c'.repeat(28),d:'d'.repeat(28)};let g1,g14;

await clock(START);
await C(1,'主照顧者建立 1 天授權',async()=>{g1=await invite(O1,P1,1,START,codes.a);assert.equal(new Date(g1.ends_at)-new Date(g1.starts_at),864e5);
 assert.equal((await accept(S1,codes.a)).grant_id,g1.id)});
await C(2,'建立 14 天授權',async()=>{g14=await invite(O1,P1,14,null,codes.b);assert.equal(new Date(g14.ends_at)-new Date(g14.starts_at),14*864e5);await accept(S2,codes.b)});
await C(3,'15 天拒絕',async()=>{const n=await count('public.pet_sitter_grants');await rejected(invite(O1,P1,15,null,codes.c),'22023','15 days');assert.equal(await count('public.pet_sitter_grants'),n)});
await C(4,'0／負數／空值／無限時間拒絕',async()=>{for(const d of [0,-1,null])await rejected(invite(O1,P1,d,null,codes.c),'22023','days '+d);
 for(const s of ['infinity','-infinity',T('28 08:00:00'),'2027-06-01T00:00:00Z'])await rejected(invite(O1,P1,1,s,codes.c),'22023','start '+s);
 await assert.rejects(db.query(`insert into public.pet_sitter_grants(pet_id,owner_id,code_hash,code_expires_at,starts_at,ends_at,created_at) values('${P1}','${O1}','${hash('z')}',now(),'${START}'::timestamptz,'${START}'::timestamptz+interval '15 days',now())`),e=>e.code==='23514')});
await C(5,'開始前 1 秒／1 毫秒讀照護卡拒絕',async()=>{for(const t of ['28 08:59:59','28 08:59:59.999']){await clock(T(t));await denied(card(S1,P1),t);const m=await one(S1,'select public.pawdays_sitter_mine()');assert(m.grants.every(g=>g.state==='upcoming'&&g.pet_name===null))}});
await C(6,'開始那一刻可讀；只有固定欄位',async()=>{await clock(START);const c=await card(S1,P1),txt=JSON.stringify(c);assert.equal(c.pet.name,'假狗豆豆');assert.equal(c.pet.allergies,'雞肉');assert.equal(c.emergency.contact_phone,'0900-000-000');assert.equal(c.medications.length,1);
 assert.deepEqual(Object.keys(c).sort(),['dose_logs','emergency','ends_at','events','grant_id','medications','pet','server_now']);assert.deepEqual(Object.keys(c.pet).sort(),['allergies','birthday','breed','care_notes','id','name','species']);
 assert(!/SECRET|900000000000001|"chip"/.test(txt),txt)});
await C(7,'到期那一刻讀取拒絕（不含終點）；前 1 毫秒可讀',async()=>{await clock(T('29 08:59:59.999'));await card(S1,P1);await clock(END);await denied(card(S1,P1),'end')});
await C(8,'到期後讀取拒絕',async()=>{await clock(T('29 09:00:01'));await denied(card(S1,P1),'after');assert.deepEqual((await one(S1,'select public.pawdays_sitter_mine()')).grants,[])});
await C(9,'到期那一刻與之後勾選拒絕，零寫入',async()=>{const n=await count('public.pet_sitter_events');for(const t of ['29 09:00:00','29 09:00:01']){await clock(T(t));await denied(check(S1,P1,'feed'),t)}assert.equal(await count('public.pet_sitter_events'),n)});
await clock(T('28 12:00:00'));let feedId;
await C(10,'勾選餵食',async()=>{const o=op(),r=await check(S1,P1,'feed',{op:o});assert.equal(r.status,'saved');feedId=r.id;const again=await check(S1,P1,'feed',{op:o});assert(again.replayed&&again.id===r.id,'重送不新增');await rejected(check(S1,P1,'water',{op:o}),'22023','同編號不同內容')});
await C(11,'勾選散步、喝水、廁所',async()=>{for(const k of ['walk','water','toilet'])assert.equal((await check(S1,P1,k)).status,'saved')});
const noWrite=async(u,sql,why)=>{let n=0;try{n=(await as(u,sql)).affectedRows}catch(e){assert.equal(e.code,'42501',why+' '+e.message)}assert.equal(n||0,0,why)};
const noRead=async(u,t)=>{let n=0;try{n=(await as(u,`select * from ${t}`)).rows.length}catch(e){assert.equal(e.code,'42501',t+' '+e.message)}assert.equal(n,0,'不得讀 '+t)};
await C(12,'改毛孩資料拒絕',async()=>{await noWrite(S1,`update public.pets set name='改' where id='${P1}'`,'pets');await denied(check(S1,P1,'edit_profile'),'task');assert.equal(await count('public.pets',`name='假狗豆豆'`),1)});
await C(13,'改用藥資料與紀錄拒絕',async()=>{for(const q of [`update public.medications set dose='改' where id='${M1}'`,`delete from public.medications where id='${M1}'`,`insert into public.medications(pet_id,owner_id,name) values('${P1}','${O1}','x')`,`insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,dose_time,status) values('${P1}','${O1}','${M1}','2026-12-28','08:00','skipped')`,`delete from public.medication_logs`])await noWrite(S1,q,q)});
await C(14,'回報已投藥；重複先提醒、確認後才多記一筆',async()=>{const d={med:M1,day:'2026-12-28',slot:'08:00'};assert.equal((await check(S1,P1,'medication_given',d)).status,'saved');
 const l=(await db.query('select status,recorded_by,owner_id from public.medication_logs')).rows;assert.deepEqual(l,[{status:'taken',recorded_by:S1,owner_id:O1}]);
 const n=await count('public.pet_sitter_events');assert.equal((await check(S1,P1,'medication_given',d)).status,'already_recorded');assert.equal(await count('public.pet_sitter_events'),n);
 assert.equal((await check(S1,P1,'medication_given',{...d,confirm:true})).repeat,true);assert.equal(await count('public.medication_logs'),1);
 await rejected(check(S1,P1,'medication_given',{...d,slot:'09:00'}),'22023','非排定時間');await rejected(check(S1,P1,'medication_given',{...d,day:'2026-12-20'}),'22023','日期太遠');
 await denied(check(S1,P1,'medication_given',{...d,med:M2}),'別家的藥');await rejected(check(S1,P1,'feed',{med:M1}),'22023','餵食不得帶藥')});
await C(15,'OCR 匯入（任何紀錄表的寫入）拒絕',async()=>{for(const q of [`insert into public.health_records(pet_id,owner_id,kind,note,occurred_on) values('${P1}','${O1}','visit','x','2026-12-28')`,`insert into public.media_assets(pet_id,owner_id,object_path,mime_type,size_bytes) values('${P1}','${O1}','${O1}/${P1}/ocr.jpg','image/jpeg',10)`,`insert into storage.objects(bucket_id,name,owner) select id,'${O1}/${P1}/ocr.jpg','${S1}' from storage.buckets`])await denied(as(S1,q),q);await denied(check(S1,P1,'ocr_import'),'task')});
await C(16,'收據、保險、基金、照片拒絕',async()=>{for(const t of ['public.fund_transactions','public.pet_documents','public.media_assets','storage.objects'])await noRead(S1,t)});
await C(17,'匯出：所有毛孩資料表直接讀取皆為 0 列',async()=>{const ts=(await db.query(`select distinct table_name t from information_schema.columns where table_schema='public' and column_name in('pet_id','owner_id') and table_name in (select table_name from information_schema.tables where table_schema='public' and table_type='BASE TABLE')`)).rows.map(r=>r.t);assert(ts.length>=12,ts.join());for(const t of ts)await noRead(S1,'public.'+t);await noRead(S1,'public.pets')});
await C(18,'邀請、撤銷、自行延長拒絕',async()=>{await denied(invite(S1,P1,1,null,codes.c),'invite');await denied(revoke(S1,g14.id),'revoke other');await denied(revoke(S1,g1.id),'revoke self');await noWrite(S1,`update public.pet_sitter_grants set ends_at=ends_at+interval '1 day'`,'extend');await denied(as(S1,`insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values('${P1}','${O1}','${hash('q')}',now()+interval '1 day')`),'家人邀請');await denied(invite(CO,P1,1,null,codes.c),'家人不能建立');await denied(revoke(CO,g1.id),'家人不能撤銷')});
await C(19,'移交、刪除拒絕',async()=>{await assert.rejects(as(S1,`select public.pawdays_transfer_pet('${P1}','${CO}')`));await noWrite(S1,`delete from public.pets where id='${P1}'`,'delete');assert.equal(await count('public.pets',`owner_id='${O1}'`),1)});
await C(20,'訂閱操作拒絕',async()=>{await denied(check(S1,P1,'subscription'),'task');
 /* 方案資料表在 v45；PD-103 沒有任何函式碰訂閱 */const src=(await db.query(`select string_agg(prosrc,' ') s from pg_proc where proname like 'pawdays_sitter%'`)).rows[0].s;assert(!/subscription|entitlement/i.test(src))});
await C(21,'別家毛孩的照護卡與勾選拒絕',async()=>{await denied(card(S1,P2),'card');await denied(check(S1,P2,'feed'),'check');await denied(card(S1,id(77,'1')),'不存在的毛孩回同樣錯誤')});
await C(22,'撤銷後立刻拒絕讀寫',async()=>{await clock(T('28 10:00:00'));await card(S2,P1);await revoke(O1,g14.id);await denied(card(S2,P1),'card');await denied(check(S2,P1,'feed'),'check');const a=await revoke(O1,g14.id);assert(a,'重複撤銷不出錯');assert.equal(await count('public.pet_sitter_events',`grant_id='${g14.id}' and kind='grant_revoked'`),1)});
await C(23,'沒有授權的人、未登入者拒絕',async()=>{for(const u of [X,O2])await denied(card(u,P1),'card');await denied(check(X,P1,'feed'),'check');await denied(card(null,P1),'anon');await denied(check(null,P1,'feed'),'anon check');for(const c of ['short','n'.repeat(28)])await rejected(accept(X,c),'22023','bad code');await rejected(accept(X,codes.a),'22023','邀請碼只能用一次')});
await C(24,'勾選留下只能新增的稽核：角色＋時間＋裝置',async()=>{const e=(await db.query(`select * from public.pet_sitter_events where id=${feedId}`)).rows[0];assert.equal(e.actor_role,'temporary_sitter');assert.equal(e.actor_id,S1);assert.equal(e.device,'sitter-iphone');assert.equal(+new Date(e.created_at),+new Date(T('28 12:00:00')));
 for(const q of [`update public.pet_sitter_events set device='x' where id=${feedId}`,`delete from public.pet_sitter_events where id=${feedId}`]){await assert.rejects(db.query(q),e=>e.code==='23514','連資料庫管理者直接改也擋');for(const u of [O1,S1,CO])await noWrite(u,q,q)}
 await noWrite(S1,`insert into public.pet_sitter_events(pet_id,grant_id,op_id,actor_role,kind,device,created_at) values('${P1}','${g1.id}','${op()}','owner','feed','x',now())`,'forge');
 for(const d of ['',' ',null,'x'.repeat(81)])await rejected(check(S1,P1,'feed',{device:d}),'22023','裝置必填');
 assert((await as(O1,'select * from public.pet_sitter_events')).rows.length>=6,'主照顧者看得到');await noRead(S1,'public.pet_sitter_events');await noRead(CO,'public.pet_sitter_events');await denied(as(O1,'select code_hash from public.pet_sitter_grants'),'雜湊不外流')});
await C(25,'到期後 1 秒讀寫都拒絕（清快取由 UI 測試驗）',async()=>{await clock(T('29 09:00:01'));await denied(card(S1,P1),'card');await denied(check(S1,P1,'feed'),'check')});
assert.deepEqual(done,Array.from({length:25},(_,i)=>i+1));

// ---- 追加反例 ----
await clock(T('28 12:00:00'));
// 48 小時邀請碼；開始前撤銷；自己／家人不能當保姆
let g=await invite(O1,P1,14,null,codes.c);await rejected(accept(O1,codes.c),'22023','own pet');await rejected(accept(CO,codes.c),'22023','already family');
await clock('2026-12-30T12:00:00+08:00');await rejected(accept(X,codes.c),'22023','48h');await clock('2026-12-30T11:59:59.999+08:00');await accept(X,codes.c);await card(X,P1);
// 移交：保姆授權自動撤銷；新主照顧者看得到稽核
await db.exec(`delete from public.pet_documents where pet_id='${P1}'`);await as(O1,`select public.pawdays_transfer_pet('${P1}','${CO}')`);assert.equal(await count('public.pets',`owner_id='${CO}'`),1);
await denied(card(X,P1),'移交後');assert.equal(await count('public.pet_sitter_events',`grant_id='${g.id}' and actor_role='system'`),1);
// 毛孩刪除：授權與稽核連帶刪除，沒有孤兒
await db.exec(`delete from public.pets where id='${P1}'`);assert.equal(await count('public.pet_sitter_grants'),0);assert.equal(await count('public.pet_sitter_events'),0);
// v45 唯讀封存的毛孩：保姆也不能寫
await clock(T('28 12:00:00'));await invite(O2,P2,1,null,codes.d);await accept(S1,codes.d);await check(S1,P2,'feed');await db.exec(`update public.pets set archived_at=now() where id='${P2}'`);await denied(check(S1,P2,'feed'),'封存');await db.exec(`update public.pets set archived_at=null where id='${P2}'`);
// 停用的藥不能回報；每隻毛孩最多 5 個有效授權
await db.exec(`update public.medications set active=false where id='${M2}'`);await denied(check(S1,P2,'medication_given',{med:M2,day:'2026-12-28',slot:'08:00'}),'停用藥');
for(let i=0;i<4;i++)await invite(O2,P2,1,null,String(i).repeat(28));await rejected(invite(O2,P2,1,null,'9'.repeat(28)),'22023','limit');
// 真實時鐘：產品函式內沒有其他時間來源
assert(!/\bnow\(\)|current_timestamp|localtimestamp/.test(patch.replace(/--.*$/gm,'')),'只能用 sitter_now');
// 回滾後完全復原，且可以再套用
await db.exec(read('supabase/checks/pd103-temporary-sitter-rollback.sql'));assert.equal(await schemaDigest(),before);assert.equal((await db.query(`select count(*)::int n from pg_proc where proname like '%sitter%'`)).rows[0].n,0);await db.exec(patch);
console.log('PASS PD-103 資料庫層 25/25＋移交、刪除、邀請碼、上限、回滾（隔離 PGlite；正式庫未動）');
