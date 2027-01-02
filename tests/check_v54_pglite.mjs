// v54 草稿：付費功能免費 1 次＋臨時照顧者依方案限制。隔離 PGlite、全假資料，永不連正式庫。
// V54_MUTATE=<name> 會先故意改壞 SQL，此時必須失敗；不帶參數時會自己逐一跑過所有改壞版本。
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {db,read,patch,id} from './fixtures/pd103_db.mjs';
let sql=read('supabase/drafts/v54-paid-feature-uses-DRAFT.sql');
const MUTATIONS={
 'no-count':[/values \(new\.owner_id, 'temporary_sitter', new\.pet_id, new\.accepted_at\) on conflict do nothing;\n  if not found or/,"select new.owner_id, 'temporary_sitter', new.pet_id, new.accepted_at where false;\n  if"],
 'second-accept':[/if not found or exists/,'if exists'],
 'no-insert-check':[/raise exception 'free use finished' using errcode = '22023';\n  end if;\n  return new;/,'null;\n  end if;\n  return new;'],
 'two-active':[/raise exception 'free sitter active' using errcode = '22023';/,'null;'],
 'count-subscriber':[/(create or replace function public\.pawdays_sitter_plan_accept[\s\S]*?begin\n)  if public\.pawdays_effective_plan\(new\.owner_id\) = 'subscriber' then return new; end if;\n/,'$1'],
 'redo-forever':[/\n               and u\.used_at > t - interval '7 days'/,''],
 'redo-any-period':[/\n               and u\.period_from = [^\n]*/,''],
 'member-burns-owner':[/if owner <> me then [^\n]*/,''],
 'client-writes':[/grant select on public\.paid_feature_uses to authenticated;/,'grant select,insert,delete on public.paid_feature_uses to authenticated;create policy x on public.paid_feature_uses for all to authenticated using(true) with check(true);'],
 'pet-delete-resets':[/pet_id uuid not null,  /,'pet_id uuid not null references public.pets(id) on delete cascade,  '],
};
if(process.env.V54_MUTATE){const m=MUTATIONS[process.env.V54_MUTATE];assert(m&&m[0].test(sql),'mutation must apply');sql=sql.replace(m[0],m[1])}
await db.exec(patch);
const digest=async()=>JSON.stringify((await db.query(`select 'p' k,schemaname||'.'||tablename||'.'||policyname||coalesce(qual,'')||coalesce(with_check,'') v from pg_policies
 union all select 'c',table_name||'.'||column_name||data_type from information_schema.columns where table_schema='public'
 union all select 't',tgrelid::regclass||'.'||tgname from pg_trigger where not tgisinternal
 union all select 'f',p.oid::regprocedure::text||md5(p.prosrc) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in('public','pawdays_private') order by 1,2`)).rows);
const before=await digest();
await db.exec(sql);await db.exec(sql);
const O=id(1),CO=id(2),S1=id(3),S2=id(4),SUB=id(5),X=id(6),P1=id(1,'1'),P2=id(2,'1'),P3=id(3,'1');
await db.exec(`insert into auth.users(id,email,email_confirmed_at) values ${[O,CO,S1,S2,SUB,X].map((u,i)=>`('${u}','fake${i}@example.test',now())`).join()};
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${O}','假狗一','dog','2025-01-01'),('${P2}','${O}','假狗二','dog','2025-01-01'),('${P3}','${SUB}','假貓三','cat','2025-01-01');
insert into public.pet_members(pet_id,owner_id,member_id,display_name) values('${P1}','${O}','${CO}','假家人'),('${P3}','${SUB}','${CO}','假家人');`);
const as=async(u,q)=>{await db.exec(`reset role;set role ${u?'authenticated':'anon'};select set_config('request.jwt.claim.sub','${u||''}',false);`);try{return (await db.query(q)).rows}finally{await db.exec('reset role')}};
const one=async(u,q)=>Object.values((await as(u,q))[0])[0];
const no=(p,code,msg,why)=>assert.rejects(p,e=>{assert.equal(e.code,code,why+' → '+e.message);assert.match(e.message,msg,why);return true},why);
let n=0;const code=()=>'c'.repeat(24)+String(++n).padStart(4,'0'),hash=c=>createHash('sha256').update(c).digest('hex');
const invite=async(u,p,days=3)=>{const c=code(),g=await one(u,`select public.pawdays_sitter_invite('${p}','${hash(c)}',${days})`);return {c,id:g.id}};
const accept=(u,g)=>one(u,`select public.pawdays_sitter_accept('${g.c}','假照顧者')`);
const revoke=(u,g)=>one(u,`select public.pawdays_sitter_revoke('${g.id}')`);
const report=(u,p,a,b)=>one(u,`select public.pawdays_use_vet_report('${p}',${a?`'${a}'`:'null'},${b?`'${b}'`:'null'})`);
const left=u=>one(u,`select public.pawdays_my_paid_features()`);
const uses=async(w='true')=>(await db.query(`select count(*)::int n from public.paid_feature_uses where ${w}`)).rows[0].n;
const billing=on=>db.exec(`create or replace function public.pawdays_billing_enforced() returns boolean language sql stable set search_path='' as $$ select ${on} $$`);
const sub=async(u,status,end)=>{ // 不能用 upsert：v45 的試用檢查在 insert 觸發，第二次會被當成重複試用
 const r=await db.query(`update public.subscriptions set status='${status}',current_period_end=${end} where user_id='${u}'`);
 if(!r.affectedRows)await db.exec(`insert into public.subscriptions(user_id,plan,period,status,trial_used,current_period_end,source) values('${u}','subscriber','monthly','${status}',true,${end},'web')`)};

