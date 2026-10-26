/* PawDays V2 / prototype implementation. Never insert privileged keys into this file. */
const $ = (id) => document.getElementById(id);
const STORE_KEY = 'pawdays-v2-guest';
const BUCKET = 'pawdays-private';
const TABLES = ['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets'];
const fresh = () => Object.fromEntries(TABLES.map(t=>[t,[]]));
const uuid = () => crypto.randomUUID?.() || `local-${Date.now()}-${Math.random().toString(36).slice(2)}`;
const localDate = (d = new Date()) => [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const esc = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const formatMoney = minor => 'NT$' + (Number(minor||0)/100).toLocaleString('zh-TW',{maximumFractionDigits:0});
const petEmoji = p => p?.species==='cat'?'🐈':'🐕';
const labelKind = {visit:'就醫',weight:'體重',vaccine:'疫苗',test:'檢查',other:'其他'};
const moodIcon = {happy:'🥰',calm:'🌿',playful:'🎾',tired:'😴',other:'💛'};
function daysTogether(s){if(!s)return 0;const a=new Date(`${s}T12:00:00`),b=new Date(`${localDate()}T12:00:00`);return Math.max(1,Math.round((b-a)/86400000)+1)}
const meta = {mode:'guest', currentPet:null, tab:'home', busy:false, modal:'', user:null, client:null, photoUrls:{}, guestsPhotos:new Map(), activeWalk:null, walkSeconds:0, state:fresh(), viewer:null, cloudStatus:'idle', cloudError:'', cloudReadSeq:0, photoReadSeq:0, photoLinksExpiresAt:0};
const config = window.PAWDAYS_CONFIG||{};
const configured = Boolean(config.supabaseUrl?.startsWith('https://') && /^(sb_publishable_|eyJ)/.test(config.supabasePublishableKey||''));
function loadGuest(){try{const parsed=JSON.parse(localStorage.getItem(STORE_KEY)||'null');if(parsed?.state?.pets){meta.state={...fresh(),...parsed.state};meta.currentPet=parsed.currentPet||null;return}}catch{}meta.state=fresh();meta.currentPet=null;}
function saveGuest(){if(meta.mode==='guest')try{localStorage.setItem(STORE_KEY,JSON.stringify({state:meta.state,currentPet:meta.currentPet}));}catch(e){toast('本機儲存空間不足，請先匯出備份')}}
function toast(message){const n=$('toast');n.textContent=message;n.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>n.classList.remove('show'),3300)}
function owned(table){const p=currentPet();return p?meta.state[table].filter(row=>row.pet_id===p.id):[]}
function currentPet(){return meta.state.pets.find(p=>p.id===meta.currentPet)||meta.state.pets[0]||null}
function changePet(id){if(id!==meta.currentPet&&(meta.activeWalk||meta.walkSeconds>0)){toast('請先完成或取消目前的散步計時，再切換毛孩');return}meta.currentPet=id;if(meta.mode==='guest')saveGuest();meta.tab='home';meta.photoReadSeq++;render()}
function chooseValidPet(){if(!meta.state.pets.some(p=>p.id===meta.currentPet))meta.currentPet=meta.state.pets[0]?.id||null}
function section(name, action='', label=''){return `<div class="section-row"><h3>${esc(name)}</h3>${action?`<button class="mini-link" data-action="${action}">${esc(label||'新增 ＋')}</button>`:''}</div>`}
function heading(name,desc,btn=''){return `<div class="heading"><div><h2>${esc(name)}</h2><p>${esc(desc)}</p></div>${btn?`<button class="pet-switch" data-action="${btn}">${btn==='pets'?'切換毛孩':'新增 ＋'}</button>`:''}</div>`}
function empty(message){return `<div class="empty">${message}</div>`}
function row(emoji,title,subtitle,right=''){return `<div class="entry"><div class="entry-emoji">${emoji}</div><div class="entry-text"><strong>${esc(title)}</strong><small>${esc(subtitle)}</small></div>${right?`<div class="entry-end">${right}</div>`:''}</div>`}
function validRecordDate(date){return /^\d{4}-\d{2}-\d{2}$/.test(date)&&date<=localDate()&&new Date(date+'T00:00:00Z').toISOString().slice(0,10)===date}
function editOptions(choices,current){return choices.map(([value,label])=>'<option value="'+esc(value)+'"'+(value===current?' selected':'')+'>'+esc(label)+'</option>').join('')}
function editButton(action,id){return `<button class="mini-button" data-action="${esc(action)}" data-id="${esc(id)}" aria-label="編輯紀錄">編輯</button>`}
function moneyBalance(){return owned('fund_transactions').reduce((s,r)=>s+(r.kind==='deposit'?Number(r.amount_minor):-Number(r.amount_minor)),0)}
function petIntro(){const p=currentPet();if(!p)return `<div class="empty"><div style="font-size:43px;margin-bottom:10px">🐾</div>從建立第一隻毛孩開始吧。<br><button class="button" style="margin-top:15px" data-action="addPet">＋ 建立毛孩檔案</button></div>`;return `<div class="hero"><div class="avatar">${petEmoji(p)}</div><div><small>今天也要陪你一起長大</small><h2>${esc(p.name)}</h2><div class="days">我們相伴第 ${daysTogether(p.joined_on).toLocaleString('zh-TW')} 天 ✨</div><small>加入家庭 ${esc(p.joined_on)}</small></div></div>`}
function home(){const p=currentPet();return heading('今天也很美好','每一天的小事，都是重要的回憶。','pets')+petIntro()+(p?`${section('快速記錄')}<div class="grid2">${[['diary','📖','生活日記','收藏今天的心情'],['health','🩺','健康照護','看診、用藥、體重'],['fund','🪙','醫療基金','記錄存入與支出'],['walk','🌳','散步打卡','保留每次出門']].map(([tab,em,n,d])=>`<button class="panel panel-button" data-tab="${tab}"><span class="emoji">${em}</span><strong>${n}</strong><span class="desc">${d}</span></button>`).join('')}</div>${section('今天的摘要')}<div class="entry"><div class="entry-emoji">💊</div><div class="entry-text"><strong>用藥紀錄</strong><small>今天已記錄 ${owned('medication_logs').filter(m=>m.dose_on===localDate()&&m.status==='taken').length} 筆</small></div></div><div class="entry"><div class="entry-emoji">💚</div><div class="entry-text"><strong>毛孩基金</strong><small>${esc(p.name)} 的照護預備金</small></div><strong class="entry-end">${formatMoney(moneyBalance())}</strong></div><div class="card-note">🐾 這是測試版：健康紀錄屬飼主自行輸入，不能取代獸醫診療；目前沒有背景提醒。</div>`:'')}
function diary(){if(!currentPet())return home();const items=owned('diary_entries').sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on));return heading('生活日記','每天都有值得留下的一個瞬間。')+`<button class="button wide" data-action="addDiary">＋ 記錄今天的故事</button>`+section('回憶時間軸')+(items.length?items.map(d=>row(moodIcon[d.mood]||'🐾',d.note,d.occurred_on,editButton('editDiary',d.id))).join(''):empty('還沒有日記。<br>從今天的第一個小故事開始。'))}
function health(){if(!currentPet())return home();const rs=owned('health_records').sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on));const ms=owned('medications');const logs=owned('medication_logs');return heading('健康檔案','把就醫、體重、疫苗和醫囑整理在一起。')+`<div class="two-buttons"><button class="button" data-action="addHealth">＋ 健康紀錄</button><button class="button secondary" data-action="addMedication">＋ 用藥備忘</button></div>${section('今日用藥')}`+(ms.length?ms.map(m=>{const log=logs.find(l=>l.medication_id===m.id&&l.dose_on===localDate());return `<div class="entry medicate"><div class="entry-emoji">💊</div><div class="entry-text"><strong>${esc(m.name)}</strong><small>${m.active?esc(m.reminder_time?.slice(0,5)||'未設提醒時間'):'已停用'} · ${esc(m.instructions||'依獸醫指示')}</small></div>${editButton('editMedication',m.id)}${m.active?`<button class="button ${log?'secondary':''}" data-action="dose" data-id="${esc(m.id)}">${log?'✓ 已記錄':'完成打卡'}</button>`:''}</div>`}).join(''):empty('尚未建立用藥備忘'))+`<p class="caption">用藥打卡僅供紀錄，不會自動發送背景通知，也不提供任何藥物／劑量建議。</p>`+section('醫療時間軸')+(rs.length?rs.map(r=>row(r.kind==='weight'?'⚖️':'🩺',`${labelKind[r.kind]||'其他'} · ${r.note}`,r.occurred_on+(r.weight_kg?` · ${r.weight_kg} kg`:''),editButton('editHealth',r.id))).join(''):empty('還沒有健康紀錄'))}
function fund(){if(!currentPet())return home();const goal=Number(currentPet().fund_target_minor||0),balance=moneyBalance(),pct=goal?Math.max(0,Math.min(100,balance/goal*100)):0,rs=owned('fund_transactions').sort((a,b)=>b.occurred_on.localeCompare(a.occurred_on));return heading('寵物基金','把未來的醫療與照護費用慢慢準備起來。')+`<div class="panel"><p class="caption">目前記帳餘額</p><div class="figure">${formatMoney(balance)}</div><div class="stat" style="margin-top:11px"><small>儲蓄目標 ${formatMoney(goal)}</small><small>${pct.toFixed(0)}%</small></div><div class="progress"><span style="width:${pct}%"></span></div><button class="button secondary wide" data-action="fundGoal">調整儲蓄目標</button></div><div class="two-buttons" style="margin-top:12px"><button class="button" data-action="fundDeposit">＋ 存入基金</button><button class="button outline" data-action="fundExpense">－ 記錄支出</button></div>${section('基金流水帳')}`+(rs.length?rs.map(x=>row(x.kind==='deposit'?'💚':'🧾',x.note,x.occurred_on,`<span style="color:${x.kind==='deposit'?'#417454':'#985b45'}">${x.kind==='deposit'?'+':'−'}${formatMoney(x.amount_minor)}</span>${editButton('editFund',x.id)}`)).join(''):empty('尚無收支紀錄'))+`<p class="caption">基金是手動帳本，不會代你保管資金或連結銀行帳戶。</p>`}
function timerString(s){return [Math.floor(s/3600),Math.floor(s%3600/60),Math.floor(s%60)].map(x=>String(x).padStart(2,'0')).join(':')}
function walkElapsed(){return meta.walkSeconds+(meta.activeWalk?Math.max(0,Math.floor((Date.now()-meta.activeWalk)/1000)):0)}
function walk(){if(!currentPet())return home();const w=owned('walk_sessions').sort((a,b)=>b.started_at.localeCompare(a.started_at));const tot=w.reduce((s,x)=>s+Number(x.duration_seconds),0);return heading('散步打卡','陪牠走過的每一段路，都有意義。')+`<div class="walk-circle"><div style="font-size:58px">${petEmoji(currentPet())}</div><p class="eyeline">今天要不要一起出去走走？</p><div class="timer" id="timer">${timerString(walkElapsed())}</div><div class="two-buttons"><button class="button" data-action="walkToggle">${meta.activeWalk?'暫停計時':walkElapsed()?'繼續計時':'開始計時'}</button><button class="button secondary" data-action="walkSave">完成打卡</button></div>${(meta.activeWalk||meta.walkSeconds>0)?`<button class="button outline wide" style="margin-top:10px" data-action="walkReset">取消本次計時</button>`:''}</div><div class="grid2" style="margin-top:12px"><div class="panel"><span class="emoji">📆</span><strong>${w.length} 次</strong><span class="desc">累積散步次數</span></div><div class="panel"><span class="emoji">⏱</span><strong>${Math.round(tot/60)} 分</strong><span class="desc">累積散步時間</span></div></div>${section('散步歷史')}`+(w.length?w.map(x=>row('🍃','散步完成',new Date(x.started_at).toLocaleString('zh-TW'),`${Math.ceil(x.duration_seconds/60)} 分鐘`)).join(''):empty('還沒有散步紀錄'))+`<p class="caption">測試版為前景計時，不使用 GPS；重新載入或關閉網頁將中斷未儲存的計時。</p>`}
function gallery(){if(!currentPet())return home();const imgs=owned('media_assets').sort((a,b)=>b.created_at.localeCompare(a.created_at));return heading('回憶相簿','把牠的模樣，好好收藏。')+`<button class="button wide" data-action="addDiary">＋ 日記與照片</button><div class="card-note">${meta.mode==='cloud'?'☁️ 已上傳的圖片儲存在私人儲存桶，以限時連結檢視。':'📱 本機試用照片存於此瀏覽器的 IndexedDB，可能因清除網站資料而遺失；完整 ZIP 備份可包含照片，請妥善保存。'}</div>${section('照片回憶')}<div class="gallery">${imgs.map(x=>`<button class="gallery-item" data-action="viewPhoto" data-id="${x.id}"><div class="thumb">${meta.photoUrls[x.id]?`<img src="${esc(meta.photoUrls[x.id])}" alt="毛孩照片" loading="lazy">`:'📷'}</div><div class="date">${new Date(x.created_at).toLocaleDateString('zh-TW')}</div></button>`).join('')}</div>${!imgs.length?empty('還沒有照片。<br>上傳第一張回憶吧！'):''}`}
function render(){chooseValidPet();document.querySelectorAll('[data-tab]').forEach(x=>x.classList.toggle('selected',x.dataset.tab===meta.tab&&x.closest('.tabbar')!==null));$('account-btn').textContent=meta.mode==='cloud'?'☁️ 我的帳號':'📱 本機試用';$('mode-banner').className='mode-banner'+(meta.mode==='cloud'?' cloud':'');$('mode-banner').textContent=meta.mode==='cloud'?(meta.cloudStatus==='error'?'⚠️ 雲端讀取失敗 · 請勿新增重要紀錄，先檢查連線或資料庫':meta.cloudStatus==='loading'?'☁️ 正在檢查雲端紀錄…':'☁️ 已登入個人資料庫 · 儲存後請檢查同步結果'):'📱 本機試用｜尚未雲端備份，清除瀏覽器資料可能遺失';$('screen').innerHTML=({home,diary,health,fund,walk,gallery}[meta.tab]||home)()}
function field(label,name,type='text',extra=''){return `<label class="field" for="field-${name}">${label}</label><input class="input" id="field-${name}" name="${name}" type="${type}" ${extra}>`}
function modal(title,content){meta.modal=title;$('overlay').innerHTML=`<div class="modal-backdrop" data-action="backdrop"><div class="modal" role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="modal-top"><h3>${esc(title)}</h3><button type="button" class="close" data-action="close" aria-label="關閉">✕</button></div>${content}</div></div>`}
function close(){meta.modal='';$('overlay').innerHTML=''}
function openModal(action,id){const p=currentPet();if(action==='pets')return modal('管理毛孩',`${meta.state.pets.map(x=>`<div class="pet-card"><div class="entry-emoji">${petEmoji(x)}</div><div class="pet-meta"><strong>${esc(x.name)}</strong><small>相伴第 ${daysTogether(x.joined_on)} 天</small></div><button class="mini-button" data-action="editPet" data-id="${x.id}">編輯</button><button class="mini-button" data-action="choosePet" data-id="${x.id}">切換</button></div>`).join('')}${meta.state.pets.length?'<div class="line"></div>':''}<button class="button secondary wide" data-action="addPet">＋ 新增毛孩</button><button class="button outline wide" data-action="export">匯出文字紀錄 JSON</button><button class="button secondary wide" data-action="exportFull">完整備份 ZIP（含照片，單次最多 50 MB）</button>`);
if(action==='restoreGuest'){
 if(meta.mode!=='guest')throw Error('雲端帳號不支援直接匯入');
 if(TABLES.some(t=>meta.state[t].length))return modal('還原本機備份','<div class="card-note">⚠️ 目前已有本機資料。為防止覆寫，請在全新的空白本機試用環境操作。請先下載備份，勿清除原始資料。</div>');
 return modal('還原本機 ZIP 備份',
 '<div class="card-note">僅支援 PawDays 本機試用完整 ZIP。會先檢查所有資料和照片，只能匯入空白本機。雲端帳號及資料完全不會變更。</div>'+
 '<form data-form="restoreGuest"><label class="field" for="restore-archive">選擇之前下載的 ZIP</label>'+
 '<input class="input" id="restore-archive" type="file" name="archive" accept=".zip,application/zip" required>'+
 '<label class="field"><input type="checkbox" name="accept" value="yes" required> 我確認本機沒有要保留的紀錄，並已自行安全保存此 ZIP。</label>'+
 '<button class="button wide" type="submit">驗證並還原本機資料</button></form>');
}

if(action==='editPet'){
 const e=meta.state.pets.find(x=>x.id===id);
 if(!e)return toast('找不到這隻毛孩，請重新開啟檔案');
 return modal('編輯毛孩檔案',
 '<form data-form="petEdit"><input type="hidden" name="petId" value="'+esc(e.id)+'">'+
 field('毛孩名字','name','text','maxlength="60" required value="'+esc(e.name)+'"')+
 '<label class="field">種類</label><select class="input" name="species">'+
 '<option value="dog"'+(e.species==='dog'?' selected':'')+'>🐕 狗狗</option>'+
 '<option value="cat"'+(e.species==='cat'?' selected':'')+'>🐈 貓咪</option></select>'+
 field('加入家庭日期','joined_on','date','value="'+esc(e.joined_on)+'" max="'+localDate()+'" required')+
 field('生日（可略過）','birthday','date','value="'+esc(e.birthday||'')+'" max="'+localDate()+'"')+
 '<button class="button wide" type="submit">儲存修改</button>'+
 '<p class="smallprint">只更新這隻毛孩的基本資料，原有日記、健康及基金紀錄都會保留。</p></form>');
}
if(action==='addPet')return modal('新增毛孩',`<form data-form="pet">${field('毛孩名字','name','text','maxlength="60" required placeholder="例如：麻糬"')}<label class="field">種類</label><select class="input" name="species"><option value="dog">🐕 狗狗</option><option value="cat">🐈 貓咪</option></select>${field('加入家庭日期','joined_on','date',`value="${localDate()}" required`)}${field('生日（可略過）','birthday','date')}<button class="button wide" type="submit">建立毛孩檔案</button><p class="smallprint">免費測試版最多先建立兩隻；正式付費權限尚未開通。</p></form>`);
if(action==='editDiary'){
 const d=meta.state.diary_entries.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!d)throw Error('日記不存在或不屬於目前毛孩');
 return modal('編輯生活日記','<form data-form="diaryEdit"><input type="hidden" name="recordId" value="'+esc(d.id)+'">'+
 field('日期','occurred_on','date','value="'+esc(d.occurred_on)+'" required')+
 '<label class="field">當天心情</label><select class="input" name="mood">'+
 editOptions([['happy','🥰 開心'],['calm','🌿 平靜'],['playful','🎾 活潑'],['tired','😴 疲累'],['other','💛 其他']],d.mood)+'</select>'+
 '<label class="field">今天發生的故事</label><textarea class="input" name="note" maxlength="5000" required>'+esc(d.note)+'</textarea>'+
 '<p class="smallprint">僅修改文字、心情與日期，不會變更原照片。</p><button class="button wide" type="submit">儲存修改</button></form>');
}
if(action==='editHealth'){
 const h=meta.state.health_records.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!h)throw Error('健康紀錄不存在或不屬於目前毛孩');
 return modal('編輯健康紀錄','<form data-form="healthEdit"><input type="hidden" name="recordId" value="'+esc(h.id)+'">'+
 '<label class="field">紀錄類型</label><select class="input" name="kind">'+editOptions([['visit','就醫'],['weight','體重'],['vaccine','疫苗'],['test','檢查'],['other','其他']],h.kind)+'</select>'+
 field('日期','occurred_on','date','value="'+esc(h.occurred_on)+'" required')+
 field('體重 kg（可略過）','weight_kg','number','min="0.01" max="499.99" step="0.01" value="'+esc(h.weight_kg||'')+'"')+
 '<label class="field">紀錄內容</label><textarea class="input" name="note" maxlength="5000" required>'+esc(h.note)+'</textarea>'+
 '<button class="button wide" type="submit">儲存修改</button></form>');
}
if(action==='editMedication'){
 const m=meta.state.medications.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!m)throw Error('用藥備忘不存在或不屬於目前毛孩');
 return modal('編輯用藥備忘','<form data-form="medicationEdit"><input type="hidden" name="recordId" value="'+esc(m.id)+'">'+
 field('藥物名稱','name','text','maxlength="200" required value="'+esc(m.name)+'"')+
 field('每日時間（非背景通知）','reminder_time','time','value="'+esc(m.reminder_time?.slice(0,5)||'')+'"')+
 '<label class="field">目前狀態</label><select name="active" class="input">'+
 editOptions([['yes','使用中'],['no','已停用（保留過去打卡）']],m.active?'yes':'no')+'</select>'+
 '<label class="field">獸醫指示</label><textarea name="instructions" class="input" maxlength="2000">'+esc(m.instructions||'')+'</textarea>'+
 '<p class="smallprint">停用後不再出現打卡按鈕，過去用藥紀錄仍會保留。</p><button class="button wide" type="submit">儲存修改</button></form>');
}
if(action==='editFund'){
 const t=meta.state.fund_transactions.find(x=>x.id===id&&x.pet_id===p?.id);
 if(!t)throw Error('基金交易不存在或不屬於目前毛孩');
 return modal('編輯基金紀錄','<form data-form="fundEdit"><input type="hidden" name="recordId" value="'+esc(t.id)+'">'+
 '<label class="field">交易類型</label><select name="kind" class="input">'+
 editOptions([['deposit','存入'],['expense','支出']],t.kind)+'</select>'+
 field('金額 NT'新增生活日記',`<form data-form="diary">${field('日期','occurred_on','date',`value="${localDate()}" required`)}<label class="field">今天的心情</label><select class="input" name="mood"><option value="happy">🥰 開心</option><option value="calm">🌿 平靜</option><option value="playful">🎾 活潑</option><option value="tired">😴 疲累</option><option value="other">💛 其他</option></select><label class="field">今天發生的故事</label><textarea class="input" maxlength="5000" name="note" required placeholder="今天和毛孩做了什麼？"></textarea>${field('搭配照片（可略過，5 MB 以下）','photo','file','accept="image/jpeg,image/png,image/webp"')}<button class="button wide" type="submit">保存日記</button><p class="smallprint">圖片不會公開。請使用「完整 ZIP 備份」另存照片（目前還不支援一鍵匯入）。</p></form>`);
if(action==='addHealth')return modal('新增健康紀錄',`<form data-form="health"><label class="field">紀錄類型</label><select class="input" name="kind"><option value="visit">就醫</option><option value="weight">體重</option><option value="vaccine">疫苗</option><option value="test">檢查</option><option value="other">其他</option></select>${field('日期','occurred_on','date',`value="${localDate()}" required`)}${field('體重 kg（可略過）','weight_kg','number','min="0.01" max="499.99" step="0.01"')}<label class="field">紀錄內容</label><textarea class="input" name="note" required maxlength="5000" placeholder="實際看診情況、檢查項目、獸醫說明……"></textarea><button class="button wide">保存健康紀錄</button></form>`);
if(action==='addMedication')return modal('新增用藥備忘',`<form data-form="medication">${field('藥物名稱','name','text','maxlength="200" required')}${field('每日時間（非背景通知）','reminder_time','time','value="20:00"')}<label class="field">獸醫指示（可略過）</label><textarea class="input" name="instructions" maxlength="2000" placeholder="請依正式處方填寫"></textarea><button class="button wide">保存用藥備忘</button><p class="smallprint">沒有自動通知、藥物交互作用檢查或劑量建議。</p></form>`);
if(action==='fundDeposit'||action==='fundExpense')return modal(action==='fundDeposit'?'存入基金':'基金支出',`<form data-form="fund"><input type="hidden" name="kind" value="${action==='fundDeposit'?'deposit':'expense'}">${field('金額 NT$','amount','number','min="1" max="999999999" step="1" required')}${field('備註','note','text','maxlength="300" required placeholder="例如：定期存入／回診費用"')}${field('日期','occurred_on','date',`value="${localDate()}" required`)}<button class="button wide">保存基金紀錄</button></form>`);
if(action==='fundGoal')return modal('儲蓄目標',`<form data-form="goal">${field('醫療預備金目標 NT$','goal','number',`min="0" max="999999999" step="1" value="${Math.round(Number(p.fund_target_minor||0)/100)}" required`)}<button class="button wide">更新目標</button></form>`);
if(action==='account')return modal('帳號與資料安全',`${meta.mode==='cloud'?`<div class="card-note">☁️ 已登入 ${esc(meta.user?.email||'雲端帳號')}。資料會儲存在你的 Supabase 專案中；這不是已由開發團隊營運的正式雲端服務。</div><button class="button secondary wide" data-action="syncNow">立即重新讀取雲端紀錄</button><button class="button secondary wide" data-action="diagnostics">執行雲端連線診斷</button><button class="button outline wide" data-action="export">匯出文字紀錄 JSON</button><button class="button secondary wide" data-action="exportFull">下載含照片的完整 ZIP 備份</button><button class="button danger wide" data-action="logout">登出雲端帳號</button>`:`<div class="login-note">你正在本機試用。登入雲端前請先匯出備份，本機紀錄不會自動轉移到雲端。</div><button class="button outline wide" data-action="export">匯出本機文字紀錄 JSON</button><button class="button secondary wide" data-action="exportFull">下載含照片的完整 ZIP 備份</button><button class="button outline wide" data-action="restoreGuest">從 ZIP 還原到空白本機</button>${configured?`<form data-form="login">${field('Email','email','email','required autocomplete="email" placeholder="name@example.com"')}<button class="button wide">寄送登入連結</button></form><p class="smallprint">在自己的 Supabase 專案中啟用 Email OTP 並設置網站 Redirect URLs。此功能需要 HTTPS 網站，非 file:// 模式。</p>`:`<div class="card-note">🔒 尚未設定 Supabase。請先閱讀 README，建立自己的 Supabase 專案並填入 config.js 的公開金鑰。現在可以繼續免費本機試用。</div>`}`}<div class="line"></div><button class="button secondary wide" data-action="premium">查看免費／終身版規劃</button>`);
if(action==='premium')return modal('會員方案｜規劃中',`<p class="caption">目前只展示產品商業模式，沒有付款按鈕、購買驗證或付費功能解鎖。</p><div class="pricing-row"><small>自由試用 · 永久免費方案規劃</small><br><strong>NT$0</strong><p>核心健康、日記、基金與散步記錄</p></div><div class="pricing-row"><small>創始會員 · 一次買斷測試價</small><br><strong>NT$490</strong><p>規劃：進階統計、多寵管理、回憶匯出</p></div><p class="smallprint">NT$1,980 尚未成為真實成交原價，不能以虛構折扣促銷。終身版不承諾無限雲端容量；需等 Apple 正式內購驗證後才開放。</p>`);
if(action==='viewPhoto')return;
}
function enterCloudUser(user){
 if(meta.mode==='cloud'&&meta.user?.id===user.id)return false;
 meta.cloudReadSeq++;meta.photoReadSeq++;meta.photoLinksExpiresAt=0;
 // Never display guest data or a previous account's private records while cloud data loads.
 for(const url of Object.values(meta.photoUrls))if(url?.startsWith('blob:'))URL.revokeObjectURL(url);
 meta.state=fresh();meta.currentPet=null;meta.photoUrls={};
 meta.activeWalk=null;meta.walkSeconds=0;meta.tab='home';
 meta.mode='cloud';meta.user=user;meta.cloudStatus='loading';meta.cloudError='';
 render();return true;
}
async function getClient(){if(meta.client)return meta.client;if(!configured)throw Error('請先在 config.js 設定 Supabase 公開專案資訊');const module=await import('https://esm.sh/@supabase/supabase-js@2.118.0');meta.client=module.createClient(config.supabaseUrl,config.supabasePublishableKey,{auth:{persistSession:true,detectSessionInUrl:true}});meta.client.auth.onAuthStateChange((event,session)=>{if(session?.user){if(enterCloudUser(session.user))setTimeout(()=>loadCloud().catch(error=>toast('雲端讀取失敗：'+error.message)),0)}else if(event==='SIGNED_OUT'&&meta.mode==='cloud'){meta.mode='guest';meta.user=null;meta.cloudStatus='idle';meta.cloudError='';meta.photoUrls={};loadGuest();render()}});return meta.client}
async function initializeCloud(){if(!configured)return;try{const c=await getClient();const {data,error}=await c.auth.getSession();if(error)throw error;if(data.session?.user&&enterCloudUser(data.session.user))await loadCloud()}catch(e){toast('雲端尚未連線，本機試用可繼續：'+e.message)}}
async function readCloudTable(client,table){
 const rows=[],batch=500,max=10000;
 for(let offset=0;offset<=max;offset+=batch){
  const response=await client.from(table).select('*').order('id',{ascending:true}).range(offset,offset+batch-1);
  if(response.error)throw Error(table+'：'+response.error.message);
  const page=response.data||[];
  rows.push(...page);
  if(rows.length>max)throw Error(table+' 紀錄量超出目前安全讀取上限，已停止同步以避免備份缺漏');
  if(page.length<batch)return rows;
 }
 throw Error(table+' 分頁讀取未正常結束');
}

async function refreshGalleryPhotos(){
 if(meta.mode!=='cloud'||meta.cloudStatus!=='ready'||meta.tab!=='gallery')return;
 if(Date.now()<meta.photoLinksExpiresAt&&owned('media_assets').every(m=>Boolean(meta.photoUrls[m.id])))return;
 const userId=meta.user?.id,petId=currentPet()?.id,seq=++meta.photoReadSeq;
 if(!userId||!petId)return;
 const assets=owned('media_assets');
 if(!assets.length){meta.photoLinksExpiresAt=Date.now()+480000;return}
 const c=await getClient(),urls={},failures=[];
 let cursor=0;
 async function worker(){
  while(cursor<assets.length){
   if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
   const asset=assets[cursor++];
   const {data,error}=await c.storage.from(BUCKET).createSignedUrl(asset.object_path,600);
   if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
   if(error||!data?.signedUrl)failures.push(asset.id);
   else urls[asset.id]=data.signedUrl;
  }
 }
 await Promise.all(Array.from({length:Math.min(4,assets.length)},()=>worker()));
 if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
 if(failures.length){meta.photoLinksExpiresAt=0;toast('有 '+failures.length+' 張照片未成功載入，可重新開啟相簿重試')}
 else meta.photoLinksExpiresAt=Date.now()+480000;
 meta.photoUrls={...meta.photoUrls,...urls};render();
}

async function loadCloud(){
 if(meta.mode!=='cloud')return;
 const requestUserId=meta.user?.id,requestSeq=++meta.cloudReadSeq;
 meta.cloudStatus='loading';meta.cloudError='';render();
 try{
  const c=await getClient();const data=fresh();
  for(const table of TABLES){
   if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
   data[table]=await readCloudTable(c,table)
  }
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  meta.state=data;chooseValidPet();meta.photoUrls={};meta.photoLinksExpiresAt=0;meta.photoReadSeq++;meta.cloudStatus='ready';render();
  if(meta.tab==='gallery')await refreshGalleryPhotos();
 }catch(e){if(meta.mode==='cloud'&&meta.user?.id===requestUserId&&meta.cloudReadSeq===requestSeq){meta.cloudStatus='error';meta.cloudError=e.message||'雲端錯誤';render();throw e}}
}
async function write(table,values,mode='insert',matchId){if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端尚未讀取成功，請先按「立即重新讀取雲端紀錄」');if(meta.busy)return null;meta.busy=true;try{if(meta.mode==='guest'){if(mode==='insert'){meta.state[table].push({...values,id:values.id||uuid(),created_at:new Date().toISOString()})}else if(mode==='update'){const item=meta.state[table].find(x=>x.id===matchId);if(item)Object.assign(item,values)}else if(mode==='delete')meta.state[table]=meta.state[table].filter(x=>x.id!==matchId);saveGuest();return mode==='insert'?meta.state[table].at(-1):true}const c=await getClient();let q=c.from(table);if(mode==='insert')q=q.insert(values).select().single();if(mode==='update')q=q.update(values).eq('id',matchId).select().single();if(mode==='delete')q=q.delete().eq('id',matchId).select().single();const {data,error}=await q;if(error)throw error;return data}finally{meta.busy=false}}
async function afterWrite(success='已保存'){if(meta.mode==='cloud')await loadCloud();else render();toast(success);close()}
async function savePhoto(file, diaryId,petId){if(!file)return;if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5*1024*1024)throw Error('請選擇 JPG、PNG 或 WebP，且檔案不超過 5 MB');if(meta.mode==='guest'){const id=uuid();await idbPut(id,file);meta.state.media_assets.push({id,pet_id:petId,diary_id:diaryId,object_path:`local:${id}`,mime_type:file.type,size_bytes:file.size,created_at:new Date().toISOString()});saveGuest();meta.photoUrls[id]=URL.createObjectURL(file);return}const c=await getClient();const id=uuid(),ext=({'image/jpeg':'jpg','image/png':'png','image/webp':'webp'})[file.type],path=`${meta.user.id}/${petId}/${id}.${ext}`;const put=await c.storage.from(BUCKET).upload(path,file,{contentType:file.type,upsert:false});if(put.error)throw put.error;try{const {error}=await c.from('media_assets').insert({id,pet_id:petId,owner_id:meta.user.id,diary_id:diaryId,object_path:path,mime_type:file.type,size_bytes:file.size});if(error)throw error}catch(e){await c.storage.from(BUCKET).remove([path]);throw e}}
async function idbPut(id,blob){const db=await idb();return new Promise((resolve,reject)=>{const tx=db.transaction('images','readwrite');tx.objectStore('images').put(blob,id);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error)})}
async function idbGet(id){const db=await idb();return new Promise((resolve,reject)=>{const q=db.transaction('images','readonly').objectStore('images').get(id);q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)})}
function idb(){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return reject(Error('目前環境不支援 IndexedDB'));const req=indexedDB.open('pawdays-v2-photos',1);req.onupgradeneeded=()=>req.result.createObjectStore('images');req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error)})}
async function exportPhotosAndRecords(){
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端紀錄尚未讀取完整，請先重新同步');
 if(meta.exporting)throw Error('備份正在製作中，請不要重複點擊');
 meta.exporting=true;
 toast('正在整理紀錄與照片，請保留此頁面開啟…');
 const trigger=document.querySelector('[data-action=exportFull]');if(trigger)trigger.disabled=true;
 try{
  const encoder=new TextEncoder(),photoFiles=[],entries=[],limit=50*1024*1024;
  let total=0;
  const c=meta.mode==='cloud'?await getClient():null;
  const ownerId=meta.user?.id;
  for(const m of meta.state.media_assets){
   if(meta.mode==='cloud'&&(!ownerId||meta.user?.id!==ownerId))throw Error('登入帳號已改變，請重新開始備份');
   let blob;
   if(meta.mode==='guest')blob=await idbGet(m.id);
   else{
    const {data,error}=await c.storage.from(BUCKET).download(m.object_path);
    if(error)throw Error('照片下載失敗：'+error.message);
    blob=data;
   }
   if(!blob)throw Error('有照片檔案遺失，備份未完成；可先匯出純文字 JSON');
   if(!['image/jpeg','image/png','image/webp'].includes(m.mime_type))throw Error('不支援的照片格式，無法備份');
   total+=blob.size;
   if(total>limit)throw Error('照片總量超過單次 50 MB 上限，請先使用純文字 JSON 匯出');
   const ext=({'image/jpeg':'jpg','image/png':'png','image/webp':'webp'})[m.mime_type];
   const filename='photos/'+String(m.id).replace(/[^a-zA-Z0-9-]/g,'')+'.'+ext;
   photoFiles.push({media_id:m.id,file:filename,mime_type:m.mime_type,size_bytes:blob.size});
   entries.push({name:filename,data:new Uint8Array(await blob.arrayBuffer())});
  }
  if(meta.mode==='cloud'&&meta.user?.id!==ownerId)throw Error('帳號已切換，已停止備份');
  const manifest={schema:'pawdays-v2-full-backup',version:1,created_at:new Date().toISOString(),mode:meta.mode,notes:'含私人資料與照片，請妥善保存。此版本尚未支援一鍵匯入還原。',tables:meta.state,photos:photoFiles};
  entries.unshift({name:'records.json',data:encoder.encode(JSON.stringify(manifest,null,2))});
  const archive=window.PawDaysBackup.zip(entries);
  window.PawDaysBackup.download(archive,'pawdays-full-'+localDate()+'.zip');
  toast('完整備份已產生（'+photoFiles.length+' 張照片）');
 }finally{meta.exporting=false;if(trigger?.isConnected)trigger.disabled=false}
}

