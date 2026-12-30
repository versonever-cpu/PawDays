// Append features/temporary-sitter.js to the end of app.js as one generated block (PD-103).
// It comes after the last round so it wraps the final version of the functions it extends; the order is in generated_tail_blocks.json.
const fs=require('node:fs');
const {checkTail}=require('./generated_block_contract.cjs');
const start='/* BEGIN GENERATED PD-103 TEMPORARY SITTER — edit features/temporary-sitter.js */';
const end='/* END GENERATED PD-103 TEMPORARY SITTER */';
const source=fs.readFileSync('features/temporary-sitter.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated PD-103 markers');
checkTail(app); // before replacing: with broken markers the block could swallow its neighbours
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
checkTail(next);
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_temporary_sitter.cjs before testing');console.log('PASS PD-103 temporary sitter block in app.js matches features/temporary-sitter.js')}
else fs.writeFileSync('app.js',next);
