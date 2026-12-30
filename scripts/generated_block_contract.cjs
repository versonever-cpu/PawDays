// The end of app.js, from the ROUND 18 block on, is generated blocks only. Same rules as tests/fixtures/generated_block_contract.py:
// matching names, each name once, rounds in ascending order with their own source file, then the blocks listed in
// generated_tail_blocks.json in that order, and only white space around them. A new tail block has to be added to that list.
const fs=require('node:fs'),path=require('node:path');
const BLOCKS=JSON.parse(fs.readFileSync(path.join(__dirname,'generated_tail_blocks.json'),'utf8'));
const FIRST='CLAUDE ROUND 18',MARKER=/\/\* (BEGIN|END) GENERATED ([^*\n]*?)(?: — edit (features\/[\w.-]+\.js))? \*\//g;
const count=(text,part)=>text.split(part).length-1;
function tailErrors(app){
  const own=`/* END GENERATED ${FIRST} */`,errors=[];
  if(count(app,own)!==1)return [`${own} appears ${count(app,own)} times, expected once`];
  for(const {name} of BLOCKS)if(count(app,`/* BEGIN GENERATED ${name} `)>1)errors.push(`${name} is used twice`);
  const tail=app.slice(app.indexOf(own)+own.length),names=new Set([FIRST]);
  let last=18,place=-1,opened=null,at=0;
  for(const m of tail.matchAll(MARKER)){
    const [text,kind,name,source]=m;
    if(opened===null&&tail.slice(at,m.index).trim())errors.push(`code outside a generated block before ${text}`);
    if(kind==='BEGIN'){
      if(opened!==null)errors.push(`${name} begins before ${opened} ends`);
      if(names.has(name))errors.push(`${name} is used twice`);
      names.add(name);
      const round=/^CLAUDE ROUND (\d+)$/.exec(name),index=BLOCKS.findIndex(b=>b.name===name);
      const expected=round?`features/claude-round${round[1]}.js`:BLOCKS[index]?.source;
      if(!expected)errors.push(`${name} is not a registered block`);
      else if(source!==expected)errors.push(`${name} must name ${expected}, not ${source||'nothing'}`);
      else if(!fs.existsSync(source))errors.push(`${source} does not exist`);
      if(round){if(place>=0||+round[1]<=last)errors.push(`${name} is out of order`);last=+round[1]}
      else if(index>=0){if(index<place)errors.push(`${name} is out of order`);place=index}
      opened=name;
    }else{
      if(source||opened!==name)errors.push(`END ${name} does not match BEGIN ${opened}`);
      opened=null;
    }
    at=m.index+text.length;
  }
  if(opened!==null)errors.push(`${opened} has no end marker`);
  else if(tail.slice(at).trim())errors.push('code after the last generated block');
  return errors;
}
function checkTail(app){const errors=tailErrors(app);if(errors.length)throw Error('Generated block contract: '+errors.join('; '))}
module.exports={tailErrors,checkTail};
