/* Calendar drafts remain in worker memory: no private details in URLs, caches or server requests. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const handlers={},clients=new Map([['client-a',{id:'client-a'}]]);
let now=Date.parse('2026-10-28T00:00:00Z');
class Clock extends Date {constructor(...args){super(...(args.length?args:[now]))}static now(){return now}}
const context={Date:Clock,Response,URL,TextEncoder,TextDecoder,atob,crypto:require('node:crypto').webcrypto,
 self:{location:{origin:'https://pawdays.invalid'},clients:{get:async id=>clients.get(id)},addEventListener:(type,fn)=>handlers[type]=fn}};
vm.runInNewContext(fs.readFileSync('sw.js','utf8')+'\nthis.test={calendarResponse,icsValidate};',context);
async function message(data,source={id:'client-a',url:'https://pawdays.invalid/'}){
 let result,pending;
 handlers.message({data,source,ports:[{postMessage:v=>result=v}],waitUntil:p=>pending=p});
 await pending;return result;
}
const payload={calName:'私人照護',events:[{uid:'test-1',title:'藥名與毛孩',start:'2026-10-28T08:00',durationMin:10,alarmsMin:[0,10],description:'內容\r\nBEGIN:VEVENT',repeat:{freq:'DAILY',until:'2026-11-01'}}]};
const get=key=>context.test.calendarResponse(new URL('https://pawdays.invalid/pawdays-calendar.ics?key='+key));
(async()=>{
 const draft=await message({type:'calendar-prepare',payload});
 assert.match(draft.key,/^[a-f0-9-]{36}$/);assert.ok(!draft.key.includes('藥'));
 const response=await get(draft.key),body=await response.text();
 assert.equal(response.status,200);assert.equal(response.headers.get('cache-control'),'no-store');
 assert.ok(body.includes('DESCRIPTION:內容\\nBEGIN:VEVENT'));
 assert.equal(body.match(/^BEGIN:VEVENT$/gm).length,1);
 assert.ok(body.split('\r\n').every(line=>Buffer.byteLength(line)<=75));
 const refused=await message({type:'calendar-prepare',payload},{id:'foreign',url:'https://elsewhere.invalid/'});
 assert.equal(refused,undefined);
 await message({type:'calendar-clear'});assert.equal((await get(draft.key)).status,400);
 const again=await message({type:'calendar-prepare',payload});
 now+=5*60*1000;assert.equal((await get(again.key)).status,400);
 const vanished=await message({type:'calendar-prepare',payload});clients.delete('client-a');
 assert.equal((await get(vanished.key)).status,400);
 const bad=await message({type:'calendar-prepare',payload:{events:[{...payload.events[0],repeat:{freq:'DAILY',until:'2026-02-30'}}]}});
 assert.ok(bad.error);
 const invalidDate=await message({type:'calendar-prepare',payload:{events:[{...payload.events[0],start:'2026-02-01T08:00',repeat:{freq:'DAILY',until:'2026-02-30'}}]}});
 assert.ok(invalidDate.error);
 assert.equal((await context.test.calendarResponse(new URL('https://pawdays.invalid/pawdays-calendar.ics?d=private'))).status,400);
 console.log('PASS: opaque calendar handles, escaped content, origin checks, expiry, revocation and invalid dates');
})().catch(error=>{console.error(error);process.exitCode=1});
