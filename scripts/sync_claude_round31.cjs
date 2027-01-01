// Append features/claude-round31.js to the END of app.js as one generated block (quick entry links and Chinese form messages, 2026-12-23).
// Kept at the end so it runs after every function it wraps and never touches an existing app.js line.
const fs=require('node:fs');
const start='/* BEGIN GENERATED CLAUDE ROUND 31 — edit features/claude-round31.js */';
const end='/* END GENERATED CLAUDE ROUND 31 */';
const source=fs.readFileSync('features/claude-round31.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated polish markers');
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_claude_round31.cjs before testing');console.log('PASS claude round31 block in app.js matches features/claude-round31.js')}
else fs.writeFileSync('app.js',next);
