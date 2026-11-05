/* Memory lane helpers for PD-10. Pure checks only: no network, no storage, no photo bytes. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysMemoryLane=api})(globalThis,function(){
'use strict';
const LEGEND=Object.freeze([
 Object.freeze({mark:'記',label:'已記錄',hint:'已經發生、飼主留下的內容'}),
 Object.freeze({mark:'計',label:'計畫',hint:'回診、用藥或例行照護的安排；未打卡不代表已完成'})
]);
function fail(message){throw Error(message)}
function isDay(day){
 if(typeof day!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(day))return false;
 const [y,m,d]=day.split('-').map(Number),dt=new Date(Date.UTC(y,m-1,d));
 return dt.getUTCFullYear()===y&&dt.getUTCMonth()===m-1&&dt.getUTCDate()===d;
}
function filterByDay(rows,day,getDay){
 if(!Array.isArray(rows)||typeof getDay!=='function')fail('回憶清單不正確');
 if(!day)return rows.slice();
 if(!isDay(day))fail('日期格式不正確');
 return rows.filter(row=>getDay(row)===day);
}
function partition(events){
 if(!Array.isArray(events))fail('月曆項目不正確');
 const actual=[],planned=[];
 for(const event of events){
  if(!event||typeof event!=='object'||Array.isArray(event))fail('月曆項目不正確');
  (event.planned===true?planned:actual).push(event);
 }
 return {actual,planned};
}
function dayMarks(events){
 const {actual,planned}=partition(events),bits=[];
 if(actual.length)bits.push(actual.length+' 記');
 if(planned.length)bits.push(planned.length+' 計');
 return {actual:actual.length,planned:planned.length,text:bits.join(' · '),aria:bits.length?bits.join('、'):'沒有紀錄或安排'};
}
function summary(diaryCount,photoCount){
 if(!Number.isSafeInteger(diaryCount)||diaryCount<0||!Number.isSafeInteger(photoCount)||photoCount<0)fail('回憶數量不正確');
 return '這隻毛孩目前有 '+diaryCount+' 篇日記、'+photoCount+' 張照片。切換日記、相簿、月曆不會改編號或照片歸屬。';
}
function safetyNote(mode){
 if(mode==='cloud')return '只讀取這一頁、這一隻毛孩的限時連結。失敗時不會改顯示其他毛孩或帳號的縮圖，也不會因為打開相簿而重新上傳。';
 return '照片留在這台裝置。打開相簿或月曆不會上傳。每次只讀畫面上的照片；換毛孩後不會顯示上一隻的縮圖。';
}
function samePet(assetPetId,currentPetId){return typeof assetPetId==='string'&&assetPetId.length>0&&assetPetId===currentPetId}
function viewPhotoPlan(mode,tab,hasUrl){
 if(hasUrl)return 'ready';
 if(mode==='cloud'&&tab==='gallery')return 'page';
 return 'one';
}
return {LEGEND,isDay,filterByDay,partition,dayMarks,summary,safetyNote,samePet,viewPhotoPlan};
});
if(typeof module==='object'&&module.exports&&require.main===module&&String(process.argv[1]||'').endsWith('memory-lane.js')){
 const api=module.exports,events=[{id:'a',planned:false},{id:'b',planned:true},{id:'c',planned:true}];
 const parts=api.partition(events);
 if(parts.actual.length!==1||parts.planned.length!==2||parts.actual[0]!==events[0])throw Error('記與計沒有分開');
 const marks=api.dayMarks(events);
 if(marks.text!=='1 記 · 2 計'||marks.aria!=='1 記、2 計'||api.dayMarks([]).aria!=='沒有紀錄或安排')throw Error('日期格標記不正確');
 if(api.filterByDay([{day:'2026-11-01'},{day:'2026-11-02'}],'',r=>r.day).length!==2)throw Error('空白篩選應保留全部');
 if(api.filterByDay([{day:'2026-11-01'},{day:'2026-11-02'}],'2026-11-02',r=>r.day).length!==1)throw Error('日期篩選不正確');
 let bad=false;try{api.filterByDay([],'2026-02-31',r=>r)}catch{bad=true}if(!bad)throw Error('不存在的日期應被拒絕');
 if(!api.samePet('pet-a','pet-a')||api.samePet('pet-a','pet-b')||api.summary(1,2).includes('不會改編號')===false)throw Error('毛孩或摘要不正確');
 if(api.viewPhotoPlan('guest','calendar',false)!=='one'||api.viewPhotoPlan('cloud','gallery',false)!=='page'||api.viewPhotoPlan('cloud','calendar',true)!=='ready')throw Error('照片讀取方式不正確');
 if(api.LEGEND.map(item=>item.mark).join('')!=='記計'||api.safetyNote('guest').includes('不會上傳')===false||api.safetyNote('cloud').includes('其他毛孩')===false)throw Error('圖例或安全說明不正確');
 const frozen=Object.isFrozen(api.LEGEND)&&Object.isFrozen(api.LEGEND[0]);
 if(!frozen)throw Error('圖例不應在畫面流程中被改寫');
 console.log('PASS memory-lane');
}
