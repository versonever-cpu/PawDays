// Append features/claude-round18.js to the END of app.js as one generated block (Claude scheduled round 18, 2026-11-17).
// It reuses round-17 helpers, so it must come after the CLAUDE ROUND 17 block and stay the last thing in app.js.
const fs=require('node:fs');
const start='/* BEGIN GENERATED CLAUDE ROUND 18 — edit features/claude-round18.js */';
const end='/* END GENERATED CLAUDE ROUND 18 */';
const r17end='/* END GENERATED CLAUDE ROUND 17 */';
const source=fs.readFileSync('features/claude-round18.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated round18 markers');
if(app.indexOf(r17end)<0)throw Error('The round17 block is missing; run node scripts/sync_claude_round17.cjs first');
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(next.indexOf(r17end)>next.indexOf(start)||!next.trimEnd().replace(/(?:\/\* BEGIN GENERATED (?!CLAUDE )([^*\n]+?) — edit features\/[\w.-]+\.js \*\/[\s\S]*?\/\* END GENERATED \1 \*\/\s*)+$/,'').trimEnd().replace(/\/\* BEGIN GENERATED CLAUDE (?:ROUND 2\d|ROUND 3\d)[\s\S]*\/\* END GENERATED CLAUDE (?:ROUND 2\d|ROUND 3\d) \*\/$/,'').trimEnd().endsWith(end))throw Error('The round18 block must follow round17 and end app.js');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_claude_round18.cjs before testing');console.log('PASS claude round18 block in app.js matches features/claude-round18.js')}
else fs.writeFileSync('app.js',next);
