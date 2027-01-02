/* Versioned relationships only. Existing media assets retain their bytes and ownership. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysRecordPhotos=api})(globalThis,function(){
 'use strict';
 const SCHEMA='pawdays-record-photos',TABLES=['health_records','fund_transactions','custom_tracking'];
 const clone=x=>JSON.parse(JSON.stringify(x));
 const fail=s=>{throw Error(s)};
 function object(x,keys){if(!x||typeof x!=='object'||Array.isArray(x)||![Object.prototype,null].includes(Object.getPrototypeOf(x))||Object.keys(x).length!==keys.length||keys.some(k=>!Object.hasOwn(x,k)))fail('Photo relationship fields are not valid.');}
 function id(x){if(typeof x!=='string'||!/^[a-zA-Z0-9_-]{1,128}$/.test(x))fail('Photo relationship ID is not valid.');return x;}
 function caption(x){if(typeof x!=='string'||x.length>120||/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(x))fail('Photo captions can contain up to 120 characters.');return x;}
 function stamp(x){if(typeof x!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(x)||!Number.isFinite(Date.parse(x))||new Date(x).toISOString()!==x)fail('The photo attachment time is not valid.');return x;}
 function key(table,recordId){if(!TABLES.includes(table))fail('This record type does not support photo relationships.');return table+':'+id(recordId);}
 function empty(){return {schema:SCHEMA,version:1,revision:0,links:[]};}
 function validate(raw){
  object(raw,['schema','version','revision','links']);if(raw.schema!==SCHEMA||raw.version!==1||!Number.isSafeInteger(raw.revision)||raw.revision<0||!Array.isArray(raw.links)||raw.links.length>100)fail('The photo relationship version or limit is not valid.');
  const records=new Set();for(const row of raw.links){object(row,['table','record_id','photos']);const k=key(row.table,row.record_id);if(records.has(k))fail('A record appears twice in photo relationships.');records.add(k);if(!Array.isArray(row.photos)||!row.photos.length||row.photos.length>3)fail('Attach between 1 and 3 photos to each record.');const assets=new Set();for(const photo of row.photos){object(photo,['asset_id','caption','added_at']);id(photo.asset_id);caption(photo.caption);stamp(photo.added_at);if(assets.has(photo.asset_id))fail('This photo is already attached to the record.');assets.add(photo.asset_id);}}
  if(new TextEncoder().encode(JSON.stringify(raw)).length>65536)fail('Photo relationships exceed the local limit.');return clone(raw);
 }
 function rows(context,table){const found=context?.records?.[table];if(!Array.isArray(found))fail('The source records are unavailable.');return found;}
 function record(context,table,recordId){key(table,recordId);const found=rows(context,table).find(r=>r.id===recordId);if(!found||found.pet_id!==context.pet_id)fail('This record is missing or belongs to another pet.');return found;}
 function asset(context,assetId){id(assetId);const found=context?.assets?.find(r=>r.id===assetId);if(!found||found.pet_id!==context.pet_id||!['image/jpeg','image/png','image/webp'].includes(found.mime_type))fail('This photo is unavailable for the selected pet.');return found;}
 function inspect(raw,context){const doc=validate(raw);return doc.links.map(link=>{let source=true;try{record(context,link.table,link.record_id)}catch{source=false}return {...link,source_present:source,photos:link.photos.map((p,index)=>{let present=true;try{asset(context,p.asset_id)}catch{present=false}return {...p,position:index+1,cover:index===0,metadata_present:present}})};});}
 function apply(raw,context,command,now=new Date().toISOString()){
  const doc=validate(raw);object(command,['kind','table','record_id','base','values']);if(command.base!==doc.revision)fail('Photo relationships changed. Reopen the record.');if(context?.mode!=='guest')fail('These photo relationships are currently available in local mode only.');id(context.pet_id);record(context,command.table,command.record_id);stamp(now);
  const k=key(command.table,command.record_id);let row=doc.links.find(r=>key(r.table,r.record_id)===k),photos=row?.photos||[],changed=false;
  const find=assetId=>{const i=photos.findIndex(p=>p.asset_id===assetId);if(i<0)fail('This attachment no longer exists.');return i;};
  const add=values=>{object(values,['asset_id','caption']);asset(context,values.asset_id);caption(values.caption);if(photos.some(p=>p.asset_id===values.asset_id))fail('This photo is already attached to the record.');if(photos.length>=3)fail('A record can have up to 3 photos.');photos.push({asset_id:values.asset_id,caption:values.caption,added_at:now});changed=true;};
  const v=command.values;
  if(command.kind==='attach')add(v);
  else if(command.kind==='attach_many'){object(v,['photos']);if(!Array.isArray(v.photos)||!v.photos.length||v.photos.length>3)fail('Choose between 1 and 3 photos.');for(const photo of v.photos)add(photo);}
  else if(command.kind==='caption'){object(v,['asset_id','caption']);const i=find(v.asset_id);caption(v.caption);changed=photos[i].caption!==v.caption;photos[i].caption=v.caption;}
  else if(command.kind==='move'){object(v,['asset_id','position']);const i=find(v.asset_id);if(!Number.isSafeInteger(v.position)||v.position<0||v.position>=photos.length)fail('Choose a valid photo position.');changed=i!==v.position;const [p]=photos.splice(i,1);photos.splice(v.position,0,p);}
  else if(command.kind==='cover'){object(v,['asset_id']);const i=find(v.asset_id);changed=i!==0;const [p]=photos.splice(i,1);photos.unshift(p);}
  else if(command.kind==='replace'){object(v,['asset_id','replacement_id']);const i=find(v.asset_id);asset(context,v.replacement_id);if(photos.some(p=>p.asset_id===v.replacement_id))fail('The replacement photo is already attached.');photos[i]={...photos[i],asset_id:v.replacement_id,added_at:now};changed=true;}
  else if(command.kind==='detach'){object(v,['asset_id']);photos.splice(find(v.asset_id),1);changed=true;}
  else if(command.kind==='clear'){if(v!==null)fail('Clear does not accept extra fields.');changed=photos.length>0;photos=[];}
  else fail('Unsupported photo relationship action.');
  if(!changed)return doc;if(row)row.photos=photos;else if(photos.length)doc.links.push({table:command.table,record_id:command.record_id,photos});doc.links=doc.links.filter(r=>r.photos.length);if(doc.revision===Number.MAX_SAFE_INTEGER)fail('Photo relationship revision is exhausted.');doc.revision++;return validate(doc);
 }
 function forRecord(raw,table,recordId){const k=key(table,recordId);return validate(raw).links.find(r=>key(r.table,r.record_id)===k)?.photos||[];}
 function references(raw,assetId){id(assetId);return validate(raw).links.filter(r=>r.photos.some(p=>p.asset_id===assetId)).map(r=>({table:r.table,record_id:r.record_id}));}
 function portable(raw,context){const doc=validate(raw);for(const link of doc.links){record(context,link.table,link.record_id);for(const photo of link.photos)asset(context,photo.asset_id);}return doc;}
 return Object.freeze({TABLES:Object.freeze(TABLES),empty,validate,apply,inspect,forRecord,references,portable});
});
