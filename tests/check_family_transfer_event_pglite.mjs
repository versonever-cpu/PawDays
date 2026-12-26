// Hand-over history: one "transferred" row, nothing else changes (PGlite, fake accounts, full repo schema).
//   node tests/check_family_transfer_event_pglite.mjs [--without-patch]
import assert from 'node:assert/strict';
import {createDb,asUser,patchSQL,TRANSFER} from './family_lab/db.mjs';
const u=n=>`00000000-0000-4000-8000-00000000000${n}`,A=u(1),B=u(2),C=u(3),D=u(4),pid=n=>`10000000-0000-4000-8000-00000000000${n}`,P=pid(1),OLD=pid(2),DOC=pid(3),Q=pid(4);
const patched=!process.argv.includes('--without-patch'),db=await createDb({transfer:false});
let failed=0;const check=async(name,fn)=>{try{await fn();console.log('ok   '+name)}catch(e){failed++;console.log('FAIL '+name+' :: '+String(e.message).split('\n').slice(0,3).join(' | '))}};
const q=(who,sql,p=[])=>asUser(db,who,tx=>tx.query(sql,p)).then(r=>r.rows),give=(who,pet,to)=>q(who,'select public.pawdays_transfer_pet($1,$2)',[pet,to]);
const events=async pet=>(await db.query('select id,kind,owner_id,member_id,actor_id,detail,created_at from public.pet_member_events where pet_id=$1 order by id',[pet])).rows;
const mark=async pet=>{const last=(await events(pet)).at(-1)?.id||0;return async()=>(await events(pet)).filter(e=>e.id>last)},kinds=r=>r.map(e=>e.kind);
const member=(pet,owner,who)=>db.query('insert into public.pet_members(pet_id,owner_id,member_id,display_name) values($1,$2,$3,$4)',[pet,owner,who,'假家人']);
const snapshot=async()=>{const o={};for(const t of ['pets','pet_members','pet_invites','pet_member_events','diary_entries'])o[t]=(await db.query(`select * from public.${t} order by 1,2,3`)).rows;return JSON.stringify(o)};
await db.exec(`insert into auth.users(id,email) values('${A}','a@example.invalid'),('${B}','b@example.invalid'),('${C}','c@example.invalid'),('${D}','d@example.invalid');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P}','${A}','假犬甲','dog','2025-01-01'),('${OLD}','${A}','假貓乙','cat','2025-01-01'),('${DOC}','${C}','有文件的狗','dog','2025-01-01'),('${Q}','${D}','丁的貓','cat','2025-01-01');
insert into public.diary_entries(pet_id,owner_id,occurred_on,mood,note) values('${P}','${A}','2026-12-01','happy','甲的日記');`);
// history written by the live rules, before the patch exists
await member(OLD,A,B);await give(A,OLD,B);const history=JSON.stringify(await events(OLD));
await check('before the patch a hand-over leaves an extra "removed" (the reported problem)',async()=>assert.deepEqual(kinds(await events(OLD)),['joined','removed','transferred']));
if(patched)await db.exec(patchSQL(TRANSFER));
await check('applying the patch rewrites no old history',async()=>assert.equal(JSON.stringify(await events(OLD)),history));
await member(P,A,B);await member(P,A,C);
await check('a failed hand-over leaves no trace (stranger, non-member target, target is self)',async()=>{const s=await snapshot();await assert.rejects(give(C,P,C),/not the owner/);await assert.rejects(give(A,P,D),/current member/);await assert.rejects(give(A,P,A),/current member/);assert.equal(await snapshot(),s)});
await check('a hand-over that breaks halfway rolls everything back, history included',async()=>{const s=await snapshot();await db.exec(`create function public.lab_boom() returns trigger language plpgsql as $$begin raise exception 'lab boom'; end $$;create trigger zz_lab_boom after insert on public.pet_members for each row execute function public.lab_boom();`);
 try{await assert.rejects(give(A,P,B),/lab boom/)}finally{await db.exec('drop trigger zz_lab_boom on public.pet_members;drop function public.lab_boom()')}assert.equal(await snapshot(),s)});
