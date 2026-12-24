// Append features/claude-p1-polish.js to the END of app.js as one generated block (F1 P1-1/P1-3 polish 2026-12-23).
// Kept at the end so it runs after every function it wraps and never touches an existing app.js line.
const fs=require('node:fs');
const start='/* BEGIN GENERATED CLAUDE ROUND 32 — edit features/claude-p1-polish.js */';
const end='/* END GENERATED CLAUDE ROUND 32 */';
const source=fs.readFileSync('features/claude-p1-polish.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated polish markers');
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_claude_p1_polish.cjs before testing');console.log('PASS claude P1 polish block in app.js matches features/claude-p1-polish.js')}
else fs.writeFileSync('app.js',next);
