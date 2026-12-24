/* Shared by test_user_text_not_translated.py (Chromium / Playwright WebKit) and any WebDriver-based WebKit run.
   Runs inside the app's own scope. Synthetic guest data only. Every value is ALSO a word the interface uses. */
(async () => {
 const out=[],ok=(name,pass,got='')=>out.push([name,!!pass,String(got).slice(0,200)]);
 const wait=ms=>new Promise(r=>setTimeout(r,ms)),$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
 const until=async f=>{for(let i=0;i<60;i++){if(f())return true;await wait(50)}return false};
 const settle=()=>wait(180),setLocale=async l=>{localStorage.setItem('pawdays-locale:'+appearanceScope(),l);render();await settle()};
 const submit=async(open,values,count)=>{
  close();await open();await settle();const f=$('.modal form[data-form]');if(!f)throw Error('no form: '+open);
  for(const [k,v] of Object.entries(values)){const el=f.elements[k];if(!el)throw Error('no field '+k);
   el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}
  const n=count();f.requestSubmit();
  if(!await until(()=>count()>n))throw Error('not saved: '+f.dataset.form+' '+(f.querySelector('[role=alert]')?.textContent||''));
  await settle();close()};
 const st=()=>meta.state,EVIL='保存<img src=x onerror="window.__xss=1">&';
 const pet=n=>submit(()=>openModal('addPet'),{name:n},()=>st().pets.length);
 await pet('散步');await pet(EVIL);
 const [walk,evil]=['散步',EVIL].map(n=>st().pets.find(p=>p.name===n));
 meta.currentPet=walk.id;render();await settle();
 await submit(()=>openModal('addMedication'),{name:'取消'},()=>st().medications.length);
 await submit(async()=>{await handleAction('addRoutine');await settle();$('.modal [data-action=routinePreset][data-id=custom]')?.click()},{title:'體重'},()=>st().care_routines.length);
 await submit(()=>openModal('addDiary'),{note:'備註'},()=>st().diary_entries.length);
 savePetGroups({groups:[{id:crypto.randomUUID(),name:'用藥',members:[walk.id,evil.id]}],batches:[]});
 const before=JSON.stringify(st());
 const text=s=>$$(s).map(x=>x.textContent.trim()),marks=/[\u2068\u2069\ue800-\uefff]/;

 meta.tab='home';render();await settle();
 ok('zh home shows the name',text('#screen .hero h2').includes('散步'),text('#screen h2').join('|'));
 ok('zh page has no isolation marks',!marks.test(document.body.innerHTML));
 await setLocale('en');
 ok('home name',text('#screen .hero h2').includes('散步'),text('#screen h2').join('|'));
 ok('other pet name keeps its HTML as text',text('.pd-other').some(t=>t.includes(EVIL)),text('.pd-other').join('|'));
 ok('home routine title',text('#screen .entry-text strong').some(t=>t.startsWith('體重')),text('#screen .entry-text strong').join('|'));
 ok('home medicine name',text('#screen .entry-text strong').some(t=>t.startsWith('取消')),text('#screen .entry-text strong').join('|'));
 const doses=()=>$$('#screen [data-action=dose]').map(x=>x.getAttribute('aria-label')||x.textContent);
 ok('dose button label keeps the medicine name',doses().length&&doses().every(t=>t.includes('取消')&&/[a-z]{3}/i.test(t)),doses().join('|'));
 ok('interface is still English',/Health/.test(document.body.textContent)&&/Diary|Memories/.test(document.body.textContent));
 meta.tab='diary';render();await settle();
 ok('diary note',text('#screen .entry-text strong').includes('備註'),text('#screen .entry-text strong').join('|'));
 meta.tab='health';render();await settle();
 ok('health medicine name',text('#screen .entry-text strong').some(t=>t.startsWith('取消')),text('#screen .entry-text strong').join('|'));
 openModal('pets');await settle();
 ok('pet list',text('.modal .pet-meta strong').includes('散步')&&text('.modal .pet-meta strong').includes(EVIL),text('.modal .pet-meta strong').join('|'));
 ok('group name',text('.modal strong').some(t=>t.includes('用藥')),text('.modal strong').join('|'));
 openModal('editPet',walk.id);await settle();
 ok('edit form holds the exact name',$('.modal [name=name]').value==='散步',$('.modal [name=name]').value);
 close();handleAction('addActivity');await settle();
 const act=$('.modal').textContent;
 ok('the interface word 散步 is still Walk',/Walk/.test(act),act.slice(0,160));
 close();
 ok('HTML stays escaped',!window.__xss&&!$$('img').some(i=>i.getAttribute('src')==='x'));
 ok('translated page has no isolation marks',!marks.test(document.body.innerHTML));
 ok('nothing saved changed',JSON.stringify(st())===before);
 const own=typeof ownTitle==='function'?ownTitle:v=>v,probe=document.createElement('p');
 probe.textContent=own('洗澡');document.body.append(probe);await settle();
 ok('ready-made title still reads in English',/bath/i.test(probe.textContent),probe.textContent);
 // Mixed sentences: a symbol in front of the owner's word, and text that needs a second pass, still end up in English.
 for(const [name,zh,keep] of [['symbol before a name','🐾 '+ownText('散步')+' 的文件','散步'],['date that needs two passes','每天 23:50 · 12/21（一） 起 · 準時','Dec 21']]){
  probe.textContent=zh;await settle();ok(name,!/[㐀-鿿]/.test(probe.textContent.replace(keep,''))&&probe.textContent.includes(keep),probe.textContent)}
 probe.remove();
 meta.tab='home';await setLocale('zh');
 ok('back to Chinese',text('#screen .hero h2').includes('散步')&&!marks.test(document.body.innerHTML)&&/健康/.test(document.body.textContent));
 await setLocale('en');
 ok('English again',text('#screen .hero h2').includes('散步'),text('#screen h2').join('|'));
 ok('fits the screen',document.documentElement.scrollWidth<=innerWidth+1,document.documentElement.scrollWidth+'>'+innerWidth);
 return out;
})()
