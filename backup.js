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
