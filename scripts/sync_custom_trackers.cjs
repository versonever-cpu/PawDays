// Keep one public app.js asset so older local test servers and the PWA use the same contract.
const fs=require('node:fs');
const start='/* BEGIN GENERATED CUSTOM TRACKERS — edit features/custom-trackers.js */';
const end='/* END GENERATED CUSTOM TRACKERS */';
const source=fs.readFileSync('features/custom-trackers.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated contract markers');
const next=begin<0?block+app:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_custom_trackers.cjs before testing');console.log('PASS custom-tracker browser contract matches canonical module')}
else fs.writeFileSync('app.js',next);
require('./sync_pet_groups.cjs');
