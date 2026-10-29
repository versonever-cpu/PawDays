/* PawDays vet-pack portable export (PD-16-06).
   Uses the preview text already assembled for the vet pack.
   PDF is the browser print dialog plus a print stylesheet. CSV is UTF-8 with BOM. */
(function(global){
 'use strict';
 const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function csvCell(value){
  let text=String(value??'');
  if(/^[=+\-@]/.test(text))text="'"+text;
  return '"'+text.replace(/"/g,'""')+'"';
 }
 function buildCsv(text){
  const lines=String(text??'').replace(/\r\n/g,'\n').replace(/\r/g,'\n').split('\n');
  let section='看診準備包';
  const rows=[['段落','內容']];
  for(const line of lines){
   const heading=/^【([^】]{1,80})】$/.exec(line);
   if(heading)section=heading[1];
   rows.push([section,line]);
  }
  return '\uFEFF'+rows.map(columns=>columns.map(csvCell).join(',')).join('\r\n')+'\r\n';
 }
 function buildPrintHtml(text, title, generatedAt){
  const heading=title||'看診準備包';
  return '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(heading)+'</title><style>'+
   'html,body{height:auto;overflow:visible}body{font-family:"PingFang TC","Noto Sans TC","Heiti TC",sans-serif;color:#173326;background:#fff;margin:24px;line-height:1.7}'+
   'h1{font-size:22px;line-height:1.4}pre{font:inherit;white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;max-height:none;overflow:visible}'+
   'small{color:#42594b}@page{size:A4;margin:16mm}@media print{body{margin:0}h1,pre{page-break-inside:auto}}'+
   '</style></head><body><h1>'+esc(heading)+'</h1><small>由飼主紀錄整理，給獸醫參考 · '+esc(generatedAt||'')+'。文字全文如下，沒有截斷，也沒有上傳。</small><pre>'+esc(text)+'</pre></body></html>';
 }
 function buttonsHtml(){
  return '<div class="vet-export"><p class="smallprint">獸醫可帶走的 PDF／CSV，內容與上方預覽相同。LINE 與系統分享仍可使用，取消分享不代表已送達。</p><div class="two-buttons"><button type="button" class="button" data-action="exportVetPdf">列印／存成 PDF</button><button type="button" class="button secondary" data-action="exportVetCsv">匯出 CSV</button></div><div data-vet-export-result></div></div>';
 }
 function resultBox(sheet){
  const box=sheet?.querySelector('[data-vet-export-result]');
  if(!box)throw Error('請重新開啟看診準備包');
  return box;
 }
 function clear(sheet){
  if(!sheet)return;
  if(sheet._vetCsvUrl){URL.revokeObjectURL(sheet._vetCsvUrl);sheet._vetCsvUrl=null}
  sheet._vetPrintHtml='';
  sheet.querySelector('[data-vet-export-result]')?.replaceChildren();
  sheet.querySelector('[data-vet-print-frame]')?.remove();
 }
 function revealCsv(sheet, text, options){
  if(!String(text||'').trim())throw Error('請保留至少一段要輸出的內容');
  clear(sheet);
  const csv=buildCsv(text);
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  sheet._vetCsvUrl=url;
  const name='PawDays_看診包_'+(options?.date||'export')+'.csv';
  resultBox(sheet).innerHTML='<p class="smallprint">CSV 為 UTF-8（含 BOM），方便試算表開啟繁中。檔案只在這台裝置，沒有上傳。若沒有自動存檔，請再點下面的連結。</p><a class="button wide backup-save-link" data-vet-csv download="'+esc(name)+'" href="'+url+'">下載看診包 CSV</a>';
  try{resultBox(sheet).querySelector('[data-vet-csv]')?.click()}catch{}
 }
 function revealPdf(sheet, text, options){
  if(!String(text||'').trim())throw Error('請保留至少一段要輸出的內容');
  clear(sheet);
  const html=buildPrintHtml(text, options?.title||'看診準備包', options?.generatedAt||'');
  sheet._vetPrintHtml=html;
  const frame=document.createElement('iframe');
  frame.dataset.vetPrintFrame='';
  frame.title='看診包列印';
  frame.setAttribute('aria-hidden','true');
  frame.style.cssText='position:fixed;width:1px;height:1px;opacity:0;border:0;pointer-events:none';
  sheet.append(frame);
  const doc=frame.contentDocument;
  doc.open();doc.write(html);doc.close();
  if(!options?.suppressPrint){
   const printFrame=()=>{try{frame.contentWindow?.focus();frame.contentWindow?.print()}catch{}};
   if(doc.readyState==='complete')printFrame();
   else frame.onload=printFrame;
  }
  resultBox(sheet).innerHTML='<p class="smallprint">已準備列印。請在對話框選「儲存為 PDF」或印出。這不代表手機已經存好檔案。若沒有出現對話框，請再按一次。</p><button type="button" class="button outline wide" data-action="exportVetPdf">再次開啟列印</button>';
 }
 global.PawDaysVisitPack={buttonsHtml,revealCsv,revealPdf,clear,buildCsv,buildPrintHtml};
})(globalThis);
