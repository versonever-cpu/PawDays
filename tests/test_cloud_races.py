"""Cloud login races: stale async responses must never mix account records."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
INIT="""() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});
}"""
INJECT="""
let releaseOld;
const oldRequest=new Promise(resolve=>releaseOld=resolve);
const requestLog=[];
window.__staleTests=async()=>{
 let current='alice',pending=true;
 const client={
  from:(table)=>({select:()=>({limit:async()=>({data:[],error:null}),order:()=>({range:async(start,end)=>{
   requestLog.push([current,table,start,end]);
   if(current==='alice'&&table==='pets'&&pending){
    pending=false;
    return await oldRequest;
   }
   if(table==='pets')return {data:[{id:'pet-bob',name:'Bob only',species:'dog',joined_on:'2025-01-01'}],error:null};
   return {data:[],error:null};
  }})})})
 };
 getClient=async()=>client;
 enterCloudUser({id:'alice',email:'alice@example.invalid'});
 const old=loadCloud();
 await Promise.resolve();await Promise.resolve();
 current='bob';
 enterCloudUser({id:'bob',email:'bob@example.invalid'});
 await loadCloud();
 const before={user:meta.user?.id,status:meta.cloudStatus,pets:meta.state.pets.map(p=>p.name)};
 releaseOld({data:[{id:'pet-alice',name:'Alice private',species:'cat',joined_on:'2025-01-01'}],error:null});
 await old;
 const after={user:meta.user?.id,status:meta.cloudStatus,pets:meta.state.pets.map(p=>p.name)};
 return {before,after,requests:requestLog.length};
};
"""
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[]
 page.on('pageerror',lambda err:errors.append(str(err)))
 page.set_content((ROOT/'index.html').read_text())
 page.add_style_tag(content=(ROOT/'style.css').read_text())
 page.evaluate(INIT)
 page.evaluate((ROOT/'app.js').read_text()+INJECT)
 result=page.evaluate('window.__staleTests()')
 assert result['before']=={'user':'bob','status':'ready','pets':['Bob only']},result
 assert result['after']==result['before'],result
 assert not errors,errors
 browser.close()
print('PASS: outdated account response cannot overwrite current signed-in user')
