// The same rules as tests/fixtures/generated_block_contract.py, for the sync scripts. Both read generated_blocks.json.
const fs=require('node:fs'),path=require('node:path');
const KNOWN=JSON.parse(fs.readFileSync(path.join(__dirname,'generated_blocks.json'),'utf8')).blocks;
const ROUND=/^CLAUDE ROUND (\d+)$/;
function tailErrors(app,ownEnd){
 const parts=app.split(ownEnd),own=/^\/\* END GENERATED (CLAUDE ROUND (\d+)) \*\/$/.exec(ownEnd);
 if(!own)return [ownEnd+' is not the end marker of a Claude round'];
 if(parts.length!==2)return [ownEnd+' appears '+(parts.length-1)+' times, expected once'];
 const tail=parts[1],errors=[],names=new Set([own[1]]);let round=Number(own[2]),other=-1,open=null,at=0;
 for(const m of tail.matchAll(/\/\* (BEGIN|END) GENERATED ([^*\n]*?)(?: — edit (features\/[\w.-]+\.js))? \*\//g)){
  const [text,kind,name,source]=m;
  if(open===null&&tail.slice(at,m.index).trim())errors.push('code outside a generated block before '+text);
  if(kind==='BEGIN'){
   if(open!==null)errors.push(name+' begins before '+open+' ends');
   if(names.has(name))errors.push(name+' is used twice');names.add(name);
   const n=ROUND.exec(name),place=KNOWN.findIndex(b=>b[0]===name);
   if(!n&&place<0)errors.push(name+' is not a known block');
   else{const expected=n?'features/claude-round'+n[1]+'.js':KNOWN[place][1];
    if(source!==expected)errors.push(name+' must name '+expected+', not '+source);
    else if(!fs.existsSync(path.join(__dirname,'..',source)))errors.push(source+' does not exist');
    if(n){if(other>=0||Number(n[1])<=round)errors.push(name+' is out of order');round=Number(n[1])}
    else{if(place<=other)errors.push(name+' is out of order');other=Math.max(other,place)}}
   open=name}
  else{if(source||open!==name)errors.push('END '+name+' does not match BEGIN '+open);open=null}
  at=m.index+text.length}
 if(open!==null)errors.push(open+' has no end marker');else if(tail.slice(at).trim())errors.push('code after the last generated block');
 return errors}
// Sync one block of generated_blocks.json into app.js. A missing block goes back to its place in the list, not simply to
// the end. The result must keep the rules above; if it does not, this throws and app.js stays as it was.
function syncBlock(name){
 const script='node scripts/'+path.basename(process.argv[1]),place=KNOWN.findIndex(b=>b[0]===name),file=KNOWN[place][1];
 const begins=n=>'/* BEGIN GENERATED '+n+' — edit '+KNOWN.find(b=>b[0]===n)[1]+' */',start=begins(name),end='/* END GENERATED '+name+' */';
 const app=fs.readFileSync('app.js','utf8'),block=start+'\n'+fs.readFileSync(file,'utf8').trimEnd()+'\n'+end+'\n';
 const count=app.split(start).length-1,ends=app.split(end).length-1;
 if(count!==ends||count>1)throw Error(name+': '+count+' begin and '+ends+' end markers in app.js, expected one of each');
 let next;
 if(count)next=app.slice(0,app.indexOf(start))+block+app.slice(app.indexOf(end)+end.length).replace(/^\n/,'');
 else{const later=KNOWN.slice(place+1).map(b=>app.indexOf(begins(b[0]))).filter(i=>i>=0),at=later.length?Math.min(...later):-1;
  next=at<0?app.replace(/\n*$/,'\n')+block:app.slice(0,at)+block+app.slice(at)}
 const first='/* END GENERATED CLAUDE ROUND 18 */',wrong=tailErrors(next,first);
 for(const [n] of KNOWN)if(next.slice(0,next.indexOf(first)).includes(' GENERATED '+n+' '))wrong.push(n+' stands before the Claude rounds');
 if(wrong.length)throw Error('app.js was not changed: '+wrong.join('; '));
 if(process.argv.includes('--check')){if(next!==app)throw Error('Run '+script+' before testing');console.log('PASS '+name+' block in app.js matches '+file)}
 else fs.writeFileSync('app.js',next)}
module.exports={tailErrors,syncBlock};
