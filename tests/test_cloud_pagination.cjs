/* Tests deterministic cloud pagination without Supabase or network. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('app.js','utf8');
const section=source.match(/async function readCloudTable\(client,table\)\{[\s\S]*?(?=\nasync function refreshGalleryPhotos\()/);
assert.ok(section,'readCloudTable should be independently testable');
const ctx={};
vm.runInNewContext(section[0]+'\nthis.readCloudTable=readCloudTable;',ctx);
const rows=Array.from({length:1201},(_,i)=>({id:String(i).padStart(4,'0')}));
const ranges=[];
const client={from(table){
 assert.equal(table,'diary_entries');
 return {select(columns){
  assert.equal(columns,'*');
  return {order(key,{ascending}){
   assert.equal(key,'id');assert.equal(ascending,true);
   return {async range(start,end){
    ranges.push([start,end]);
    return {data:rows.slice(start,end+1),error:null};
   }};
  }};
 }};
}};
(async()=>{
 const out=await ctx.readCloudTable(client,'diary_entries');
 assert.equal(out.length,1201);
 assert.deepEqual(ranges,[[0,499],[500,999],[1000,1499]]);
 const errClient={from:()=>({select:()=>({order:()=>({range:async()=>({data:null,error:{message:'offline'}})})})})};
 await assert.rejects(ctx.readCloudTable(errClient,'diary_entries'),/offline/);
 const big=Array.from({length:10001},(_,i)=>({id:String(i)}));
 const bigClient={from:()=>({select:()=>({order:()=>({range:async(a,b)=>({data:big.slice(a,b+1)})})})})};
 await assert.rejects(ctx.readCloudTable(bigClient,'diary_entries'),/上限/);
 console.log('PASS cloud paginated 1201, fail-closed network errors and safety cap');
})().catch(e=>{console.error(e);process.exitCode=1});