function inspectGuestArchive(files){
 const bytes=files.get('records.json');
 if(!bytes)throw Error('備份缺少 records.json');
 let manifest;
 try{manifest=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes))}catch{throw Error('無法讀取備份紀錄 JSON')}
 if(!manifest||manifest.schema!=='pawdays-v2-full-backup'||manifest.version!==1||manifest.mode!=='guest')throw Error('目前只能還原 PawDays 本機試用模式的完整 ZIP 備份');
 if(!manifest.tables||typeof manifest.tables!=='object'||!Array.isArray(manifest.photos))throw Error('備份內容結構不正確');
 const data=fresh(),ids=new Set();
 let total=0;
 for(const table of TABLES){
  const rows=manifest.tables[table];
  if(!Array.isArray(rows)||rows.length>5000)throw Error(table+' 紀錄數量或格式不正確');
  if(table==='pets'&&rows.length>2)throw Error('目前最多支援兩隻毛孩');
  total+=rows.length;
  if(total>10000)throw Error('備份紀錄過多，無法安全還原');
  data[table]=rows.map(row=>{
   if(!row||Array.isArray(row)||typeof row!=='object'||typeof row.id!=='string'||! /^[a-zA-Z0-9_-]{1,128}$/.test(row.id)||ids.has(row.id)||Object.hasOwn(row,'owner_id'))throw Error('備份 ID、帳號欄位或紀錄格式不正確');
   ids.add(row.id);
   return row;
  });
 }
 const petIds=new Set(data.pets.map(p=>p.id)),diaryIds=new Set(data.diary_entries.map(d=>d.id)),medIds=new Set(data.medications.map(m=>m.id));
 for(const pet of data.pets){
  if(typeof pet.name!=='string'||!pet.name.trim()||pet.name.length>60||!['cat','dog'].includes(pet.species)||typeof pet.joined_on!=='string'||!/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(pet.joined_on))throw Error('毛孩基本資料不正確');
 }
 for(const table of TABLES.filter(t=>t!=='pets')){
  for(const row of data[table]){
   if(!petIds.has(row.pet_id))throw Error(table+' 有找不到所屬毛孩的紀錄');
   if(table==='medication_logs'&&!medIds.has(row.medication_id))throw Error('用藥紀錄失去關聯');
   if(table==='media_assets'&&!diaryIds.has(row.diary_id))throw Error('照片日記關聯不完整');
  }
 }
 if(manifest.photos.length!==data.media_assets.length||manifest.photos.length>500)throw Error('照片清單與紀錄數量不符');
 const photoMap=new Map(),used=new Set();
 for(const photo of manifest.photos){
  if(!photo||typeof photo!=='object'||typeof photo.media_id!=='string'||used.has(photo.media_id))throw Error('照片備份清單重複或格式錯誤');
  used.add(photo.media_id);photoMap.set(photo.media_id,photo);
 }
 const restorePhotos=[];
 for(const m of data.media_assets){
  const p=photoMap.get(m.id);
  const types={'image/jpeg':['jpg'],'image/png':['png'],'image/webp':['webp']};
  if(!p||!Object.hasOwn(types,m.mime_type)||p.mime_type!==m.mime_type||!Number.isSafeInteger(p.size_bytes)||p.size_bytes>5242880||p.size_bytes<1||m.size_bytes!==p.size_bytes||m.object_path!=='local:'+m.id)throw Error('照片資訊無法通過檢查');
  const expected='photos/'+m.id+'.'+types[m.mime_type][0];
  if(p.file!==expected||!files.has(expected))throw Error('ZIP 中缺少預期的照片檔案');
  const b=files.get(expected);
  if(b.length!==p.size_bytes)throw Error('照片大小與紀錄不符');
  const png=b.length>=8&&[137,80,78,71,13,10,26,10].every((x,i)=>b[i]===x);
  const jpeg=b.length>=3&&b[0]===255&&b[1]===216&&b[2]===255;
  const webp=b.length>=12&&String.fromCharCode(...b.subarray(0,4))==='RIFF'&&String.fromCharCode(...b.subarray(8,12))==='WEBP';
  if(!(m.mime_type==='image/png'&&png||m.mime_type==='image/jpeg'&&jpeg||m.mime_type==='image/webp'&&webp))throw Error('照片格式與副檔名不符');
  restorePhotos.push({id:m.id,blob:new Blob([b],{type:m.mime_type})});
 }
 if(files.size!==restorePhotos.length+1)throw Error('ZIP 包含多餘的非備份檔案');
 return {data,restorePhotos};

}

