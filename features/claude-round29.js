/* Claude round 29 (2026-11-18): PD30 R29 — personal reading and input aids (♿ 閱讀與輸入輔助).
   Settings → 顯示與偏好 → 「♿ 閱讀與輸入輔助」. Every aid is OFF by default; nothing changes a record, nothing is sent to
   the cloud or written into a backup. Saved per device and per account scope (same scope as 外觀). Duplicate check:
   high contrast (batch 20), unsaved-change warning, display preferences (batch 23) already exist and are not redone.
   Appended after CLAUDE ROUND 28 (node scripts/sync_claude_round29.cjs); no existing app.js line changes.
   See docs/CLAUDE_ROUND_20261118E.md. */
const R29_PREFIX='pawdays-r29:';
const R29_SIZES=[['std','標準','Standard',100],['l','大','Large',112],['xl','特大','Extra large',125]];
const R29_TOASTS=[['std','一般','Normal',0],['long','較久（6 秒）','Longer (6 s)',6]];
/* [key, zh, en, zh help, en help] — reading aids, then input aids. */
const R29_READ=[['bold','粗體文字','Bold text','說明和小字也用粗體，比較好認。','Captions and small print turn bold.'],
 ['spacing','行距加大','More line spacing','段落行距加大，長說明比較不擠。','Longer line spacing for paragraphs.'],
 ['motion','減少動態','Reduce motion','關掉淡入、滑動等動畫。','Turns off fades and sliding animations.'],
 ['underline','可點的字加底線','Underline tappable text','不靠顏色也看得出哪些字可以點。','Links show an underline, not just a colour.'],
 ['bigtap','按鈕與焦點框加大','Bigger buttons & focus ring','按鈕至少 52 px 高，鍵盤焦點框加粗。','Buttons at least 52 px tall; a thicker focus ring.']];
const R29_INPUT=[['dates','日期快捷：今天／昨天／前天','Date shortcuts: today / yesterday / 2 days ago','原本沒有快捷的日期欄位（例如生日、開始／結束日期），下方多三顆按鈕，點一下就填好。','Date fields that had no shortcuts (birthday, start / end dates…) get three one-tap buttons.'],
 ['now','時間快捷：現在／15 分鐘前／1 小時前','Time shortcuts: now / 15 min ago / 1 h ago','時間欄位下方多三顆按鈕，補記剛剛發生的事比較快。','Three buttons under each time field for things that just happened.'],
 ['selectnum','數字欄位點一下全選','Select number on tap','點進數字欄位就全選，直接打新數字取代。','Tapping a number field selects it so typing replaces it.'],
 ['enternext','鍵盤 Enter 跳到下一欄','Enter moves to the next field','單行欄位按 Enter 先跳下一欄，最後一欄才送出。','Enter moves to the next single-line field; the last one submits.'],
 ['focusfield','正在輸入的欄位加亮','Highlight the field you are typing in','目前輸入的欄位加粗外框和淡色底，比較不會填錯格。','The field you are typing in gets a thick border and a tint.'],
 ['totop','長頁面「⬆ 回到頂端」','“⬆ Back to top” on long pages','頁面往下捲很長時，右下角出現回到頂端的按鈕。','A back-to-top button appears once a page is scrolled far down.']];
const R29_KEYS=[...R29_READ,...R29_INPUT].map(r=>r[0]);
/* 站長 11/18 13:16：輸入輔助直接套用，不讓使用者自己設定 → the six input aids are always on and have no switch. */
const R29_ALWAYS=R29_INPUT.map(r=>r[0]);
const r29Live={draft:null};
function r29T(z,e){return uiCopy(z,e)}
function r29Key(){return R29_PREFIX+appearanceScope()}
function r29Default(){const o={size:'std',sizePct:100,toast:'std',toastSec:0};for(const k of R29_KEYS)o[k]=R29_ALWAYS.includes(k);return o}
function r29Clean(v){const o=r29Default();if(!v||typeof v!=='object')return o;
 if(v.size==='custom'&&Number.isInteger(v.sizePct)&&v.sizePct>=90&&v.sizePct<=160){o.size='custom';o.sizePct=v.sizePct}
 else{const s=R29_SIZES.find(r=>r[0]===v.size);if(s){o.size=s[0];o.sizePct=s[3]}}
 if(v.toast==='custom'&&Number.isInteger(v.toastSec)&&v.toastSec>=3&&v.toastSec<=15){o.toast='custom';o.toastSec=v.toastSec}
 else if(v.toast==='long'){o.toast='long';o.toastSec=6}
 for(const k of R29_KEYS)o[k]=R29_ALWAYS.includes(k)||v[k]===true;return o}
