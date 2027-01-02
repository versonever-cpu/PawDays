// One tiny page API: Chromium or WebKit (engine pw-webkit) through Playwright, WebKit through WebKitGTK's own WebKitWebDriver
// (W3C protocol, no extra package). WebKitGTK is a real WebKit engine but not Safari and not an iPhone.
import {spawn} from 'node:child_process';
import {createRequire} from 'node:module';
import {writeFile} from 'node:fs/promises';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const until=async(page,fn,args,label,ms=8000)=>{const end=Date.now()+ms;let last;while(Date.now()<end){try{if(await page.eval(fn,...args))return}catch(e){last=e}await wait(80)}throw Error('timed out waiting for '+label+(last?' ('+last.message+')':''))};
// Runs inside app.js's module scope once the app has loaded, so tests can read its state.
const inApp=fn=>`(globalThis.__lab?__lab(${JSON.stringify('('+fn+')')}):(${fn}))`;
const common=page=>Object.assign(page,{
 until:(fn,label,...args)=>until(page,fn,args,label),
 see:sel=>until(page,s=>{const n=document.querySelector(s);return !!n&&n.getClientRects().length>0},[sel],sel),
 text:(sel='body')=>page.eval(s=>document.querySelector(s)?.innerText||'',sel)});
export async function launchChromium(engine='chromium'){
 const need=createRequire(import.meta.url);let pw;try{pw=need('playwright')}catch{pw=need('playwright-core')} /* CI has the core package only */
 const browser=engine==='pw-webkit'?await pw.webkit.launch():await pw.chromium.launch(process.env.PAWDAYS_CHROMIUM?{executablePath:process.env.PAWDAYS_CHROMIUM}:{});
 return {name:(engine==='pw-webkit'?'Playwright WebKit ':'Chromium ')+browser.version(),close:()=>browser.close(),async open(width,base){
  const ctx=await browser.newContext({viewport:{width,height:844},locale:'zh-TW',timezoneId:'Asia/Taipei',deviceScaleFactor:2}),p=await ctx.newPage(),errors=[],blocked=[];
  await ctx.route(u=>!u.href.startsWith(base),r=>{blocked.push(r.request().url());return r.abort()});p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(8000);
  return common({errors,blocked,goto:u=>p.goto(u),reload:()=>p.reload(),eval:(fn,...a)=>p.evaluate(`${inApp(fn)}(...${JSON.stringify(a)})`),click:s=>p.locator(s).first().click(),fill:(s,v)=>p.locator(s).first().fill(v),
   shot:f=>p.screenshot({path:f}),offline:async on=>{await ctx.setOffline(on)},pageErrors:async()=>errors.splice(0),close:()=>ctx.close()})}}}
export async function launchWebKit(){
 const display=':'+(90+process.pid%800),xvfb=spawn('Xvfb',[display,'-screen','0','1400x1200x24'],{stdio:'ignore'}),procs=[xvfb];let next=20000+process.pid*16%20000,name='WebKitGTK';await wait(700);
 return {get name(){return name},close:async()=>{for(const p of procs)p.kill()},async open(width,base){
  const port=next++,drv=spawn('WebKitWebDriver',['--port='+port],{stdio:'ignore',env:{...process.env,DISPLAY:display,WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS:'1',WEBKIT_DISABLE_COMPOSITING_MODE:'1',TZ:'Asia/Taipei',LANG:'C.UTF-8',http_proxy:'',https_proxy:'',HTTP_PROXY:'',HTTPS_PROXY:'',no_proxy:'*'}});procs.push(drv);
  const call=async(m,path,body)=>{const r=await fetch('http://127.0.0.1:'+port+path,{method:m,body:body===undefined?undefined:JSON.stringify(body)}),j=await r.json();if(j.value?.error)throw Error(j.value.error+': '+j.value.message);return j.value};
  let s;for(let i=0;;i++)try{s=await call('POST','/session',{capabilities:{alwaysMatch:{browserName:'MiniBrowser','webkitgtk:browserOptions':{binary:process.env.PAWDAYS_MINIBROWSER||'/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser',args:['--automation']}}}});break}catch(e){if(i>25)throw e;await wait(200)}
  name='WebKitGTK '+s.capabilities.browserVersion;const S='/session/'+s.sessionId,errors=[],blocked=[];
  const run=async(fn,...a)=>{const r=await call('POST',S+'/execute/async',{script:`const d=arguments[arguments.length-1];Promise.resolve().then(()=>${inApp(fn)}(...arguments[0])).then(v=>d({v:v===undefined?null:v}),e=>d({e:String(e&&e.message||e)}))`,args:[a]});if(r.e)throw Error(r.e);return r.v};
  const el=async css=>Object.values(await call('POST',S+'/element',{using:'css selector',value:css}))[0];
  await call('POST',S+'/window/rect',{width:Math.max(width+20,500),height:1000});await call('POST',S+'/url',{url:base+'lab/frame?w='+width});
  const top=()=>call('POST',S+'/frame',{id:null}),enter=async()=>{await top();const f=await call('POST',S+'/element',{using:'css selector',value:'#app'});await call('POST',S+'/frame',{id:f});return f};
  const hook=()=>run(()=>{if(window.__errs)return;window.__errs=[];addEventListener('error',e=>__errs.push(e.message))}).catch(()=>{});
  const load=async js=>{await enter();await run(()=>{window.__old=1}).catch(()=>{});await top();await run(js[0],...js[1]);await enter();await until({eval:run},()=>!window.__old&&document.readyState==='complete',[],'page load');await hook()};
  const page=common({errors,blocked,goto:async u=>{const here=await enter().then(()=>run(()=>location.href)).catch(()=>'');if(u.includes('#')&&here.split('#')[0]===u.split('#')[0])return run(h=>{location.hash=h},new URL(u).hash);return load([v=>{document.querySelector('#app').src=v},[u]])},
   reload:()=>load([()=>{document.querySelector('#app').contentWindow.location.reload()},[]]),eval:run,
   click:async css=>{const e=await el(css);await run(c=>document.querySelector(c).scrollIntoView({block:'center'}),css);await call('POST',S+'/element/'+e+'/click',{})},
   fill:async(css,v)=>{const e=await el(css);await call('POST',S+'/element/'+e+'/clear',{});await call('POST',S+'/element/'+e+'/value',{text:v})},
   shot:async f=>{await top();const e=await el('#app');await writeFile(f,Buffer.from(await call('GET',S+'/element/'+e+'/screenshot'),'base64'));await enter()},
   offline:async on=>{await run(v=>{Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>!v});dispatchEvent(new Event(v?'offline':'online'))},on)},
   pageErrors:()=>run(()=>window.__errs||[]),close:async()=>{await call('DELETE',S).catch(()=>{});drv.kill()}});return page}}}
