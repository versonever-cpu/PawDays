"""V2.5 cloud safety: until supabase/patches/v25-features-approval-required.sql is applied, cloud writes
must omit the new columns (otherwise every save would fail) and cloud-only V2.5 inputs stay hidden.
After the patch, the same writes carry the new fields. Avatar links are signed only for pets with avatars."""
from pathlib import Path
import os, shutil
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parents[1]
BOOT = """() => {
 window.PAWDAYS_CONFIG={};window.__store={};
 Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v,removeItem:k=>delete window.__store[k]}});
}"""
HARNESS = """
window.__upgraded=false;window.__partial='';window.__writes=[];window.__signs=0;
const pets=[{id:'p1',owner_id:'owner-a',name:'雲端狗',species:'dog',joined_on:'2025-01-01',fund_target_minor:0},
            {id:'p2',owner_id:'owner-a',name:'雲端貓',species:'cat',joined_on:'2025-01-01',fund_target_minor:0,avatar_media_id:'m2'}];
const media=[{id:'m2',pet_id:'p2',owner_id:'owner-a',diary_id:null,object_path:'owner-a/p2/m2.jpg',mime_type:'image/jpeg',size_bytes:10,created_at:'2026-01-01T00:00:00Z'}];
window.__tables={pets,media_assets:media};
const reply=(table,values)=>async()=>{window.__writes.push({table,values});return {data:{id:'new-'+window.__writes.length,...values},error:null}};
window.__client={
 from:(table)=>({
  select:(cols)=>({
   order:()=>({range:async(a,b)=>({data:(window.__tables[table]||[]).slice(a,b+1),error:null})}),
   limit:async()=>window.__upgraded&&table!==window.__partial?{data:[],error:null}:{data:null,error:{code:'42703',message:'V2.5 column does not exist'}}
  }),
  insert:(values)=>({select:()=>({single:reply(table,values)})}),
  update:(values)=>({eq:()=>({select:()=>({single:reply(table,values)})})})
 }),
 storage:{from:()=>({createSignedUrl:async()=>{window.__signs++;return {data:{signedUrl:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO6+0x8AAAAASUVORK5CYII='},error:null}}})}
};
getClient=async()=>window.__client;
window.__run=async(upgraded,partial='')=>{
 window.__upgraded=upgraded;window.__partial=partial;window.__writes=[];window.__signs=0;
 // RLS never returns another account's pet without a membership row, so the fake pets belong to whoever is signed in.
 for(const r of [...pets,...media])r.owner_id=upgraded?'owner-b':'owner-a';
 enterCloudUser({id:upgraded?'owner-b':'owner-a',email:'x@example.invalid'});
 await loadCloud();
 const out={schema:meta.schemaV25,signs:window.__signs,avatarShown:false};
 meta.currentPet='p2';meta.tab='home';render();
 out.avatarShown=Boolean(document.querySelector('.hero img.pet-photo'));
 await refreshAvatarUrls();out.signsAfterCachedRefresh=window.__signs;
 meta.currentPet='p1';meta.tab='walk';render();
 out.segmented=Boolean(document.querySelector('.segmented'));out.backfill=Boolean(document.querySelector('[data-action=addActivity]'));
 out.medForm=medForm(null);
 await handleAction('avatarMenu');out.avatarModal=document.querySelector('.modal')?.innerText||'';close();
 meta.activeWalk=Date.now()-5000;await handleAction('walkSave');
 await write('pets',{name:'雲端狗',species:'dog',joined_on:'2025-01-01',birthday:null,sex:'male',care_notes:'怕打雷'},'update','p1');
 await write('medications',{pet_id:'p1',name:'藥',instructions:'',reminder_time:'08:00',dose:'1 顆',repeat_kind:'daily',dose_times:['08:00'],active:true});
 out.writes=window.__writes;
 return out;
};
"""
with sync_playwright() as pw:
    browser = pw.webkit.launch() if os.environ.get('PAWDAYS_BROWSER') == 'webkit' else pw.chromium.launch(
        executable_path=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome') or None, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Taipei')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((R / 'index.html').read_text())
    page.add_style_tag(content=(R / 'style.css').read_text())
    page.evaluate(BOOT)
    page.evaluate((R / 'app.js').read_text() + HARNESS)

    old = page.evaluate('window.__run(false)')
    assert old['schema'] is False, old
    assert not old['segmented'] and not old['backfill'] and 'repeat_kind' not in old['medForm'] and 'name="dose"' not in old['medForm'], old
    assert '尚未升級到 V2.5' in old['avatarModal'], old['avatarModal']
    walk, pet, med = old['writes']
    assert walk['table'] == 'walk_sessions' and 'activity_type' not in walk['values'] and 'entry_mode' not in walk['values'] and walk['values']['duration_seconds'] >= 4, walk
    assert pet['table'] == 'pets' and 'sex' not in pet['values'] and 'care_notes' not in pet['values'] and pet['values']['name'] == '雲端狗', pet
    assert med['table'] == 'medications' and 'dose' not in med['values'] and 'dose_times' not in med['values'] and med['values']['reminder_time'] == '08:00', med

    new = page.evaluate('window.__run(true)')
    assert new['schema'] is True and new['segmented'] and new['backfill'] and 'repeat_kind' in new['medForm'], new
    assert new['signs'] == 1 and new['avatarShown'] and new['signsAfterCachedRefresh'] == 1, new  # only p2 has an avatar; cached links reused
    walk, pet, med = new['writes']
    assert walk['values']['activity_type'] == 'walk' and walk['values']['entry_mode'] == 'timer' and walk['values']['owner_id'] == 'owner-b', walk
    assert pet['values']['sex'] == 'male' and pet['values']['care_notes'] == '怕打雷', pet
    assert med['values']['dose'] == '1 顆' and med['values']['dose_times'] == ['08:00'], med

    partial = page.evaluate("window.__run(true,'medication_logs')")
    assert partial['schema'] is False and not partial['segmented'] and 'repeat_kind' not in partial['medForm'], partial
    assert not errors, errors
    browser.close()
print('PASS: cloud writes omit V2.5 columns before the database patch and include them after it')

