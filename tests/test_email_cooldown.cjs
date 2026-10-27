/* Test client-side email magic-link throttling without network services. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync('app.js','utf8');
const start=src.indexOf("if(type==='login'){"),end=src.indexOf("if(!p)throw",start);
assert.ok(start>0&&end>start,'login branch present');
let calls=0,clock=1000000,sendResult={error:null};
const meta={emailCooldownUntil:0};
const context={
 type:'login',meta,emailOtpEnabled:false,navigator:{onLine:true},location:{protocol:'https:',hostname:'test.invalid',href:'https://test.invalid/'},
 Date:{now:()=>clock},clean:()=> 'demo@example.invalid',
 getClient:async()=>({auth:{signInWithOtp:async()=>{calls++;return sendResult}}}),
 close:()=>{},toast:()=>{},Error,Math
};
const fn=vm.runInNewContext('(async()=>{'+src.slice(start,end)+'})',context);
(async()=>{
 await fn();assert.equal(calls,1);
 await assert.rejects(fn(),/請等待/);assert.equal(calls,1);
 clock+=61000;
 sendResult={error:{status:429,code:'over_email_send_rate_limit'}};
 await assert.rejects(fn(),/額度上限/);assert.equal(calls,2);
 clock+=60000;
 await assert.rejects(fn(),/請等待/);assert.equal(calls,2);
 clock+=600000;
 sendResult={error:null};
 await fn();assert.equal(calls,3);
 console.log('PASS: magic-link 60-second cooldown and 429 10-minute cooldown');
})().catch(err=>{console.error(err);process.exitCode=1});
