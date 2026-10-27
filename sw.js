/* PawDays app shell only. No private records, authentication responses, or cross-origin assets are cached. */
const SHELL_CACHE='pawdays-app-shell-v2.4.0';
const APP_SHELL=[
 './index.html','./app.js','./backup.js','./style.css','./config.js',
 './manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png','./icons/apple-touch-icon.png'
];
const PUBLIC_FILES=new Set(APP_SHELL.map(path=>path.replace(/^\.\//,'')));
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
