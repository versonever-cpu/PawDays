/* Cycle 1: multi-medication plans use entered schedules; never infer intervals or given doses. */
(()=>{
 const H=PawDaysWorkbench.helpers,{cv,html,input,select,check,button,value,checked,dates,picked,bad,csv,ics}=H;
 const weekdays=()=>'<fieldset><legend>'+html(cv('顯示星期','Show weekdays'))+'</legend>'+['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].map((en,i)=>check('weekday',['一','二','三','四','五','六','日'][i],en,true,'value="'+(i+1)+'"')).join('')+'</fieldset>';
 PawDaysWorkbench.register({id:'medication',title:['跨用藥計畫檢視','Medication plan review'],
 fields:data=>'<p>'+html(cv('只列飼主已輸入的安排，不判斷劑量或建議間隔；預覽不代表已給藥。','Shows schedules already entered by the owner, without dose or interval recommendations. A plan does not mean a dose was given.'))+'</p><div class="wb-grid">'+input('from','開始日期','Start date',localDate(),'date')+input('to','結束日期','End date',addDays(localDate(),6),'date')+input('query','名稱或用法搜尋','Search name or instructions','')+select('group','排列方式','Group by',[['date','依日期','Date'],['medicine','依藥品','Medicine'],['time','依時間','Time']])+'</div><div class="wb-actions">'+button('seven','七天預覽','Seven-day preview')+button('thirty','三十天預覽','Thirty-day preview')+'</div>'+check('instructions','清冊包含已輸入的用法','Include entered instructions in files')+check('inactive','列出停用／已結束資訊（不列為待給藥）','Show inactive/ended information (not scheduled doses)')+weekdays()+'<fieldset><legend>'+html(cv('選取藥品','Select medicines'))+'</legend>'+data.medications.map(m=>'<label class="wb-check"><input type="checkbox" data-wb-input="medicine" value="'+html(m.id)+'" checked><span data-no-translate>'+html(m.name)+'</span></label>').join('')+'</fieldset>',
 action(u,key){if(['seven','thirty'].includes(key)){u.form.querySelector('[data-wb-input=to]').value=addDays(value(u,'from'),key==='seven'?6:29)}},
 build(u){const period=dates(u,31),ids=new Set(picked(u,'medicine')),days=new Set(picked(u,'weekday').map(Number)),q=value(u,'query').normalize('NFKC').toLocaleLowerCase('en-US'),meds=u.data.medications.filter(m=>ids.has(m.id)&&(!q||[m.name,m.instructions].some(v=>String(v||'').normalize('NFKC').toLocaleLowerCase('en-US').includes(q))));
 if(!ids.size)bad('medicine','請至少選一項藥品。','Select at least one medicine.');if(!days.size)bad('weekday','請至少選一個星期。','Select at least one weekday.');
 const rows=[],issues=[];
 for(const m of meds){let valid=true;const repeat=medRepeat(m);if(['once','every_n_days'].includes(repeat)&&!validDate(m.start_on)){valid=false;issues.push([m.name,cv('這種安排需要明確開始日期，不猜測日期','This schedule needs an explicit start date; the tool will not guess')])}if(repeat==='weekly'&&!medWeekdays(m).length){valid=false;issues.push([m.name,cv('每週安排未選星期','No weekdays are selected for this weekly schedule')])}if(repeat==='every_n_days'&&(!Number.isInteger(Number(m.repeat_interval))||Number(m.repeat_interval)<1)){valid=false;issues.push([m.name,cv('未填有效間隔','No valid interval is entered')])}if(m.dose_pattern){try{validateDosePattern(m.dose_pattern);if(!validDate(m.start_on)){valid=false;issues.push([m.name,cv('週期缺少有效開始日','A cycle needs a valid start date')])}}catch{valid=false;issues.push([m.name,cv('週期資料需要檢查','Review the cycle data')])}}
 if(m.start_on&&!validDate(m.start_on)||m.end_on&&!validDate(m.end_on)||m.start_on&&m.end_on&&m.end_on<m.start_on){valid=false;issues.push([m.name,cv('起訖日期需要檢查','Review the start/end dates')])}
 if(!valid)continue;
 for(const date of period.days){if(!days.has(isoWeekday(date))||!medDueOn(m,date))continue;const slots=medSlots(m,date);for(const time of slots){if(!TIME_RE.test(time||'')){issues.push([m.name,cv('尚未填明確時刻，不猜測時間','No explicit time; the tool will not guess')]);continue;}rows.push([date,time,m.name,m.dose||'',checked(u,'instructions')?m.instructions||'':'']);}}
 }
 if(rows.length>2000)throw Error(cv('安排超過2000筆，請縮短日期或減少選取。','The plan exceeds 2,000 entries. Shorten the range or select fewer medicines.'));
 const group=value(u,'group');rows.sort((a,b)=>{const keys=group==='medicine'?[2,0,1]:group==='time'?[1,0,2]:[0,1,2];for(const k of keys){const n=String(a[k]).localeCompare(String(b[k]));if(n)return n}return 0});
 const byDay=new Map(),byTime=new Map();for(const r of rows){byDay.set(r[0],(byDay.get(r[0])||0)+1);const key=r[0]+' '+r[1];if(!byTime.has(key))byTime.set(key,[]);byTime.get(key).push(r[2]);}
 const inactive=meds.filter(m=>!m.active||m.end_on&&m.end_on<period.from).map(m=>[m.name,!m.active?cv('停用','Inactive'):cv('已結束','Ended'),m.end_on||'']);
 const headers=['date','time','medicine','entered_dose_label','entered_instructions'];
 return {note:cv('預覽 '+rows.length+' 筆已輸入時刻；同時刻群組僅做整理，不表示衝突或可一起使用。','Planned entries: '+rows.length+'. Same-time groups are organizational only; they do not mean a conflict or that medicines can be taken together.'),sections:[
 [cv('日期數量','Entries by day'),[cv('日期','Date'),cv('安排筆數','Planned entries')],[...byDay.entries()].sort()],
 [cv('計畫明細','Plan details'),[cv('日期','Date'),cv('時間','Time'),cv('藥品','Medicine'),cv('已輸入份量','Entered dose label'),cv('已輸入用法','Entered instructions')],rows],
 [cv('相同時刻群組','Same-time groups'),[cv('日期與時間','Date and time'),cv('藥品','Medicines')],[...byTime].filter(([,a])=>a.length>1).map(([k,a])=>[k,a.join(' / ')])],
 [cv('需要補齊的安排','Schedule details to review'),[cv('藥品','Medicine'),cv('原因','Reason')],[...new Map(issues.map(x=>[JSON.stringify(x),x])).values()]],
 ...(checked(u,'inactive')?[[cv('非待給藥資訊','Not scheduled as doses'),[cv('藥品','Medicine'),cv('狀態','Status'),cv('結束日期','End date')],inactive]]:[])],files:rows.length?{
 csv:{type:'text/csv;charset=utf-8',text:csv(headers,rows)},
 ics:{type:'text/calendar;charset=utf-8',text:ics(rows.map(r=>({date:r[0],time:r[1],title:r[2],description:cv('已輸入的計畫，不代表已給藥。','Entered plan only; not a given-dose record.')+(r[3]?'\n'+r[3]:'')+(r[4]?'\n'+r[4]:'' )})))}}:{}};
 }});
})();