function photosTransaction(photos,method){
 return idb().then(db=>new Promise((resolve,reject)=>{
  const tx=db.transaction('images','readwrite'),store=tx.objectStore('images');
  for(const photo of photos){
   if(method==='add')store.add(photo.blob,photo.id);
   else store.delete(photo.id);
  }
  tx.oncomplete=()=>{db.close();resolve()};
  tx.onabort=()=>{const error=tx.error;db.close();reject(error||Error('照片儲存交易失敗'))};
  tx.onerror=()=>{};
 }));
}
async function restoreGuestArchive(file){
 if(meta.mode!=='guest'||meta.user)throw Error('只能在本機試用模式匯入；雲端帳號不會受到影響');
 if(meta.restoring)throw Error('正在執行備份還原');
 if(TABLES.some(t=>meta.state[t].length)||meta.activeWalk||meta.walkSeconds)throw Error('為保護現有紀錄，只能還原到沒有任何紀錄的空白本機試用環境');
 if(!file||typeof file.arrayBuffer!=='function'||file.size>60*1024*1024||file.size<22||!/\.zip$/i.test(file.name))throw Error('請選擇 60 MB 以下的 PawDays ZIP 備份');
 meta.restoring=true;
 const previous=localStorage.getItem(STORE_KEY);
 try{
  if(previous){
   let old;
   try{old=JSON.parse(previous)}catch{throw Error('本機已經有其他資料，拒絕覆蓋')}
   if(!old||!old.state||TABLES.some(t=>!Array.isArray(old.state[t])||old.state[t].length))throw Error('已有本機資料，拒絕覆蓋');
  }
  const zipped=window.PawDaysBackup.readZip(new Uint8Array(await file.arrayBuffer()));
  const {data,restorePhotos}=inspectGuestArchive(zipped);
  const content=JSON.stringify({state:data,currentPet:data.pets[0]?.id||null});
  if(content.length>2*1024*1024)throw Error('紀錄過大，無法安全還原');
  if(meta.mode!=='guest'||meta.user||TABLES.some(t=>meta.state[t].length)||localStorage.getItem(STORE_KEY)!==previous)throw Error('本機資料已變更，為避免覆蓋而停止匯入');
  let photosSaved=false;
  try{
   if(restorePhotos.length){await photosTransaction(restorePhotos,'add');photosSaved=true}
   if(meta.mode!=='guest'||meta.user||TABLES.some(t=>meta.state[t].length)||localStorage.getItem(STORE_KEY)!==previous)throw Error('本機資料或帳號狀態在匯入時改變');
   localStorage.setItem(STORE_KEY,content);
  }catch(error){
   if(photosSaved){
    try{await photosTransaction(restorePhotos,'delete')}catch{throw Error('還原中斷且照片清理失敗，請勿繼續操作，先保留 ZIP 備份')}
   }
   throw error;
  }
  meta.state=data;meta.currentPet=data.pets[0]?.id||null;meta.tab='home';
  close();render();toast('本機紀錄和 '+restorePhotos.length+' 張照片已還原');
 }finally{meta.restoring=false}
}

