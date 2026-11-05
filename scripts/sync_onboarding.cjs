// Keep onboarding decisions inside app.js so the public asset list stays at ten files.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const start='/* BEGIN GENERATED ONBOARDING — edit features/onboarding.js */';
const end='/* END GENERATED ONBOARDING */';
const anchor='/* END GENERATED CUSTOM TRACKERS */\n';
const source=fs.readFileSync('features/onboarding.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8');
const block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0)||finish>=0&&finish<begin)throw Error('Incomplete onboarding contract markers');
const next=begin<0?(app.includes(anchor)?app.replace(anchor,anchor+block):block+app):app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
function verifyContract(){
 const OB=require('../features/onboarding.js');
 assert.equal(OB.showWelcome({petCount:0,mode:'guest',cloudReady:true,dismissed:false}),true);
 assert.equal(OB.showWelcome({petCount:0,mode:'guest',cloudReady:true,dismissed:true}),false);
 assert.equal(OB.showWelcome({petCount:1,mode:'guest',cloudReady:true,dismissed:false}),false);
 assert.equal(OB.showWelcome({petCount:0,mode:'cloud',cloudReady:false,dismissed:false}),false);
 assert.equal(OB.showWelcome({petCount:0,mode:'cloud',cloudReady:true,dismissed:false}),true);
 assert.notEqual(OB.storageKey('guest',null),OB.storageKey('cloud','user-1'));
 assert.equal(OB.storageKey('guest','someone'),OB.storageKey('guest',null));
 assert.equal(OB.isDismissed(OB.dismissValue()),true);
 assert.equal(OB.isDismissed('{"v":1,"skipped":true,"extra":1}'),false);
 const cleared=OB.ageChoice('unknown',{birthday:'2020-01-01',years:'2',months:'1'});
 assert.equal(cleared.birthday,'');
 assert.equal(cleared.years,'');
 assert.equal(cleared.months,'');
 assert.equal(cleared.inventedBirthday,false);
 const approx=OB.ageChoice('approx',{birthday:'2020-01-01',years:'2',months:'3'});
 assert.equal(approx.birthday,'');
 assert.equal(approx.years,'2');
 assert.equal(approx.openApprox,true);
 const dated=OB.ageChoice('date',{birthday:'2020-01-01',years:'2',months:'3'});
 assert.equal(dated.birthday,'2020-01-01');
 assert.equal(dated.years,'');
 assert.equal(OB.initialAgeChoice(true,true),'date');
 assert.equal(OB.initialAgeChoice(false,true),'approx');
 assert.equal(OB.initialAgeChoice(false,false),'unknown');
 assert.equal(OB.welcomeHtml().includes('data-action="onboardingSkip"'),true);
 assert.equal(OB.laterHtml().includes('下一步'),true);
 assert.throws(()=>OB.ageChoice('birthday',{}));
}
if(process.argv.includes('--check')){
 if(next!==app)throw Error('Run node scripts/sync_onboarding.cjs before testing');
 verifyContract();
 console.log('PASS onboarding browser copy matches features/onboarding.js and does not invent a birthday');
}else{
 fs.writeFileSync('app.js',next);
 verifyContract();
 console.log('Wrote onboarding contract into app.js');
}
