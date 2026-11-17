'use strict';
const fs=require('node:fs'),start='/* RECORD_PHOTO_GENERATED_BEGIN */',end='/* RECORD_PHOTO_GENERATED_END */';
const source=['features/record-photo-links.js','features/record-photo-ui.js'].map(p=>fs.readFileSync(p,'utf8').trimEnd()).join('\n');
const app=fs.readFileSync('app.js','utf8'),a=app.indexOf(start),b=app.indexOf(end),block=start+'\n'+source+'\n'+end;
if((a<0)!==(b<0)||app.split(start).length>2||app.split(end).length>2)throw Error('Invalid record-photo generated markers');
const next=a<0?app+'\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length);
if(process.argv.includes('--check')){if(next!==app)throw Error('Run scripts/sync_record_photos.cjs');console.log('PASS record-photo sources match browser delivery');}else fs.writeFileSync('app.js',next);
