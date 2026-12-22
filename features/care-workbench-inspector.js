/* Cycle 5: bounded local export inspection. Never imports, restores or uploads records. */
(()=>{
 const {cv,html,input,select,check,value,checked,bad,csv}=PawDaysWorkbench.helpers;
 const LIMIT=1024*1024,MAX_ROWS=2000,MAX_COLUMNS=64,MAX_CELL=20000;
 const formula=s=>typeof s==='string'&&/^[\s\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+\-@]/u.test(s);
 const error=(zh,en)=>{throw Error(cv(zh,en))};
 const textArea=(key,z,e)=>'<label class="field" for="wb-'+key+'">'+html(cv(z,e))+'<textarea id="wb-'+key+'" name="wb_'+key+'" class="input" data-wb-input="'+key+'" rows="3" maxlength="3000"></textarea></label>';
 function table(headers,rows,format,identity={}){
  if(!headers.length||headers.length>MAX_COLUMNS||headers.some(s=>typeof s!=='string'||!s.trim()||s.length>120||/[\u0000-\u001f\u007f]/.test(s))||new Set(headers).size!==headers.length)error('表頭不可空白、重複、含控制字元或超過64欄。','Headers must be unique, nonblank, without control characters, and within 64 columns.');
  if(rows.length>MAX_ROWS)error('檔案最多2000筆資料列。','Files can contain up to 2,000 data rows.');
  for(const row of rows){if(row.length!==headers.length)error('每列欄位數必須與表頭相同。','Each row must have the same number of cells as the header.');for(const cell of row){if(typeof cell==='number'&&Number.isInteger(cell)&&!Number.isSafeInteger(cell))error('整數過大，無法精確檢視。請在匯出檔以文字儲存大整數。','The whole number is too large to inspect exactly. Export large whole numbers as text.');if(cell!=null&&!['string','number','boolean'].includes(typeof cell)||typeof cell==='number'&&!Number.isFinite(cell)||String(cell??'').length>MAX_CELL)error('儲存格必須是簡單值且不超過20000字元。','Cells must be scalar values, within 20,000 characters.');}}
  return {headers,rows,format,identity};
 }
 function parseCSV(raw){
  const rows=[];let row=[],cell='',quoted=false,closed=false;
  const pushCell=()=>{row.push(cell);cell='';closed=false;if(row.length>MAX_COLUMNS)error('CSV超過64欄。','The CSV exceeds 64 columns.');};
  const pushRow=()=>{pushCell();rows.push(row);row=[];if(rows.length>MAX_ROWS+1)error('CSV超過2000筆資料列。','The CSV exceeds 2,000 data rows.');};
  for(let i=0;i<raw.length;i++){const ch=raw[i];if(quoted){if(ch==='"'){if(raw[i+1]==='"'){cell+='"';i++}else{quoted=false;closed=true}}else cell+=ch;}else if(ch===',')pushCell();else if(ch==='\r'||ch==='\n'){pushRow();if(ch==='\r'&&raw[i+1]==='\n')i++}else if(ch==='"'){if(cell||closed)error('CSV引號位置無效。','The CSV has a misplaced quote.');quoted=true;}else{if(closed)error('CSV關閉引號後只能接逗號或換行。','A closing CSV quote must be followed by a comma or newline.');cell+=ch;}if(cell.length>MAX_CELL)error('CSV儲存格超過20000字元。','A CSV cell exceeds 20,000 characters.');}
  if(quoted)error('CSV有未關閉的引號。','The CSV contains an unclosed quote.');if(cell||row.length||closed)pushRow();
  const headers=rows.shift()||[];return table(headers,rows,'CSV');
 }
 function parseJSON(raw,dataset){
  let data;try{data=JSON.parse(raw)}catch{error('JSON格式無法讀取，原檔未修改。','The JSON could not be parsed. The original file is unchanged.')}
  if(!data||Array.isArray(data)||data.version!==1)error('只支援列出的PawDays第1版匯出格式，不支援備份還原。','Only the listed PawDays version 1 export formats are supported. This is not backup restore.');
  let headers,objects,pet='',currency='';
  if(data.schema==='pawdays-document-inventory'){headers=['title','filename','category','date','mime_type','size_bytes','note','file_check','checked_at'];objects=data.documents;pet=data.pet;}
  else if(data.schema==='pawdays-record-review'){headers=['type','date','item','status','value','unit','amount_minor','currency','scheduled_time','actual_time','original_time','note','clinic','recorder','original_kind','original_status','food_type','food_brand'];objects=data.records;pet=data.pet;}
  else if(data.schema==='pawdays-metadata-review'){headers=['category','level','title','date','detail','note'];objects=data.items;pet=data.pet_name;}
  else if(data.schema==='pawdays-fund-scenario'){currency=data.currency;if(!['TWD','USD'].includes(currency))error('基金檔案幣別無法辨識。','The fund file currency is not recognised.');headers=dataset==='shares'?['share','weight','amount_minor']:['month','date','closing_minor','available_minor','gap_minor'];objects=dataset==='shares'?data.shares:data.projection;}
  else if(data.schema==='pawdays-share-text'){if(typeof data.text!=='string')error('文字稿缺少文字。','The text draft has no text.');headers=['line','text'];objects=data.text.split(/\r?\n/).map((text,i)=>({line:i+1,text}));}
  else error('不支援這個JSON格式；可選文件清冊、紀錄整理、完整度、基金情境或分享文字稿。','Unsupported JSON format. Choose a document inventory, record review, completeness review, fund scenario or share text draft.');
  if(!Array.isArray(objects)||objects.length>MAX_ROWS||objects.some(r=>!r||typeof r!=='object'||Array.isArray(r)))error('JSON缺少有效資料列，或超過2000筆。','The JSON has no valid row array, or exceeds 2,000 rows.');
  if(pet&&typeof pet!=='string')error('毛孩名稱欄位格式無效。','The pet-name field has an invalid format.');
  const currencies=new Set(objects.map(r=>r.currency).filter(Boolean));if(currencies.size===1)currency=[...currencies][0];if(currencies.size>1)currency='mixed';
  return table(headers,objects.map(r=>headers.map(h=>Object.hasOwn(r,h)?r[h]:'')),data.schema,{pet:pet||'',currency});
 }
 async function read(file,dataset){
  const extension=file?.name.toLowerCase().match(/\.(csv|json)$/)?.[1];if(file&&!extension)error('請選擇副檔名為CSV或JSON的文字匯出檔。','Choose a CSV or JSON filename for a text export.');
  if(!file||file.size<1||file.size>LIMIT)error('請選1位元組至1MB的UTF-8 CSV或支援JSON檔。','Choose a UTF-8 CSV or supported JSON file from 1 byte to 1 MB.');
  let raw;try{raw=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()).replace(/^\ufeff/,'')}catch{error('檔案不是有效UTF-8文字。請另選UTF-8匯出檔。','The file is not valid UTF-8 text. Choose a UTF-8 export.')}
  if(raw.includes('\u0000'))error('檔案含NUL字元，請另選文字匯出檔。','The file contains NUL characters. Choose a text export.');
  return extension==='json'?parseJSON(raw,dataset):parseCSV(raw);
 }
 const list=(u,key)=>value(u,key).split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
 function identity(t){const result={...t.identity};for(const [field,key] of [['pet','pet'],['currency','currency']]){const at=t.headers.indexOf(field);if(at>=0){const names=new Set(t.rows.map(r=>String(r[at]??'')).filter(Boolean));if(names.size===1)result[key]=[...names][0];else if(names.size>1)result[key]='mixed';}}return result;}
 function sameContext(a,b){for(const k of ['pet','currency'])if(a[k]==='mixed'||b[k]==='mixed'||a[k]&&b[k]&&a[k]!==b[k])error('兩份檔案的毛孩名稱或幣別不同／混合，不能自動比對。','The files have different or mixed pet names or currencies. Automatic comparison is unavailable.');}
 PawDaysWorkbench.register({id:'inspector',title:['匯出檔案檢視與比較','Export file inspector'],fields:()=>'<p>'+html(cv('檔案只在此瀏覽器讀取，不上傳、不寫回紀錄。JSON只讀已公布欄位：文件清冊、紀錄整理、完整度、基金情境及分享文字稿。CSV最多64欄／2000列／1MB。','Files stay in this browser. No upload or record writes. JSON reads published fields from document inventories, record reviews, completeness reviews, fund scenarios and share text drafts. CSV limits: 64 columns, 2,000 rows, 1 MB.'))+'</p>'+input('file-a','主要檔案（CSV／JSON）','Primary file (CSV/JSON)','','file','accept=".csv,.json,text/csv,application/json"')+input('file-b','比較檔案（可略過）','Comparison file (optional)','','file','accept=".csv,.json,text/csv,application/json"')+select('dataset','基金JSON的資料表','Table within fund JSON',[['projection','每月投影','Monthly projection'],['shares','權重分配','Weighted allocation']])+input('query','逐字搜尋資料列（含所有輸入欄位）','Literal row search (all input columns)','','search','maxlength="200"')+check('case','搜尋區分大小寫','Case-sensitive search')+textArea('columns','顯示／匯出欄位：每行一個表頭，留白顯示全部','Columns to show/export: one header per line, blank for all')+textArea('keys','比較鍵：每行一個表頭，兩檔皆須唯一且在顯示欄位內','Comparison keys: one header per line; unique in each file and included in shown columns'),
 async build(u){const file=k=>u.form.querySelector('[data-wb-input="'+k+'"]').files[0],fa=file('file-a'),fb=file('file-b'),dataset=value(u,'dataset'),a=await read(fa,dataset),b=fb?await read(fb,dataset):null;
  const ia=identity(a),ib=b?identity(b):null;if(b)sameContext(ia,ib);
  let columns=list(u,'columns');if(!columns.length)columns=a.headers.slice();if(new Set(columns).size!==columns.length||columns.some(k=>!a.headers.includes(k)||b&&!b.headers.includes(k)))bad('columns','欄位不可重複，且必須存在於所選檔案的表頭。','Columns must be unique headers present in the selected files.');
  const needle=value(u,'query'),sensitive=checked(u,'case'),matches=r=>!needle||r.some(v=>sensitive?String(v??'').includes(needle):String(v??'').toLocaleLowerCase().includes(needle.toLocaleLowerCase())),project=t=>t.rows.filter(matches).map(r=>columns.map(k=>r[t.headers.indexOf(k)])),ar=project(a),br=b?project(b):[],keys=list(u,'keys'),changes=[],summary=[];
  if(b){if(!keys.length||new Set(keys).size!==keys.length||keys.some(k=>!columns.includes(k)))bad('keys','請填不重複的比較鍵，並包含在顯示欄位內。','Enter unique comparison key headers, included in the shown columns.');
   const index=rows=>{const map=new Map();for(const row of rows){const values=keys.map(k=>row[columns.indexOf(k)]);if(values.some(v=>v==null||String(v)===''))bad('keys','比較鍵不可空白。','Comparison key values cannot be blank.');const key=JSON.stringify(values.map(String));if(map.has(key))bad('keys','比較鍵在檔案內不唯一；請增加欄位或移除重複候選。','The comparison key is not unique within a file. Add key columns or review repeated candidates.');map.set(key,row)}return map};
   const am=index(ar),bm=index(br);let added=0,removed=0,changed=0,unchanged=0;
   for(const [key,row] of am){const next=bm.get(key);if(!next){removed++;changes.push({kind:'removed',key:JSON.parse(key),before:row,after:null});continue;}const cells=columns.flatMap((column,i)=>String(row[i]??'')===String(next[i]??'')?[]:[{column,before:row[i],after:next[i]}]);if(cells.length){changed++;changes.push({kind:'changed',key:JSON.parse(key),cells})}else unchanged++}
   for(const [key,row] of bm)if(!am.has(key)){added++;changes.push({kind:'added',key:JSON.parse(key),before:null,after:row})}
   summary.push([cv('新增列','Added rows'),added],[cv('移除列','Removed rows'),removed],[cv('變更列','Changed rows'),changed],[cv('相同列','Unchanged rows'),unchanged]);
  }
  let riskCount=0;const risky=[];for(const [label,rows] of [[cv('主要','Primary'),ar],[cv('比較','Comparison'),br]])rows.forEach((r,n)=>r.forEach((v,i)=>{if(formula(v)){riskCount++;if(risky.length<200)risky.push([label,n+1,columns[i],v])}}));
  const sections=[[cv('檔案摘要','File overview'),[cv('項目','Item'),cv('內容','Value')],[[cv('主要格式','Primary format'),a.format],[cv('主要原列數','Primary total rows'),a.rows.length],[cv('主要符合列數','Primary matching rows'),ar.length],[cv('比較符合列數','Comparison matching rows'),br.length],[cv('已知毛孩名稱','Known pet name'),ia.pet||cv('未提供，無法確認身份','Not provided; identity cannot be confirmed')],[cv('已知幣別','Known currency'),ia.currency||cv('未提供','Not provided')],[cv('公式樣式儲存格總數','Total formula-like cells'),riskCount],...summary]],[cv('主要檔案預覽','Primary file preview'),columns,ar.slice(0,200)],[cv('公式樣式儲存格','Formula-like cells'),[cv('檔案','File'),cv('符合列序號','Matching row'),cv('欄位','Column'),cv('原文（不執行）','Literal text (never executed)')],risky]];
  if(b)sections.push([cv('差異內容','Differences'),[cv('變更','Change'),cv('鍵值','Key'),cv('內容','Details')],changes.slice(0,200).map(r=>[r.kind==='added'?cv('新增','Added'):r.kind==='removed'?cv('移除','Removed'):cv('變更','Changed'),JSON.stringify(r.key),JSON.stringify(r.cells||{before:r.before,after:r.after})])]);
  const report={schema:'pawdays-export-comparison',version:1,notice:'Local inspection only. Query applies to both files. Safe CSV protects formula-like strings; original files are unchanged. Pet names are labels, not verified identity.',columns,keys,query:needle,case_sensitive:sensitive,primary_rows:ar.length,comparison_rows:br.length,changes};
  return {note:cv('各表最多顯示前200項，CSV／JSON保留全部符合結果。搜尋套用至兩份檔案，隱藏欄位不輸出也不比對。名稱不是身份驗證；CSV中的公式樣式字串會加前導單引號以顯示文字。原檔未改變。','Each table shows up to 200 items; CSV/JSON keep all matching results. Search applies to both files. Hidden columns are neither exported nor compared. Names do not verify identity. Safe CSV prefixes formula-like strings with an apostrophe to keep them literal. Original files are unchanged.'),sections,files:{csv:{type:'text/csv;charset=utf-8',text:csv(columns,ar)},json:{type:'application/json;charset=utf-8',text:JSON.stringify(report,null,2)}}};
 }});
})();
