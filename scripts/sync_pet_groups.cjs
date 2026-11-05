// Keep pet-group rules in features/ and ship them inside the existing app.js asset.
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const start='/* BEGIN GENERATED PET GROUPS — edit features/pet-groups.js */';
const end='/* END GENERATED PET GROUPS */';
const source=fs.readFileSync(path.join(root,'features/pet-groups.js'),'utf8').trimEnd();
const appPath=path.join(root,'app.js');
const app=fs.readFileSync(appPath,'utf8');
const block=start+'\n'+source+'\n'+end+'\n';
const begin=app.indexOf(start),finish=app.indexOf(end);
if((begin<0)!==(finish<0)||begin>=0&&finish<begin)throw Error('Incomplete pet-group contract markers');
const anchor='/* END GENERATED CUSTOM TRACKERS */\n';
const next=begin<0
 ? (app.includes(anchor)?app.replace(anchor,anchor+block):block+app)
 : app.slice(0,begin)+block+app.slice(finish+end.length).replace(/^\n/,'');
if(process.argv.includes('--check')){
 if(next!==app)throw Error('Run node scripts/sync_pet_groups.cjs before testing');
 require(path.join(root,'tests/test_pet_groups_contract.cjs'));
 console.log('PASS pet-group browser contract matches canonical module');
}else fs.writeFileSync(appPath,next);