function r29Read(){try{return r29Clean(JSON.parse(localStorage.getItem(r29Key())||'null'))}catch(e){return r29Default()}}
function r29Write(v){localStorage.setItem(r29Key(),JSON.stringify(r29Clean(v)))}
function r29Count(v){return R29_KEYS.filter(k=>v[k]&&!R29_ALWAYS.includes(k)).length+(v.size!=='std'?1:0)+(v.toast!=='std'?1:0)}
function r29Now(){return r29Live.draft||r29Read()}

/* ---------- Apply (F01–F06 reading aids, applied to the whole app) ---------- */
function r29Apply(v=r29Now()){const de=document.documentElement;
 if(v.sizePct!==100){de.dataset.r29Size='';de.style.setProperty('--r29-zoom',String(v.sizePct/100))}else{delete de.dataset.r29Size;de.style.removeProperty('--r29-zoom')}
 for(const k of [...R29_READ.map(r=>r[0]),'focusfield']){const a='r29'+k[0].toUpperCase()+k.slice(1);if(v[k])de.dataset[a]='';else delete de.dataset[a]}
 /* tap-to-close only works if the message accepts taps; the base style lets taps pass through so it never blocks buttons */
 if((v.toastSec??r29Read().toastSec)>0)de.dataset.r29ToastTap='';else delete de.dataset.r29ToastTap}