// 1. 總開關關閉：不計次、不擋任何人
assert.equal((await db.query('select public.pawdays_billing_enforced() b')).rows[0].b,false,'草稿不會打開收費');
for(let i=0;i<2;i++){const g=await invite(O,P1);await accept(i?S2:S1,g);await revoke(O,g);assert.deepEqual(await report(O,P1,'2026-12-0'+(i+1),'2026-12-20'),{counted:false})}
assert.equal(await uses(),0);assert.deepEqual(await left(O),{enforced:false,vet_report_left:null,temporary_sitter_left:null});

await billing(true);
// 2. 照顧者：過期與接受前取消都不計次
let g=await invite(O,P1);await revoke(O,g);assert.equal(await uses(),0);
g=await invite(O,P1);await db.exec(`update public.pet_sitter_grants set created_at=created_at-interval '3 days',code_expires_at=code_expires_at-interval '3 days' where id='${g.id}'`);await no(accept(S1,g),'22023',/invalid invite/,'過期邀請');assert.equal(await uses(),0);
assert.equal((await left(O)).temporary_sitter_left,1);
// 3. 兩張免費邀請只有 1 人成功；失敗的那張完全沒有留下授權
const a=await invite(O,P1,14),b=await invite(O,P2);await accept(S1,a);assert.equal(await uses(`user_id='${O}' and feature='temporary_sitter'`),1);
await no(accept(S2,b),'22023',/^owner cannot add sitter$/,'第二人');
assert.equal((await db.query(`select accepted_at,sitter_id from public.pet_sitter_grants where id='${b.id}'`)).rows[0].sitter_id,null);await no(as(S2,`select public.pawdays_sitter_card('${P2}')`),'42501',/not allowed/,'沒有權限');
await no(invite(O,P2),'22023',/free sitter active/,'使用中');assert.equal((await one(S1,`select public.pawdays_sitter_card('${P1}')`)).pet.name,'假狗一');
// 4. 撤銷立刻生效；第二次在建立邀請時就擋；刪掉毛孩也不會還次數
await revoke(O,a);await no(as(S1,`select public.pawdays_sitter_card('${P1}')`),'42501',/not allowed/,'撤銷');await no(accept(S2,b),'22023',/^owner cannot add sitter$/,'第一位結束後，舊邀請也不能再用');await no(invite(O,P2),'22023',/free use finished/,'一生 1 次');
await db.exec(`update public.paid_feature_uses set used_at=used_at-interval '5 years'`);await no(invite(O,P2),'22023',/free use finished/,'不重置');
// 5. 訂閱版：同時 5 位、不計次；降級後進行中的照常，不能新增；沒用過的免費 1 次還在
await sub(SUB,'active',`now()+interval '20 days'`);const five=[];for(let i=0;i<5;i++)five.push(await invite(SUB,P3,14));
await no(invite(SUB,P3),'22023',/sitter limit reached/,'訂閱版上限 5');await accept(S1,five[0]);await accept(S2,five[1]);assert.equal(await uses(`user_id='${SUB}'`),0);
for(const [st,end,ok] of [['trialing',`now()+interval '1 day'`,1],['canceled',`now()+interval '1 day'`,1],['past_due',`now()-interval '23 hours'`,1],['past_due',`now()-interval '25 hours'`,0],['canceled',`now()-interval '1 minute'`,0],['expired',`now()-interval '1 day'`,0]]){
 await sub(SUB,st,end);assert.equal((await left(SUB)).temporary_sitter_left,ok?null:1,st+' '+end)}
