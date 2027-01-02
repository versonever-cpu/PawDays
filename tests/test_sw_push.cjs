// Service worker push + notificationclick handlers (Node vm, no browser). Untrusted payload fields are clipped,
// a foreign URL is replaced by the app start page, clicking focuses an open PawDays window or opens one.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'..','sw.js'),'utf8');
const handlers={},shown=[],opened=[],focused=[],posted=[];let windows=[];
const self={location:{origin:'https://pawdays.example'},registration:{scope:'https://pawdays.example/app/',showNotification:async(t,o)=>shown.push([t,o])},
  clients:{matchAll:async()=>windows,openWindow:async u=>opened.push(u),claim:async()=>{}},addEventListener:(n,f)=>handlers[n]=f,skipWaiting:()=>{}};
vm.runInNewContext(src,{self,caches:{},crypto:globalThis.crypto,URL,Response,Headers,fetch:()=>{},Map,Set,Date,Promise,console,TextEncoder});
const run=async(name,event)=>{let p;event.waitUntil=x=>p=x;handlers[name](event);await p};
(async()=>{
  await run('push',{data:{json:()=>({title:'PawDays 提醒',body:'有 2 項照護提醒，點開查看。',tag:'pawdays-reminder',url:'./'})}});
  assert.equal(shown[0][0],'PawDays 提醒');assert.equal(shown[0][1].body,'有 2 項照護提醒，點開查看。');assert.equal(shown[0][1].data.url,'./');assert.equal(shown[0][1].tag,'pawdays-reminder');
  await run('push',{data:{json:()=>({title:'x'.repeat(200),body:5,url:'https://evil.example/phish'})}});
  assert.equal(shown[1][0].length,60);assert.equal(shown[1][1].body,'有照護提醒，點開查看。');assert.equal(shown[1][1].data.url,'./','foreign url replaced');
  await run('push',{data:{json:()=>{throw Error('not json')}}});assert.equal(shown[2][0],'PawDays 提醒');
  await run('push',{data:null});assert.equal(shown.length,4);
  await run('push',{data:{json:()=>({url:'javascript:alert(1)'})}});assert.equal(shown[4][1].data.url,'./');
  let closed=0;const note=()=>({close:()=>closed++,data:{url:'./'}});
  await run('notificationclick',{notification:note()});assert.deepEqual(opened,['https://pawdays.example/app/']);
  windows=[{url:'https://other.example/',focus:async()=>focused.push('other'),postMessage(){}},{url:'https://pawdays.example/app/',focus:async()=>focused.push('app'),postMessage:m=>posted.push(m)}];
  await run('notificationclick',{notification:note()});assert.deepEqual(focused,['app']);assert.equal(opened.length,1);assert.equal(posted[0].type,'push-open');assert.equal(closed,2);
  console.log('PASS service worker push: clipped untrusted payload, safe click target, focus or open the app');
})().catch(e=>{console.error(e);process.exit(1)});
