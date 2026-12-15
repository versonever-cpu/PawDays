// Backup consistency snapshot (review-only draft). Isolated PGlite + fake data only; never production.
// Loads supabase/patches/v40-backup-snapshot-approval-required.sql for real and checks the data contract.
// PGlite is a single connection: it CANNOT prove multi-connection MVCC isolation. See the plan doc
// for the two-session psql script that must be run on a real (free, local) PostgreSQL.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {PGlite} from '@electric-sql/pglite';
const root=new URL('..',import.meta.url);
const read=p=>readFileSync(new URL(p,root),'utf8');
const DRAFT=read('supabase/patches/v40-backup-snapshot-approval-required.sql');
const BASE=['v25-features-approval-required','v261-observations-approval-required','v27-care-routines-approval-required','routine-atomic-transactions','care-brushing-fixed-anchor','frequency-and-care-reversal'];
async function boot({v29=true,v30=true}={}){
 const db=new PGlite();
 await db.exec(`create role anon nologin;create role authenticated nologin;
create schema auth;create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
grant usage on schema auth to anon,authenticated;grant execute on function auth.uid() to anon,authenticated;
create schema storage;create table storage.buckets(id text primary key,name text,public boolean,file_size_limit bigint,allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(),bucket_id text,name text,owner uuid);
alter table storage.objects enable row level security;
create function storage.foldername(name text) returns text[] language sql immutable as $$select string_to_array(name,'/')$$;
alter default privileges in schema public grant all on tables to anon, authenticated;`);
 await db.exec(read('supabase/001_init.sql').replace(/create extension if not exists pgcrypto;/i,''));
 for(const p of BASE)await db.exec(read(`supabase/patches/${p}.sql`));
 if(v29)await db.exec(read('supabase/patches/v29-record-archive-approval-required.sql'));
 if(v30)await db.exec(read('supabase/patches/v30-offline-op-ledger-approval-required.sql'));
 return db;
}
const check=(name,ok)=>{assert.ok(ok,name);console.log('ok   '+name)};
const as=(db,u)=>db.exec(`reset role;set role authenticated;select set_config('request.jwt.claim.sub','${u}',false);`);
const su=db=>db.exec('reset role');
const one=async(db,q,p)=>(await db.query(q,p)).rows[0];
const snap=async(db,pet=null)=>(await one(db,'select public.pawdays_backup_snapshot($1) j',[pet])).j;
const err=async fn=>{try{await fn();return null}catch(e){return e.message}};

