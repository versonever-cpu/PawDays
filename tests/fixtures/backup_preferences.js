// Synthetic data only. Shared by format and real-browser recovery tests.
window.__preferencePets=[
 {id:'prefs-p1',name:'偏好測試貓',species:'cat',joined_on:'2024-01-01',birthday:'2020-06-01'},
 {id:'prefs-p2',name:'偏好測試犬',species:'dog',joined_on:'2025-01-01',birthday:'2021-04-01'}
];
window.__preferencesFixture=()=>({schema:'pawdays-local-preferences',version:1,
 app:{appearance:{mode:'dark',accent:'blue',surface:'warm'},locale:'ja',
  home_layout:{show:{pins:false,tasks:true,quick:true,feed:true,summary:false,shortcuts:false},order:['feed','quick','tasks','summary','shortcuts']}},pets:[
 {pet_id:'prefs-p1',fund_categories:[{name:'舊自訂分類',active:false},{name:'新自訂分類',active:true}],
  observation_templates:[
   {id:'prefs-template-1',label:'喝水範本',values:{kind:'water',status:'usual',food_type:'',amount:25.5,unit:'mL',event_count:null,note:'測試範本，不含實際資料'}},
   {id:'prefs-template-2',label:'沒有便便',values:{kind:'stool',status:'none',food_type:'',amount:null,unit:null,event_count:0,note:''}}
  ],trackers:{order:['energy','vomit','urine','stool','water','appetite'],hidden:['water','energy']},
  weight_axis:{mode:'custom',low:2.01,high:8.75},daily_reminder:{enabled:true,time:'19:25',kinds:['water','stool']},
  insights:{budget_by_currency:{TWD:150000,USD:12005},weekly_goal_min:75},
  anniversaries:{display:'hide',birthday:{enabled:true,time:'08:20',ahead:3},joined:{enabled:false,time:'09:10',ahead:7}}},
 {pet_id:'prefs-p2',fund_categories:[{name:'另一隻專用',active:true}],
  observation_templates:[{id:'prefs-template-3',label:'乾糧範本',values:{kind:'appetite',status:'finished',food_type:'乾糧',amount:18.25,unit:'g',event_count:null,note:'品牌：測試品牌\n保留原備註'}}],
  trackers:{order:['appetite','water','stool','urine','vomit','energy'],hidden:[]},weight_axis:{mode:'auto'},
  daily_reminder:{enabled:false,time:'20:45',kinds:[]},anniversaries:{display:'show',joined:{enabled:true,time:'10:30',ahead:1}},
  insights:{budget_minor:99899,weekly_goal_min:0}}
]});
window.__seedPreferenceData=()=>{
 discardPreparedBackup();close();meta.mode='guest';meta.user=null;meta.state=fresh();meta.state.pets=structuredClone(__preferencePets);
 meta.state.diary_entries=[{id:'prefs-diary',pet_id:'prefs-p1',occurred_on:'2026-10-01',mood:'happy',note:'合成日記，不含真實資料'}];
 meta.currentPet='prefs-p1';saveGuest();
 const preferences=__preferencesFixture();for(const [key,value]of backupPreferenceWrites(preferences,meta.state.pets)){if(value===null)localStorage.removeItem(key);else localStorage.setItem(key,value)}
 // Fake excluded state must never enter the portable preferences envelope.
 localStorage.setItem('sb-unit-test-auth-token','NOT-A-REAL-TOKEN-DO-NOT-EXPORT');
 localStorage.setItem('pawdays-retention-plan:'+trackerKey(),JSON.stringify({enabled:true,execution_consent:'NEVER-EXPORT-CONSENT'}));
 localStorage.setItem('pawdays-activity-draft:["cloud","unrelated"]','NEVER-EXPORT-OPERATION');
 localStorage.setItem('pawdays-fund-cats:["cloud","another-account","prefs-p1"]',JSON.stringify([{name:'別人的分類',active:true}]));
 localStorage.setItem('pawdays-insights:["cloud","another-account","prefs-p1"]',JSON.stringify({budget_by_currency:{USD:51321},weekly_goal_min:35}));
 render();return preferences;
};
window.__preferenceZip=(manifest,extras=[])=>new File([PawDaysBackup.zip([{name:'records.json',data:new TextEncoder().encode(JSON.stringify(manifest))},...extras])],'preference-test.zip',{type:'application/zip'});
window.__seedBackupToolbox=()=>{
 const [care,notebook]=backupToolboxKeys();
 const pin=(text)=>({id:'same-pin-id',text,rem:{on:'2026-12-01',at:'08:00',every:'week',times:3}});
 const contact={id:'contact-id',kind:'醫院',name:'假資料聯絡人',phone:'000-123-456',address:'合成地址',note:'合成備註',h24:false,star:true,called:'2026-11-20'};
 localStorage.setItem(care,JSON.stringify({v:1,contacts:[contact],pets:{
  'prefs-p1':{pins:[pin('甲的備忘')],targetKg:4.23,tricks:[{id:'cue-1',name:'坐下',status:'done',count:3,last:'2026-11-21',learned:'2026-11-20',plan:{word:'坐',days:[1,3],log:[{on:'2026-11-21',tries:3,ok:2,note:'假資料'}]}}]},
  'prefs-p2':{pins:[pin('乙的備忘')],goalMin:120,trip:[{id:'trip-1',text:'帶水',done:true}]},
  'stale-pet':{pins:[pin('EXCLUDE-STALE-PET')]}
 }}));
 localStorage.setItem(notebook,JSON.stringify({v:1,pets:{
  'prefs-p1':{notes:[{id:'memo',title:'甲的記事',body:'第一行\n第二行',at:'2026-11-20',pin:true}],wish:[{id:'wish-1',name:'外出袋',price:25000,shop:'測試商店',bought:'2026-11-22'}],exps:[],recent:['EXCLUDE-RECENT'],tdone:{day:'2026-11-20',n:{a:2}}},
  'prefs-p2':{notes:[{id:'memo',title:'乙的記事',body:'乙專用'}],timers:[{id:'template-id',name:'梳理範本',min:10}]}
 }}));
 localStorage.setItem('pawdays-r17:["cloud","another-account"]',JSON.stringify({v:1,contacts:[{...contact,name:'EXCLUDE-OTHER-ACCOUNT'}],pets:{}}));
 meta.state.pets.forEach(pet=>pet.name='同名的假毛孩');
};
window.__exportPreferenceData=async()=>{
 discardPreparedBackup();let error=null;try{await exportPhotosAndRecords()}catch(e){error=e.message}
 if(error)return {error};const files=PawDaysBackup.readZip(new Uint8Array(await meta.preparedBackup.file.arrayBuffer()));
 return {error,manifest:JSON.parse(new TextDecoder().decode(files.get('records.json'))),names:[...files.keys()]};
};
0;