async function renderLocalPhotos(){if(meta.mode!=='guest')return;for(const m of owned('media_assets')){if(meta.photoUrls[m.id])continue;try{const blob=await idbGet(m.id);if(blob)meta.photoUrls[m.id]=URL.createObjectURL(blob)}catch{}}if(meta.tab==='gallery')render()}
async function handleSubmit(form){const v=Object.fromEntries(new FormData(form));const type=form.dataset.form,p=currentPet();const clean=(k)=>String(v[k]||'').trim();const owner_id=meta.user?.id;const inject=(r)=>owner_id?{...r,owner_id}:r;
if(type==='restoreGuest'){
 if(meta.mode!=='guest'||v.accept!=='yes')throw Error('還原前請確認本機試用及資料保護條件');
 await restoreGuestArchive(v.archive);
 return;
}
if(type==='petEdit'){
 const editing=meta.state.pets.find(x=>x.id===v.petId);
 if(!editing)throw Error('找不到要編輯的毛孩');
 const name=clean('name'),joined=clean('joined_on'),birthday=clean('birthday')||null;
 if(!name||name.length>60)throw Error('請輸入 1 至 60 字的毛孩名字');
 if(!['cat','dog'].includes(v.species))throw Error('毛孩種類不正確');
 if(!/^\d{4}-\d{2}-\d{2}$/.test(joined)||joined>localDate())throw Error('加入家庭日期不可晚於今天');
 if(birthday&&(!/^\d{4}-\d{2}-\d{2}$/.test(birthday)||birthday>joined))throw Error('生日不能晚於加入家庭日期');
 await write('pets',{name,species:v.species,joined_on:joined,birthday},'update',editing.id);
 await afterWrite('毛孩檔案已更新');return;
}
if(type==='pet'){if(meta.state.pets.length>=2){toast('測試版目前最多建立兩隻毛孩');return}const name=clean('name'),joined=clean('joined_on'),birthday=clean('birthday')||null;if(!name||name.length>60)throw Error('請輸入 1 至 60 字的毛孩名字');if(!['cat','dog'].includes(v.species))throw Error('毛孩種類不正確');if(!/^\d{4}-\d{2}-\d{2}$/.test(joined)||joined>localDate())throw Error('加入家庭日期不可晚於今天');if(birthday&&(!/^\d{4}-\d{2}-\d{2}$/.test(birthday)||birthday>joined))throw Error('生日不能晚於加入家庭日期');const row=await write('pets',inject({name,species:v.species,joined_on:joined,birthday,fund_target_minor:1000000}));if(row){meta.currentPet=row.id;await afterWrite('毛孩檔案已建立')}return}
if(type==='login'){if(location.protocol!=='https:'&&location.hostname!=='localhost')throw Error('雲端 Email 登入需透過 HTTPS 網址開啟');const c=await getClient();const {error}=await c.auth.signInWithOtp({email:clean('email'),options:{emailRedirectTo:location.href.split('#')[0].split('?')[0]}});if(error){if(error.status===429||error.code==='over_email_send_rate_limit')throw Error('Supabase 暫時達到寄送登入信的額度上限；本次未寄出，請稍後再嘗試，不要連續點擊。');throw error;}close();toast('登入信申請成功；請至 Email 查看（寄送成功不代表一定送達）');return}
if(!p)throw Error('請先建立毛孩檔案');
if(type==='diary'){const file=form.querySelector('[name=photo]').files[0];if(file&&(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5242880))throw Error('照片需為 JPG、PNG 或 WebP 且小於 5 MB');const row=await write('diary_entries',inject({pet_id:p.id,occurred_on:v.occurred_on,mood:v.mood,note:clean('note')}));if(!row)return;let warn='';if(file)try{await savePhoto(file,row.id,p.id)}catch(e){warn='；照片未成功保存：'+e.message}await afterWrite('日記已儲存'+warn);return}
if(type==='health'){const w=v.weight_kg?Number(v.weight_kg):null;if(w!==null&&!(w>0&&w<500))throw Error('請輸入正確體重');await write('health_records',inject({pet_id:p.id,kind:v.kind,occurred_on:v.occurred_on,note:clean('note'),weight_kg:w}));await afterWrite();return}
if(type==='medication'){await write('medications',inject({pet_id:p.id,name:clean('name'),instructions:clean('instructions'),reminder_time:v.reminder_time||null,active:true}));await afterWrite('用藥備忘已保存（無背景通知）');return}
if(type==='fund'){const amt=Number(v.amount);if(!Number.isSafeInteger(amt)||amt<=0||amt>999999999)throw Error('請填寫正確金額');await write('fund_transactions',inject({pet_id:p.id,kind:v.kind,amount_minor:amt*100,note:clean('note'),occurred_on:v.occurred_on}));await afterWrite();return}
if(type==='goal'){const amt=Number(v.goal);if(!Number.isSafeInteger(amt)||amt<0||amt>999999999)throw Error('目標必須為非負整數');await write('pets',{fund_target_minor:amt*100},'update',p.id);await afterWrite('儲蓄目標已更新');return}}
async function handleAction(action,id){
if(action==='syncNow'){
 if(meta.mode!=='cloud')throw Error('尚未登入雲端');
 await loadCloud();close();toast('雲端資料已重新讀取');return;
}
if(action==='diagnostics'){
 if(meta.mode!=='cloud')throw Error('尚未登入雲端');
 const c=await getClient(),results=[];
 const session=await c.auth.getUser();results.push(['登入身分',Boolean(session.data?.user)&&!session.error,session.error?.message]);
 for(const table of TABLES){const out=await c.from(table).select('id').limit(1);results.push([table,!out.error,out.error?.message]);}
 const files=await c.storage.from(BUCKET).list('',{limit:1});results.push(['私人相簿 bucket',!files.error,files.error?.message]);
 const ok=results.filter(x=>x[1]).length;
 modal('雲端連線診斷',`<div class="card-note">通過 ${ok}/${results.length} 項。這僅確認目前帳號能存取端點，不能取代兩帳號 RLS 安全測試。</div>${results.map(([label,passed,error])=>`<div class="entry"><span>${passed?'✅':'⚠️'}</span><div class="entry-text"><strong>${esc(label)}</strong>${error?`<small>${esc(error)}</small>`:''}</div></div>`).join('')}<button class="button wide" data-action="syncNow">重新讀取紀錄</button>`);
 return;
}
if(action==='close')return close();if(action==='backdrop'){return}if(action==='account'||action==='premium'||action==='pets'||action==='addPet'||action==='addDiary'||action==='addHealth'||action==='addMedication'||action==='fundDeposit'||action==='fundExpense'||action==='fundGoal')return openModal(action);
if(action==='choosePet'){close();return changePet(id)}
if(action==='editPet')return openModal('editPet',id);
if(action==='restoreGuest')return openModal('restoreGuest');
if(action==='dose'){const m=meta.state.medications.find(x=>x.id===id),record=meta.state.medication_logs.find(x=>x.medication_id===id&&x.dose_on===localDate());if(!m)return;if(record)await write('medication_logs',{},'delete',record.id);else await write('medication_logs',meta.user?{pet_id:m.pet_id,owner_id:meta.user.id,medication_id:m.id,dose_on:localDate(),status:'taken'}:{pet_id:m.pet_id,medication_id:m.id,dose_on:localDate(),status:'taken'});return afterWrite(record?'已取消今日打卡':'今日已完成打卡')}
if(action==='walkToggle'){if(meta.activeWalk){meta.walkSeconds=walkElapsed();meta.activeWalk=null}else meta.activeWalk=Date.now();render();return}
if(action==='walkReset'){meta.activeWalk=null;meta.walkSeconds=0;render();toast('已取消未儲存的散步計時');return}
if(action==='walkSave'){const sec=walkElapsed();if(sec<1){toast('請先開始計時');return}const date=new Date(),start=new Date(date.getTime()-sec*1000);await write('walk_sessions',meta.user?{pet_id:currentPet().id,owner_id:meta.user.id,started_at:start.toISOString(),ended_at:date.toISOString(),duration_seconds:sec}:{pet_id:currentPet().id,started_at:start.toISOString(),ended_at:date.toISOString(),duration_seconds:sec});meta.activeWalk=null;meta.walkSeconds=0;return afterWrite('散步紀錄已保存')}
if(action==='viewPhoto'){const media=meta.state.media_assets.find(x=>x.id===id),url=meta.photoUrls[id];if(!media||!url)return toast('照片尚未載入，請重新開啟相簿');return modal('照片回憶',`<img style="width:100%;max-height:60dvh;object-fit:contain;border-radius:13px" alt="毛孩照片" src="${esc(url)}"><p class="smallprint">${esc(new Date(media.created_at).toLocaleString('zh-TW'))} · 私人照片</p><a class="button wide" style="text-decoration:none;display:block;text-align:center" href="${esc(url)}" download="pawdays-photo">查看／儲存照片</a>`)}
if(action==='exportFull')return exportPhotosAndRecords();
if(action==='export'){if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端資料尚未讀取完成，不能匯出不完整的備份');const backup={schema:'pawdays-v2',created_at:new Date().toISOString(),mode:meta.mode,warning:'包含私人紀錄，不含照片檔案；請安全保管。',tables:meta.state};const blob=new Blob([JSON.stringify(backup,null,2)],{type:'application/json'});const link=document.createElement('a'),url=URL.createObjectURL(blob);link.href=url;link.download=`pawdays-records-${localDate()}.json`;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);return toast('已匯出文字紀錄 JSON（不含照片）')}
if(action==='logout')return modal('確認登出雲端帳號','<div class="card-note">登出不會刪除雲端毛孩與照片。不過下次登入需要重新收取 Email 驗證信，Supabase 的免費寄信額度可能暫時不足。</div><button class="button outline wide" data-action="close">取消，保持登入</button><button class="button danger wide" data-action="confirmLogout">我確認要登出</button>');
if(action==='confirmLogout'){const c=await getClient();const {error}=await c.auth.signOut();if(error)throw error;meta.mode='guest';meta.user=null;meta.cloudStatus='idle';meta.cloudError='';meta.photoUrls={};loadGuest();close();render();toast('已登出雲端帳號；已切回本機資料')}}
document.addEventListener('click',async event=>{const t=event.target.closest('[data-action],[data-tab]');if(!t)return;if(t.dataset.tab){meta.tab=t.dataset.tab;$('screen').scrollTop=0;render();if(meta.tab==='gallery'){if(meta.mode==='guest')await renderLocalPhotos();else await refreshGalleryPhotos()}return}if(t.dataset.action==='backdrop'&&event.target!==t)return;try{await handleAction(t.dataset.action,t.dataset.id)}catch(e){console.error(e);toast('操作失敗：'+(e.message||'未知錯誤'))}});
document.addEventListener('submit',async event=>{const f=event.target.closest('form[data-form]');if(!f)return;event.preventDefault();if(meta.busy)return;const btn=f.querySelector('[type=submit],button');if(btn)btn.disabled=true;try{await handleSubmit(f)}catch(e){console.error(e);toast('未能儲存：'+(e.message||'未知錯誤'))}finally{if(btn?.isConnected)btn.disabled=false}});
setInterval(()=>{const n=$('timer');if(n)n.textContent=timerString(walkElapsed())},500);
loadGuest();render();if(configured)initializeCloud();
,'amount','number','min="1" max="999999999" step="1" value="'+esc(Number(t.amount_minor)/100)+'" required')+
 field('備註','note','text','maxlength="300" required value="'+esc(t.note)+'"')+
 field('日期','occurred_on','date','value="'+esc(t.occurred_on)+'" required')+
 '<p class="smallprint">修改後會重新計算基金餘額，歷史紀錄不會被刪除。</p><button class="button wide" type="submit">儲存修改</button></form>');
}
if(action==='addDiary')return modal('新增生活日記',`<form data-form="diary">${field('日期','occurred_on','date',`value="${localDate()}" required`)}<label class="field">今天的心情</label><select class="input" name="mood"><option value="happy">🥰 開心</option><option value="calm">🌿 平靜</option><option value="playful">🎾 活潑</option><option value="tired">😴 疲累</option><option value="other">💛 其他</option></select><label class="field">今天發生的故事</label><textarea class="input" maxlength="5000" name="note" required placeholder="今天和毛孩做了什麼？"></textarea>${field('搭配照片（可略過，5 MB 以下）','photo','file','accept="image/jpeg,image/png,image/webp"')}<button class="button wide" type="submit">保存日記</button><p class="smallprint">圖片不會公開。請使用「完整 ZIP 備份」另存照片（目前還不支援一鍵匯入）。</p></form>`);
if(action==='addHealth')return modal('新增健康紀錄',`<form data-form="health"><label class="field">紀錄類型</label><select class="input" name="kind"><option value="visit">就醫</option><option value="weight">體重</option><option value="vaccine">疫苗</option><option value="test">檢查</option><option value="other">其他</option></select>${field('日期','occurred_on','date',`value="${localDate()}" required`)}${field('體重 kg（可略過）','weight_kg','number','min="0.01" max="499.99" step="0.01"')}<label class="field">紀錄內容</label><textarea class="input" name="note" required maxlength="5000" placeholder="實際看診情況、檢查項目、獸醫說明……"></textarea><button class="button wide">保存健康紀錄</button></form>`);
if(action==='addMedication')return modal('新增用藥備忘',`<form data-form="medication">${field('藥物名稱','name','text','maxlength="200" required')}${field('每日時間（非背景通知）','reminder_time','time','value="20:00"')}<label class="field">獸醫指示（可略過）</label><textarea class="input" name="instructions" maxlength="2000" placeholder="請依正式處方填寫"></textarea><button class="button wide">保存用藥備忘</button><p class="smallprint">沒有自動通知、藥物交互作用檢查或劑量建議。</p></form>`);
if(action==='fundDeposit'||action==='fundExpense')return modal(action==='fundDeposit'?'存入基金':'基金支出',`<form data-form="fund"><input type="hidden" name="kind" value="${action==='fundDeposit'?'deposit':'expense'}">${field('金額 NT$','amount','number','min="1" max="999999999" step="1" required')}${field('備註','note','text','maxlength="300" required placeholder="例如：定期存入／回診費用"')}${field('日期','occurred_on','date',`value="${localDate()}" required`)}<button class="button wide">保存基金紀錄</button></form>`);
if(action==='fundGoal')return modal('儲蓄目標',`<form data-form="goal">${field('醫療預備金目標 NT$','goal','number',`min="0" max="999999999" step="1" value="${Math.round(Number(p.fund_target_minor||0)/100)}" required`)}<button class="button wide">更新目標</button></form>`);
if(action==='account')return modal('帳號與資料安全',`${meta.mode==='cloud'?`<div class="card-note">☁️ 已登入 ${esc(meta.user?.email||'雲端帳號')}。資料會儲存在你的 Supabase 專案中；這不是已由開發團隊營運的正式雲端服務。</div><button class="button secondary wide" data-action="syncNow">立即重新讀取雲端紀錄</button><button class="button secondary wide" data-action="diagnostics">執行雲端連線診斷</button><button class="button outline wide" data-action="export">匯出文字紀錄 JSON</button><button class="button secondary wide" data-action="exportFull">下載含照片的完整 ZIP 備份</button><button class="button danger wide" data-action="logout">登出雲端帳號</button>`:`<div class="login-note">你正在本機試用。登入雲端前請先匯出備份，本機紀錄不會自動轉移到雲端。</div><button class="button outline wide" data-action="export">匯出本機文字紀錄 JSON</button><button class="button secondary wide" data-action="exportFull">下載含照片的完整 ZIP 備份</button><button class="button outline wide" data-action="restoreGuest">從 ZIP 還原到空白本機</button>${configured?`<form data-form="login">${field('Email','email','email','required autocomplete="email" placeholder="name@example.com"')}<button class="button wide">寄送登入連結</button></form><p class="smallprint">在自己的 Supabase 專案中啟用 Email OTP 並設置網站 Redirect URLs。此功能需要 HTTPS 網站，非 file:// 模式。</p>`:`<div class="card-note">🔒 尚未設定 Supabase。請先閱讀 README，建立自己的 Supabase 專案並填入 config.js 的公開金鑰。現在可以繼續免費本機試用。</div>`}`}<div class="line"></div><button class="button secondary wide" data-action="premium">查看免費／終身版規劃</button>`);
if(action==='premium')return modal('會員方案｜規劃中',`<p class="caption">目前只展示產品商業模式，沒有付款按鈕、購買驗證或付費功能解鎖。</p><div class="pricing-row"><small>自由試用 · 永久免費方案規劃</small><br><strong>NT$0</strong><p>核心健康、日記、基金與散步記錄</p></div><div class="pricing-row"><small>創始會員 · 一次買斷測試價</small><br><strong>NT$490</strong><p>規劃：進階統計、多寵管理、回憶匯出</p></div><p class="smallprint">NT$1,980 尚未成為真實成交原價，不能以虛構折扣促銷。終身版不承諾無限雲端容量；需等 Apple 正式內購驗證後才開放。</p>`);
if(action==='viewPhoto')return;
}
function enterCloudUser(user){
 if(meta.mode==='cloud'&&meta.user?.id===user.id)return false;
 meta.cloudReadSeq++;meta.photoReadSeq++;meta.photoLinksExpiresAt=0;
 // Never display guest data or a previous account's private records while cloud data loads.
 for(const url of Object.values(meta.photoUrls))if(url?.startsWith('blob:'))URL.revokeObjectURL(url);
 meta.state=fresh();meta.currentPet=null;meta.photoUrls={};
 meta.activeWalk=null;meta.walkSeconds=0;meta.tab='home';
 meta.mode='cloud';meta.user=user;meta.cloudStatus='loading';meta.cloudError='';
 render();return true;
}
async function getClient(){if(meta.client)return meta.client;if(!configured)throw Error('請先在 config.js 設定 Supabase 公開專案資訊');const module=await import('https://esm.sh/@supabase/supabase-js@2.118.0');meta.client=module.createClient(config.supabaseUrl,config.supabasePublishableKey,{auth:{persistSession:true,detectSessionInUrl:true}});meta.client.auth.onAuthStateChange((event,session)=>{if(session?.user){if(enterCloudUser(session.user))setTimeout(()=>loadCloud().catch(error=>toast('雲端讀取失敗：'+error.message)),0)}else if(event==='SIGNED_OUT'&&meta.mode==='cloud'){meta.mode='guest';meta.user=null;meta.cloudStatus='idle';meta.cloudError='';meta.photoUrls={};loadGuest();render()}});return meta.client}
async function initializeCloud(){if(!configured)return;try{const c=await getClient();const {data,error}=await c.auth.getSession();if(error)throw error;if(data.session?.user&&enterCloudUser(data.session.user))await loadCloud()}catch(e){toast('雲端尚未連線，本機試用可繼續：'+e.message)}}
async function readCloudTable(client,table){
 const rows=[],batch=500,max=10000;
 for(let offset=0;offset<=max;offset+=batch){
  const response=await client.from(table).select('*').order('id',{ascending:true}).range(offset,offset+batch-1);
  if(response.error)throw Error(table+'：'+response.error.message);
  const page=response.data||[];
  rows.push(...page);
  if(rows.length>max)throw Error(table+' 紀錄量超出目前安全讀取上限，已停止同步以避免備份缺漏');
  if(page.length<batch)return rows;
 }
 throw Error(table+' 分頁讀取未正常結束');
}