const A='00000000-0000-0000-0000-00000000000a',B='00000000-0000-0000-0000-00000000000b',C='00000000-0000-0000-0000-00000000000c';
const P1='10000000-0000-0000-0000-000000000001',P2='10000000-0000-0000-0000-000000000002',PB='20000000-0000-0000-0000-000000000001';
const M1='50000000-0000-0000-0000-000000000001',M2='50000000-0000-0000-0000-000000000002',MB='50000000-0000-0000-0000-0000000000b1';
async function seed(db){
 await db.exec(`insert into auth.users values('${A}'),('${B}'),('${C}');
 insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${A}','大橘','cat','2020-01-01'),('${P2}','${A}','小黑','cat','2020-01-01'),('${PB}','${B}','別人的狗','dog','2020-01-01');
 insert into public.medications(id,pet_id,owner_id,name) values('${M1}','${P1}','${A}','藥一'),('${M2}','${P2}','${A}','藥二'),('${MB}','${PB}','${B}','B藥');
 insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,status,dose_time)
   select '${P1}','${A}','${M1}',d::date,'taken','08:00' from generate_series('2024-01-01'::date,'2024-01-10'::date,'1 day') d;
 insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,status,dose_time) values('${P1}','${A}','${M1}',current_date,'taken','08:00'),('${P2}','${A}','${M2}','2024-02-01','taken','08:00'),('${PB}','${B}','${MB}','2024-01-01','taken','08:00');
 insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values
   ('${P1}','${A}','other','2024-03-01','例行照護｜洗澡'),('${P1}','${A}','weight','2024-03-02','體重'),('${P2}','${A}','other','2024-03-03','例行照護｜梳毛'),('${PB}','${B}','other','2024-03-01','例行照護｜B');
 insert into public.diary_entries(pet_id,owner_id,occurred_on,note) values('${P1}','${A}','2026-10-01','日記'),('${PB}','${B}','2026-10-01','B日記');
 insert into public.fund_transactions(pet_id,owner_id,kind,amount_minor,note,occurred_on) values('${P1}','${A}','expense',1000,'飼料','2026-10-01'),('${PB}','${B}','expense',1,'B','2026-10-01');
 insert into public.walk_sessions(pet_id,owner_id,started_at,ended_at,duration_seconds) values('${P2}','${A}','2026-10-01T00:00:00Z','2026-10-01T00:10:00Z',600);
 insert into public.health_observations(pet_id,owner_id,recorded_by,kind,status,occurred_at,occurred_on,utc_offset_minutes) values('${P1}','${A}','${A}','stool','formed','2026-10-01T04:00:00Z','2026-10-01',480);
 insert into public.care_routines(pet_id,owner_id,kind,title,repeat_unit,repeat_every,next_due_on) values('${P1}','${A}','bath','洗澡','week',1,current_date);`);
}
// Independent oracle: what A owns right now, as (table:id) keys, read by the superuser outside the draft.
async function oracle(db,owner,pet=null){
 await su(db);
 const tabs=['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'];
 const main=new Set();
 for(const t of tabs){const col=t==='pets'?'id':'pet_id';for(const r of (await db.query(`select id from public.${t} where owner_id=$1 and ($2::uuid is null or ${col}=$2)`,[owner,pet])).rows)main.add(t+':'+r.id)}
 const live=new Set(),tomb=new Set();
 if((await one(db,"select to_regclass('public.record_archive') is not null x")).x)
  for(const r of (await db.query('select source_table,id,restored_at from public.record_archive where owner_id=$1 and ($2::uuid is null or pet_id=$2)',[owner,pet])).rows)(r.restored_at?tomb:live).add(r.source_table+':'+r.id);
 return {main,live,tomb};
}
function keysOf(s){
 const main=[],live=[],tomb=[];
 for(const [t,rows] of Object.entries(s.tables))for(const r of rows)main.push(t+':'+r.id);
 for(const a of s.archive.rows)(a.restored_at?tomb:live).push(a.source_table+':'+a.id);
 return {main,live,tomb};
}
// The contract the frontend relies on. Returns a list of problems (empty = good).
function contract(s,o,owner,pet=null){
 const k=keysOf(s),p=[];
 const dup=a=>a.length!==new Set(a).size;
 if(dup(k.main))p.push('duplicate main row');
 if(dup(k.live))p.push('duplicate live archive row');
 const both=k.main.filter(x=>k.live.includes(x));if(both.length)p.push('row in both main and archive: '+both[0]);
 const eq=(a,b)=>a.length===b.size&&a.every(x=>b.has(x));
 if(!eq(k.main,o.main))p.push('main rows differ from owner truth (missing or foreign)');
 if(!eq(k.live,o.live))p.push('live archive rows differ from owner truth');
 if(!eq(k.tomb,o.tomb))p.push('tombstones differ from owner truth');
 for(const rows of Object.values(s.tables))for(const r of rows){if(r.owner_id!==owner)p.push('foreign owner row');if(pet&&(r.pet_id??r.id)!==pet)p.push('other pet row')}
 for(const a of s.archive.rows){if(a.owner_id!==owner)p.push('foreign archive row');if(pet&&a.pet_id!==pet)p.push('other pet archive row')}
 if(s.owner_id!==owner)p.push('owner_id header wrong');
 return p;
}

// ---------- main scenario ----------
let db=await boot();await seed(db);
const fnHash=async()=>JSON.stringify((await db.query("select proname,md5(prosrc) h,proacl::text a from pg_proc where proname like 'pawdays_%' and proname<>'pawdays_backup_snapshot' order by 1")).rows);
const polHash=async()=>JSON.stringify((await db.query('select * from pg_policies order by schemaname,tablename,policyname')).rows);
const defaults=async()=>JSON.stringify((await db.query("select column_name,column_default from information_schema.columns where table_name='completed_record_retention' and column_name in ('keep_days','purge_grace_days','enabled') order by 1")).rows);
const dataHash=async()=>JSON.stringify((await db.query("select (select jsonb_agg(to_jsonb(x) order by id) from public.medication_logs x) l,(select jsonb_agg(to_jsonb(x) order by id) from public.health_records x) h,(select count(*) from public.pets) p")).rows);
const [f0,p0,d0,x0]=[await fnHash(),await polHash(),await defaults(),await dataHash()];
await db.exec(DRAFT);await db.exec(DRAFT);
check('draft re-loads; v29/v30 functions, grants and all policies unchanged',await fnHash()===f0&&await polHash()===p0);
check('existing data untouched by loading the draft',await dataHash()===x0);
check('retention defaults unchanged (180 / 30 / enabled=false)',d0===await defaults()&&d0.includes('180')&&d0.includes('30')&&d0.includes('false'));
check('snapshot RPC is STABLE security invoker; anon cannot execute',(await one(db,"select provolatile v,prosecdef d from pg_proc where proname='pawdays_backup_snapshot'")).v==='s'&&!(await one(db,"select prosecdef d from pg_proc where proname='pawdays_backup_snapshot'")).d&&!(await one(db,"select has_function_privilege('anon','public.pawdays_backup_snapshot(uuid)','execute') p")).p);

