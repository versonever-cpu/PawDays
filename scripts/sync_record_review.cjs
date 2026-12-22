#!/usr/bin/env node
'use strict';
// Keep the review module in the existing public app.js asset. No whitelist or SW changes.
const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'..'),appPath=path.join(root,'app.js');
const source=fs.readFileSync(path.join(root,'features/record-review.js'),'utf8').trimEnd();
const begin='/* RECORD_REVIEW_GENERATED_BEGIN */',end='/* RECORD_REVIEW_GENERATED_END */';
const block=begin+'\n'+source+'\nif(typeof document!==\'undefined\')PawDaysRecordReview.install();\n'+end;
const app=fs.readFileSync(appPath,'utf8');
if(app.split(begin).length>2||app.split(end).length>2)throw Error('Duplicate record review markers');
const start=app.indexOf(begin),finish=app.indexOf(end);
if((start<0)!==(finish<0)||start>=0&&finish<start)throw Error('Incomplete record review markers');
if(process.argv.includes('--check')){
  if(start<0||app.slice(start,finish+end.length)!==block){console.error('Record review embedded copy is out of sync');process.exit(1);}
  console.log('PASS record review embedded copy matches its source');
}else{
  const next=start<0?app.trimEnd()+'\n\n'+block+'\n':app.slice(0,start)+block+app.slice(finish+end.length);
  fs.writeFileSync(appPath,next);
}
