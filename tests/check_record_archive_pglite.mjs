// v29: execute the approval-required record archive SQL ONLY in isolated Postgres/WASM (PGlite).
// Never point this at production.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url),db=new PGlite();
const read=p=>readFileSync(new URL(p,root),'utf8');
await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
-- Mirror Supabase: new public tables are granted ALL to anon/authenticated by default.
alter default privileges in schema public grant all on tables to anon, authenticated;`);
await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
for(const p of ['v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','v25-features-approval-required','frequency-and-care-reversal'])await db.exec(read(`supabase/patches/${p}.sql`));

const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b';
const P='10000000-0000-0000-0000-000000000001',PB='20000000-0000-0000-0000-000000000001',M='50000000-0000-0000-0000-000000000001';
const L1='60000000-0000-0000-0000-000000000001',L2='60000000-0000-0000-0000-000000000002',LS='60000000-0000-0000-0000-000000000003',LR='60000000-0000-0000-0000-000000000004';
const HC='70000000-0000-0000-0000-000000000001',HP='70000000-0000-0000-0000-000000000002',HW='70000000-0000-0000-0000-000000000003',HV='70000000-0000-0000-0000-000000000004',HR='70000000-0000-0000-0000-000000000005',HC2='70000000-0000-0000-0000-000000000006',HC3='70000000-0000-0000-0000-000000000007';
await db.exec(`insert into auth.users values('${A}'),('${B}');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','測試狗','dog','2020-01-01'),('${PB}','${B}','別人的狗','dog','2020-01-01');
insert into public.medications(id,pet_id,owner_id,name) values('${M}','${P}','${A}','測試藥');
insert into public.medication_logs(id,pet_id,owner_id,medication_id,dose_on,status,dose_time) values
 ('${L1}','${P}','${A}','${M}','2025-01-01','taken','08:00'),('${L2}','${P}','${A}','${M}','2025-01-02','taken','08:00'),
 ('${LS}','${P}','${A}','${M}','2025-01-03','skipped','08:00'),('${LR}','${P}','${A}','${M}',current_date,'taken','08:00');
insert into public.health_records(id,pet_id,owner_id,kind,occurred_on,note) values
 ('${HC}','${P}','${A}','other','2025-02-01','例行照護｜洗澡'),('${HP}','${P}','${A}','other','2025-02-02','例行照護｜梳毛'),
 ('${HW}','${P}','${A}','weight','2025-02-03','體重'),('${HR}','${P}','${A}','other',current_date,'例行照護｜洗澡');