// Empty account.
await as(db,C);
const sc=await snap(db);
check('empty account: every table an empty array, archive included and empty',Object.values(sc.tables).every(r=>r.length===0)&&sc.archive.status==='included'&&sc.archive.rows.length===0&&sc.missing_tables.length===0);

// Normal data, nothing archived yet.
await as(db,A);
let s=await snap(db),o=await oracle(db,A);await as(db,A);
check('normal data: exact owner ID set, no duplicates, nothing foreign',contract(s,o,A).length===0&&o.main.size>15);

// Move records to the archive with the real v29 RPCs (P1: archive strategy).
const pv=(await one(db,`select public.pawdays_retention_preview('${P1}',180,array['medication','care'],'Asia/Taipei') j`)).j;
await db.query(`select public.pawdays_save_retention('${P1}',0,true,'archive',180,30,array['medication','care'],'Asia/Taipei',$1,'80000000-0000-0000-0000-000000000001',true)`,[pv.fingerprint]);
const run=(await one(db,`select public.pawdays_run_retention('${P1}',1,'90000000-0000-0000-0000-000000000001') j`)).j;
check('fixture: v29 run moved P1 old taken logs + care record (11)',run.archived===11);
// Restore one → tombstone; P2 uses delete strategy → purge-pending rows.
const restoredId=(await one(db,"select id from public.record_archive where source_table='medication_logs' order by record_on limit 1")).id;
await db.query(`select public.pawdays_restore_archived('${P1}',$1::jsonb)`,[JSON.stringify([{table:'medication_logs',id:restoredId}])]);
const pv2=(await one(db,`select public.pawdays_retention_preview('${P2}',180,array['medication','care'],'Asia/Taipei') j`)).j;
await db.query(`select public.pawdays_save_retention('${P2}',0,true,'delete',180,30,array['medication','care'],'Asia/Taipei',$1,'80000000-0000-0000-0000-000000000002',true)`,[pv2.fingerprint]);
await db.query(`select public.pawdays_run_retention('${P2}',1,'90000000-0000-0000-0000-000000000002')`);
s=await snap(db);o=await oracle(db,A);await as(db,A);
check('after moves: exact ID set across main + live archive, none twice, none missing',contract(s,o,A).length===0);
check('restored row is in main exactly once and its tombstone is kept in archive',s.tables.medication_logs.filter(r=>r.id===restoredId).length===1&&s.archive.rows.some(a=>a.id===restoredId&&a.restored_at&&Object.keys(a.row_data).length===3));
check('purge-pending rows (delete strategy, 30-day buffer) are included with purge_after',s.archive.rows.filter(a=>a.purge_after&&a.pet_id===P2).length===2);
check('B rows never appear in A snapshot',!JSON.stringify(s).includes(PB)&&!JSON.stringify(s).includes(B));

// Pet filter and forged pet ids.
const s1=await snap(db,P1);o=await oracle(db,A,P1);await as(db,A);
check('pet filter: only that pet, exact ID set',contract(s1,o,A,P1).length===0&&s1.tables.pets.length===1);
check('forged pet_id (another owner\'s pet) rejected',(await err(()=>snap(db,PB)))?.includes('SNAPSHOT_PET_DENIED'));
check('random pet_id rejected',(await err(()=>snap(db,'10000000-0000-0000-0000-0000000000ff')))?.includes('SNAPSHOT_PET_DENIED'));