/* ---------- Settings sheet (F14 live preview + restore defaults, F15 per scope) ---------- */
function r29Sheet(){const v=r29Now(),esc2=s=>esc(s);
 const radio=(n,val,l,on)=>'<label><input type="radio" name="'+n+'" value="'+val+'"'+(on?' checked':'')+'>'+esc2(l)+'</label>';
 const tog=([k,z,e,hz,he])=>'<label class="r29-tog"><input type="checkbox" name="'+k+'" data-r29-tog="'+k+'"'+(v[k]?' checked':'')+'><span><b>'+esc2(r29T(z,e))+'</b><small>'+esc2(r29T(hz,he))+'</small></span></label>';
 return modal(r29T('閱讀與輸入輔助','Reading & input aids'),'<form data-form="r29Prefs" data-scope="'+esc(appearanceScope())+'" novalidate>'+
  '<p class="caption">'+esc2(r29T('閱讀輔助預設關閉，輸入輔助已自動開啟。只存在這台裝置、這個帳號；不會改到任何紀錄，也不會上傳或放進備份。勾選後下面的範例會立刻變，按「儲存」才保留。','Reading aids start off; input aids are always on. Saved on this device for this account only; no record changes, nothing is uploaded or put into backups. The sample below changes as you tick; tap Save to keep it.'))+'</p>'+
  '<h4 class="r29-h">'+esc2(r29T('閱讀','Reading'))+'</h4>'+
  '<fieldset class="appearance-accents"><legend>'+esc2(r29T('文字大小','Text size'))+'</legend>'+R29_SIZES.map(([k,z,e,p])=>radio('size',k,r29T(z,e)+' '+p+'%',v.size===k)).join('')+radio('size','custom','✏️ '+r29T('自填','Custom'),v.size==='custom')+
  '<div class="r29-custom" data-r29-custom="size"'+(v.size==='custom'?'':' hidden')+'><label class="field" for="r29-size-pct">'+esc2(r29T('自填大小（90～160 %）','Custom size (90–160 %)'))+'</label><input class="input" id="r29-size-pct" name="sizePct" type="number" inputmode="numeric" min="90" max="160" step="1" data-no-quick value="'+(v.size==='custom'?v.sizePct:'')+'"></div></fieldset>'+
  R29_READ.map(tog).join('')+
  '<div class="r29-sample" data-r29-sample aria-live="polite"><strong>'+esc2(r29T('範例：今天散步 25 分鐘','Sample: 25-minute walk today'))+'</strong><p>'+esc2(r29T('這段字會跟著你的選擇變大、變粗或行距變寬。','This text grows, turns bold or spreads out as you choose.'))+'</p><a href="#" data-r29-demo>'+esc2(r29T('可以點的字','Tappable text'))+'</a></div>'+
  '<h4 class="r29-h">'+esc2(r29T('輸入輔助','Input aids'))+'</h4>'+'<p class="caption" data-r29-always>'+esc2(r29T('已自動開啟，不用設定：','Always on, nothing to set: '))+'</p><ul class="r29-always">'+R29_INPUT.map(([k,z,e])=>'<li data-r29-always-item="'+k+'">'+esc2(r29T(z,e))+'</li>').join('')+'</ul>'+
  '<fieldset class="appearance-accents"><legend>'+esc2(r29T('提示訊息停留','Messages stay for'))+'</legend>'+R29_TOASTS.map(([k,z,e])=>radio('toast',k,r29T(z,e),v.toast===k)).join('')+radio('toast','custom','✏️ '+r29T('自填','Custom'),v.toast==='custom')+
  '<div class="r29-custom" data-r29-custom="toast"'+(v.toast==='custom'?'':' hidden')+'><label class="field" for="r29-toast-sec">'+esc2(r29T('自填秒數（3～15 秒）','Custom seconds (3–15)'))+'</label><input class="input" id="r29-toast-sec" name="toastSec" type="number" inputmode="numeric" min="3" max="15" step="1" data-no-quick value="'+(v.toast==='custom'?v.toastSec:'')+'"></div>'+
  '<p class="caption">'+esc2(r29T('停留時也可以點一下提示訊息把它關掉。','You can tap a message to close it early.'))+'</p></fieldset>'+
  '<button type="button" class="button outline wide" data-action="r29Reset">↺ '+esc2(r29T('恢復預設（閱讀輔助全部關閉）','Restore defaults (reading aids off)'))+'</button>'+
  '<p class="caption" data-r29-state>'+esc2(r29StateText(v))+'</p>'+
  '<div class="r17-save-row"><button type="button" class="button outline" data-action="r29Back">← '+esc2(r29T('返回','Back'))+'</button><button type="submit" class="button">'+esc2(r29T('儲存','Save'))+'</button></div></form>')}
function r29StateText(v){const n=r29Count(v);return n?r29T('閱讀輔助目前開啟 '+n+' 項。','Reading aids on: '+n+'.'):r29T('閱讀輔助目前全部關閉。','Reading aids are all off.')}
function r29FormValue(form){const f=new FormData(form),o={size:String(f.get('size')||'std'),toast:String(f.get('toast')||'std')};
 const sp=String(f.get('sizePct')||'').trim(),ts=String(f.get('toastSec')||'').trim();
 if(o.size==='custom'){const n=Number(sp);if(!sp||!Number.isInteger(n)||n<90||n>160)throw Error(r29T('自填大小請輸入 90～160 的整數','Custom size must be a whole number from 90 to 160'));o.sizePct=n}
 if(o.toast==='custom'){const n=Number(ts);if(!ts||!Number.isInteger(n)||n<3||n>15)throw Error(r29T('自填秒數請輸入 3～15 的整數','Custom seconds must be a whole number from 3 to 15'));o.toastSec=n}
 for(const k of R29_KEYS)o[k]=!!form.querySelector('[name="'+k+'"]')?.checked;return r29Clean(o)}
