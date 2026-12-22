/* Cycle 2: compare entered care schedules, with no completion or reminder writes. */
(()=>{
 const H=PawDaysWorkbench.helpers,{cv,html,input,select,check,button,value,checked,dates,picked,bad,csv,ics}=H;
 const labels={vaccine:'Vaccination',rabies:'Rabies',flea:'Flea prevention',deworm:'Deworming',heartworm:'Heartworm prevention',checkup:'Health check',dental:'Teeth cleaning',bath:'Bath',nail:'Nail trim',brush:'Brushing',custom:'Custom care'};
 const kindLabel=k=>cv(ROUTINE_KINDS[k]?.[1]||k,labels[k]||k);
 PawDaysWorkbench.register({id:'care',title:['跨照護日程檢視','Care schedule review'],
 fields:data=>'<p>'+html(cv('依固定日期列出預覽；依完成日期的安排只列下一期，不猜測之後何時完成。','Fixed schedules can be previewed. Completion-based schedules show only their next occurrence; later completion dates are not guessed.'))+'</p><div class="wb-grid">'+input('from','開始日期','Start date',localDate(),'date')+input('to','結束日期','End date',addDays(localDate(),29),'date')+select('kind','照護類型','Care type',[['','全部','All'],...Array.from(new Set(data.care_routines.map(r=>r.kind))).map(k=>[k,ROUTINE_KINDS[k]?.[1]||k,labels[k]||k])])+select('anchor','排程方式','Schedule basis',[['','全部','All'],['fixed','固定日期','Fixed dates'],['completion','依完成日期','After completion']])+'</div><div class="wb-actions">'+button('month','30天','30 days')+button('quarter','90天','90 days')+button('half','180天','180 days')+'</div>'+check('paused','列出暫停／已完成單次資訊','Show paused/completed one-time information')+check('notes','輸出包含已輸入的備註','Include entered notes in files')+'<fieldset><legend>'+html(cv('選取照護項目','Select care items'))+'</legend>'+data.care_routines.map(r=>'<label class="wb-check"><input type="checkbox" data-wb-input="routine" value="'+html(r.id)+'" checked><span data-no-translate>'+html(r.title)+'</span></label>').join('')+'</fieldset>',
 action(u,key){const n={month:29,quarter:89,half:179}[key];if(n!==undefined)u.form.querySelector('[data-wb-input=to]').value=addDays(value(u,'from'),n)},
 build(u){const period=dates(u,183),ids=new Set(picked(u,'routine')),kind=value(u,'kind'),basis=value(u,'anchor');if(!ids.size)bad('routine','請至少選一項照護。','Select at least one care item.');const chosen=u.data.care_routines.filter(r=>ids.has(r.id)&&(!kind||r.kind===kind)&&(!basis||(basis==='fixed'?r.anchor==='fixed':r.anchor!=='fixed')));
 const rows=[],overdue=[],issues=[],paused=[],completion=[];
 for(const r of chosen){if(r.paused){paused.push([r.title,r.last_done_on||'',cv('不列入預覽','Not included in the plan')]);continue;}
 const repeats=r.repeat_times==null?1:Number(r.repeat_times);
 if(!validDate(r.next_due_on)||r.end_on&&(!validDate(r.end_on)||r.end_on<r.next_due_on)||r.anchor==='fixed'&&r.schedule_anchor_on&&!validDate(r.schedule_anchor_on)||!Number.isInteger(repeats)||repeats<1||repeats>12||!['once',...Object.keys(ROUTINE_LIMITS)].includes(r.repeat_unit)||r.repeat_unit!=='once'&&(!Number.isInteger(Number(r.repeat_every))||Number(r.repeat_every)<1||Number(r.repeat_every)>ROUTINE_LIMITS[r.repeat_unit])){issues.push([r.title,cv('日期、頻率或次數需要核對','Review dates, frequency or repeat count')]);continue;}
 if(r.next_due_on<period.from)overdue.push([r.title,r.next_due_on,repeats]);
 if(r.anchor!=='fixed'&&r.repeat_unit!=='once')completion.push([r.title,r.next_due_on,cv('僅此下一期，後續依實際完成日期','Only this next occurrence; later dates depend on actual completion')]);
 const projected=routineDates(r,184,period.from).filter(d=>d>=period.from&&d<=period.to);
 for(const date of projected)rows.push([date,r.title,kindLabel(r.kind),r.anchor==='fixed'?cv('固定日期預覽','Fixed-date preview'):cv('下一期待辦日期','Next occurrence'),repeats,checked(u,'notes')?r.note||'':'']);
 }
 if(rows.length>2000)throw Error(cv('日程超過2000筆，請縮短範圍。','The plan exceeds 2,000 entries. Shorten the range.'));rows.sort((a,b)=>a[0].localeCompare(b[0])||a[1].localeCompare(b[1]));const summary=new Map(),groups=new Map();for(const r of rows){const prior=summary.get(r[0])||[0,0];summary.set(r[0],[prior[0]+1,prior[1]+r[4]]);if(!groups.has(r[0]))groups.set(r[0],[]);groups.get(r[0]).push(r[1])}
 return {note:cv('這些是日期預覽，不代表照護已完成或通知已送達。','These are date previews, not completed care or delivered notifications.'),sections:[
 [cv('每日項目與次數','Care items and repetitions by day'),[cv('日期','Date'),cv('照護項目數','Care items'),cv('已設定次數','Entered repetitions')],[...summary].map(([d,a])=>[d,...a])],
 [cv('日期明細','Schedule details'),[cv('日期','Date'),cv('項目','Item'),cv('類型','Type'),cv('依據','Basis'),cv('次數','Repetitions'),cv('備註','Notes')],rows],
 [cv('早於範圍的未完成日期','Outstanding dates before the range'),[cv('項目','Item'),cv('原定日期','Entered date'),cv('次數','Repetitions')],overdue],
 [cv('同日多項照護','Several care items on one day'),[cv('日期','Date'),cv('項目','Items')],[...groups].filter(([,a])=>a.length>1).map(([d,a])=>[d,a.join(' / ')])],
 [cv('依完成日安排的限制','Completion-based schedule limits'),[cv('項目','Item'),cv('下一期','Next occurrence'),cv('說明','Details')],completion],
 [cv('待核對','Needs review'),[cv('項目','Item'),cv('原因','Reason')],issues],
 ...(checked(u,'paused')?[[cv('暫停或已完成單次','Paused or completed one-time items'),[cv('項目','Item'),cv('上次完成','Last completion'),cv('狀態','Status')],paused]]:[])],files:rows.length?{
 csv:{type:'text/csv;charset=utf-8',text:csv(['date','item','type','basis','entered_repetitions','note'],rows)},
 ics:{type:'text/calendar;charset=utf-8',text:ics(rows.map(r=>({date:r[0],title:r[1],description:cv('預覽，未記錄完成。已設定次數：','Preview only; completion not recorded. Entered repetitions: ')+r[4]+(r[5]?'\n'+r[5]:'' )})))}}:{}};
 }});
})();