// B sees only B.
await as(db,B);
const sb=await snap(db);o=await oracle(db,B);
check('B snapshot: only B data, exact set',contract(sb,o,B).length===0&&!JSON.stringify(sb).includes(P1));

// Unauthenticated and anon.
await db.exec("reset role;set role authenticated;select set_config('request.jwt.claim.sub','',false);");
check('logged-out authenticated role rejected with SNAPSHOT_LOGIN_REQUIRED',(await err(()=>snap(db)))?.includes('SNAPSHOT_LOGIN_REQUIRED'));
await db.exec("reset role;set role anon;");
check('anon cannot call',(await err(()=>snap(db)))!==null);

// ---------- why the old two-read flow is not enough (statement-level reproduction) ----------
await as(db,A);
// Restore must target the archived row's own pet (rows are random UUIDs; picking any pet made this check flaky).
const {id:archivedId,pet_id:archivedPet}=await one(db,"select id,pet_id from public.record_archive where owner_id=$1 and restored_at is null and source_table='medication_logs' order by id limit 1",[A]);
const oldMain=(await db.query('select id from public.medication_logs')).rows.map(r=>r.id);     // = meta.state read earlier
const restoreOut=(await db.query(`select public.pawdays_restore_archived($2::uuid,$1::jsonb) r`,[JSON.stringify([{table:'medication_logs',id:archivedId}]),archivedPet])).rows[0].r; // another device restores
check('reproduction setup: the restore really happened',!JSON.stringify(restoreOut).includes('conflict')&&!JSON.stringify(restoreOut).includes('not_found'));
const oldArchive=(await db.query('select id,restored_at from public.record_archive where restored_at is null')).rows.map(r=>r.id); // backup reads archive later
check('old flow reproduction: a restore between the two reads drops the record from both halves',!oldMain.includes(archivedId)&&!oldArchive.includes(archivedId));
s=await snap(db);
check('snapshot after the same restore contains that record exactly once',keysOf(s).main.filter(k=>k==='medication_logs:'+archivedId).length===1&&!keysOf(s).live.includes('medication_logs:'+archivedId));

// ---------- limits ----------
await su(db);
await db.exec(`insert into auth.users values('00000000-0000-0000-0000-00000000000d');insert into public.pets(id,owner_id,name,species,joined_on) values('10000000-0000-0000-0000-00000000000d','00000000-0000-0000-0000-00000000000d','大量','dog','2020-01-01');
 insert into public.walk_sessions(pet_id,owner_id,started_at,ended_at,duration_seconds) select '10000000-0000-0000-0000-00000000000d','00000000-0000-0000-0000-00000000000d',t,t+interval '1 minute',60 from generate_series(1,10000) g, lateral (select '2020-01-01'::timestamptz + g*interval '1 hour' t) x;`);
await as(db,'00000000-0000-0000-0000-00000000000d');
const at=await err(()=>snap(db));
check('10000 small rows already exceed the 2 MB text budget: the byte limit binds first (SNAPSHOT_TOO_LARGE)',at?.includes('SNAPSHOT_TOO_LARGE'));
await su(db);await db.exec(`insert into public.walk_sessions(pet_id,owner_id,started_at,ended_at,duration_seconds) values('10000000-0000-0000-0000-00000000000d','00000000-0000-0000-0000-00000000000d','2019-01-01','2019-01-01 00:01',60)`);
await as(db,'00000000-0000-0000-0000-00000000000d');
check('10001 rows in one table rejected (SNAPSHOT_TABLE_TOO_LARGE), no partial data',(await err(()=>snap(db)))?.includes('SNAPSHOT_TABLE_TOO_LARGE'));
await su(db);await db.exec(`insert into auth.users values('00000000-0000-0000-0000-00000000000e');insert into public.pets(id,owner_id,name,species,joined_on) values('10000000-0000-0000-0000-00000000000e','00000000-0000-0000-0000-00000000000e','長文','cat','2020-01-01');
 insert into public.diary_entries(pet_id,owner_id,occurred_on,note) select '10000000-0000-0000-0000-00000000000e','00000000-0000-0000-0000-00000000000e','2026-10-01',repeat('x',5000) from generate_series(1,400);`);