function r29Preview(form){let v;try{v=r29FormValue(form)}catch(e){return}r29Live.draft=v;r29Apply(v);const s=form.querySelector('[data-r29-state]');if(s)s.textContent=r29StateText(v)}
function r29Save(form){if(form.dataset.scope!==appearanceScope())throw Error(r29T('帳號已切換，請重新打開設定','The account changed; open the settings again'));
 const v=r29FormValue(form);r29Write(v);r29Live.draft=null;r29Apply(v);r29PaintAll();form.closest('.modal')&&(form.closest('.modal')._initial=modalDraftSnapshot(form.closest('.modal')));close();
 toast(r29T('已儲存閱讀與輸入輔助','Reading & input aids saved'),'success')}
function r29Back(){r29Live.draft=null;r29Apply();close()}
function r29Reset(){const form=document.querySelector('.modal form[data-form=r29Prefs]');if(!form)return;
 form.querySelectorAll('[data-r29-tog]').forEach(i=>{i.checked=false});form.querySelector('[name=size][value=std]').checked=true;form.querySelector('[name=toast][value=std]').checked=true;
 form.querySelectorAll('[data-r29-custom]').forEach(d=>{d.hidden=true;d.querySelector('input').value=''});r29Preview(form);toast(r29T('已改回預設，按「儲存」才保留','Back to defaults; tap Save to keep'))}

/* Larger text uses CSS zoom on the page and sheet contents. Chrome then under-scrolls scrollIntoView (it stops short by
   the zoom factor), so the app's own "jump to this field" calls would stop half way. Only while 文字大小 is not 100 %,
   finish the scroll on the nearest page or sheet container. */
const r29NativeScroll=Element.prototype.scrollIntoView;
Element.prototype.scrollIntoView=function(arg){const r=r29NativeScroll.apply(this,arguments);
 try{if(document.documentElement.dataset.r29Size===undefined)return r;const sc=this.closest('.modal,.body-area');if(!sc||sc===this)return r;
  const block=(arg&&typeof arg==='object'&&arg.block)||(arg===false?'end':'start'),a=sc.getBoundingClientRect(),b=this.getBoundingClientRect();let want;
  if(block==='center')want=a.top+(a.height-b.height)/2;else if(block==='end')want=a.bottom-b.height;
  else if(block==='nearest'){if(b.top>=a.top&&b.bottom<=a.bottom)return r;want=b.top<a.top?a.top:a.bottom-b.height}else want=a.top;
  if(Math.abs(b.top-want)>1)sc.scrollTop+=b.top-want}catch(e){}return r};

/* ---------- F11 messages stay longer; tap to close ---------- */
const r29BaseToast=toast;
toast=function(message,tone){const r=r29BaseToast.apply(this,arguments);const sec=r29Read().toastSec;
 /* the original reads its timer from the current `toast` binding (this wrapper), so clear that one */
 if(sec>0){clearTimeout(toast.t);clearTimeout(r29BaseToast.t);toast.t=r29BaseToast.t=setTimeout(()=>$('toast')?.classList.remove('show'),sec*1000)}return r};
document.addEventListener('click',e=>{const n=e.target.closest?.('#toast.show');if(n&&r29Read().toastSec>0){clearTimeout(toast.t);n.classList.remove('show')}});