let since=await mark(P);
await check('a hand-over is logged once, as "transferred"',async()=>{await give(A,P,B);const r=await since();assert.deepEqual(kinds(r),['transferred']);assert.deepEqual([r[0].owner_id,r[0].member_id,r[0].actor_id],[B,A,A])});
await check('the hand-over itself is unchanged: owner, records and members',async()=>{assert.equal((await db.query('select owner_id from public.pets where id=$1',[P])).rows[0].owner_id,B);assert.equal((await db.query('select owner_id from public.diary_entries where pet_id=$1',[P])).rows[0].owner_id,B);assert.deepEqual((await db.query('select member_id from public.pet_members where pet_id=$1 order by 1',[P])).rows.map(x=>x.member_id),[A,C])});
await check('sending the same hand-over again is refused and logs nothing',async()=>{since=await mark(P);await assert.rejects(give(A,P,B),/not the owner/);assert.deepEqual(await since(),[])});
await check('both sides can read the hand-over row; other members and strangers cannot',async()=>{const see=async w=>(await q(w,"select id from public.pet_member_events where pet_id=$1 and kind='transferred'",[P])).length;assert.deepEqual([await see(A),await see(B),await see(C),await see(D)],[1,1,0,0])});
await check('a normal removal is still "removed"',async()=>{since=await mark(P);await q(B,'delete from public.pet_members where pet_id=$1 and member_id=$2',[P,C]);const r=await since();assert.deepEqual(kinds(r),['removed']);assert.deepEqual([r[0].member_id,r[0].actor_id],[C,B])});
await check('changing a switch and leaving are still "permissions" and "left"',async()=>{since=await mark(P);await q(B,'update public.pet_members set can_dose=false where pet_id=$1 and member_id=$2',[P,A]);await q(A,'delete from public.pet_members where pet_id=$1 and member_id=$2',[P,A]);assert.deepEqual(kinds(await since()),['permissions','left'])});
await check('a removal later in the same transaction as a hand-over is still logged',async()=>{await member(P,B,A);await member(P,B,C);since=await mark(P);await asUser(db,B,async tx=>{await tx.query('select public.pawdays_transfer_pet($1,$2)',[P,A])});await asUser(db,A,async tx=>{await tx.query('select public.pawdays_transfer_pet($1,$2)',[P,B]);await tx.query("select set_config('request.jwt.claim.sub',$1,true)",[B]);await tx.query('delete from public.pet_members where pet_id=$1 and member_id=$2',[P,A])});assert.deepEqual(kinds(await since()),['transferred','transferred','removed'])});
await check('app roles still cannot write history',async()=>{for(const s of ['insert into public.pet_member_events(pet_id,owner_id,member_id,kind) values($1,$2,$2,\'transferred\')','update public.pet_member_events set kind=\'joined\' where pet_id=$1 and owner_id=$2','delete from public.pet_member_events where pet_id=$1 and owner_id=$2'])await assert.rejects(q(B,s,[P,B]),/permission denied/)});
await check('only signed-in users may call the hand-over; nobody may call the log function',async()=>{const can=async(r,f)=>(await db.query('select has_function_privilege($1,$2,\'execute\') x',[r,f])).rows[0].x;assert.deepEqual([await can('anon','public.pawdays_transfer_pet(uuid,uuid)'),await can('authenticated','public.pawdays_transfer_pet(uuid,uuid)'),await can('authenticated','public.pawdays_member_event_log()')],[false,true,false])});
if(patched){
 await check('the patch can be applied again',()=>db.exec(patchSQL(TRANSFER)));
 const src=async d=>(await d.query("select proname,prosrc,proacl::text,prosecdef,proconfig from pg_proc where proname in ('pawdays_transfer_pet','pawdays_member_event_log') order by 1")).rows;
 await check('the rollback block restores the live functions and keeps history',async()=>{const s=JSON.stringify(await events(P)),sql=patchSQL(TRANSFER).split('-- ROLLBACK BEGIN')[1].split('-- ROLLBACK END')[0].replace(/^-- ?/gm,'');await db.exec(sql);const base=await createDb({transfer:false});assert.deepEqual(await src(db),await src(base));assert.equal(JSON.stringify(await events(P)),s)});
 await check('a function changed by someone else stops the patch',async()=>{await db.exec("create or replace function public.pawdays_member_event_log() returns trigger language plpgsql security definer set search_path='' as $$begin return null; end $$");await assert.rejects(db.exec(patchSQL(TRANSFER)),/pre-check/);await db.exec('rollback')});
}
console.log(failed?failed+' failed':'family transfer event: all checks passed');process.exit(failed?1:0);
