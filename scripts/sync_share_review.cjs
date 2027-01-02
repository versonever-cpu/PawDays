#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),file=path.join(root,'app.js');
const begin='/* SHARE_REVIEW_GENERATED_BEGIN */',end='/* SHARE_REVIEW_GENERATED_END */';
const source=fs.readFileSync(path.join(root,'features/share-review.js'),'utf8').trimEnd();
const block=begin+'\n'+source+"\nif(typeof document!=='undefined')PawDaysShareReview.install();\n"+end;
const app=fs.readFileSync(file,'utf8'),a=app.indexOf(begin),b=app.indexOf(end);
if(app.split(begin).length>2||app.split(end).length>2||(a<0)!==(b<0)||a>=0&&b<a)throw Error('Invalid share review markers');
if(process.argv.includes('--check')){if(a<0||app.slice(a,b+end.length)!==block)throw Error('Run node scripts/sync_share_review.cjs');console.log('PASS share review embedded copy matches its source');}
else fs.writeFileSync(file,a<0?app+'\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length));