insert into public.health_records(id,pet_id,owner_id,kind,occurred_on,note,clinic_name) values('${HV}','${P}','${A}','other','2025-02-04','例行照護｜看診','某診所');
insert into public.care_routines(pet_id,owner_id,kind,title,repeat_unit,repeat_every,next_due_on,completion_log) values
 ('${P}','${A}','brush','梳毛','day',1,current_date,jsonb_build_object('version',1,'period_on','2025-02-02','previous','{}'::jsonb,'entries',jsonb_build_array(jsonb_build_object('record',jsonb_build_object('id','${HP}')))));`);

const one=async(sql,params)=>(await db.query(sql,params)).rows[0];
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const fails=async fn=>{try{await fn();return false}catch{return true}};
const as=async u=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const su=()=>db.exec('reset role');
const snapshot=async()=>JSON.stringify((await db.query(`select (select jsonb_agg(to_jsonb(h) order by id) from public.health_records h) h,(select jsonb_agg(to_jsonb(l) order by id) from public.medication_logs l) l`)).rows);
const before=await snapshot();
const oldPolicies=JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);

const patch=read('supabase/patches/v29-record-archive-approval-required.sql');
await db.exec(patch);await db.exec(patch);
check('patch is re-runnable and leaves existing rows unchanged',await snapshot()===before);
check('existing policies unchanged',JSON.stringify((await db.query("select * from pg_policies where tablename not in ('completed_record_retention','record_archive') order by schemaname,tablename,policyname")).rows)===oldPolicies);
for(const t of ['completed_record_retention','record_archive']){
 check(`${t}: RLS enabled`,(await one(`select relrowsecurity r from pg_class where oid='public.${t}'::regclass`)).r);
 check(`${t}: four owner policies`,(await one(`select count(*)::int n from pg_policies where tablename='${t}'`)).n===4);
 check(`${t}: anon has no privileges`,!(await one(`select has_table_privilege('anon','public.${t}','select,insert,update,delete') p`)).p);
}
const fns=['pawdays_retention_candidates(uuid,date,text[])','pawdays_retention_assert_pet(uuid)','pawdays_retention_preview(uuid,integer,text[],text)','pawdays_save_retention(uuid,integer,boolean,text,integer,integer,text[],text,text,uuid,boolean)','pawdays_run_retention(uuid,integer,uuid)','pawdays_restore_archived(uuid,jsonb)'];
for(const f of fns){
 check(`${f.split('(')[0]}: anon cannot execute`,!(await one(`select has_function_privilege('anon','public.${f}','execute') p`)).p);
 check(`${f.split('(')[0]}: security invoker`,!(await one(`select prosecdef d from pg_proc where oid='public.${f}'::regprocedure`)).d);
}
check('old review-only draft is removed from the repo',await fails(async()=>read('supabase/patches/completed-retention-review-only.sql')));

await as(A);
const zone='Asia/Taipei';
const preview=async(days=180,kinds=['medication','care'],z=zone,pet=P)=>(await one('select public.pawdays_retention_preview($1,$2,$3,$4) j',[pet,days,kinds,z])).j;
const save=async o=>(await one('select public.pawdays_save_retention($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11) j',[o.pet??P,o.rev,o.enabled,o.strategy??'archive',o.days??180,o.grace??30,o.kinds??['medication','care'],o.zone??zone,o.fp??null,o.cid,o.ack??false])).j;
const run=async(rev,rid,pet=P)=>(await one('select public.pawdays_run_retention($1,$2,$3) j',[pet,rev,rid])).j;
const restore=async(items,pet=P)=>(await one('select public.pawdays_restore_archived($1,$2::jsonb) j',[pet,JSON.stringify(items)])).j;
const count=async(t,id)=>(await one(`select count(*)::int n from public.${t} where id='${id}'`)).n;

const pv=await preview();
check('preview selects only old taken logs and unprotected plain care records',pv.medication===2&&pv.care===1&&pv.count===3);
check('preview reports care record still referenced by undo log as protected',pv.protected===1);
check('preview changed nothing',(await su(),await snapshot())===before);await as(A);
check('29 days rejected',await fails(()=>preview(29)));
check('unknown kind rejected',await fails(()=>preview(180,['weight'])));
check('duplicate kinds rejected',await fails(()=>preview(180,['care','care'])));
check('invalid timezone rejected',await fails(()=>preview(180,['care'],'Not/AZone')));
check('direct insert cannot enable without confirmation timestamp',await fails(()=>db.exec(`insert into public.completed_record_retention(pet_id,enabled) values('${P}',true)`)));
check('default keep_days is 180 and grace is 30',await (async()=>{await su();const d=(await db.query(`select column_name,column_default from information_schema.columns where table_name='completed_record_retention' and column_name in ('keep_days','purge_grace_days','enabled')`)).rows;await as(A);return d.find(r=>r.column_name==='keep_days').column_default==='180'&&d.find(r=>r.column_name==='purge_grace_days').column_default==='30'&&d.find(r=>r.column_name==='enabled').column_default==='false'})());

const C1='80000000-0000-0000-0000-000000000001';
check('enable without acknowledgement rejected',await fails(()=>save({rev:0,enabled:true,fp:pv.fingerprint,cid:C1})));
check('enable with stale fingerprint rejected',await fails(()=>save({rev:0,enabled:true,fp:'stale',cid:C1,ack:true})));
const s1=await save({rev:0,enabled:true,fp:pv.fingerprint,cid:C1,ack:true});
check('confirmed save enables policy at revision 1',s1.enabled===true&&s1.revision===1&&s1.keep_days===180);
check('lost-response retry with same confirmation returns same row',(await save({rev:0,enabled:true,fp:pv.fingerprint,cid:C1,ack:true})).revision===1);
check('same confirmation with changed payload rejected',await fails(()=>save({rev:0,enabled:true,days:365,fp:pv.fingerprint,cid:C1,ack:true})));
check('stale revision rejected',await fails(()=>save({rev:0,enabled:false,cid:'80000000-0000-0000-0000-000000000009'})));

await as(B);
check('other account cannot preview',await fails(()=>preview()));
check('other account cannot run',await fails(()=>run(1,'90000000-0000-0000-0000-0000000000b1')));
check('other account cannot see settings',(await one('select count(*)::int n from public.completed_record_retention')).n===0);
await as(A);

const R1='90000000-0000-0000-0000-000000000001';
check('run with stale revision rejected',await fails(()=>run(9,R1)));
const r1=await run(1,R1);
check('run archives three records and reports no remainder',r1.archived===3&&r1.has_more===false&&r1.replayed===false);
check('archived rows leave the main tables',(await count('medication_logs',L1))+(await count('medication_logs',L2))+(await count('health_records',HC))===0);
check('skipped, recent, protected, weight and clinic records untouched',(await count('medication_logs',LS))+(await count('medication_logs',LR))+(await count('health_records',HP))+(await count('health_records',HW))+(await count('health_records',HV))+(await count('health_records',HR))===6);
check('archive strategy sets no purge date',(await one(`select count(*)::int n from public.record_archive where purge_after is not null`)).n===0);
const r1b=await run(1,R1);
check('retry with same run id replays without archiving again',r1b.replayed===true&&r1b.archived===3&&(await one('select count(*)::int n from public.record_archive')).n===3);
check('second run finds nothing',(await run(1,'90000000-0000-0000-0000-000000000002')).archived===0);

await as(B);
check('other account sees no archive rows',(await one('select count(*)::int n from public.record_archive')).n===0);
check('other account cannot restore',await fails(()=>restore([{table:'medication_logs',id:L1}])));
check('other account cannot forge archive row for foreign pet',await fails(()=>db.exec(`insert into public.record_archive(source_table,id,pet_id,owner_id,record_on,row_data,run_id) values('health_records',gen_random_uuid(),'${P}','${A}','2025-01-01','{}','${R1}')`)));
await as(A);

const archivedL1=(await one(`select row_data from public.record_archive where id='${L1}'`)).row_data;
const rs=await restore([{table:'medication_logs',id:L1}]);
check('restore returns record to main table',rs.items[0].status==='restored'&&(await count('medication_logs',L1))===1);
check('restored row is byte-identical to archived snapshot',JSON.stringify((await one(`select to_jsonb(l) j from public.medication_logs l where id='${L1}'`)).j)===JSON.stringify(archivedL1));
check('archive keeps only identity tombstone after restore',Object.keys((await one(`select row_data from public.record_archive where id='${L1}'`)).row_data).sort().join()==='id,owner_id,pet_id');
check('repeat restore is idempotent',(await restore([{table:'medication_logs',id:L1}])).items[0].status==='already_restored');
check('restored old record is not re-archived by next run',(await run(1,'90000000-0000-0000-0000-000000000003')).archived===0&&(await count('medication_logs',L1))===1);
await db.exec(`insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,status,dose_time) values('${P}','${A}','${M}','2025-01-02','taken','08:00')`);
const rc=await restore([{table:'medication_logs',id:L2},{table:'health_records',id:HC}]);
check('slot conflict reported per item without aborting the batch',rc.items[0].status==='conflict'&&rc.items[1].status==='restored');
check('conflicting archive row stays intact',(await one(`select restored_at is null and row_data->>'status'='taken' ok from public.record_archive where id='${L2}'`)).ok);
check('unknown id reported missing',(await restore([{table:'health_records',id:'70000000-0000-0000-0000-0000000000ff'}])).items[0].status==='missing');
check('malformed restore list rejected',await fails(()=>restore([{table:'pets',id:P}]))&&await fails(()=>restore([])));

// Delete strategy: archive first, purge only after grace, cancellable by switching back.
await su();await db.exec(`insert into public.health_records(id,pet_id,owner_id,kind,occurred_on,note) values('${HC2}','${P}','${A}','other','2025-03-01','例行照護｜剪指甲'),('${HC3}','${P}','${A}','other','2025-03-02','例行照護｜刷牙')`);await as(A);
// HC was restored above, so it is not a candidate again; HC2/HC3 are new.
const pv2=await preview(180,['care']);
check('preview after restore excludes restored record',pv2.care===2);
const s2=await save({rev:1,enabled:true,strategy:'delete',kinds:['care'],grace:30,fp:pv2.fingerprint,cid:'80000000-0000-0000-0000-000000000002',ack:true});
const r2=await run(s2.revision,'90000000-0000-0000-0000-000000000004');
check('delete strategy archives with a ~30-day purge date',r2.archived===2&&(await one(`select bool_and(purge_after between now()+interval '29 days' and now()+interval '31 days') ok from public.record_archive where id in ('${HC2}','${HC3}')`)).ok);
check('records inside grace period are not purged yet',r2.purged===0);
check('restore still possible during grace period',(await restore([{table:'health_records',id:HC3}])).items[0].status==='restored'&&(await one(`select purge_after is null ok from public.record_archive where id='${HC3}'`)).ok);
await su();await db.exec(`update public.record_archive set purge_after=now()-interval '1 second' where id='${HC2}'`);await as(A);
const r3=await run(s2.revision,'90000000-0000-0000-0000-000000000005');
check('expired record purged permanently on next run',r3.purged===1&&(await one(`select count(*)::int n from public.record_archive where id='${HC2}'`)).n===0&&(await count('health_records',HC2))===0);
// Switching back to archive cancels pending purges.
await su();await db.exec(`insert into public.record_archive(source_table,id,pet_id,owner_id,record_on,row_data,run_id,purge_after) values('health_records','${HC2}','${P}','${A}','2025-03-01',jsonb_build_object('id','${HC2}','owner_id','${A}','pet_id','${P}'),'${R1}',now()+interval '10 days')`);await as(A);
await save({rev:s2.revision,enabled:true,strategy:'archive',kinds:['care'],fp:(await preview(180,['care'])).fingerprint,cid:'80000000-0000-0000-0000-000000000003',ack:true});
check('switching back to archive cancels pending purge',(await one(`select count(*)::int n from public.record_archive where purge_after is not null`)).n===0);
const s4=await save({rev:s2.revision+1,enabled:false,cid:'80000000-0000-0000-0000-000000000004'});
check('disabled policy cannot run',s4.enabled===false&&await fails(()=>run(s4.revision,'90000000-0000-0000-0000-000000000006')));

await db.exec(`reset role;set role anon;select set_config('request.jwt.claim.sub','',false);`);
check('anon cannot call preview',await fails(()=>preview()));
check('anon cannot read archive',await fails(()=>db.query('select * from public.record_archive')));
await su();
await db.exec(`delete from public.pets where id='${P}'`);
check('deleting the pet cascades archive and settings',(await one(`select (select count(*) from public.record_archive)+(select count(*) from public.completed_record_retention) n`)).n==0);
console.log('v29 record archive PGlite checks passed');
for(const t of ['completed_record_retention','record_archive'])for(const priv of ['truncate','references','trigger'])check(`${t}: authenticated has no ${priv} despite Supabase default grants`,!(await one(`select has_table_privilege('authenticated','public.${t}','${priv}') p`)).p);
check('settings: authenticated cannot delete directly',!(await one(`select has_table_privilege('authenticated','public.completed_record_retention','delete') p`)).p);
// 2026-11-06: the repo patch must keep hashing to what production runs (supabase/checks/v29-production-parity.sql;
// read-only, production returned all ok on 11/06). If v29 is edited, production needs a new approved migration.
await db.exec('reset role');
const parity=(await db.query(read('supabase/checks/v29-production-parity.sql'))).rows;
check('v29 parity script: 6 functions + 2 RLS tables, all match the recorded production hashes',parity.length===8&&parity.every(r=>r.ok===true));
