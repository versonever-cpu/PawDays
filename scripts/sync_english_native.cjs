// Append features/english-native-strings.js + features/english-native.js to the END of app.js as one generated block (Claude 11/07 English-native layer).
// Kept at the end so it runs after every function it wraps and never touches an existing app.js line.
const fs=require('node:fs');
const start='/* BEGIN GENERATED CLAUDE ENGLISH NATIVE — edit features/english-native.js */';
const end='/* END GENERATED CLAUDE ENGLISH NATIVE */';
const source=fs.readFileSync('features/english-native-strings.js','utf8').trimEnd()+'\n'+fs.readFileSync('features/english-native.js','utf8').trimEnd();
const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0))throw Error('Incomplete generated English-native markers');
const next=begin<0?app.replace(/\n*$/,'\n')+block:app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){if(next!==app)throw Error('Run node scripts/sync_english_native.cjs before testing');console.log('PASS English-native block in app.js matches features/english-native.js')}
else fs.writeFileSync('app.js',next);
