"""ZIP v8 preference contract: round trips, old versions, malicious input and scope.
Only synthetic guest records; no external service or credentials are used.
"""
from pathlib import Path
import os,shutil,json,copy
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.webkit.launch() if os.getenv('PAWDAYS_BROWSER')=='webkit' else pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,timezone_id='Asia/Taipei')
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content((ROOT/'index.html').read_text());p.add_style_tag(content=(ROOT/'style.css').read_text())
    p.evaluate("""()=>{window.PAWDAYS_CONFIG={};window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>__store[k]??null,setItem:(k,v)=>__store[k]=String(v),removeItem:k=>delete __store[k]}})}""")
    p.add_script_tag(content=(ROOT/'backup.js').read_text());p.add_script_tag(content=(ROOT/'app.js').read_text());p.add_script_tag(content=(ROOT/'tests/fixtures/backup_preferences.js').read_text())
    expected=p.evaluate('()=>__seedPreferenceData()');result=p.evaluate('()=>__exportPreferenceData()')
    assert result['error'] is None,result
    manifest=result['manifest'];assert manifest['version']==8 and manifest['preferences']==expected
    assert result['names']==['records.json']
    serialized=json.dumps(manifest,ensure_ascii=False)
    for excluded in ['NOT-A-REAL-TOKEN','NEVER-EXPORT-CONSENT','NEVER-EXPORT-OPERATION','別人的分類','another-account']:
        assert excluded not in serialized,excluded
    assert '3 個自訂分類' in p.locator('[data-backup-preferences]').inner_text()
    assert '3 個觀察範本' in p.locator('[data-backup-preferences]').inner_text()
    assert p.locator('[data-backup-home-layout]').count()==1
    assert p.evaluate("meta.currentPet")=='prefs-p1'
    print('PASS v8 preserves categories/templates/card order/axis/appearance/locale and both reminder families; excludes unrelated account/auth/operations/retention consent',flush=True)

    # Snapshot preferences once, before asynchronous image/file work.
    result=p.evaluate("""async()=>{
      const original=idbGet;const image=new Blob([new Uint8Array([137,80,78,71,13,10,26,10])],{type:'image/png'});
      meta.state.media_assets=[{id:'frozen-photo',pet_id:'prefs-p1',object_path:'local:frozen-photo',mime_type:'image/png',size_bytes:8,created_at:new Date().toISOString()}];
      idbGet=async()=>{localStorage.setItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].fund_categories,JSON.stringify([{name:'讀取後才修改',active:true}]));return image};
      const result=await __exportPreferenceData();idbGet=original;meta.state.media_assets=[];return result;
    }""")
    assert result['error'] is None and result['manifest']['preferences']==expected,result
    print('PASS preference export remains frozen while attachment reads change current settings',flush=True)

    # Legacy backups without preferences keep their prior versions and restore contract.
    p.evaluate("()=>{close();meta.state=fresh();meta.state.pets=structuredClone(__preferencePets);meta.currentPet='prefs-p1';for(const k of Object.keys(__store))delete __store[k];saveGuest()}")
    legacy=p.evaluate('()=>__exportPreferenceData()')['manifest'];assert legacy['version']==3 and 'preferences' not in legacy
    for version in [1,2,3,4]:
        old=dict(legacy,version=version)
        result=p.evaluate("async m=>{try{return (await readGuestBackupFile(__preferenceZip(m))).preferences}catch(e){return {error:e.message}}}",old)
        assert result is None,(version,result)
    print('PASS no preference block keeps old v3 output; v1-v4 preference-free inputs still validate (v5-v7 covered by existing archive/group/document suites)',flush=True)

    def variant(change):
        m=copy.deepcopy(manifest);change(m);return m
    def pet(m):return m['preferences']['pets'][0]
    bad={
      'unsupported envelope':variant(lambda m:m['preferences'].update(version=9)),
      'unknown root credential key':variant(lambda m:m['preferences'].update(access_token='fake')),
      'prototype key':variant(lambda m:m['preferences'].update(__proto__={'polluted':True})),
      'unknown app key':variant(lambda m:m['preferences']['app'].update(owner_id='fake')),
      'wrong locale':variant(lambda m:m['preferences']['app'].update(locale='unsupported')),
      'wrong appearance':variant(lambda m:m['preferences']['app']['appearance'].update(accent='missing')),
      'home layout fixed card':variant(lambda m:m['preferences']['app']['home_layout']['show'].update(pet=False)),
      'home layout non-boolean':variant(lambda m:m['preferences']['app']['home_layout']['show'].update(pins='false')),
      'home layout incomplete order':variant(lambda m:m['preferences']['app']['home_layout']['order'].pop()),
      'home layout duplicate order':variant(lambda m:m['preferences']['app']['home_layout']['order'].__setitem__(1,'feed')),
      'unknown pet':variant(lambda m:pet(m).update(pet_id='not-in-backup')),
      'missing pet preferences':variant(lambda m:m['preferences']['pets'].pop()),
      'duplicate pet':variant(lambda m:m['preferences']['pets'].__setitem__(1,copy.deepcopy(pet(m)))),
      'category duplicate':variant(lambda m:pet(m)['fund_categories'].append(copy.deepcopy(pet(m)['fund_categories'][0]))),
      'category built-in collision':variant(lambda m:pet(m)['fund_categories'][0].update(name='醫療')),
      'category unsafe name':variant(lambda m:pet(m)['fund_categories'][0].update(name='錯\n誤')),
      'category limit':variant(lambda m:pet(m).update(fund_categories=[{'name':f'分類{i}','active':True} for i in range(51)])),
      'category active type':variant(lambda m:pet(m)['fund_categories'][0].update(active='yes')),
      'template duplicate id':variant(lambda m:pet(m)['observation_templates'].append(copy.deepcopy(pet(m)['observation_templates'][0]))),
      'template injected field':variant(lambda m:pet(m)['observation_templates'][0]['values'].update(owner_id='fake')),
      'template bad unit':variant(lambda m:pet(m)['observation_templates'][0]['values'].update(unit='kg')),
      'template exponent string':variant(lambda m:pet(m)['observation_templates'][0]['values'].update(amount='1e3')),
      'template zero usual count':variant(lambda m:pet(m)['observation_templates'][1]['values'].update(status='formed')),
      'template unsafe id':variant(lambda m:pet(m)['observation_templates'][0].update(id='../escape')),
      'template limit':variant(lambda m:pet(m).update(observation_templates=[dict(pet(m)['observation_templates'][0],id=f't{i}') for i in range(21)])),
      'card missing kind':variant(lambda m:pet(m)['trackers']['order'].pop()),
      'card duplicate hidden':variant(lambda m:pet(m)['trackers'].update(hidden=['water','water'])),
      'axis wrong order':variant(lambda m:pet(m)['weight_axis'].update(high=1)),
      'axis hidden bounds':variant(lambda m:pet(m)['weight_axis'].update(mode='auto')),
      'reminder wrong time':variant(lambda m:pet(m)['daily_reminder'].update(time='24:00')),
      'reminder duplicate kind':variant(lambda m:pet(m)['daily_reminder'].update(kinds=['water','water'])),
      'anniversary bad ahead':variant(lambda m:pet(m)['anniversaries']['birthday'].update(ahead=2)),
      'anniversary execution consent':variant(lambda m:pet(m)['anniversaries'].update(execution_consent=True)),
      'v7 with preference payload':dict(manifest,version=7),
      'v8 missing preference payload':{k:v for k,v in manifest.items() if k!='preferences'},
      'oversized preference payload':variant(lambda m:pet(m)['observation_templates'][0]['values'].update(note='測'*300000)),
    }
    p.evaluate("()=>{close();meta.state=fresh();meta.currentPet=null;for(const k of Object.keys(__store))delete __store[k];render()}")
    for label,m in bad.items():
        result=p.evaluate("""async text=>{const m=JSON.parse(text);let error=null;try{await restoreGuestArchive(__preferenceZip(m),{applyPreferences:true})}catch(e){error=e.message}return {error,state:JSON.stringify(meta.state),store:JSON.stringify(__store),polluted:({}).polluted||null}}""",json.dumps(m,ensure_ascii=False))
        assert result['error'] and result['store']=='{}' and result['polluted'] is None,(label,result)
        assert all(not value for value in json.loads(result['state']).values()),label
    assert p.evaluate("()=>{try{const v=__preferencesFixture();v.pets[0].observation_templates[0].values.event_count=Infinity;validateBackupPreferences(v,__preferencePets);return false}catch{return true}}")
    print(f'PASS {len(bad)} malformed/forged preference variants plus nonfinite numbers rejected without any writes',flush=True)

    # Preserve distinct historical template IDs even when their values happen to match.
    m=copy.deepcopy(manifest);template=copy.deepcopy(pet(m)['observation_templates'][0]);template['id']='legacy-same-content';pet(m)['observation_templates'].append(template)
    value=p.evaluate("async m=>(await readGuestBackupFile(__preferenceZip(m))).preferences",m)
    assert len(value['pets'][0]['observation_templates'])==3
    print('PASS existing same-content templates with distinct IDs are preserved; only duplicate identities rejected',flush=True)

    p.evaluate('()=>__seedPreferenceData()')
    scoped=p.evaluate("captureBackupPreferences('cloud','another-account',__preferencePets)")
    assert scoped['pets'][0]['fund_categories']==[{'name':'別人的分類','active':True}]
    assert 'observation_templates' not in scoped['pets'][0] and scoped['app']=={}
    p.evaluate("""()=>localStorage.setItem('pawdays-home-show:["cloud","another-account"]',JSON.stringify(pdHsDefault()))""")
    assert p.evaluate("captureBackupPreferences('cloud','another-account',__preferencePets).app.home_layout")==p.evaluate('pdHsDefault()')
    assert p.evaluate("captureBackupPreferences('cloud','missing-owner',__preferencePets)") is None
    print('PASS explicit account scope reads only that account preferences; guest data cannot leak into a cloud preference snapshot',flush=True)

    # Corrupt local settings stop export rather than silently losing them.
    p.evaluate('()=>__seedPreferenceData()')
    p.evaluate("()=>localStorage.setItem(backupPreferenceKeys('guest',null,['prefs-p1']).pets[0].fund_categories,'{broken')")
    r=p.evaluate('()=>__exportPreferenceData()');assert r['error'] and '無法讀取' in r['error'],r
    assert p.evaluate('meta.state.pets.length')==2
    assert not errors,errors
    b.close()
print('PASS ZIP v8 preference format, complete scoped export, strict validation and legacy compatibility')
