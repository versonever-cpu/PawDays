/* CC5 integration: derived reminders, explicit calendar download and restore ownership checks. */
(function(){
 'use strict';
 const cv=(z,e)=>uiCopy(z,e),VA=window.PawDaysVisitAgenda,TC=window.PawDaysTemporaryCare;
 let pending=null,epoch=0,lastScope='';
 const scope=()=>JSON.stringify([meta.mode,meta.user?.id||'',currentPet()?.id||'',meta.tab]);
 const clear=()=>{if(pending?.url)URL.revokeObjectURL(pending.url);pending=null;};
 function rows(pet){
  if(!pet||meta.mode!=='guest'||meta.user)return [];
  try{return VA.reminderRows(pet.profile_details?.visit_agenda||VA.empty(),pet.id).map(r=>({...r,next_visit_at:new Date(Date.parse(r.when+':00Z')-r.utc_offset_minutes*60000).toISOString(),_agenda_followup:true}));}catch{return [];}
 }
 const priorVisits=upcomingVisits;
 upcomingVisits=function(pet=currentPet()){
  const from=Date.now()-3*3600000;
  return [...priorVisits(pet),...rows(pet).filter(r=>Date.parse(r.next_visit_at)>=from)].sort((a,b)=>Date.parse(a.next_visit_at)-Date.parse(b.next_visit_at));
 };
 const priorCard=visitCard;
 visitCard=function(r){if(!r._agenda_followup)return priorCard(r);const p=visitParts(r.next_visit_at);return '<div class="visit-card" data-agenda-reminder="'+esc(r.id)+'"><div class="visit-when"><span class="visit-badge">'+esc(cv('後續事項提醒','Follow-up reminder'))+'</span><strong>'+esc(mdText(p.date)+' '+p.time)+'</strong><small data-no-translate>'+esc(r.label)+'</small></div><div class="visit-actions"><button class="button outline" data-action="agendaReminderCalendar" data-id="'+esc(r.id)+'">'+esc(cv('加入行事曆','Add to calendar'))+'</button><button class="button secondary" data-action="visitAgendaOpen">'+esc(cv('查看議程','View agendas'))+'</button></div></div>';};
 const escapeIcs=x=>String(x).replace(/\\/g,'\\\\').replace(/\r\n|\r|\n/g,'\\n').replace(/;/g,'\\;').replace(/,/g,'\\,');
 function fold(line){let out='',part='',n=0;for(const c of line){const size=new TextEncoder().encode(c).length;if(n+size>75){out+=part+'\r\n';part=' ';n=1;}part+=c;n+=size;}return out+part;}
 function ics(r,notes){const stamp=s=>s.replace(/[-:]/g,'').replace(/\.\d{3}/,'');return ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//PawDays//Owner follow-up//EN','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+r.id+'@pawdays.local','DTSTAMP:'+stamp(new Date().toISOString()),'DTSTART:'+stamp(r.next_visit_at),'SUMMARY:'+escapeIcs(r.label),...(notes&&r.note?['DESCRIPTION:'+escapeIcs(r.note)]:[]),'END:VEVENT','END:VCALENDAR'].map(fold).join('\r\n')+'\r\n';}
 function current(){const pet=currentPet();if(!pending||pending.epoch!==epoch||pending.scope!==scope()||meta.mode!=='guest'||meta.user)return null;const r=rows(pet).find(x=>x.id===pending.id);return r&&JSON.stringify(r)===pending.fingerprint?r:null;}
 function open(id){const r=rows(currentPet()).find(x=>x.id===id);clear();if(!r)throw Error(cv('這個提醒已變更，請重新查看。','This reminder has changed. Review it again.'));pending={id,scope:scope(),epoch,fingerprint:JSON.stringify(r)};modal(cv('加入行事曆','Add to calendar'),'<p data-no-translate>'+esc(r.label)+'</p><p>'+esc(cv('只準備行事曆檔案。請自行匯入並確認裝置提醒；修改或取消後，舊行事曆事件需另行核對。','Prepare a calendar file, then import it and check device reminders yourself. Review old calendar events separately after edits or cancellation.'))+'</p><label class="field" for="agenda-include-note"><input id="agenda-include-note" type="checkbox" data-agenda-include-note> '+esc(cv('加入私人備註（預設不含）','Include private notes (off by default)'))+'</label><button class="button wide" data-action="agendaReminderPrepare">'+esc(cv('準備檔案','Prepare file'))+'</button><div data-agenda-calendar-file></div>');}
 const priorAction=handleAction;
 handleAction=async function(action,id,...args){
  if(action==='agendaReminderCalendar'||action==='calendarVisit'&&rows(currentPet()).some(r=>r.id===id))return open(id);
  if(action==='agendaReminderPrepare'){
   const r=current();if(!r){clear();throw Error(cv('來源已變更，請重新開啟提醒。','The source changed. Reopen the reminder.'));}
   const host=document.querySelector('[data-agenda-calendar-file]');if(!host)return;
   if(pending.url)URL.revokeObjectURL(pending.url);
   pending.preparedNotes=!!document.querySelector('[data-agenda-include-note]')?.checked;
   pending.url=URL.createObjectURL(new Blob([ics(r,pending.preparedNotes)],{type:'text/calendar;charset=utf-8'}));
   host.innerHTML='<a class="button wide" data-agenda-calendar-download href="'+esc(pending.url)+'" download="pawdays-follow-up.ics">'+esc(cv('點按下載行事曆檔案','Tap to download calendar file'))+'</a>';return;
  }
  if(['close','backdrop'].includes(action))clear();
  return priorAction.call(this,action,id,...args);
 };
 document.addEventListener('click',e=>{if(e.target.closest('[data-agenda-calendar-download]')&&(!current()||pending.preparedNotes!==!!document.querySelector('[data-agenda-include-note]')?.checked)){e.preventDefault();e.stopImmediatePropagation();clear();}},true);
 document.addEventListener('change',e=>{if(!e.target.matches('[data-agenda-include-note]')||!pending)return;if(pending.url)URL.revokeObjectURL(pending.url);pending.url=null;delete pending.preparedNotes;const host=document.querySelector('[data-agenda-calendar-file]');if(host)host.textContent=cv('分享內容已變更，請重新準備檔案。','Sharing selection changed. Prepare the file again.');});
 const priorRender=render;render=function(...args){const next=scope();if(next!==lastScope){lastScope=next;epoch++;if(pending){clear();if(document.querySelector('[data-agenda-calendar-file]'))close();}}return priorRender.apply(this,args);};
 const priorInspect=inspectGuestArchive;
 inspectGuestArchive=function(files){const result=priorInspect(files),data=result.data,documents=result.restoreDocs.map(d=>d.meta),petIds=data.pets.map(p=>p.id);for(const p of data.pets){const profile=p.profile_details||{};if(profile.visit_agenda)VA.portable(profile.visit_agenda,p.id,{records:{health_records:data.health_records,health_observations:data.health_observations},documents});if(profile.temporary_care)TC.portable(profile.temporary_care,p.id,petIds,{documents,assets:data.media_assets,medications:data.medications});}return result;};
 window.addEventListener('pagehide',clear);
})();
