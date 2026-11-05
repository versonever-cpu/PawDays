/* First-run choices for PD-02. The generated copy in app.js is what the browser runs. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PawDaysOnboarding=api})(globalThis,function(){
'use strict';
const CHOICES=['date','approx','unknown'];
function storageKey(mode,ownerId){
 const cloud=mode==='cloud';
 const owner=cloud&&typeof ownerId==='string'&&ownerId?ownerId:'guest';
 return 'pawdays-onboarding-v1:'+JSON.stringify([cloud?'cloud':'guest',owner]);
}
function isDismissed(raw){
 if(typeof raw!=='string'||raw.length>80)return false;
 try{const value=JSON.parse(raw);return !!value&&value.v===1&&value.skipped===true&&Object.keys(value).every(key=>key==='v'||key==='skipped')}catch{return false}
}
function dismissValue(){return JSON.stringify({v:1,skipped:true})}
function showWelcome({petCount,mode,cloudReady,dismissed}){
 if(Number(petCount)>0||dismissed)return false;
 if(mode==='cloud'&&!cloudReady)return false;
 return true;
}
function welcomeHtml(){
 return '<div class="empty" data-onboarding="welcome"><p>第一次使用只要填名字，再選貓或狗，就能進到今日首頁。照片、生日、品種和提醒都可以略過，之後再補。</p><button type="button" class="button" data-action="addPet">建立第一隻毛孩</button><button type="button" class="button outline" data-action="onboardingSkip">先略過，稍後再補</button></div>';
}
function laterHtml(){
 return '<div class="empty" data-onboarding="later"><p>還沒有毛孩。下一步：建立一隻，今日首頁就能開始記錄。</p><button type="button" class="button" data-action="addPet">＋ 建立毛孩檔案</button></div>';
}
function loadingHtml(){
 return '<div class="empty" data-onboarding="loading"><p>正在讀取這個帳號的毛孩。讀取完成後，若還沒有毛孩，可以建立第一隻，或先略過。</p></div>';
}
function emptyPetHtml(opts){
 if(opts?.mode==='cloud'&&!opts.cloudReady)return loadingHtml();
 return showWelcome(opts)?welcomeHtml():laterHtml();
}
function initialAgeChoice(hasBirthday,hasEstimate){return hasBirthday?'date':hasEstimate?'approx':'unknown'}
function choiceButtons(selected){
 const items=[['date','知道生日'],['approx','大約幾歲'],['unknown','先不填']];
 if(!items.some(([id])=>id===selected))selected='unknown';
 return '<fieldset class="profile-group" data-age-choice><legend>生日或大約年齡（可略過）</legend><p class="caption">三選一。選「先不填」不會變成假的生日。歲與月使用數字鍵盤。</p>'+items.map(([id,label])=>'<label class="button '+(selected===id?'secondary ':'outline ')+'wide"><input type="radio" name="age_mode" value="'+id+'"'+(selected===id?' checked':'')+'> '+label+'</label>').join('')+'</fieldset>';
}
function ageChoice(choice,fields){
 if(!CHOICES.includes(choice))throw Error('請選擇知道生日、大約年齡，或先不填');
 const birthday=typeof fields?.birthday==='string'?fields.birthday:'';
 const years=typeof fields?.years==='string'?fields.years:'';
 const months=typeof fields?.months==='string'?fields.months:'';
 if(choice==='date')return {choice,birthday,years:'',months:'',openApprox:false,focus:'birthday',inventedBirthday:false};
 if(choice==='approx')return {choice,birthday:'',years,months,openApprox:true,focus:'estimated_years',inventedBirthday:false};
 return {choice:'unknown',birthday:'',years:'',months:'',openApprox:false,focus:'',inventedBirthday:false};
}
return {storageKey,isDismissed,dismissValue,showWelcome,welcomeHtml,laterHtml,loadingHtml,emptyPetHtml,initialAgeChoice,choiceButtons,ageChoice};
});