await as(db,'00000000-0000-0000-0000-00000000000e');
check('text over the ZIP 2 MB budget rejected (SNAPSHOT_TOO_LARGE)',(await err(()=>snap(db)))?.includes('SNAPSHOT_TOO_LARGE'));
await su(db);await db.exec(`delete from public.diary_entries where owner_id='00000000-0000-0000-0000-00000000000e' and id in (select id from public.diary_entries where owner_id='00000000-0000-0000-0000-00000000000e' limit 50)`);
await as(db,'00000000-0000-0000-0000-00000000000e');
const near=await snap(db);
check('just under the budget succeeds and reports bytes <= 1,900,000',near.bytes<=1900000&&near.tables.diary_entries.length===350);

// ---------- v29 not installed: degrade explicitly ----------
const db2=await boot({v29:false,v30:false});await seed(db2);await db2.exec(DRAFT);await as(db2,A);
const s2=await snap(db2),o2=await oracle(db2,A);await as(db2,A);
check('without v29: archive status not_installed, main tables still exact',s2.archive.status==='not_installed'&&s2.archive.rows.length===0&&contract(s2,o2,A).length===0);

// ---------- mutations: the contract check must catch a broken draft ----------
async function mutant(label,from,to){
 const sql=DRAFT.replace(from,to);assert.notEqual(sql,DRAFT,'mutation did not apply: '+label);
 const m=await boot();await seed(m);await m.exec(sql);
 await as(m,A);
 const pvm=(await one(m,`select public.pawdays_retention_preview('${P1}',180,array['medication','care'],'Asia/Taipei') j`)).j;
 await m.query(`select public.pawdays_save_retention('${P1}',0,true,'archive',180,30,array['medication','care'],'Asia/Taipei',$1,'80000000-0000-0000-0000-000000000001',true)`,[pvm.fingerprint]);
 await m.query(`select public.pawdays_run_retention('${P1}',1,'90000000-0000-0000-0000-000000000001')`);
 // Give B an archived row too, so a missing owner filter on the archive is observable.
 await su(m);await m.exec(`insert into public.record_archive(source_table,id,pet_id,owner_id,record_on,row_data,run_id) select 'health_records',id,pet_id,owner_id,occurred_on,to_jsonb(h),gen_random_uuid() from public.health_records h where owner_id='${B}';delete from public.health_records where owner_id='${B}';`);
 // Make RLS not the only guard for this check: run the mutant as the table owner (as a definer bug would).
 await m.exec(`select set_config('request.jwt.claim.sub','${A}',false);`);
 let ms;try{ms=(await one(m,'select public.pawdays_backup_snapshot(null) j')).j}catch(e){return ['threw: '+e.message]}
 return contract(ms,await oracle(m,A),A);
}
check('mutation: dropping walk_sessions from the table list is caught',(await mutant('omit table',"'fund_transactions','walk_sessions',","'fund_transactions',")).length>0);
check('mutation: removing the owner filter from the archive query is caught',(await mutant('no owner filter','where r.owner_id = $1 and ($2::uuid is null or r.pet_id = $2)','where ($2::uuid is null or r.pet_id = $2) and $1 is not null')).length>0);
// ---------- 2026-10-30 drift / reverse checks against the current repo ----------
const APP=read('app.js');
const appTables=(()=>{const core=JSON.parse(/const CORE_TABLES = (\[[^\]]*\])/.exec(APP)[1].replace(/'/g,'"'));const extra=/const TABLES = \[\.\.\.CORE_TABLES,([^\]]*)\]/.exec(APP)[1].split(',').map(x=>x.trim().replace(/'/g,''));return [...core,...extra]})();
// R45: memorial_records is read beside the snapshot by the client (readBackupSnapshot) until the snapshot function lists it.
appTables.splice(appTables.indexOf('memorial_records')>=0?appTables.indexOf('memorial_records'):appTables.length,1);
const sqlTables=/tabs constant text\[\] := array\[([^\]]*)\]/.exec(DRAFT)[1].split(',').map(x=>x.trim().replace(/'/g,''));
check('draft table list is exactly the app TABLES list (no table silently left out of cloud ZIP)',JSON.stringify(sqlTables)===JSON.stringify(appTables));
const appArch=JSON.parse(/const ARCHIVE_SOURCES=(\[[^\]]*\])/.exec(APP)[1].replace(/'/g,'"'));
const v29src=/source_table text not null check \(source_table in \(([^)]*)\)\)/.exec(read('supabase/patches/v29-record-archive-approval-required.sql'))[1].split(',').map(x=>x.trim().replace(/'/g,''));
check('archive source tables agree between app (ARCHIVE_SOURCES) and v29',JSON.stringify(appArch.sort())===JSON.stringify(v29src.sort()));
check('frontend calls the draft by its exact name and validates its format/version',APP.includes("'pawdays_backup_snapshot'")&&APP.includes("pawdays-backup-snapshot")&&/version!==1|version===1/.test(APP));
// Full stack with the other unapplied drafts (v32 groups, v33 deletion) installed: still exact, no leak.
const db3=await boot();
for(const p of ['v32-pet-groups-approval-required','v33-safe-deletion-approval-required'])await db3.exec(read(`supabase/patches/${p}.sql`));
await seed(db3);await db3.exec(DRAFT);
await su(db3);await db3.exec(`insert into public.pet_groups(id,owner_id,name) values('70000000-0000-0000-0000-000000000001','${A}','家裡的貓');insert into public.pet_group_members(group_id,owner_id,pet_id) values('70000000-0000-0000-0000-000000000001','${A}','${P1}'),('70000000-0000-0000-0000-000000000001','${A}','${P2}');`);
await as(db3,A);const s3=await snap(db3),o3=await oracle(db3,A);await as(db3,A);
check('with v32+v33 also installed the snapshot is still exact for the 10 tables',contract(s3,o3,A).length===0&&s3.missing_tables.length===0);
check('known gap made explicit: cloud groups (v32) are NOT in the snapshot yet',!('pet_groups' in s3.tables)&&!('pet_group_members' in s3.tables));
await as(db3,B);const sb3=await snap(db3);
check('B snapshot with groups installed still contains nothing of A',!JSON.stringify(sb3).includes(A)&&!JSON.stringify(sb3).includes('家裡的貓'));
// ---------- batch 9 (2026-11-05): production-order base, verify script, rollback draft, reapply ----------
// Production order (no v30): pet-profile-details, v29 archive, v28 sharing, v37 photos, v38 indexes, then v40.
const db4=await boot({v29:false,v30:false});
await db4.exec('create role service_role nologin;grant usage on schema public to anon,authenticated,service_role;');
for(const p of ['pet-profile-details','v29-record-archive-approval-required','v28-family-sharing-approval-required','v37-observation-photos-approval-required','v38-recorder-indexes-approval-required'])await db4.exec(read(`supabase/patches/${p}.sql`));
await seed(db4);await db4.exec(DRAFT);await db4.exec(DRAFT);
const verify4=async()=>{await su(db4);return Object.fromEntries((await db4.query(read('supabase/checks/v39-v40-verify.sql'))).rows.map(r=>[r.item,r.ok]))};
let v4=await verify4();
check('production order: v40 applies twice; verify script reports every v40 item ok',['v40 snapshot function present','v40 runs as caller (security invoker, stable)','v40 anon cannot call, signed-in users can'].every(k=>v4[k]===true));
check('production order: verify script reports v39 not installed (no error)',v4['v39 functions present']===false);
await as(db4,A);const s4=await snap(db4),o4=await oracle(db4,A);
check('production order: snapshot exact for A',contract(s4,o4,A).length===0);
await db4.exec('reset role;set role anon');
check('production order: anon cannot call the snapshot',!!(await err(()=>snap(db4))));
await su(db4);
const rows4=async()=>(await one(db4,`select (select count(*) from public.pets)+(select count(*) from public.medication_logs)+(select count(*) from public.record_archive)::int n`)).n;
const r0=await rows4(),RB=read('supabase/checks/v40-backup-snapshot-rollback.sql');
await db4.exec(RB);
check('v40 rollback removes only the snapshot function, data untouched',(await one(db4,`select to_regprocedure('public.pawdays_backup_snapshot(uuid)') f`)).f===null&&await rows4()===r0&&(await one(db4,`select to_regclass('public.record_archive') t`)).t!==null);
v4=await verify4();
check('verify script after v40 rollback: v40 items not ok',v4['v40 snapshot function present']===false&&v4['v40 anon cannot call, signed-in users can']===false);
await db4.exec(RB);check('v40 rollback safe to run twice',true);
await db4.exec(DRAFT);await as(db4,A);
check('v40 reapplied after rollback: snapshot identical to before',JSON.stringify(contract(await snap(db4),await oracle(db4,A),A))==='[]');
console.log('archive snapshot PGlite checks passed (data contract only; real multi-connection MVCC still to be verified)');
