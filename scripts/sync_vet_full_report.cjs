// Append features/vet-full-report.js to the end of app.js as one generated block.
// It stays last so it wraps the final version of the functions it extends.
const fs=require('node:fs');
const {checkTail}=require('./generated_block_contract.cjs');
const start='/* BEGIN GENERATED VET FULL REPORT — edit features/vet-full-report.js */';
const end='/* END GENERATED VET FULL REPORT */';
const source=fs.readFileSync('features/vet-full-report.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated vet full report markers');
checkTail(app); // before replacing: with broken markers the block could swallow its neighbours
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
checkTail(next);
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_vet_full_report.cjs before testing');console.log('PASS vet full report block in app.js matches features/vet-full-report.js')}
else fs.writeFileSync('app.js',next);
