/* PawDays app shell only. No private records, authentication responses, or cross-origin assets are cached. */
const SHELL_CACHE='pawdays-app-shell-v2.6.7-dev-codex-weight-reminders-20261105';
const APP_SHELL=[
 './index.html','./app.js','./backup.js','./style.css','./config.js',
 './manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png','./icons/apple-touch-icon.png'
];
const PUBLIC_FILES=new Set(APP_SHELL.map(path=>path.replace(/^\.\//,'')));
// Calendar files are generated HERE, on the phone. The event details travel only from the page to
// this worker; they never reach Netlify, Supabase or any log. Never cached.
const CALENDAR_PATH='pawdays-calendar.ics';
// Only an opaque, short-lived handle appears in the URL. A browser/Calendar app which bypasses
// this worker can at most send that random handle to the host, never medication or clinic details.
const calendarDrafts=new Map();
const CALENDAR_TTL=5*60*1000;
self.addEventListener('message',event=>{
 const message=event.data,source=event.source;
 if(!source?.id||!source.url||new URL(source.url).origin!==self.location.origin)return;
 if(message?.type==='calendar-clear'){
  for(const [key,draft] of calendarDrafts)if(draft.clientId===source.id)calendarDrafts.delete(key);
  return;
 }
 if(message?.type!=='calendar-prepare'||!event.ports?.[0])return;
 event.waitUntil((async()=>{
  const port=event.ports[0];
  try{
   for(const [key,draft] of calendarDrafts)if(draft.expires<=Date.now()||draft.clientId===source.id)calendarDrafts.delete(key);
   if(calendarDrafts.size>=20)icsFail('目前有太多行事曆檔案，請稍後再試');
   const body=buildIcs(icsValidate(message.payload));
   const key=crypto.randomUUID();
   calendarDrafts.set(key,{body,clientId:source.id,expires:Date.now()+CALENDAR_TTL});
   port.postMessage({key});
  }catch(error){port.postMessage({error:error instanceof IcsError?error.message:'無法建立行事曆檔案'})}
 })());
});
// Web Push: the server sends only a title, a short body, a tag and an in-app path. Doses and medical text are
// never sent; pet names only when the user turned on "顯示毛孩名稱" for this device.
function pushNote(data){
 let note={};
 try{note=data?data.json():{}}catch{note={}}
 const text=(v,max)=>typeof v==='string'?v.slice(0,max):'';
 const url=text(note.url,200);
 return {title:text(note.title,60)||'PawDays 提醒',body:text(note.body,300)||'有照護提醒，點開查看。',tag:text(note.tag,40)||'pawdays-reminder',url:/^\.?\/?[A-Za-z0-9#?=&._-]*$/.test(url)?url:'./'};
}
self.addEventListener('push',event=>{
 const note=pushNote(event.data);
 event.waitUntil(self.registration.showNotification(note.title,{body:note.body,tag:note.tag,renotify:true,icon:'./icons/icon-192.png',badge:'./icons/icon-192.png',data:{url:note.url}}));
});
self.addEventListener('notificationclick',event=>{
 event.notification.close();
 const target=new URL(event.notification.data?.url||'./',self.registration.scope).href;
 event.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(list=>{
  for(const client of list)if(new URL(client.url).origin===self.location.origin&&'focus' in client){client.postMessage({type:'push-open'});return client.focus()}
  return self.clients.openWindow?self.clients.openWindow(target):undefined;
 }));
});
self.addEventListener('install',event=>{
 event.waitUntil(caches.open(SHELL_CACHE)
  .then(cache=>cache.addAll(APP_SHELL))
  .then(()=>self.skipWaiting()));
});
self.addEventListener('activate',event=>{
 event.waitUntil(Promise.all([
  caches.keys().then(names=>Promise.all(names.filter(name=>name.startsWith('pawdays-app-shell-')&&name!==SHELL_CACHE).map(name=>caches.delete(name)))),
  self.clients.claim()
 ]));
});
self.addEventListener('fetch',event=>{
 const request=event.request;
 if(request.method!=='GET')return;
 const url=new URL(request.url);
 if(url.origin!==self.location.origin)return;
 const scopePath=new URL(self.registration.scope).pathname;
 if(!url.pathname.startsWith(scopePath))return;
 const relative=url.pathname.slice(scopePath.length);
 if(relative===CALENDAR_PATH){event.respondWith(calendarResponse(url));return}
 // On navigations, serve only the pre-cached generic app shell as offline fallback.
 // A query-bearing online page may contain an Auth callback; NEVER cache its URL
 // or its response. Offline fallback contains no query-specific/private bytes.
 if(request.mode==='navigate'){
  if(relative&&relative!=='index.html')return;
  event.respondWith(fetch(request).then(async response=>{
   if(!url.search&&response.ok&&response.type==='basic'){
    const cache=await caches.open(SHELL_CACHE);
    await cache.put('./index.html',response.clone());
   }
   return response;
  }).catch(async()=>{
   const cache=await caches.open(SHELL_CACHE);
   return await cache.match('./index.html')||Response.error();
  }));
  return;
 }
 // Never cache query-bearing JS/assets or any non-allowlisted path.
 if(url.search)return;
 if(!PUBLIC_FILES.has(relative))return;
 // Network-first prevents old SW caches pinning obsolete previews or account config.
 event.respondWith(caches.open(SHELL_CACHE).then(async cache=>{
  try{
   const response=await fetch(request);
   if(response.ok&&response.type==='basic')await cache.put(request,response.clone());
   return response;
  }catch(error){
   return await cache.match(request)||Response.error();
  }
 }));
});

/* ---------- iCalendar (RFC 5545) builder — Asia/Taipei wall-clock times ---------- */
class IcsError extends Error{}
const ICS_WEEKDAYS=['MO','TU','WE','TH','FR','SA','SU'];
const ICS_LIMITS={events:20,title:120,description:1000,location:200,alarms:2,maxAlarmMin:10080};
const icsEnc=new TextEncoder();
function icsFail(message){throw new IcsError(message)}
function icsInt(n,lo,hi){return typeof n==='number'&&Number.isInteger(n)&&n>=lo&&n<=hi}
function icsStr(v,field,max,required=false){
 if(v===undefined||v===null||v===''){if(required)icsFail(field+' 必填');return undefined}
 if(typeof v!=='string')icsFail(field+' 格式錯誤');
 if([...v].length>max)icsFail(field+' 太長');
 return v;
}
function icsParseLocal(s){
 const m=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})$/.exec(s);
 if(!m)icsFail('開始時間格式錯誤');
 const [y,mo,d,h,mi]=m.slice(1).map(Number);
 const dt=new Date(Date.UTC(y,mo-1,d,h,mi));
 if(dt.getUTCFullYear()!==y||dt.getUTCMonth()!==mo-1||dt.getUTCDate()!==d||h>23||mi>59)icsFail('開始時間不是有效日期');
 return {y,mo,d,h,mi};
}
function icsValidate(raw){
 if(!raw||typeof raw!=='object')icsFail('資料格式錯誤');
 if(!Array.isArray(raw.events)||!raw.events.length)icsFail('沒有行程');
 if(raw.events.length>ICS_LIMITS.events)icsFail('行程太多');
 return {calName:icsStr(raw.calName,'行事曆名稱',60),events:raw.events.map(ev=>{
  if(!ev||typeof ev!=='object')icsFail('行程格式錯誤');
  const uid=icsStr(ev.uid,'uid',120,true);
  if(!/^[A-Za-z0-9._-]+$/.test(uid))icsFail('uid 格式錯誤');
  const title=icsStr(ev.title,'標題',ICS_LIMITS.title,true);
  const start=icsStr(ev.start,'開始時間',16,true);icsParseLocal(start);
  const durationMin=ev.durationMin===undefined?15:ev.durationMin;
  if(!icsInt(durationMin,1,1440))icsFail('時長錯誤');
  const alarms=ev.alarmsMin===undefined?[]:ev.alarmsMin;
  if(!Array.isArray(alarms)||alarms.length>ICS_LIMITS.alarms||alarms.some(a=>!icsInt(a,0,ICS_LIMITS.maxAlarmMin)))icsFail('提醒設定錯誤');
  let repeat;
  if(ev.repeat!==undefined){
   const r=ev.repeat;
   if(!r||typeof r!=='object'||!['DAILY','WEEKLY','MONTHLY','YEARLY'].includes(r.freq))icsFail('重複設定錯誤');
   const interval=r.interval===undefined?1:r.interval;
   if(!icsInt(interval,1,r.freq==='DAILY'?90:r.freq==='WEEKLY'?26:r.freq==='MONTHLY'?24:5))icsFail('重複間隔錯誤');
   let byDay;
   if(r.byDay!==undefined){
    if(r.freq!=='WEEKLY'||!Array.isArray(r.byDay)||!r.byDay.length||r.byDay.some(d=>!ICS_WEEKDAYS.includes(d)))icsFail('星期設定錯誤');
    byDay=ICS_WEEKDAYS.filter(d=>r.byDay.includes(d));
   }
   if(r.count!==undefined&&r.until!==undefined)icsFail('次數與結束日期只能擇一');
   if(r.count!==undefined&&!icsInt(r.count,1,366))icsFail('重複次數錯誤');
   if(r.until!==undefined){
    if(typeof r.until!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(r.until)||r.until<start.slice(0,10))icsFail('結束日期錯誤');
    icsParseLocal(r.until+'T00:00');
   }
   repeat={freq:r.freq,interval,byDay,count:r.count,until:r.until};
  }
  return {uid,title,start,durationMin,alarmsMin:alarms,repeat,
   description:icsStr(ev.description,'說明',ICS_LIMITS.description),
   location:icsStr(ev.location,'地點',ICS_LIMITS.location)};
 })};
}
const icsP2=n=>String(n).padStart(2,'0');
const icsLocal=p=>`${p.y}${icsP2(p.mo)}${icsP2(p.d)}T${icsP2(p.h)}${icsP2(p.mi)}00`;
const icsUtc=d=>d.toISOString().replace(/[-:]/g,'').replace(/\.\d{3}/,'');
function icsAddMinutes(p,min){const t=new Date(Date.UTC(p.y,p.mo-1,p.d,p.h,p.mi)+min*60000);return {y:t.getUTCFullYear(),mo:t.getUTCMonth()+1,d:t.getUTCDate(),h:t.getUTCHours(),mi:t.getUTCMinutes()}}
function icsEscape(s){return s.replace(/\\/g,'\\\\').replace(/;/g,'\\;').replace(/,/g,'\\,').replace(/\r\n|\r|\n/g,'\\n')}
function icsFold(line){
 if(icsEnc.encode(line).length<=75)return line;
 const out=[];let cur='',bytes=0,limit=75;
 for(const ch of line){const b=icsEnc.encode(ch).length;if(bytes+b>limit){out.push(cur);cur='';bytes=0;limit=74}cur+=ch;bytes+=b}
 out.push(cur);return out.join('\r\n ');
}
function icsRule(r){
 const parts=['FREQ='+r.freq];
 if(r.interval>1)parts.push('INTERVAL='+r.interval);
 if(r.byDay?.length)parts.push('BYDAY='+r.byDay.join(','));
 if(r.count)parts.push('COUNT='+r.count);
 // DTSTART has a TZID, so UNTIL must be UTC: the end of that Taipei day is 15:59:59Z.
 if(r.until){const [y,mo,d]=r.until.split('-').map(Number);parts.push('UNTIL='+icsUtc(new Date(Date.UTC(y,mo-1,d,23,59,59)-8*3600000)))}
 return parts.join(';');
}
function icsTrigger(min){if(!min)return 'PT0S';if(min%1440===0)return '-P'+min/1440+'D';if(min%60===0)return '-PT'+min/60+'H';return '-PT'+min+'M'}
function buildIcs(input,now=new Date()){
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//PawDays//PawDays Reminders//ZH-TW','CALSCALE:GREGORIAN','METHOD:PUBLISH'];
 if(input.calName)lines.push('X-WR-CALNAME:'+icsEscape(input.calName));
 lines.push('X-WR-TIMEZONE:Asia/Taipei','BEGIN:VTIMEZONE','TZID:Asia/Taipei','X-LIC-LOCATION:Asia/Taipei','BEGIN:STANDARD','TZOFFSETFROM:+0800','TZOFFSETTO:+0800','TZNAME:CST','DTSTART:19700101T000000','END:STANDARD','END:VTIMEZONE');
 const stamp=icsUtc(now);
 for(const ev of input.events){
  const start=icsParseLocal(ev.start),end=icsAddMinutes(start,ev.durationMin||15);
  lines.push('BEGIN:VEVENT','UID:'+ev.uid+'@pawdays.app','DTSTAMP:'+stamp,'DTSTART;TZID=Asia/Taipei:'+icsLocal(start),'DTEND;TZID=Asia/Taipei:'+icsLocal(end),'SUMMARY:'+icsEscape(ev.title));
  if(ev.repeat)lines.push('RRULE:'+icsRule(ev.repeat));
  if(ev.description)lines.push('DESCRIPTION:'+icsEscape(ev.description));
  if(ev.location)lines.push('LOCATION:'+icsEscape(ev.location));
  lines.push('TRANSP:TRANSPARENT','STATUS:CONFIRMED');
  // Apple-style alarms (UID + X-WR-ALARMUID): Apple's own exports keep their alarms when imported.
  ev.alarmsMin.forEach((min,i)=>{const aid=ev.uid+'-a'+i+'@pawdays.app';lines.push('BEGIN:VALARM','UID:'+aid,'X-WR-ALARMUID:'+aid,'TRIGGER:'+icsTrigger(min),'ACTION:DISPLAY','DESCRIPTION:'+icsEscape(ev.title),'END:VALARM')});
  lines.push('END:VEVENT');
 }
 lines.push('END:VCALENDAR');
 return lines.map(icsFold).join('\r\n')+'\r\n';
}
const NO_STORE={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'};
async function calendarResponse(url){
 // The app checks that THIS worker version is installed before offering the button.
 if(url.searchParams.get('probe')==='1')return new Response(null,{status:204,headers:{...NO_STORE,'X-PawDays-Calendar':'2'}});
 try{
  const key=url.searchParams.get('key'),draft=calendarDrafts.get(key);
  if(!draft||draft.expires<=Date.now()){calendarDrafts.delete(key);icsFail('連結已失效，請回 App 重新準備')}
  const client=await self.clients.get(draft.clientId);
  if(!client){calendarDrafts.delete(key);icsFail('請回 App 重新準備行事曆')}
  return new Response(draft.body,{status:200,headers:{...NO_STORE,'Content-Type':'text/calendar; charset=utf-8','Content-Disposition':'inline; filename="pawdays.ics"'}});
 }catch(error){
  const message=error instanceof IcsError?error.message:'無法建立行事曆檔案';
  const safe=message.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  return new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PawDays</title><body style="font:17px -apple-system,sans-serif;padding:24px;line-height:1.6"><p>無法加入行事曆：'+safe+'</p><p><a href="./">回到 PawDays 重新操作</a></p>',{status:400,headers:{...NO_STORE,'Content-Type':'text/html; charset=utf-8'}});
 }
}

