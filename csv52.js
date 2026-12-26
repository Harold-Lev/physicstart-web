'use strict';
(()=>{
function rows(text){
 if(text.length>524288)throw Error('Tệp quá lớn. Giới hạn 512 KiB.');
 text=text.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
 const first=text.split('\n')[0],sep=first.includes('\t')?'\t':first.includes(';')?';':',';
 const list=[];let row=[],cell='',quoted=false;
 for(let i=0;i<=text.length;i++){
   const ch=i===text.length?'\n':text[i];
   if(ch==='"'){
     if(quoted&&text[i+1]==='"'){cell+='"';i++}
     else if(!quoted&&cell)throw Error('Dấu ngoặc kép sai vị trí.');
     else quoted=!quoted;
   }else if(!quoted&&(ch===sep||ch==='\n')){
     row.push(cell.trim());cell='';
     if(row.length>40)throw Error('Quá nhiều cột.');
     if(ch==='\n'){if(row.some(Boolean))list.push(row);row=[]}
   }else cell+=ch;
 }
 if(quoted)throw Error('Thiếu dấu ngoặc kép cuối ô.');
 return list;
}
function points(text){
 const r=rows(text);if(/^(x|t|thời gian)(\s|$)/i.test(r[0]?.[0]))r.shift();
 if(!r.length||r.length>1000)throw Error('Cần từ 1 đến 1.000 dòng dữ liệu.');
 return r.map((a,i)=>{
   if(a.length!==2||a.some(s=>!s||!Number.isFinite(Number(s.replace(',','.')))))throw Error('Kiểm tra cặp số ở hàng '+(i+1)+'.');
   return a.map(s=>Number(s.replace(',','.')));
 });
}
function output(table){
 return '\uFEFF'+table.map(row=>row.map(v=>{
   let s=String(v??'');if(typeof v==='string'&&/^\s*[=+@-]/.test(s)&&!Number.isFinite(Number(s)))s="'"+s;
   return '"'+s.replace(/"/g,'""')+'"';
 }).join(',')).join('\r\n');
}
async function read(file){
 if(!file||file.size>524288)throw Error('Chọn tệp CSV UTF-8 tối đa 512 KiB.');
 try{return new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer())}catch{throw Error('Hãy lưu tệp dưới dạng UTF-8.')}
}
const api={rows,points,output,read};if(typeof module!=='undefined')module.exports=api;else window.CSV52=api;
})();
