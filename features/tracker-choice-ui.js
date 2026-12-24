/* Choice tracker interface. Canonical records still use commitCustomTracker and its existing lock/CAS. */
(()=>{
 'use strict';
 if(typeof customDefinitionForm!=='function'||typeof CT==='undefined')return;
 const cv=(zh,en)=>uiCopy(zh,en),clone=v=>JSON.parse(JSON.stringify(v));
 let opening=0;
 const formNow=()=>document.querySelector('.modal form[data-form=customDefinition],.modal form[data-form=customRecord]');
 const button=(action,label,id='',disabled=false)=>'<button type="button" class="button outline" data-action="'+action+'" data-id="'+esc(id)+'"'+(disabled?' disabled':'')+'>'+esc(label)+'</button>';
 const errors=new Map([
  ['選項要 2～20 個','Use 2–20 options.'],
  ['至少要有一個啟用中的選項','Keep at least one option active.'],
  ['選項名稱不能重複','Option labels must be unique.'],
  ['請填寫每個選項，最多二十個字','Enter every option label using up to 20 characters.'],
  ['這個選項已有歷史紀錄，請改用停用','This option has saved history. Deactivate it instead of removing it.'],
  ['請重新開啟自訂追蹤表單','Reopen the tracker form before continuing.'],
  ['請選擇一個啟用中的選項','Choose an active option.'],
  ['請確認這筆紀錄會改用最新選項','Confirm that this record will use the current choices.']
 ]);
 function fail(zh,en){throw Error(cv(zh,en||errors.get(zh)||zh))}
 function alive(form,submitting=false){if(!form?.isConnected||!customAlive(form._customContext)||!submitting&&form.dataset.saving==='true')fail('請重新開啟自訂追蹤表單');return form._customContext}
 function remember(form){for(const row of form.querySelectorAll('[data-choice-row]')){const option=form._choiceOptions?.find(o=>o.id===row.dataset.choiceRow);if(option)option.label=row.querySelector('[data-choice-label]').value}}
 function initial(form){
  if(form._choiceOptions)return;
  const ctx=form._customContext,v=ctx?.definition?.versions.at(-1);
  form._choiceOptions=v?.kind==='choice'?clone(v.options):[{id:uuid(),label:'',active:true}];
  const records=customCurrent().pet.records;
  form._choiceUsed=new Set(records.filter(r=>r.tracker_id===ctx.id&&r.value&&typeof r.value==='object').map(r=>r.value.option_id));
 }
 function renderOptions(form,focus=''){
  const holder=form.querySelector('[data-choice-editor]');if(!holder)return;
  holder.innerHTML='<h4>'+esc(cv('選項','Choices'))+'</h4><p class="smallprint">'+esc(cv('先填這一列，再按＋加入下一個選項。保存時需有2～20個選項，至少一個啟用。改名或排序會建立新版本，舊紀錄保留當時文字。','Fill one row, then use + to add another. Save 2–20 options with at least one active. Renaming or reordering creates a new version; old records keep their saved labels.'))+'</p>'+
   form._choiceOptions.map((o,i)=>'<div class="tc-option-row" data-choice-row="'+esc(o.id)+'"><label class="field" for="tc-option-'+esc(o.id)+'">'+esc(cv('選項 '+(i+1),'Option '+(i+1)))+'</label><input class="input" data-choice-label data-no-translate id="tc-option-'+esc(o.id)+'" name="choice_label_'+i+'" type="text" maxlength="20" required value="'+esc(o.label)+'"><input type="hidden" name="choice_id_'+i+'" value="'+esc(o.id)+'"><input type="hidden" name="choice_active_'+i+'" value="'+o.active+'"><p class="caption">'+esc(o.active?cv('啟用中','Active'):cv('已停用；保留歷史','Inactive; history kept'))+'</p><div class="tc-option-actions">'+
    button('customChoiceUp',cv('↑ 上移','↑ Move up'),o.id,i===0)+button('customChoiceDown',cv('↓ 下移','↓ Move down'),o.id,i===form._choiceOptions.length-1)+button('customChoiceToggle',o.active?cv('停用','Deactivate'):cv('啟用','Activate'),o.id)+button('customChoiceRemoveAsk',cv('移除','Remove'),o.id,form._choiceUsed.has(o.id))+'</div>'+(form._choiceUsed.has(o.id)?'<p class="smallprint">'+esc(cv('已有歷史，只能停用，不能移除。','Used in history; deactivate this option instead of removing it.'))+'</p>':'')+(form._choiceRemoving===o.id?'<div class="tc-choice-confirm" role="alert"><p>'+esc(cv('只移除這個尚未使用的選項？儲存項目後才會生效。','Remove this unused option? It takes effect only when you save the tracker.'))+'</p><div class="two-buttons">'+button('customChoiceRemoveNow',cv('確認移除','Confirm removal'),o.id)+button('customChoiceRemoveKeep',cv('保留','Keep'),o.id)+'</div></div>':'')+'</div>').join('')+
   '<button type="button" class="button secondary wide" data-action="customChoiceAdd"'+(form._choiceOptions.length>=20?' disabled':'')+'>＋ '+esc(cv('新增選項','Add option'))+'</button>';
  const enabled=form.elements.custom_kind.value==='choice';holder.hidden=!enabled;holder.querySelectorAll('input,button').forEach(n=>{if(!enabled)n.disabled=true});
  if(focus)holder.querySelector('[data-choice-row="'+CSS.escape(focus)+'"] [data-choice-label]')?.focus();
 }
 function definitionUI(form){
  if(!form)return;initial(form);
  const kindOption=form.querySelector('[name=custom_kind] option[value=choice]');if(kindOption)kindOption.textContent=cv('自訂選項','Custom choices');
  if(!form.querySelector('[data-choice-editor]')){const holder=document.createElement('div');holder.dataset.choiceEditor='';form.querySelector('[data-custom-number]').before(holder);renderOptions(form)}
  const holder=form.querySelector('[data-choice-editor]'),isChoice=form.elements.custom_kind.value==='choice';holder.hidden=!isChoice;
  holder.querySelectorAll('input').forEach(n=>n.disabled=!isChoice);
  holder.querySelectorAll('button').forEach(n=>{n.disabled=!isChoice||n.dataset.action==='customChoiceAdd'&&form._choiceOptions.length>=20||n.dataset.action==='customChoiceRemoveAsk'&&form._choiceUsed.has(n.dataset.id)||n.dataset.action==='customChoiceUp'&&form._choiceOptions[0]?.id===n.dataset.id||n.dataset.action==='customChoiceDown'&&form._choiceOptions.at(-1)?.id===n.dataset.id});
 }
 const baseDefinitionForm=customDefinitionForm;
 customDefinitionForm=async function(...args){const token=++opening,result=await baseDefinitionForm.apply(this,args);if(token!==opening)return result;const form=document.querySelector('.modal form[data-form=customDefinition]');if(form){definitionUI(form);form.closest('.modal')._initial=modalDraftSnapshot(form.closest('.modal'))}return result};
 const baseDefinitionSync=syncCustomDefinition;
 syncCustomDefinition=function(form){const result=baseDefinitionSync(form);if(form?._customContext)definitionUI(form);return result};

 const baseManager=customManager;
 customManager=async function(...args){
  const token=++opening,result=await baseManager.apply(this,args);if(token!==opening)return result;const list=document.querySelector('.modal .custom-definition-list');if(!list||meta.mode!=='guest')return result;
  const sheet=list.closest('.modal'),intro=sheet.querySelector('.smallprint');if(intro)intro.textContent=cv('只存在本機，完整 ZIP 會包含項目與歷史。可記錄數量、勾選、時間、文字或自訂選項；上下限由你自行設定，不代表醫療正常值。','Saved on this device. Full ZIP backups include definitions and history. Record numbers, checkboxes, times, text or your own choices. Your limits are not medical reference ranges.');
  const {pet,snapshot,origin}=customCurrent();for(const entry of list.querySelectorAll('.entry')){const id=entry.querySelector('[data-action=customEditDefinition]')?.dataset.id,d=pet.definitions.find(d=>d.id===id);if(d?.versions.at(-1).kind==='choice'){entry.querySelector('.entry-text strong')?.setAttribute('data-no-translate','');const state=entry.querySelector('.entry-text small');if(state)state.textContent=cv('自訂選項','Custom choices')+' · '+(d.active?cv('啟用中','Active'):cv('已停用','Inactive'))}}
  const on=sheet.querySelector('[name=custom_day]')?.value;if(on){const groups=CT.summary(snapshot,origin.petId,on),rows=sheet.querySelectorAll('.custom-day-summary .entry');for(let i=0;i<groups.length;i++)if(groups[i].kind==='choice'&&rows[i]){rows[i].querySelector('.entry-text strong')?.setAttribute('data-no-translate','');if(groups[i].count)rows[i].querySelector('.entry-text small')?.setAttribute('data-no-translate','')}}
  return result;
 };

 function selected(form){return form.querySelector('[data-choice-value] select')?.value||form.querySelector('[data-choice-value] input[type=radio]:checked')?.value||''}
 function choose(form,id){const select=form.querySelector('[data-choice-value] select');if(select)select.value=id;else for(const radio of form.querySelectorAll('[data-choice-value] input[type=radio]'))radio.checked=radio.value===id}
 function currentOption(ctx,id){return (ctx.schema.options||[]).find(o=>o.id===id)}
 function choiceControls(form,id=''){
  const ctx=form._customContext,host=form.querySelector('[data-choice-value]');if(!host)return;
  const original=ctx._choiceOriginalRecord,options=(ctx.schema.options||[]).filter(o=>o.active||original&&ctx.schema.version===original.definition_version&&o.id===original.value?.option_id);
  const title=ctx.schema.name;
  host.innerHTML='<label class="field" id="tc-value-label" for="tc-choice-value">'+esc(cv('選擇內容','Choose a value'))+'</label>'+(options.length<=4?'<fieldset class="tc-choice-grid" aria-labelledby="tc-value-label"><legend class="tc-choice-legend">'+esc(cv('請選一個','Choose one'))+'</legend>'+options.map(o=>'<label class="tc-choice-tile"><input type="radio" name="custom_value" value="'+esc(o.id)+'" required'+(id===o.id?' checked':'')+'><span data-no-translate>'+esc(o.label)+'</span>'+(!o.active?'<small>'+esc(cv('已停用；可保留原值','Inactive; keep the saved value'))+'</small>':'')+'</label>').join('')+'</fieldset>':'<select class="input" data-no-translate id="tc-choice-value" name="custom_value" required aria-label="'+esc(title)+'"><option value="">'+esc(cv('請選擇','Choose'))+'</option>'+options.map(o=>'<option value="'+esc(o.id)+'"'+(id===o.id?' selected':'')+'>'+esc(o.label)+(!o.active?' · '+esc(cv('已停用','Inactive')):'')+'</option>').join('')+'</select>');
  updateRebindWarning(form);
 }
 function updateRebindWarning(form){
  const warning=form.querySelector('[data-choice-rebind-warning]');if(!warning)return;
  const ctx=form._customContext,active=!!form.querySelector('[name=custom_rebind]')?.checked;warning.hidden=!active;
  const originalNotice=form.querySelector('[data-choice-original-notice]');if(originalNotice)originalNotice.hidden=active;
  const caption=form.closest('.modal').querySelector('[data-choice-record-caption]');if(caption)caption.textContent=ownText(currentPet().name)+' · '+cv('自訂選項','Custom choices')+' · '+cv('第 '+ctx.schema.version+' 版','Version '+ctx.schema.version);
  warning.querySelector('input').disabled=!active;warning.querySelector('input').required=active;
  const option=currentOption(ctx,selected(form));warning.querySelector('[data-choice-rebind-message]').textContent=cv('這筆會改成現在的選項「'+(option?.label||'尚未選擇')+'」，原本的「'+ctx._choiceOriginalRecord.value.label+'」不會保留在這筆紀錄。','This record will use the current choice “'+(option?.label||'not selected')+'”. Its original value “'+ctx._choiceOriginalRecord.value.label+'” will be replaced.');
 }
 function recordUI(form){
  const ctx=form?._customContext;if(!ctx||ctx.schema.kind!=='choice')return;
  const old=form.querySelector('[name=custom_value]'),label=old?.previousElementSibling;if(!old)return;
  if(label?.tagName==='LABEL')label.remove();old.remove();
  ctx._choiceOriginalSchema=clone(ctx.schema);ctx._choiceOriginalRecord=ctx.record?clone(ctx.record):null;
  const d=customCurrent().pet.definitions.find(d=>d.id===ctx.trackerId);ctx._choiceLatest=d?clone(d.versions.at(-1)):null;
  const caption=form.previousElementSibling;if(caption?.classList.contains('caption')){caption.dataset.choiceRecordCaption='';caption.dataset.noTranslate='';caption.textContent=currentPet().name+' · '+cv('自訂選項','Custom choices')+' · '+cv('第 '+ctx.schema.version+' 版','Version '+ctx.schema.version)}
  if(ctx.record){const notice=[...form.querySelectorAll('p.smallprint')].find(n=>!n.querySelector('button'));if(notice)notice.dataset.choiceOriginalNotice=''}
  const host=document.createElement('div');host.dataset.choiceValue='';form.prepend(host);
  choiceControls(form,ctx.record?.value?.option_id||'');
  if(ctx.record&&ctx._choiceLatest?.kind==='choice'&&ctx._choiceLatest.version!==ctx.version){
   const block=document.createElement('div');block.dataset.choiceRebind='';block.innerHTML='<label class="restore-preference-choice"><input type="checkbox" name="custom_rebind"> '+esc(cv('改用目前最新的選項（先確認再保存）','Use the current choices (confirm before saving)'))+'</label><div data-choice-rebind-warning hidden role="alert"><p class="smallprint" data-choice-rebind-message></p><label class="restore-preference-choice"><input type="checkbox" name="custom_rebind_confirm" disabled> '+esc(cv('我確認要取代這筆原本的選項','I confirm replacing this record’s original choice'))+'</label></div>';host.after(block);updateRebindWarning(form);
  }
  const edit=document.createElement('div');edit.dataset.choiceManage='';edit.innerHTML=button('customChoiceManage',cv('✏️ 自填或管理選項','✏️ Add or edit choices'))+'<div data-choice-leave hidden role="alert"><p class="smallprint">'+esc(cv('前往管理選項會離開這筆尚未保存的輸入。要繼續嗎？','Editing choices leaves this unsaved entry. Continue?'))+'</p><div class="two-buttons">'+button('customChoiceManageNow',cv('前往管理','Edit choices'))+button('customChoiceManageKeep',cv('繼續填寫','Keep entering'))+'</div></div>';host.after(edit);
 }
 const baseRecordForm=customRecordForm;
 customRecordForm=async function(...args){const token=++opening,result=await baseRecordForm.apply(this,args);if(token!==opening)return result;const form=document.querySelector('.modal form[data-form=customRecord]');if(form){recordUI(form);form.closest('.modal')._initial=modalDraftSnapshot(form.closest('.modal'))}return result};
 const baseEvent=customEventFromForm;
 customEventFromForm=function(form,values){const event=baseEvent(form,values),ctx=form._customContext;if(ctx.schema.kind!=='choice')return event;const option=currentOption(ctx,values.custom_value);if(!option)fail('請選擇一個啟用中的選項');event.value={option_id:option.id,label:option.label};return event};
 const baseValueText=customValueText;
 customValueText=function(row,version){if(version.kind!=='choice')return baseValueText(row,version);let inactive=false;try{const d=customCurrent().pet.definitions.find(d=>d.id===row.tracker_id),latest=d?.versions.at(-1);inactive=latest?.kind==='choice'&&!latest.options.find(o=>o.id===row.value.option_id)?.active}catch{}return String(row.value.label)+(inactive?cv('（已停用）',' (inactive)'):'')};
 const baseHistory=renderCustomHistory;
 renderCustomHistory=async function(...args){const result=await baseHistory.apply(this,args);const form=args[0];if(!form?.isConnected||!customAlive(form._customContext))return result;const {pet}=customCurrent();for(const row of document.querySelectorAll('#custom-history-results .entry')){const id=row.querySelector('[data-action=customEditRecord],[data-action=customRestoreAsk],[data-action=customWithdrawAsk]')?.dataset.id,r=pet.records.find(r=>r.id===id),d=r&&pet.definitions.find(d=>d.id===r.tracker_id),v=d?.versions.find(v=>v.version===r.definition_version);if(v?.kind==='choice'){const title=row.querySelector('.entry-text strong'),value=row.querySelector('.entry-text small');if(title){title.setAttribute('data-no-translate','');title.textContent=ownText(v.name)+(r.withdrawn?cv(' · 已撤回',' · Withdrawn'):'')}if(value){value.setAttribute('data-no-translate','');value.textContent=customValueText(r,v)}if(r.note){const note=row.querySelectorAll('.entry-text small')[2];if(note){note.setAttribute('data-no-translate','');note.textContent=r.note}}}}return result};
 const baseSubmit=handleCustomSubmit;
 handleCustomSubmit=async function(form,values){
  if(form.dataset.customPrefill==='true')fail('正在帶入上次內容，請稍候再保存','The previous value is loading. Wait before saving.');
  const type=form.dataset.form,ctx=form._customContext;
  if(type==='customDefinition'&&values.custom_kind==='choice'){
   alive(form,true);remember(form);const options=form._choiceOptions;
   if(options.length<2||options.length>20)fail('選項要 2～20 個');if(!options.some(o=>o.active))fail('至少要有一個啟用中的選項');
   const labels=new Set();for(const o of options){const label=o.label.normalize('NFKC').trim();if(!label||label.length>20||/[\u0000-\u001f\u007f]/.test(label))fail('請填寫每個選項，最多二十個字');const key=label.toLowerCase();if(labels.has(key))fail('選項名稱不能重複');labels.add(key)}
   const definition=CT.normalizeDefinition({name:values.custom_name,kind:'choice',unit:'',min:null,max:null,options:options.map(({id,label,active})=>({id,label,active}))});
   await commitCustomTracker(ctx,{id:ctx.id,base:ctx.base,kind:ctx.definition?'revise':'define',values:ctx.definition?{definition,confirm_schema_change:values.confirm_schema_change==='yes'}:definition});
   if(!customAlive(ctx))return;await customManager();render();toast(cv('自訂選項已保存','Choices saved'),'success');return;
  }
  if(type==='customRecord'&&ctx?.schema.kind==='choice'&&form.querySelector('[name=custom_rebind]')?.checked){
   alive(form,true);if(values.custom_rebind_confirm!=='on')fail('請確認這筆紀錄會改用最新選項');
   const event=customEventFromForm(form,values);await commitCustomTracker(ctx,{id:ctx.id,base:ctx.base,kind:'rebind',values:{definition_version:ctx._choiceLatest.version,event,confirm_definition_change:true}});
   if(!customAlive(ctx))return;await customHistoryModal();render();toast(cv('這筆已改用最新選項','This record now uses the current choices'),'success');return;
  }
  return baseSubmit.apply(this,arguments);
 };
 const baseAction=customAction;
 customAction=async function(action,id){
  if(action==='customChoiceAdd'||action==='customChoiceUp'||action==='customChoiceDown'||action==='customChoiceToggle'||action==='customChoiceRemoveAsk'||action==='customChoiceRemoveNow'||action==='customChoiceRemoveKeep'){
   const form=formNow();alive(form);if(form.dataset.form!=='customDefinition'||form.elements.custom_kind.value!=='choice')fail('請重新開啟自訂追蹤表單');remember(form);const options=form._choiceOptions,index=options.findIndex(o=>o.id===id);
   if(action==='customChoiceAdd'){if(options.length>=20)return;const last=options.at(-1);if(last&&!last.label.trim()){form.querySelector('[data-choice-row="'+CSS.escape(last.id)+'"] [data-choice-label]')?.focus();toast(cv('先填完這一列，再新增下一個選項。','Fill the current row before adding another option.'));return}const option={id:uuid(),label:'',active:true};options.push(option);renderOptions(form,option.id);return}
   if(index<0)fail('請重新開啟自訂追蹤表單');
   if(action==='customChoiceUp'&&index>0)[options[index-1],options[index]]=[options[index],options[index-1]];
   if(action==='customChoiceDown'&&index<options.length-1)[options[index+1],options[index]]=[options[index],options[index+1]];
   if(action==='customChoiceToggle')options[index].active=!options[index].active;
   if(action==='customChoiceRemoveAsk'){if(form._choiceUsed.has(id))fail('這個選項已有歷史紀錄，請改用停用');form._choiceRemoving=id;renderOptions(form);return}
   if(action==='customChoiceRemoveKeep'){delete form._choiceRemoving;renderOptions(form);return}
   if(action==='customChoiceRemoveNow'){if(form._choiceRemoving!==id||form._choiceUsed.has(id))fail('這個選項已有歷史紀錄，請改用停用');options.splice(index,1);delete form._choiceRemoving}
   renderOptions(form);return;
  }
  if(action==='customChoiceManage'||action==='customChoiceManageKeep'||action==='customChoiceManageNow'){
   const form=formNow(),ctx=alive(form);if(form.dataset.form!=='customRecord')fail('請重新開啟自訂追蹤表單');
   if(action==='customChoiceManage'){form.querySelector('[data-choice-leave]').hidden=false;return}
   if(action==='customChoiceManageKeep'){form.querySelector('[data-choice-leave]').hidden=true;return}
   return customDefinitionForm(ctx.trackerId);
  }
  if(action==='customSameLast'){
   const form=formNow(),ctx=form?._customContext;if(form?.dataset.form==='customRecord'&&ctx?.schema.kind==='choice'){
    alive(form);if(form.dataset.customPrefill==='true')return;const stamp=()=>JSON.stringify([selected(form),form.elements.custom_note.value,ctx.schema.version,!!form.querySelector('[name=custom_rebind]')?.checked]),signature=stamp(),buttons=[...form.querySelectorAll('button')],states=buttons.map(b=>b.disabled);form.dataset.customPrefill='true';buttons.forEach(b=>b.disabled=true);
    try{await refreshCustomTrackers();if(!form.isConnected||!customAlive(ctx)||form.dataset.saving==='true')return;if(signature!==stamp()){toast(cv('輸入已修改，請再按一次帶入上次內容','Your input changed. Choose “Use last value” again.'));return}const last=CT.lastValue(readCustomTrackers(),ctx.petId,ctx.trackerId);if(!last||!currentOption(ctx,last.value?.option_id)?.active)fail('請選擇一個啟用中的選項');choose(form,last.value.option_id);form.elements.custom_note.value=last.note;resumeDraftEditing(form);toast(cv('已帶入內容，日期與時間維持這次設定','Last value filled. This entry keeps its date and time.'));return}finally{delete form.dataset.customPrefill;if(form.dataset.saving!=='true')buttons.forEach((b,i)=>{if(b.isConnected)b.disabled=states[i]})}
   }
  }
  return baseAction.apply(this,arguments);
 };
 document.addEventListener('change',e=>{
  const form=e.target.form;if(!form?.matches('form[data-form=customRecord]')||!form._customContext?._choiceOriginalSchema)return;
  const ctx=form._customContext;
  if(e.target.name==='custom_rebind'){
   const rebind=e.target.checked;ctx.schema=clone(rebind?ctx._choiceLatest:ctx._choiceOriginalSchema);const originalId=ctx._choiceOriginalRecord?.value.option_id||'',candidate=(ctx.schema.options||[]).find(o=>o.id===originalId&&o.active);choiceControls(form,rebind?(candidate?.id||''):originalId);form.querySelector('[name=custom_rebind_confirm]').checked=false;
  }else if(e.target.name==='custom_value'){const confirm=form.querySelector('[name=custom_rebind_confirm]');if(confirm)confirm.checked=false;updateRebindWarning(form)}
 });
 const style=document.createElement('style');style.dataset.trackerChoices='';style.textContent='.tc-option-row{margin:16px 0;padding:0 0 16px;border-bottom:1px solid var(--line)}.tc-option-row .caption{margin:6px 0}.tc-option-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.tc-option-actions button{min-width:0;min-height:44px;padding:8px;white-space:normal}.tc-choice-grid{border:0;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;min-width:0}.tc-choice-legend{font-size:14px;margin-bottom:8px}.tc-choice-tile{min-width:0;min-height:48px;display:flex;align-items:center;gap:8px;padding:10px;border:1.5px solid var(--btn-edge,var(--ink));border-radius:12px;background:var(--paper);color:var(--ink);overflow-wrap:anywhere}.tc-choice-tile input{flex:none;width:22px;height:22px;accent-color:var(--ink);margin:0}.tc-choice-tile:has(input:checked){box-shadow:inset 0 0 0 2px var(--ink);font-weight:750}.tc-choice-tile:focus-within{outline:2px solid var(--ink);outline-offset:2px}.tc-choice-tile small{font-size:12px}.tc-choice-confirm,[data-choice-rebind],[data-choice-manage]{margin:12px 0}[data-choice-manage]>.button{width:100%}[data-choice-rebind-warning] p{margin:8px 0}.tc-choice-grid:has(>.tc-choice-tile:only-child){grid-template-columns:minmax(0,1fr)}@media(max-width:350px){.tc-choice-grid{grid-template-columns:minmax(0,1fr)}}';document.head.append(style);
})();