async function refreshGalleryPhotos(){
 if(meta.mode!=='cloud'||meta.cloudStatus!=='ready'||meta.tab!=='gallery')return;
 if(Date.now()<meta.photoLinksExpiresAt&&owned('media_assets').every(m=>Boolean(meta.photoUrls[m.id])))return;
 const userId=meta.user?.id,petId=currentPet()?.id,seq=++meta.photoReadSeq;
 if(!userId||!petId)return;
 const assets=owned('media_assets');
 if(!assets.length){meta.photoLinksExpiresAt=Date.now()+480000;return}
 const c=await getClient(),urls={},failures=[];
 let cursor=0;
 async function worker(){
  while(cursor<assets.length){
   if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
   const asset=assets[cursor++];
   const {data,error}=await c.storage.from(BUCKET).createSignedUrl(asset.object_path,600);
   if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
   if(error||!data?.signedUrl)failures.push(asset.id);
   else urls[asset.id]=data.signedUrl;
  }
 }
 await Promise.all(Array.from({length:Math.min(4,assets.length)},()=>worker()));
 if(meta.mode!=='cloud'||meta.user?.id!==userId||currentPet()?.id!==petId||meta.photoReadSeq!==seq)return;
 if(failures.length){meta.photoLinksExpiresAt=0;toast('有 '+failures.length+' 張照片未成功載入，可重新開啟相簿重試')}
 else meta.photoLinksExpiresAt=Date.now()+480000;
 meta.photoUrls={...meta.photoUrls,...urls};render();
}

