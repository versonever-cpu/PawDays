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
module.exports={tailErrors};
