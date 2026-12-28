// Family sharing in English: every message a member can meet must be English throughout, punctuation included.
// The pets and people keep Chinese names, as real ones do: with ASCII names the English layer tidies stray Chinese
// punctuation, with Chinese names it does not. Names are taken out first, so what is left is interface text.
//   node tests/test_family_english.mjs [chromium|webkit] [390|320]
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {createDb} from './family_lab/db.mjs';
import {startLab} from './family_lab/server.mjs';
import {launchChromium,launchWebKit} from './family_lab/browsers.mjs';
const engine=process.argv[2]||'chromium',width=+(process.argv[3]||390);
const u=n=>`00000000-0000-4000-8000-00000000000${n}`,A=u(1),B=u(2),C=u(3),pid=n=>`10000000-0000-4000-8000-00000000000${n}`,P1=pid(1),P2=pid(2),CODE='EnglishTest2345678English234';
const db=await createDb();await db.exec(`insert into auth.users(id,email) values('${A}','a@example.invalid'),('${B}','b@example.invalid'),('${C}','c@example.invalid');
insert into public.pets(id,owner_id,name,species,joined_on) values('${P1}','${A}','小黑','dog','2025-01-01'),('${P2}','${A}','花花','cat','2025-01-01')`);
await db.query("insert into public.pet_invites(pet_id,owner_id,code_hash,expires_at) values($1,$2,$3,now()+interval '6 days')",[P1,A,createHash('sha256').update(CODE).digest('hex')]);
const lab=await startLab(db),browser=await (engine==='webkit'?launchWebKit:launchChromium)(engine),results=[];
const check=async(name,fn)=>{try{await fn();results.push(true);console.log('ok   '+name)}catch(e){results.push(false);console.log('FAIL '+name+' :: '+String(e.message).split('\n').slice(0,3).join(' | '))}};
const ready=p=>p.until(()=>meta.mode==='cloud'&&meta.cloudStatus==='ready'&&!meta.busy,'cloud ready'),refresh=async p=>{await p.reload();await ready(p)};
const device=async uid=>{const p=await browser.open(width,lab.url),reload=p.reload;p.reload=async()=>{await lab.idle();return reload()};await p.goto(lab.url);await p.eval(id=>{localStorage.setItem('lab-session',JSON.stringify({id,email:'fake@example.invalid'}))},uid);await refresh(p);
 await p.eval(()=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),'en')});await refresh(p);assert.equal(await p.eval(()=>currentLocale()),'en');return p};
const CJK=/[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]/,english=(t,want)=>{assert.match(t,want);assert.doesNotMatch(t.replace(/小黑|花花|媽媽/g,''),CJK,t)};
const toastIs=async(p,want)=>{await p.until(s=>{const n=document.querySelector('#toast');return n.classList.contains('show')&&new RegExp(s).test(n.innerText)},'toast '+want,want.source);english(await p.text('#toast'),want)};
// The sheet title is "Family sharing：name" with a full-width colon since before this work, so only the body is checked.
const sheet=async(p,want)=>english(await p.eval(()=>[...document.querySelector('.modal').children].filter(n=>!n.matches('.modal-top')).map(n=>n.innerText).join('\n')),want);
const share=(pet,who)=>db.query("insert into public.pet_members(pet_id,owner_id,member_id,display_name) values($1,$2,$3,'媽媽')",[pet,A,who]),unshare=who=>db.query('delete from public.pet_members where member_id=$1',[who]);
const join=async p=>{await p.see('form[data-form=familyJoin]');await p.fill('form[data-form=familyJoin] [name=display_name]','媽媽');await p.click('form[data-form=familyJoin] button[type=submit]')};
const back=p=>p.eval(()=>{document.dispatchEvent(new Event('visibilitychange'))});
let b,c;
try{
 b=await device(B);c=await device(C);
 await check('opening an invite, a dropped connection, then joining',async()=>{await b.goto(lab.url+'#join='+CODE);await b.see('form[data-form=familyJoin]');await sheet(b,/The primary caregiver decides what you can add/);
  lab.cloud=false;try{await join(b);await b.see('.form-error')}finally{lab.cloud=true}english(await b.text('.form-error'),/Joining is not confirmed yet/);await join(b);await toastIs(b,/Joined/)});
 await check('a used invite',async()=>{await c.goto(lab.url+'#join='+CODE);await join(c);await c.see('.form-error');english(await c.text('.form-error'),/expired or was already used/)});
 await check('the member view of family sharing',async()=>{await b.eval(id=>{handleAction('family',id)},P1);await b.see('.modal [data-action=familyLeave]');await sheet(b,/What you can add/);await b.eval(()=>close())});
 await check('an entry the caregiver no longer allows',async()=>{await db.query('update public.pet_members set can_diary=true where member_id=$1',[B]);await refresh(b);await b.eval(id=>{meta.currentPet=id;render();handleAction('addDiary')},P1);await b.see('form[data-form=diary] [name=note]');
  await db.query('update public.pet_members set can_diary=false where member_id=$1',[B]);await b.fill('form[data-form=diary] [name=note]','x');await b.click('form[data-form=diary] button[type=submit]');await b.see('.form-error');english(await b.text('.form-error'),/The main caregiver changed your access/);await b.eval(()=>close())});
 await check('coming back after being removed from one pet',async()=>{await refresh(b);await unshare(B);await back(b);await toastIs(b,/You no longer have access to 小黑/)});
 await check('coming back after being removed from two pets lists both the English way',async()=>{await c.eval(()=>{sessionStorage.removeItem('pawdays-join')});await share(P1,C);await share(P2,C);await refresh(c);assert.equal(await c.eval(()=>meta.state.pets.length),2);await unshare(C);await back(c);await toastIs(c,/You no longer have access to (小黑.*花花|花花.*小黑)/)});
 await check('leaving, when the caregiver removed you first',async()=>{await share(P1,B);await refresh(b);await b.eval(id=>{handleAction('family',id)},P1);await b.see('.modal [data-action=familyLeave]');await unshare(B);await b.click('.modal [data-action=familyLeave]');await b.click('.modal [data-action=familyLeave]');await toastIs(b,/You left 小黑/)});
}finally{for(const p of [b,c])await p?.close().catch(()=>{});await browser.close();lab.close()}
const bad=results.filter(r=>!r).length;console.log(`${browser.name} ${width}px English: ${results.length-bad}/${results.length} passed`);process.exit(bad||!results.length?1:0);
