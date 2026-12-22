// Served in place of esm.sh/@supabase/supabase-js inside the lab. Same chain API the app uses; every call goes to the
// lab server, which runs it as the signed-in fake account under the real RLS rules.
const KEY='lab-session',session=()=>{const user=JSON.parse(localStorage.getItem(KEY)||'null');return user?{user,access_token:'lab'}:null};
async function send(path,body){try{const r=await fetch('/lab/'+path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({uid:session()?.user.id||null,...body})});return await r.json()}catch(e){return {data:null,error:{message:'TypeError: Failed to fetch',code:''}}}}
function builder(table){const c={table,op:null,filters:[],order:[]};const q={
 select(cols='*'){if(!c.op)c.op='select';c.cols=cols;c.returning=true;return q},
 insert(v){c.op='insert';c.values=v;return q},update(v){c.op='update';c.values=v;return q},delete(){c.op='delete';return q},
 order(k,o={}){c.order.push([k,o.ascending!==false]);return q},range(a,b){c.offset=a;c.limit=b-a+1;return q},limit(n){c.limit=n;return q},
 single(){c.single='one';return q},maybeSingle(){c.single='maybe';return q},then(a,b){return send('query',c).then(a,b)}};
 for(const op of ['eq','neq','gt','gte','lt','lte','is','in'])q[op]=(k,v)=>{c.filters.push([op,k,v]);return q};return q}
export function createClient(){const listeners=[];return {
 from:builder,rpc:(fn,args)=>send('rpc',{fn,args}),functions:{invoke:async()=>({data:null,error:{message:'not in lab'}})},
 auth:{getSession:async()=>({data:{session:session()},error:null}),getUser:async()=>({data:{user:session()?.user||null},error:null}),getUserIdentities:async()=>({data:{identities:[]},error:null}),
  onAuthStateChange(fn){listeners.push(fn);return {data:{subscription:{unsubscribe(){}}}}},
  async signOut(){localStorage.removeItem(KEY);for(const fn of listeners)fn('SIGNED_OUT',null);return {error:null}}},
 storage:{from:bucket=>({createSignedUrl:(path,ttl)=>send('sign',{bucket,path,ttl}),upload:(path)=>send('upload',{bucket,path}),remove:paths=>send('remove',{bucket,paths}),list:async()=>({data:[],error:null}),download:async()=>({data:null,error:{message:'not in lab'}})})}}}