for(const s of [S1,S2])assert.equal((await one(s,`select public.pawdays_sitter_card('${P3}')`)).pet.name,'假貓三','降級後用到原到期日');
await no(accept(X,five[2]),'22023',/owner cannot add sitter/,'降級後不能多一位');assert.equal(await uses(`user_id='${SUB}'`),0,'失敗不計次');await revoke(SUB,five[4]);await no(invite(SUB,P3),'22023',/free sitter active/,'降級後不能新增');
await revoke(SUB,five[0]);await revoke(SUB,five[1]);await accept(X,five[2]);assert.equal(await uses(`user_id='${SUB}'`),1,'降級後的免費 1 次');
// 6. 報告
const f='2026-12-01',t='2026-12-20';assert.deepEqual(await report(O,P1,f,t),{counted:true});assert.deepEqual(await report(O,P1,f,t),{counted:false},'7 天內重做');
await no(report(O,P1,f,'2026-12-21'),'22023',/free use finished/,'換期間');await no(report(O,P1,'2026-12-02',t),'22023',/free use finished/,'換開始日');await no(report(O,P2,f,t),'22023',/free use finished/,'換毛孩');
await db.exec(`update public.paid_feature_uses set used_at=now()-interval '6 days 23 hours' where feature='vet_report'`);assert.deepEqual(await report(O,P1,f,t),{counted:false});
await db.exec(`update public.paid_feature_uses set used_at=now()-interval '7 days 1 minute' where feature='vet_report'`);await no(report(O,P1,f,t),'22023',/free use finished/,'第 8 天');
for(const [x,y] of [[null,t],[f,null],[t,f],['2026-01-01','2026-04-01'],['-infinity',t]])await no(report(SUB,P3,x,y),'22023',/period/,'期間 '+x+' '+y);
await no(report(CO,P3,f,t),'42501',/owner only/,'家人不能用掉主照顧者的 1 次');assert.equal((await left(SUB)).vet_report_left,1);
await no(report(X,P1,f,t),'42501',/not allowed/,'陌生人');await no(report(X,id(9,'1'),f,t),'42501',/not allowed/,'不存在的毛孩');
await sub(SUB,'active',`now()+interval '20 days'`);assert.deepEqual(await report(CO,P3,f,t),{counted:false},'主照顧者訂閱時家人可用');assert.deepEqual(await report(SUB,P3,'2026-01-01','2026-03-31'),{counted:false},'90 天');
// 7. 權限
for(const q of [`insert into public.paid_feature_uses(user_id,feature,pet_id,used_at) values('${X}','temporary_sitter','${P1}',now())`,`delete from public.paid_feature_uses`,`update public.paid_feature_uses set used_at=now()`])await no(as(O,q),'42501',/permission denied/,'不能直接寫');
assert.equal((await as(O,'select * from public.paid_feature_uses')).length,2);assert.equal((await as(X,'select * from public.paid_feature_uses')).length,0,'看不到別人的');
for(const q of ['select * from public.paid_feature_uses','select public.pawdays_my_paid_features()',`select public.pawdays_use_vet_report('${P1}','${f}','${t}')`])await no(as(null,q),'42501',/permission denied/,'未登入');
await db.exec(`delete from public.pets where id='${P1}'`);assert.equal(await uses(`user_id='${O}'`),2,'刪毛孩不還次數');
// 8. 和 v46 並存；回滾後完全復原
await billing(false);await db.exec(read('supabase/drafts/v54-paid-feature-uses-rollback-DRAFT.sql'));assert.equal(await digest(),before,'回滾復原');
await db.exec(read('supabase/drafts/v46-family-plan-DRAFT.sql'));await db.exec(sql);await billing(true);g=await invite(X,(await db.query(`insert into public.pets(owner_id,name,species,joined_on) values('${X}','假貓四','cat','2025-01-01') returning id`)).rows[0].id);await accept(S1,g);assert.equal(await uses(`user_id='${X}'`),1,'套用 v46 後照常');
if(!process.env.V54_MUTATE){
 for(const m of Object.keys(MUTATIONS)){const r=spawnSync(process.execPath,[fileURLToPath(import.meta.url)],{env:{...process.env,V54_MUTATE:m},encoding:'utf8'});assert(r.status!==0&&/AssertionError|error:/i.test(r.stderr)&&!/mutation must apply/.test(r.stderr),'改壞沒有被抓到：'+m)}
 console.log(`PASS v54 免費 1 次與照顧者方案限制（草稿）；故意改壞 ${Object.keys(MUTATIONS).length}/${Object.keys(MUTATIONS).length} 都被抓到；正式庫未動`)}