/* ---------- F07–F13 input aids inside open sheets ---------- */
function r29Fire(el){el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}
function r29Hm(d=new Date()){return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function r29After(el){const p=el.parentElement;return p&&p.tagName==='LABEL'&&!p.classList.contains('field')?p:el}
function r29Fields(form){return [...form.querySelectorAll('input,select,textarea')].filter(e=>!e.disabled&&!e.readOnly&&e.type!=='hidden'&&!e.closest('[hidden]')&&!['checkbox','radio','submit','button','file','reset','range','color'].includes(e.type)&&e.offsetParent!==null)}
/* Now that the aids are always on (站長 11/18), stay out of fields where a shortcut row would break the layout or make no
   sense: several date/time boxes side by side (a medication's 3 daily times, from/to pairs), and times that set a future
   schedule or reminder rather than record when something happened. */
function r29Skip(inp,type){const box=r29After(inp).parentElement;if(box&&box.querySelectorAll('input[type='+type+']').length>1){const cs=getComputedStyle(box);
 if((cs.display.includes('grid')&&cs.gridTemplateColumns.trim().split(/\s+/).length>1)||(cs.display.includes('flex')&&!cs.flexDirection.startsWith('column')))return true}
 return type==='time'&&/cycle_time|rem_|remind|alarm|schedule|^ft-time$/i.test((inp.name||'')+' '+(inp.id||''))}
/* Some forms (diet/observation batches, manual activity) already offer 剛剛／30 分鐘前／1 小時前 chips; a second time row there
   would repeat 1 小時前 and leave an uneven row, so ours steps aside (站長 11/24: no duplicate shortcuts). */
function r29OwnAgo(inp){const f=inp?.closest?.('form');if(!f)return false;
 return [...f.querySelectorAll('button,.insight-chip')].some(b=>!b.closest('[data-r29-quick]')&&/^(剛剛|現在|Just now|Now|\d+\s*(分鐘|小時)前|\d+\s*(min|hr|h) ago)$/i.test((b.textContent||'').replace(/^🕒\s*/,'').trim()))}
/* A date field that already has its own chip row (吃 7 天…, 今天／明天／下週…) or looks ahead (next due, end date)
   gets no 今天／昨天／前天 row: two rows repeated 今天, and past days make no sense for a future date (站長 11/24). */
function r29OwnDates(inp){if(!inp)return false;const n=inp.nextElementSibling;
 return !!(n&&n.matches?.('[data-insight-dates],[data-b19-for],.insight-chips'))||/(^|_)(next|end|due|until|expire|expiry)(_|$)|end_on|due_on/i.test(inp.name||'')}
function r29Enhance(sheet){if(!sheet||sheet.querySelector('form[data-form=r29Prefs]'))return;const v=r29Read();
 /* the app may add its own 今天／昨天 chips a moment later; then ours step aside */
 sheet.querySelectorAll('[data-r29-quick=date]').forEach(r=>{if(r29OwnDates(r._r29For))r.remove()});
 sheet.querySelectorAll('[data-r29-quick=time]').forEach(r=>{if(r29OwnAgo(r._r29For))r.remove()});
 if(v.dates)sheet.querySelectorAll('input[type=date]:not([data-r29-date])').forEach(inp=>{inp.dataset.r29Date='';if(inp.disabled||inp.readOnly||inp.type==='hidden'||r29OwnDates(inp)||r29Skip(inp,'date'))return; /* the app's own 今天／昨天 chips already serve this field */
  const row=document.createElement('div');row.className='r29-quick';row.dataset.r29Quick='date';row.setAttribute('role','group');row.setAttribute('aria-label',r29T('日期快捷','Date shortcuts'));
  [[0,'今天','Today'],[-1,'昨天','Yesterday'],[-2,'前天','2 days ago']].forEach(([n,z,e])=>{const d=addDays(localDate(),n),b=document.createElement('button');b.type='button';b.dataset.r29Day=String(n);b.textContent=r29T(z,e);
   if((inp.min&&d<inp.min)||(inp.max&&d>inp.max)){b.disabled=true;b.title=r29T('超出這個欄位可填的範圍','Outside this field’s range')}row.append(b)});row._r29For=inp;r29After(inp).after(row)});
 if(v.now)sheet.querySelectorAll('input[type=time]:not([data-r29-now]),input[type=datetime-local]:not([data-r29-now])').forEach(inp=>{inp.dataset.r29Now='';if(inp.disabled||inp.readOnly||r29Skip(inp,inp.type)||r29OwnAgo(inp))return;
  const row=document.createElement('div');row.className='r29-quick';row.dataset.r29Quick='time';row.setAttribute('role','group');row.setAttribute('aria-label',r29T('時間快捷','Time shortcuts'));
  [[0,'🕒 現在','🕒 Now'],[15,'15 分鐘前','15 min ago'],[60,'1 小時前','1 h ago']].forEach(([m,z,e])=>{const b=document.createElement('button');b.type='button';b.dataset.r29Ago=String(m);b.textContent=r29T(z,e);row.append(b)});row._r29For=inp;r29After(inp).after(row)});
 if(v.enternext)sheet.querySelectorAll('form').forEach(r29Hints)}
function r29Hints(form){const list=r29Fields(form).filter(e=>e.tagName!=='TEXTAREA');
 form.querySelectorAll('[data-r29-hint]').forEach(e=>{if(!list.includes(e)){const o=e.dataset.r29Hint;if(o)e.setAttribute('enterkeyhint',o);else e.removeAttribute('enterkeyhint');delete e.dataset.r29Hint}});
 /* a keyboard hint the app set on purpose (e.g. 完成 on money amounts) is kept, and Enter there keeps its own meaning */
 list.forEach((e,i)=>{if(e.dataset.r29Hint===undefined)e.dataset.r29Hint=e.getAttribute('enterkeyhint')||'';if(!e.dataset.r29Hint)e.setAttribute('enterkeyhint',i<list.length-1?'next':'done')})}
/* fields can appear or hide while the sheet is open, so refresh the keyboard hint when a field is focused */
document.addEventListener('focusin',e=>{const f=e.target?.closest?.('.modal form');if(f&&!f.matches('[data-form=r29Prefs]')&&r29Read().enternext)r29Hints(f)});
function r29PaintAll(){const s=document.querySelector('#overlay .modal');if(s)r29Enhance(s);r29SettingsLink()}
function r29SettingsLink(){const anchor=document.querySelector('.modal [data-settings-group] ~ [data-action=appearance]');if(!anchor)return;
 if(anchor.parentElement.querySelector(':scope > [data-action=r29Sheet]'))return;const b=document.createElement('button');b.type='button';b.className='button outline wide';b.dataset.action='r29Sheet';
 const n=r29Count(r29Read());b.textContent='♿ '+r29T('閱讀與輸入輔助','Reading & input aids')+(n?r29T('（已開啟 '+n+' 項）',' (on: '+n+')'):r29T('（目前關閉）',' (off)'));anchor.after(b)}
new MutationObserver(()=>{try{r29PaintAll()}catch(e){r17Report(e)}}).observe(document.getElementById('overlay')||document.body,{childList:true,subtree:true});
document.addEventListener('click',e=>{const b=e.target.closest?.('.modal [data-r29-day],.modal [data-r29-ago]');if(!b||b.disabled)return;e.preventDefault();
 const inp=b.closest('[data-r29-quick]')?._r29For;if(!inp?.isConnected)return;
 if(b.dataset.r29Day!==undefined)inp.value=addDays(localDate(),Number(b.dataset.r29Day));
 else{const d=new Date(Date.now()-Number(b.dataset.r29Ago)*60000),hm=r29Hm(d);inp.value=inp.type==='time'?hm:localDate(d)+'T'+hm}r29Fire(inp)});
document.addEventListener('focusin',e=>{const t=e.target;if(!t?.matches?.('.modal input[type=number],.modal input[inputmode=decimal],.modal input[inputmode=numeric]')||!r29Read().selectnum)return;t._r29Sel=true;t._r29Fresh=true;t._r29V=t.value;setTimeout(()=>{try{if(document.activeElement===t&&t.value===t._r29V)t.select()}catch(err){}},0)});
/* A tap ends with mouseup/pointerup, which would drop the selection again; select once more right after it. */
for(const ev of ['mouseup','touchend'])document.addEventListener(ev,e=>{const t=e.target;if(!t?._r29Sel)return;t._r29Sel=false;if(ev==='mouseup')e.preventDefault();setTimeout(()=>{try{if(document.activeElement===t&&t.value===t._r29V)t.select()}catch(err){}},0)},true);
/* Other number helpers may move the caret after focus (and iOS often drops a focus selection), so the promise
   "typing replaces the number" is kept directly: the first typed character or delete after focusing clears the old value. */
document.addEventListener('beforeinput',e=>{const t=e.target;if(!t?._r29Fresh)return;t._r29Fresh=false;if(!r29Read().selectnum||!/^(insert|delete)/.test(e.inputType||''))return;
 if(t.value&&!(t.selectionStart===0&&t.selectionEnd===t.value.length)){if(/^delete/.test(e.inputType)){e.preventDefault();t.value='';r29Fire(t)}else t.select()/* not value='': WebKit then drops the typed character (4000 became 000) */}},true);
document.addEventListener('focusout',e=>{if(e.target)e.target._r29Fresh=false},true);
document.addEventListener('keydown',e=>{const t=e.target;if(e.key!=='Enter'||e.isComposing||e.keyCode===229||e.shiftKey||e.altKey||e.ctrlKey||e.metaKey)return;
 if(!t?.matches?.('.modal form input')||['checkbox','radio','submit','button','file'].includes(t.type)||!r29Read().enternext)return;
 if(t.dataset.r29Hint)return;const list=r29Fields(t.form).filter(x=>x.tagName!=='TEXTAREA'),i=list.indexOf(t);if(i<0||i>=list.length-1)return;e.preventDefault();list[i+1].focus()},true);
document.addEventListener('change',e=>{const t=e.target,form=t?.closest?.('form[data-form=r29Prefs]');if(!form)return;
 if(t.name==='size'||t.name==='toast'){const box=form.querySelector('[data-r29-custom="'+t.name+'"]');if(box){box.hidden=t.value!=='custom';if(t.value==='custom')box.querySelector('input').focus()}}r29Preview(form)});
document.addEventListener('input',e=>{const form=e.target?.closest?.('form[data-form=r29Prefs]');if(form&&['sizePct','toastSec'].includes(e.target.name))r29Preview(form)});
document.addEventListener('click',e=>{if(e.target.closest?.('[data-r29-demo]'))e.preventDefault()});

/* ---------- F13 back to top on long pages ---------- */
function r29TopButton(){let b=document.getElementById('r29-top');const area=document.querySelector('.body-area'),on=r29Now().totop&&area&&area.scrollTop>600&&!document.querySelector('.modal');
 if(!on){if(b)b.hidden=true;return}if(!b){b=document.createElement('button');b.type='button';b.id='r29-top';b.className='r29-top';b.dataset.r29Top='';document.querySelector('.phone')?.append(b)}
 b.textContent='↑';b.title=r29T('回到頂端','Back to top');b.setAttribute('aria-label',r29T('回到頁面頂端','Back to the top of the page'));b.hidden=false}
document.addEventListener('scroll',e=>{if(e.target?.classList?.contains?.('body-area'))r29TopButton()},true);
document.addEventListener('click',e=>{if(!e.target.closest?.('[data-r29-top]'))return;const a=document.querySelector('.body-area');if(a)a.scrollTo({top:0,behavior:r29Now().motion?'auto':'smooth'});r29TopButton();
 setTimeout(()=>{const h=document.querySelector('#screen h2,#screen h3,#screen button');h?.focus?.({preventScroll:true})},0)});

/* ---------- Wiring ---------- */
const R29_ACTIONS={r29Sheet:()=>{r29Live.draft=null;return r29Sheet()},r29Back:()=>r29Back(),r29Reset:()=>r29Reset()};
const r29BaseAction=handleAction,r29BaseSubmit=handleSubmit,r29BaseRender=render;
handleAction=async function(action,id,...rest){if(Object.hasOwn(R29_ACTIONS,action))return R29_ACTIONS[action](id);
 const r=await r29BaseAction(action,id,...rest);
 if(r29Live.draft&&!document.querySelector('.modal form[data-form=r29Prefs]')){r29Live.draft=null;r29Apply()}return r};
handleSubmit=async function(form,submitter=null){if(form?.dataset?.form==='r29Prefs')return r29Save(form);return r29BaseSubmit(form,submitter)};
render=function(...args){const r=r29BaseRender.apply(this,args);try{if(!r29Live.draft)r29Apply();r29TopButton()}catch(e){r17Report(e)}return r};
/* the first screen may already be drawn before this block runs (guest data loads synchronously): apply once now too */
try{r29Apply()}catch(e){r17Report(e)}
(function(){if(document.getElementById('r29-css'))return;const s=document.createElement('style');s.id='r29-css';s.textContent=
 'html[data-r29-size] .body-area>*,html[data-r29-size] .modal>:not(.modal-top),html[data-r29-size] .modal>.modal-top>*{zoom:var(--r29-zoom,1)}'+
 'html[data-r29-bold] .body-area,html[data-r29-bold] .modal{font-weight:600}html[data-r29-bold] .caption,html[data-r29-bold] small,html[data-r29-bold] .desc,html[data-r29-bold] .smallprint,html[data-r29-bold] p{font-weight:650}'+
 'html[data-r29-spacing] .body-area p,html[data-r29-spacing] .modal p,html[data-r29-spacing] .caption,html[data-r29-spacing] small,html[data-r29-spacing] .card-note{line-height:2!important}'+
 'html[data-r29-motion] *,html[data-r29-motion] *::before,html[data-r29-motion] *::after{transition:none!important;animation:none!important;scroll-behavior:auto!important}'+
 'html[data-r29-underline] a,html[data-r29-underline] .mini-link,html[data-r29-underline] [data-r29-demo]{text-decoration:underline!important;text-underline-offset:3px}'+
 'html[data-r29-bigtap] .button,html[data-r29-bigtap] .mini-button,html[data-r29-bigtap] .chip-button,html[data-r29-bigtap] .r17-seg button,html[data-r29-bigtap] .r29-quick button{min-height:52px}html[data-r29-bigtap] :focus-visible{outline:4px solid var(--action-bg,var(--green))!important;outline-offset:2px}'+
 '.r29-h{font-size:17px;font-weight:800;margin:18px 0 4px}'+
 '.r29-always{margin:0 0 12px;padding-left:22px;line-height:1.7}.r29-always li{margin:2px 0}'+
 '.r29-tog{display:flex;gap:12px;align-items:flex-start;min-height:52px;padding:10px 2px;border-bottom:1px solid var(--line)}.r29-tog input{width:22px;height:22px;margin-top:2px;flex-shrink:0;accent-color:var(--green)}.r29-tog span{display:flex;flex-direction:column;gap:3px;min-width:0}.r29-tog small{color:var(--muted);font-size:12px;line-height:1.5}'+
 '.r29-custom{padding:0 0 10px}.appearance-accents .r29-custom input.input{width:100%;height:auto;min-height:44px}.r29-sample{margin:14px 0;padding:14px;border-radius:14px;background:var(--green2);color:var(--ink)}.r29-sample p{margin:6px 0;font-size:12px;line-height:1.6}.r29-sample a{font-size:13px;font-weight:700}'+
 '.r29-quick{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:6px 0 4px}.r29-quick button{min-height:44px;border-radius:12px;border:1px solid color-mix(in srgb,var(--ink) 60%,var(--paper,var(--bg)));background:var(--paper,var(--bg));color:var(--ink);font:inherit;font-size:13px;font-weight:700;line-height:1.15;padding:2px 4px;white-space:normal;overflow-wrap:anywhere}.r29-quick button:disabled{opacity:.45}'+
 'html[data-r29-focusfield] .modal .input:focus,html[data-r29-focusfield] .modal input:not([type=checkbox]):not([type=radio]):focus,html[data-r29-focusfield] .modal textarea:focus,html[data-r29-focusfield] .modal select:focus{outline:3px solid var(--action-bg,var(--green))!important;outline-offset:1px;background:var(--green2)!important;color:var(--ink)!important}'+
 '.r29-top{position:absolute;right:14px;bottom:calc(88px + env(safe-area-inset-bottom));z-index:40;width:44px;height:44px;min-height:44px;padding:0;display:grid;place-items:center;border-radius:50%;border:1px solid color-mix(in srgb,var(--ink) 60%,var(--paper,#fff));background:var(--paper,#fff);color:var(--ink);font:inherit;font-size:20px;font-weight:700;line-height:1;box-shadow:0 4px 12px #10251f26;transition:opacity .15s}body:has(#toast.show) .r29-top{opacity:0;pointer-events:none}.r29-top[hidden]{display:none}html[data-r29-toast-tap] #toast.show{pointer-events:auto;cursor:pointer}'+
 '';
 document.head.append(s)})();
