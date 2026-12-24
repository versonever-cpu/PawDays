// Local-only stand-in for hosting + PostgREST + Storage signing. The app files are served unmodified except config.js
// (points nowhere real) and app.js (import URL of the
// Supabase client; one appended line lets tests read module-scoped state).
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {asUser} from './db.mjs';
const root=new URL('../..',import.meta.url),TYPES={js:'text/javascript',mjs:'text/javascript',css:'text/css',html:'text/html',png:'image/png',webmanifest:'application/manifest+json'};
const id=s=>{if(!/^[a-z_][a-z0-9_]*$/.test(s))throw Error('bad identifier '+s);return '"'+s+'"'};
const OPS={eq:'=',neq:'<>',gt:'>',gte:'>=',lt:'<',lte:'<='};
const lit=v=>v!==null&&typeof v==='object'?JSON.stringify(v):v;
async function query(tx,c){const p=[],arg=v=>'$'+p.push(v);
 // Typed through json_populate_record, so the values are cast exactly by column type (as PostgREST does).
 const rec=()=>`jsonb_populate_record(null::public.${id(c.table)},${arg(JSON.stringify(c.values))}::text::jsonb)`;
 const where=()=>c.filters.length?' where '+c.filters.map(([op,k,v])=>op==='is'?id(k)+' is '+(v===null?'null':v?'true':'false'):op==='in'?id(k)+'::text = any('+arg(v.map(String))+'::text[])':id(k)+'::text '+(op==='eq'||op==='neq'?OPS[op]+arg(String(v))+'::text':'is not null and '+id(k)+OPS[op]+arg(lit(v)))).join(' and '):'';
 const cols=!c.cols||c.cols==='*'?'*':c.cols.split(',').map(s=>id(s.trim())).join(',');let sql;
 if(c.op==='select')sql=`select ${cols} from public.${id(c.table)}`+where()+(c.order.length?' order by '+c.order.map(([k,a])=>id(k)+(a?'':' desc')).join(','):'')+(c.limit?` limit ${+c.limit} offset ${+(c.offset||0)}`:'');
 else if(c.op==='insert'){const ks=Object.keys(c.values).map(id);sql=`insert into public.${id(c.table)}(${ks}) select ${ks} from ${rec()}`}
 else if(c.op==='update'){const ks=Object.keys(c.values).map(id);const r=rec();sql=`update public.${id(c.table)} set `+ks.map(k=>`${k}=(select ${k} from ${r})`).join(',')+where()}
 else sql=`delete from public.${id(c.table)}`+where();
 if(c.op!=='select'&&c.returning)sql+=' returning '+cols;
 const rows=(await tx.query(sql,p)).rows;
 if(c.single){if(rows.length===1)return rows[0];if(c.single==='maybe'&&!rows.length)return null;throw Object.assign(Error('JSON object requested, multiple (or no) rows returned'),{code:'PGRST116'})}
 return c.returning||c.op==='select'?rows:null}
export async function startLab(db){
 const lab={cloud:true,fail:null,loseNextReply:null,log:[],cut:0};let open=0,last=0;
 // Resolves once no app request has been open for 150 ms. Reloading earlier cuts a read off, and Playwright's WebKit
 // reports the cut read as a page error ("due to access control checks") although the app handles it.
 lab.idle=async(ms=8000)=>{const end=Date.now()+ms;while((open||Date.now()-last<150)&&Date.now()<end)await new Promise(r=>setTimeout(r,20))};
 const api={query:(tx,b)=>query(tx,b),
  rpc:async(tx,{fn,args={}})=>{const ks=Object.keys(args);return (await tx.query(`select public.${id(fn)}(${ks.map((k,i)=>id(k)+'=>$'+(i+1))}) r`,ks.map(k=>lit(args[k])))).rows[0].r},
  sign:async(tx,{bucket,path})=>{const r=await tx.query('select 1 from storage.objects where bucket_id=$1 and name=$2',[bucket,path]);if(!r.rows.length)throw Error('Object not found');return {signedUrl:'/icons/icon-192.png?signed='+encodeURIComponent(path)}},
  upload:async(tx,{bucket,path,uid})=>{await tx.query('insert into storage.objects(bucket_id,name,owner) values($1,$2,$3)',[bucket,path,uid]);return {path}},
  remove:async(tx,{bucket,paths})=>(await tx.query('delete from storage.objects where bucket_id=$1 and name=any($2) returning name',[bucket,paths])).rows};
 const server=createServer(async(req,res)=>{const path=new URL(req.url,'http://x').pathname;
  try{if(path.startsWith('/lab/')&&req.method==='POST'){
    open++;res.on('close',()=>{open--;last=Date.now();if(!res.writableFinished&&!req.socket.labCut)lab.cut++});const cut=()=>{req.socket.labCut=true;req.socket.destroy()};
    let raw='';for await(const d of req)raw+=d;const b=JSON.parse(raw),kind=path.slice(5);
    if(!lab.cloud)return cut();if(lab.fail&&lab.fail===b.table){res.writeHead(200,{'content-type':'application/json'});return res.end(JSON.stringify({data:null,error:{message:'lab failure',code:'57014'}}))}
    let out;try{out={data:await asUser(db,b.uid,tx=>api[kind](tx,b)),error:null}}catch(e){out={data:null,error:{message:e.message,code:e.code||''}}}
    lab.log.push({uid:b.uid,kind,table:b.table||b.fn||b.path,op:b.op,error:out.error?.message||null});
    if(lab.loseNextReply&&lab.loseNextReply===(b.fn||b.table)){lab.loseNextReply=null;
     // Headers first, then cut: Chromium silently resends a POST whose reused connection died before any reply byte.
     res.writeHead(200,{'content-type':'application/json','content-length':'999'});res.write('{');return setTimeout(cut,50)}
    res.writeHead(200,{'content-type':'application/json'});return res.end(JSON.stringify(out))}
   let body,type=TYPES[path.split('.').pop()]||'text/html';
   if(path==='/config.js')body='window.PAWDAYS_CONFIG={supabaseUrl:"https://lab.invalid",supabasePublishableKey:"sb_publishable_lab"};';
   // WebKitGTK windows cannot be 320 px wide, so that engine runs the app in a same-origin frame of the exact width.
   else if(path==='/lab/frame')body='<!doctype html><body style="margin:0"><iframe id="app" style="border:0;width:'+(+new URL(req.url,'http://x').searchParams.get('w'))+'px;height:844px"></iframe>',type='text/html';
   else if(path==='/lab/client.mjs')body=await readFile(new URL('client.mjs',import.meta.url));
   else{body=await readFile(new URL('.'+(path==='/'?'/index.html':path),root));if(path==='/app.js')body=String(body).replaceAll('https://esm.sh/@supabase/supabase-js@2.118.0','/lab/client.mjs')+'\n;globalThis.__lab=s=>eval(s);'}
   res.writeHead(200,{'content-type':type,'cache-control':'no-store'});res.end(body)}catch(e){res.writeHead(404);res.end(String(e.message))}});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));lab.url='http://127.0.0.1:'+server.address().port+'/';lab.close=()=>{server.closeAllConnections();server.close()};return lab}
