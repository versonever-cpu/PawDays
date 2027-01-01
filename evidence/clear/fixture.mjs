import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {createInterface} from 'node:readline';
const base=pathToFileURL(resolve(process.env.PAWDAYS,'tests/family_lab')+'/');
const pg=await import('node:module').then(m=>m.createRequire(resolve(process.env.PAWDAYS,'package.json')).resolve('@electric-sql/pglite')).then(p=>pathToFileURL(p).href);
registerHooks({resolve(spec,ctx,next){return spec==='@electric-sql/pglite'?{url:pg,shortCircuit:true}:next(spec,ctx)}});
const {createDb}=await import(new URL('db.mjs',base));
const {startLab}=await import(new URL('server.mjs',base));
const db=await createDb(),lab=await startLab(db);
const write=data=>console.log(JSON.stringify(data));
write({url:lab.url});
for await(const line of createInterface({input:process.stdin})){
 if(line==='stop')break;
 if(line==='new'){
  const ids=(await db.query('select gen_random_uuid() a,gen_random_uuid() b,gen_random_uuid() dog,gen_random_uuid() cat')).rows[0];
  const {a,b,dog,cat}=ids;
  await db.query("insert into auth.users(id,email) values ($1,$1::uuid::text||'@example.invalid'),($2,$2::uuid::text||'@example.invalid')",[a,b]);
  await db.query("insert into public.pets(id,owner_id,name,species,joined_on) values ($1,$3,'小點測試犬','dog','2026-01-02'),($2,$3,'小圈測試貓','cat','2026-01-01')",[dog,cat,a]);
  write(ids);
 }else if(line==='count'){
  await lab.idle();
  write((await db.query("select p.id, (select count(*)::int from pet_invites i where i.pet_id=p.id and i.used_at is null) pending, (select count(*)::int from pet_members m where m.pet_id=p.id) joined from pets p")).rows);
 }
}
lab.close();await db.close();
process.exit(0);