async function loadCloud(){
 if(meta.mode!=='cloud')return;
 const requestUserId=meta.user?.id,requestSeq=++meta.cloudReadSeq;
 meta.cloudStatus='loading';meta.cloudError='';render();
 try{
  const c=await getClient();const data=fresh();
  for(const table of TABLES){
   if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
   data[table]=await readCloudTable(c,table)
  }
  if(meta.mode!=='cloud'||meta.user?.id!==requestUserId||meta.cloudReadSeq!==requestSeq)return;
  meta.state=data;chooseValidPet();meta.photoUrls={};meta.photoLinksExpiresAt=0;meta.photoReadSeq++;meta.cloudStatus='ready';render();
  if(meta.tab==='gallery')await refreshGalleryPhotos();
 }catch(e){if(meta.mode==='cloud'&&meta.user?.id===requestUserId&&meta.cloudReadSeq===requestSeq){meta.cloudStatus='error';meta.cloudError=e.message||'雲端錯誤';render();throw e}}
}
async function write(table,values,mode='insert',matchId){if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端尚未讀取成功，請先按「立即重新讀取雲端紀錄」');if(meta.busy)return null;meta.busy=true;try{if(meta.mode==='guest'){if(mode==='insert'){meta.state[table].push({...values,id:values.id||uuid(),created_at:new Date().toISOString()})}else if(mode==='update'){const item=meta.state[table].find(x=>x.id===matchId);if(item)Object.assign(item,values)}else if(mode==='delete')meta.state[table]=meta.state[table].filter(x=>x.id!==matchId);saveGuest();return mode==='insert'?meta.state[table].at(-1):true}const c=await getClient();let q=c.from(table);if(mode==='insert')q=q.insert(values).select().single();if(mode==='update')q=q.update(values).eq('id',matchId).select().single();if(mode==='delete')q=q.delete().eq('id',matchId).select().single();const {data,error}=await q;if(error)throw error;return data}finally{meta.busy=false}}
async function afterWrite(success='已保存'){if(meta.mode==='cloud')await loadCloud();else render();toast(success);close()}
async function savePhoto(file, diaryId,petId){if(!file)return;if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5*1024*1024)throw Error('請選擇 JPG、PNG 或 WebP，且檔案不超過 5 MB');if(meta.mode==='guest'){const id=uuid();await idbPut(id,file);meta.state.media_assets.push({id,pet_id:petId,diary_id:diaryId,object_path:`local:${id}`,mime_type:file.type,size_bytes:file.size,created_at:new Date().toISOString()});saveGuest();meta.photoUrls[id]=URL.createObjectURL(file);return}const c=await getClient();const id=uuid(),ext=({'image/jpeg':'jpg','image/png':'png','image/webp':'webp'})[file.type],path=`${meta.user.id}/${petId}/${id}.${ext}`;const put=await c.storage.from(BUCKET).upload(path,file,{contentType:file.type,upsert:false});if(put.error)throw put.error;try{const {error}=await c.from('media_assets').insert({id,pet_id:petId,owner_id:meta.user.id,diary_id:diaryId,object_path:path,mime_type:file.type,size_bytes:file.size});if(error)throw error}catch(e){await c.storage.from(BUCKET).remove([path]);throw e}}
async function idbPut(id,blob){const db=await idb();return new Promise((resolve,reject)=>{const tx=db.transaction('images','readwrite');tx.objectStore('images').put(blob,id);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error)})}
async function idbGet(id){const db=await idb();return new Promise((resolve,reject)=>{const q=db.transaction('images','readonly').objectStore('images').get(id);q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)})}
function idb(){return new Promise((resolve,reject)=>{if(!('indexedDB' in window))return reject(Error('目前環境不支援 IndexedDB'));const req=indexedDB.open('pawdays-v2-photos',1);req.onupgradeneeded=()=>req.result.createObjectStore('images');req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error)})}
async function exportPhotosAndRecords(){
 if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端紀錄尚未讀取完整，請先重新同步');
 if(meta.exporting)throw Error('備份正在製作中，請不要重複點擊');
 meta.exporting=true;
 toast('正在整理紀錄與照片，請保留此頁面開啟…');
 const trigger=document.querySelector('[data-action=exportFull]');if(trigger)trigger.disabled=true;
 try{
  const encoder=new TextEncoder(),photoFiles=[],entries=[],limit=50*1024*1024;
  let total=0;
  const c=meta.mode==='cloud'?await getClient():null;
  const ownerId=meta.user?.id;
  for(const m of meta.state.media_assets){
   if(meta.mode==='cloud'&&(!ownerId||meta.user?.id!==ownerId))throw Error('登入帳號已改變，請重新開始備份');
   let blob;
   if(meta.mode==='guest')blob=await idbGet(m.id);
   else{
    const {data,error}=await c.storage.from(BUCKET).download(m.object_path);
    if(error)throw Error('照片下載失敗：'+error.message);
    blob=data;
   }
   if(!blob)throw Error('有照片檔案遺失，備份未完成；可先匯出純文字 JSON');
   if(!['image/jpeg','image/png','image/webp'].includes(m.mime_type))throw Error('不支援的照片格式，無法備份');
   total+=blob.size;
   if(total>limit)throw Error('照片總量超過單次 50 MB 上限，請先使用純文字 JSON 匯出');
   const ext=({'image/jpeg':'jpg','image/png':'png','image/webp':'webp'})[m.mime_type];
   const filename='photos/'+String(m.id).replace(/[^a-zA-Z0-9-]/g,'')+'.'+ext;
   photoFiles.push({media_id:m.id,file:filename,mime_type:m.mime_type,size_bytes:blob.size});
   entries.push({name:filename,data:new Uint8Array(await blob.arrayBuffer())});
  }
  if(meta.mode==='cloud'&&meta.user?.id!==ownerId)throw Error('帳號已切換，已停止備份');
  const manifest={schema:'pawdays-v2-full-backup',version:1,created_at:new Date().toISOString(),mode:meta.mode,notes:'含私人資料與照片，請妥善保存。此版本尚未支援一鍵匯入還原。',tables:meta.state,photos:photoFiles};
  entries.unshift({name:'records.json',data:encoder.encode(JSON.stringify(manifest,null,2))});
  const archive=window.PawDaysBackup.zip(entries);
  window.PawDaysBackup.download(archive,'pawdays-full-'+localDate()+'.zip');
  toast('完整備份已產生（'+photoFiles.length+' 張照片）');
 }finally{meta.exporting=false;if(trigger?.isConnected)trigger.disabled=false}
}

