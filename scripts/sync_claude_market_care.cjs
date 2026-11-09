// Append features/claude-market-care.js to the END of app.js as one generated block (Claude market-care round 2026-11-09).
// Kept at the end so it runs after every function it wraps and never touches an existing app.js line.
const fs=require('node:fs');
const start='/* BEGIN GENERATED CLAUDE MARKET CARE — edit features/claude-market-care.js */';
const end='/* END GENERATED CLAUDE MARKET CARE */';
const source=fs.readFileSync('features/claude-market-care.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated market-care markers');
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_claude_market_care.cjs before testing');console.log('PASS claude market-care block in app.js matches features/claude-market-care.js')}
else fs.writeFileSync('app.js',next);
