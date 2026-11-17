// Keep choice controls in the same public app asset as the canonical tracker contract.
'use strict';
const fs=require('node:fs');
const begin='/* TRACKER_CHOICE_UI_GENERATED_BEGIN */',end='/* TRACKER_CHOICE_UI_GENERATED_END */';
const source=fs.readFileSync('features/tracker-choice-ui.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),a=app.indexOf(begin),b=app.indexOf(end);
if(app.split(begin).length>2||app.split(end).length>2||(a<0)!==(b<0)||a>=0&&b<a)throw Error('Invalid choice UI markers');
const block=begin+'\n'+source+'\n'+end;
const next=a<0?app+'\n'+block+'\n':app.slice(0,a)+block+app.slice(b+end.length);
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_tracker_choice_ui.cjs');console.log('PASS tracker choice UI matches canonical source');}
else fs.writeFileSync('app.js',next);