function inspectGuestArchive(files){
 const bytes=files.get('records.json');
 if(!bytes)throw Error('備份缺少 records.json');
 let manifest;
 try{manifest=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes))}catch{throw Error('無法讀取備份紀錄 JSON')}
 if(!manifest||manifest.schema!=='pawdays-v2-full-backup'||manifest.version!==1||manifest.mode!=='guest')throw Error('目前只能還原 PawDays 本機試用模式的完整 ZIP 備份');
 if(!manifest.tables||typeof manifest.tables!=='object'||!Array.isArray(manifest.photos))throw Error('備份內容結構不正確');
 const data=fresh(),ids=new Set();
 let total=0;
 for(const table of TABLES){
  const rows=manifest.tables[table];
  if(!Array.isArray(rows)||rows.length>5000)throw Error(table+' 紀錄數量或格式不正確');
  if(table==='pets'&&rows.length>2)throw Error('目前最多支援兩隻毛孩');
  total+=rows.length;
  if(total>10000)throw Error('備份紀錄過多，無法安全還原');
  data[table]=rows.map(row=>{
   if(!row||Array.isArray(row)||typeof row!=='object'||typeof row.id!=='string'||! /^[a-zA-Z0-9_-]{1,128}$/.test(row.id)||ids.has(row.id)||Object.hasOwn(row,'owner_id'))throw Error('備份 ID、帳號欄位或紀錄格式不正確');
   ids.add(row.id);
   return row;
  });
 }
 const petIds=new Set(data.pets.map(p=>p.id)),diaryIds=new Set(data.diary_entries.map(d=>d.id)),medIds=new Set(data.medications.map(m=>m.id));
 for(const pet of data.pets){
  if(typeof pet.name!=='string'||!pet.name.trim()||pet.name.length>60||!['cat','dog'].includes(pet.species)||typeof pet.joined_on!=='string'||!/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(pet.joined_on))throw Error('毛孩基本資料不正確');
 }
 for(const table of TABLES.filter(t=>t!=='pets')){
  for(const row of data[table]){
   if(!petIds.has(row.pet_id))throw Error(table+' 有找不到所屬毛孩的紀錄');
   if(table==='medication_logs'&&!medIds.has(row.medication_id))throw Error('用藥紀錄失去關聯');
   if(table==='media_assets'&&!diaryIds.has(row.diary_id))throw Error('照片日記關聯不完整');
  }
 }
 if(manifest.photos.length!==data.media_assets.length||manifest.photos.length>500)throw Error('照片清單與紀錄數量不符');
 const photoMap=new Map(),used=new Set();
 for(const photo of manifest.photos){
  if(!photo||typeof photo!=='object'||typeof photo.media_id!=='string'||used.has(photo.media_id))throw Error('照片備份清單重複或格式錯誤');
  used.add(photo.media_id);photoMap.set(photo.media_id,photo);
 }
 const restorePhotos=[];
 for(const m of data.media_assets){
  const p=photoMap.get(m.id);
  const types={'image/jpeg':['jpg'],'image/png':['png'],'image/webp':['webp']};
  if(!p||!Object.hasOwn(types,m.mime_type)||p.mime_type!==m.mime_type||!Number.isSafeInteger(p.size_bytes)||p.size_bytes>5242880||p.size_bytes<1||m.size_bytes!==p.size_bytes||m.object_path!=='local:'+m.id)throw Error('照片資訊無法通過檢查');
  const expected='photos/'+m.id+'.'+types[m.mime_type][0];
  if(p.file!==expected||!files.has(expected))throw Error('ZIP 中缺少預期的照片檔案');
  const b=files.get(expected);
  if(b.length!==p.size_bytes)throw Error('照片大小與紀錄不符');
  const png=b.length>=8&&[137,80,78,71,13,10,26,10].every((x,i)=>b[i]===x);
  const jpeg=b.length>=3&&b[0]===255&&b[1]===216&&b[2]===255;
  const webp=b.length>=12&&String.fromCharCode(...b.subarray(0,4))==='RIFF'&&String.fromCharCode(...b.subarray(8,12))==='WEBP';
  if(!(m.mime_type==='image/png'&&png||m.mime_type==='image/jpeg'&&jpeg||m.mime_type==='image/webp'&&webp))throw Error('照片格式與副檔名不符');
  restorePhotos.push({id:m.id,blob:new Blob([b],{type:m.mime_type})});
 }
 if(files.size!==restorePhotos.length+1)throw Error('ZIP 包含多餘的非備份檔案');
 return {data,restorePhotos};

}

function photosTransaction(photos,method){
 return idb().then(db=>new Promise((resolve,reject)=>{
  const tx=db.transaction('images','readwrite'),store=tx.objectStore('images');
  for(const photo of photos){
   if(method==='add')store.add(photo.blob,photo.id);
   else store.delete(photo.id);
  }
  tx.oncomplete=()=>{db.close();resolve()};
  tx.onabort=()=>{const error=tx.error;db.close();reject(error||Error('照片儲存交易失敗'))};
  tx.onerror=()=>{};
 }));
}
async function restoreGuestArchive(file){
 if(meta.mode!=='guest'||meta.user)throw Error('只能在本機試用模式匯入；雲端帳號不會受到影響');
 if(meta.restoring)throw Error('正在執行備份還原');
 if(TABLES.some(t=>meta.state[t].length)||meta.activeWalk||meta.walkSeconds)throw Error('為保護現有紀錄，只能還原到沒有任何紀錄的空白本機試用環境');
 if(!file||typeof file.arrayBuffer!=='function'||file.size>60*1024*1024||file.size<22||!/\.zip$/i.test(file.name))throw Error('請選擇 60 MB 以下的 PawDays ZIP 備份');
 meta.restoring=true;
 const previous=localStorage.getItem(STORE_KEY);
 try{
  if(previous){
   let old;
   try{old=JSON.parse(previous)}catch{throw Error('本機已經有其他資料，拒絕覆蓋')}
   if(!old||!old.state||TABLES.some(t=>!Array.isArray(old.state[t])||old.state[t].length))throw Error('已有本機資料，拒絕覆蓋');
  }
  const zipped=window.PawDaysBackup.readZip(new Uint8Array(await file.arrayBuffer()));
  const {data,restorePhotos}=inspectGuestArchive(zipped);
  const content=JSON.stringify({state:data,currentPet:data.pets[0]?.id||null});
  if(content.length>2*1024*1024)throw Error('紀錄過大，無法安全還原');
  if(meta.mode!=='guest'||meta.user||TABLES.some(t=>meta.state[t].length)||localStorage.getItem(STORE_KEY)!==previous)throw Error('本機資料已變更，為避免覆蓋而停止匯入');
  let photosSaved=false;
  try{
   if(restorePhotos.length){await photosTransaction(restorePhotos,'add');photosSaved=true}
   if(meta.mode!=='guest'||meta.user||TABLES.some(t=>meta.state[t].length)||localStorage.getItem(STORE_KEY)!==previous)throw Error('本機資料或帳號狀態在匯入時改變');
   localStorage.setItem(STORE_KEY,content);
  }catch(error){
   if(photosSaved){
    try{await photosTransaction(restorePhotos,'delete')}catch{throw Error('還原中斷且照片清理失敗，請勿繼續操作，先保留 ZIP 備份')}
   }
   throw error;
  }
  meta.state=data;meta.currentPet=data.pets[0]?.id||null;meta.tab='home';
  close();render();toast('本機紀錄和 '+restorePhotos.length+' 張照片已還原');
 }finally{meta.restoring=false}
}

