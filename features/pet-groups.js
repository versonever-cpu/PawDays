/* Pet groups are a collection of pets owned by one account.
   This is not family sharing: no invites, roles, or other people.
   The generated copy in app.js is what the browser runs. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysPetGroups=api})(globalThis,function(){
'use strict';
const GUEST_KEY='pawdays-pet-groups-v1:guest';
const LIMITS=Object.freeze({groups:20,members:10,name:40});
const LOCALES=Object.freeze(['zh-TW','zh-CN','yue','en','ja','ko']);
const COPY=Object.freeze({
 'zh-TW':{
  'filter.label':'依群組篩選',
  'filter.all':'全部毛孩',
  'filter.empty':'這個群組裡目前沒有毛孩。',
  'filter.note':'群組只是把你的毛孩放在一起，不會邀請家人，也不會分享紀錄。',
  'search.group':'先選群組（可略過）',
  'search.outside':'這隻毛孩不在所選群組'
 },
 'zh-CN':{
  'filter.label':'按群组筛选',
  'filter.all':'全部宠物',
  'filter.empty':'这个群组里目前没有宠物。',
  'filter.note':'群组只是把你的宠物放在一起，不会邀请家人，也不会分享记录。',
  'search.group':'先选群组（可留空）',
  'search.outside':'这只宠物不在所选群组'
 },
 'yue':{
  'filter.label':'按群組篩',
  'filter.all':'全部毛孩',
  'filter.empty':'呢個群組而家冇毛孩。',
  'filter.note':'群組只係將你嘅毛孩放埋一齊，唔會邀請屋企人，亦唔會分享紀錄。',
  'search.group':'先揀群組（可以留空）',
  'search.outside':'呢隻毛孩唔喺你揀嘅群組'
 },
 'en':{
  'filter.label':'Filter by group',
  'filter.all':'All pets',
  'filter.empty':'This group has no pets right now.',
  'filter.note':'A group only organizes your pets. It does not invite people or share records.',
  'search.group':'Group (optional)',
  'search.outside':'That pet is not in the selected group'
 },
 'ja':{
  'filter.label':'グループで絞り込む',
  'filter.all':'すべてのペット',
  'filter.empty':'このグループにはまだペットがいません。',
  'filter.note':'グループは自分のペットをまとめるだけです。家族の招待や記録の共有はしません。',
  'search.group':'グループ（任意）',
  'search.outside':'このペットは選んだグループにいません'
 },
 'ko':{
  'filter.label':'그룹으로 보기',
  'filter.all':'모든 반려동물',
  'filter.empty':'이 그룹에는 아직 반려동물이 없습니다.',
  'filter.note':'그룹은 내 반려동물을 모아 두는 목록입니다. 가족을 초대하거나 기록을 공유하지 않습니다.',
  'search.group':'그룹 (선택)',
  'search.outside':'선택한 그룹에 없는 반려동물입니다'
 }
});
function text(locale,key){const pack=COPY[locale]||COPY['zh-TW'];return pack[key]||COPY['zh-TW'][key]||key}
function readLive(raw,petIds){
 const pets=new Set(Array.isArray(petIds)?petIds:[]);
 const groups=(Array.isArray(raw?.groups)?raw.groups:[]).filter(g=>g&&typeof g.id==='string'&&typeof g.name==='string'&&g.name.trim())
  .slice(0,LIMITS.groups).map(g=>({id:g.id,name:g.name.trim().slice(0,LIMITS.name),members:[...new Set(Array.isArray(g.members)?g.members:[])].filter(id=>pets.has(id)).slice(0,LIMITS.members)}));
 return {groups,batches:(Array.isArray(raw?.batches)?raw.batches:[]).filter(x=>typeof x==='string').slice(-100)};
}
function validateBackup(raw,petIds){
 if(!petIds||typeof petIds.has!=='function')throw Error('備份的寵物群組格式不正確');
 if(!Array.isArray(raw)||!raw.length||raw.length>LIMITS.groups)throw Error('備份的寵物群組數量或格式不正確');
 const ids=new Set(),names=new Set();
 return raw.map(g=>{
  if(!g||typeof g!=='object'||Array.isArray(g)||Object.keys(g).some(k=>!['id','name','members'].includes(k)))throw Error('備份的寵物群組格式不正確');
  if(typeof g.id!=='string'||!/^[a-zA-Z0-9_-]{1,128}$/.test(g.id)||ids.has(g.id))throw Error('備份的寵物群組 ID 重複或不正確');
  if(typeof g.name!=='string'||!g.name.trim()||g.name!==g.name.trim()||g.name.length>LIMITS.name||names.has(g.name))throw Error('備份的寵物群組名稱重複或不正確');
  if(!Array.isArray(g.members)||g.members.length<2||g.members.length>LIMITS.members||new Set(g.members).size!==g.members.length||g.members.some(m=>typeof m!=='string'||!petIds.has(m)))throw Error('備份的寵物群組成員不在這份備份裡');
  ids.add(g.id);names.add(g.name);return {id:g.id,name:g.name,members:[...g.members]};
 });
}
function filterPets(pets,groups,groupId){
 const list=Array.isArray(pets)?pets:[];
 if(!groupId)return list.slice();
 const group=Array.isArray(groups)?groups.find(g=>g&&g.id===groupId):null;
 if(!group)return list.slice();
 const members=new Set(group.members||[]);
 return list.filter(p=>p&&members.has(p.id));
}
return Object.freeze({GUEST_KEY,LIMITS,LOCALES,text,readLive,validateBackup,filterPets,separateFromFamily:true});
});
