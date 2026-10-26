/* PawDays backup archive helper. No external network requests. */
(function(){
'use strict';
function crc32(bytes){
 let c=0xffffffff;
 for(const byte of bytes){c^=byte;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0)}
 return (c^0xffffffff)>>>0;
}
function zip(entries){
 if(entries.length>65535)throw Error('單次備份檔案數量過多');
 const encoder=new TextEncoder(),body=[],central=[];
 let offset=0,centralSize=0;
 for(const entry of entries){
  const name=encoder.encode(entry.name),data=entry.data;
  if(!(data instanceof Uint8Array)||name.length>65535||data.length>0xffffffff)throw Error('備份檔案格式不正確');
  const crc=crc32(data),local=new Uint8Array(30+name.length),view=new DataView(local.buffer);
  view.setUint32(0,0x04034b50,true);view.setUint16(4,20,true);view.setUint16(6,0x0800,true);
  view.setUint16(10,0,true);view.setUint16(12,0x21,true);
  view.setUint32(14,crc,true);view.setUint32(18,data.length,true);view.setUint32(22,data.length,true);
  view.setUint16(26,name.length,true);local.set(name,30);
  const header=new Uint8Array(46+name.length),h=new DataView(header.buffer);
  h.setUint32(0,0x02014b50,true);h.setUint16(4,20,true);h.setUint16(6,20,true);
  h.setUint16(8,0x0800,true);h.setUint16(12,0,true);h.setUint16(14,0x21,true);
  h.setUint32(16,crc,true);h.setUint32(20,data.length,true);h.setUint32(24,data.length,true);
  h.setUint16(28,name.length,true);h.setUint32(42,offset,true);header.set(name,46);
  body.push(local,data);central.push(header);
  offset+=local.length+data.length;centralSize+=header.length;
 }
 const end=new Uint8Array(22),d=new DataView(end.buffer);
 d.setUint32(0,0x06054b50,true);d.setUint16(8,entries.length,true);d.setUint16(10,entries.length,true);
 d.setUint32(12,centralSize,true);d.setUint32(16,offset,true);
 return new Blob([...body,...central,end],{type:'application/zip'});
}
function download(blob,filename){
 const url=URL.createObjectURL(blob),link=document.createElement('a');
 link.href=url;link.download=filename;document.body.append(link);link.click();link.remove();
 setTimeout(()=>URL.revokeObjectURL(url),60000);
}
window.PawDaysBackup=Object.freeze({zip,download});
})();