async function renderLocalPhotos(){if(meta.mode!=='guest')return;for(const m of owned('media_assets')){if(meta.photoUrls[m.id])continue;try{const blob=await idbGet(m.id);if(blob)meta.photoUrls[m.id]=URL.createObjectURL(blob)}catch{}}if(meta.tab==='gallery')render()}
async function handleSubmit(form){const v=Object.fromEntries(new FormData(form));const type=form.dataset.form,p=currentPet();const clean=(k)=>String(v[k]||'').trim();const owner_id=meta.user?.id;const inject=(r)=>owner_id?{...r,owner_id}:r;
if(type==='restoreGuest'){
 if(meta.mode!=='guest'||v.accept!=='yes')throw Error('還原前請確認本機試用及資料保護條件');
 await restoreGuestArchive(v.archive);
 return;
}
if(type==='petEdit'){
 const editing=meta.state.pets.find(x=>x.id===v.petId);
 if(!editing)throw Error('找不到要編輯的毛孩');
 const name=clean('name'),joined=clean('joined_on'),birthday=clean('birthday')||null;
 if(!name||name.length>60)throw Error('請輸入 1 至 60 字的毛孩名字');
 if(!['cat','dog'].includes(v.species))throw Error('毛孩種類不正確');
 if(!/^\d{4}-\d{2}-\d{2}$/.test(joined)||joined>localDate())throw Error('加入家庭日期不可晚於今天');
 if(birthday&&(!/^\d{4}-\d{2}-\d{2}$/.test(birthday)||birthday>joined))throw Error('生日不能晚於加入家庭日期');
 await write('pets',{name,species:v.species,joined_on:joined,birthday},'update',editing.id);
 await afterWrite('毛孩檔案已更新');return;
}
if(type==='pet'){if(meta.state.pets.length>=2){toast('測試版目前最多建立兩隻毛孩');return}const name=clean('name'),joined=clean('joined_on'),birthday=clean('birthday')||null;if(!name||name.length>60)throw Error('請輸入 1 至 60 字的毛孩名字');if(!['cat','dog'].includes(v.species))throw Error('毛孩種類不正確');if(!/^\d{4}-\d{2}-\d{2}$/.test(joined)||joined>localDate())throw Error('加入家庭日期不可晚於今天');if(birthday&&(!/^\d{4}-\d{2}-\d{2}$/.test(birthday)||birthday>joined))throw Error('生日不能晚於加入家庭日期');const row=await write('pets',inject({name,species:v.species,joined_on:joined,birthday,fund_target_minor:1000000}));if(row){meta.currentPet=row.id;await afterWrite('毛孩檔案已建立')}return}
if(type==='login'){if(location.protocol!=='https:'&&location.hostname!=='localhost')throw Error('雲端 Email 登入需透過 HTTPS 網址開啟');const c=await getClient();const {error}=await c.auth.signInWithOtp({email:clean('email'),options:{emailRedirectTo:location.href.split('#')[0].split('?')[0]}});if(error){if(error.status===429||error.code==='over_email_send_rate_limit')throw Error('Supabase 暫時達到寄送登入信的額度上限；本次未寄出，請稍後再嘗試，不要連續點擊。');throw error;}close();toast('登入信申請成功；請至 Email 查看（寄送成功不代表一定送達）');return}
if(!p)throw Error('請先建立毛孩檔案');
if(type==='diary'){const file=form.querySelector('[name=photo]').files[0];if(file&&(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5242880))throw Error('照片需為 JPG、PNG 或 WebP 且小於 5 MB');const row=await write('diary_entries',inject({pet_id:p.id,occurred_on:v.occurred_on,mood:v.mood,note:clean('note')}));if(!row)return;let warn='';if(file)try{await savePhoto(file,row.id,p.id)}catch(e){warn='；照片未成功保存：'+e.message}await afterWrite('日記已儲存'+warn);return}
if(type==='health'){const w=v.weight_kg?Number(v.weight_kg):null;if(w!==null&&!(w>0&&w<500))throw Error('請輸入正確體重');await write('health_records',inject({pet_id:p.id,kind:v.kind,occurred_on:v.occurred_on,note:clean('note'),weight_kg:w}));await afterWrite();return}
if(type==='medication'){await write('medications',inject({pet_id:p.id,name:clean('name'),instructions:clean('instructions'),reminder_time:v.reminder_time||null,active:true}));await afterWrite('用藥備忘已保存（無背景通知）');return}
if(type==='fund'){const amt=Number(v.amount);if(!Number.isSafeInteger(amt)||amt<=0||amt>999999999)throw Error('請填寫正確金額');await write('fund_transactions',inject({pet_id:p.id,kind:v.kind,amount_minor:amt*100,note:clean('note'),occurred_on:v.occurred_on}));await afterWrite();return}
if(type==='goal'){const amt=Number(v.goal);if(!Number.isSafeInteger(amt)||amt<0||amt>999999999)throw Error('目標必須為非負整數');await write('pets',{fund_target_minor:amt*100},'update',p.id);await afterWrite('儲蓄目標已更新');return}}
async function handleAction(action,id){
if(action==='syncNow'){
 if(meta.mode!=='cloud')throw Error('尚未登入雲端');
 await loadCloud();close();toast('雲端資料已重新讀取');return;
}
if(action==='diagnostics'){
 if(meta.mode!=='cloud')throw Error('尚未登入雲端');
 const c=await getClient(),results=[];
 const session=await c.auth.getUser();results.push(['登入身分',Boolean(session.data?.user)&&!session.error,session.error?.message]);
 for(const table of TABLES){const out=await c.from(table).select('id').limit(1);results.push([table,!out.error,out.error?.message]);}
 const files=await c.storage.from(BUCKET).list('',{limit:1});results.push(['私人相簿 bucket',!files.error,files.error?.message]);
 const ok=results.filter(x=>x[1]).length;
 modal('雲端連線診斷',`<div class="card-note">通過 ${ok}/${results.length} 項。這僅確認目前帳號能存取端點，不能取代兩帳號 RLS 安全測試。</div>${results.map(([label,passed,error])=>`<div class="entry"><span>${passed?'✅':'⚠️'}</span><div class="entry-text"><strong>${esc(label)}</strong>${error?`<small>${esc(error)}</small>`:''}</div></div>`).join('')}<button class="button wide" data-action="syncNow">重新讀取紀錄</button>`);
 return;
}
if(action==='close')return close();if(action==='backdrop'){return}if(action==='account'||action==='premium'||action==='pets'||action==='addPet'||action==='addDiary'||action==='addHealth'||action==='addMedication'||action==='fundDeposit'||action==='fundExpense'||action==='fundGoal')return openModal(action);
if(action==='choosePet'){close();return changePet(id)}
if(action==='editPet')return openModal('editPet',id);
if(action==='restoreGuest')return openModal('restoreGuest');
if(action==='dose'){const m=meta.state.medications.find(x=>x.id===id),record=meta.state.medication_logs.find(x=>x.medication_id===id&&x.dose_on===localDate());if(!m)return;if(record)await write('medication_logs',{},'delete',record.id);else await write('medication_logs',meta.user?{pet_id:m.pet_id,owner_id:meta.user.id,medication_id:m.id,dose_on:localDate(),status:'taken'}:{pet_id:m.pet_id,medication_id:m.id,dose_on:localDate(),status:'taken'});return afterWrite(record?'已取消今日打卡':'今日已完成打卡')}
if(action==='walkToggle'){if(meta.activeWalk){meta.walkSeconds=walkElapsed();meta.activeWalk=null}else meta.activeWalk=Date.now();render();return}
if(action==='walkReset'){meta.activeWalk=null;meta.walkSeconds=0;render();toast('已取消未儲存的散步計時');return}
if(action==='walkSave'){const sec=walkElapsed();if(sec<1){toast('請先開始計時');return}const date=new Date(),start=new Date(date.getTime()-sec*1000);await write('walk_sessions',meta.user?{pet_id:currentPet().id,owner_id:meta.user.id,started_at:start.toISOString(),ended_at:date.toISOString(),duration_seconds:sec}:{pet_id:currentPet().id,started_at:start.toISOString(),ended_at:date.toISOString(),duration_seconds:sec});meta.activeWalk=null;meta.walkSeconds=0;return afterWrite('散步紀錄已保存')}
if(action==='viewPhoto'){const media=meta.state.media_assets.find(x=>x.id===id),url=meta.photoUrls[id];if(!media||!url)return toast('照片尚未載入，請重新開啟相簿');return modal('照片回憶',`<img style="width:100%;max-height:60dvh;object-fit:contain;border-radius:13px" alt="毛孩照片" src="${esc(url)}"><p class="smallprint">${esc(new Date(media.created_at).toLocaleString('zh-TW'))} · 私人照片</p><a class="button wide" style="text-decoration:none;display:block;text-align:center" href="${esc(url)}" download="pawdays-photo">查看／儲存照片</a>`)}
if(action==='exportFull')return exportPhotosAndRecords();
if(action==='export'){if(meta.mode==='cloud'&&meta.cloudStatus!=='ready')throw Error('雲端資料尚未讀取完成，不能匯出不完整的備份');const backup={schema:'pawdays-v2',created_at:new Date().toISOString(),mode:meta.mode,warning:'包含私人紀錄，不含照片檔案；請安全保管。',tables:meta.state};const blob=new Blob([JSON.stringify(backup,null,2)],{type:'application/json'});const link=document.createElement('a'),url=URL.createObjectURL(blob);link.href=url;link.download=`pawdays-records-${localDate()}.json`;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);return toast('已匯出文字紀錄 JSON（不含照片）')}
if(action==='logout')return modal('確認登出雲端帳號','<div class="card-note">登出不會刪除雲端毛孩與照片。不過下次登入需要重新收取 Email 驗證信，Supabase 的免費寄信額度可能暫時不足。</div><button class="button outline wide" data-action="close">取消，保持登入</button><button class="button danger wide" data-action="confirmLogout">我確認要登出</button>');
if(action==='confirmLogout'){const c=await getClient();const {error}=await c.auth.signOut();if(error)throw error;meta.mode='guest';meta.user=null;meta.cloudStatus='idle';meta.cloudError='';meta.photoUrls={};loadGuest();close();render();toast('已登出雲端帳號；已切回本機資料')}}
document.addEventListener('click',async event=>{const t=event.target.closest('[data-action],[data-tab]');if(!t)return;if(t.dataset.tab){meta.tab=t.dataset.tab;$('screen').scrollTop=0;render();if(meta.tab==='gallery'){if(meta.mode==='guest')await renderLocalPhotos();else await refreshGalleryPhotos()}return}if(t.dataset.action==='backdrop'&&event.target!==t)return;try{await handleAction(t.dataset.action,t.dataset.id)}catch(e){console.error(e);toast('操作失敗：'+(e.message||'未知錯誤'))}});
document.addEventListener('submit',async event=>{const f=event.target.closest('form[data-form]');if(!f)return;event.preventDefault();if(meta.busy)return;const btn=f.querySelector('[type=submit],button');if(btn)btn.disabled=true;try{await handleSubmit(f)}catch(e){console.error(e);toast('未能儲存：'+(e.message||'未知錯誤'))}finally{if(btn?.isConnected)btn.disabled=false}});
setInterval(()=>{const n=$('timer');if(n)n.textContent=timerString(walkElapsed())},500);
loadGuest();render();if(configured)initializeCloud();
