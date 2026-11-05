// Keep the public app.js asset in sync with features/memory-lane.js.
// Not wired into CI: ci.yml is outside this lane. Run before committing app.js.
const fs=require('node:fs');
const start='/* BEGIN GENERATED MEMORY LANE — edit features/memory-lane.js */';
const end='/* END GENERATED MEMORY LANE */';
const source=fs.readFileSync('features/memory-lane.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if(begin<0||finish<0||finish<begin)throw Error('Missing memory lane markers in app.js');
const next=app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_memory_lane.cjs before testing');console.log('PASS memory-lane browser copy matches features/memory-lane.js')}
else fs.writeFileSync('app.js',next);
