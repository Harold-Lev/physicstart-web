'use strict';
// Restricted arithmetic grammar. Each node is a numeric closure, never JavaScript source.
(()=>{
const fail=msg=>{throw Error(msg)};
function finite(n){return Number.isFinite(n)?n:fail('Giá trị vượt giới hạn hoặc ngoài miền số thực.')}
function parse(text,mode='RAD',ans=0,variable=false){
 let s=text.trim().toLowerCase().replace(/[×·]/g,'*').replace(/÷/g,'/').replace(/[−–]/g,'-')
   .replace(/²/g,'^2').replace(/³/g,'^3').replace(/π/g,'pi').replace(/√/g,'sqrt').replace(/,/g,'.');
 if(!s||s.length>220)fail('Nhập biểu thức từ 1 đến 200 ký tự.');
 const tokens=[],re=/^(?:\s+|(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?|log10|[a-z]+|[°+\-*/^!%();|])/;
 let pos=0;
 while(pos<s.length){
   const result=s.slice(pos).match(re);if(!result)fail('Ký tự không hợp lệ ở vị trí '+(pos+1)+'.');
   pos+=result[0].length;if(result[0].trim())tokens.push(result[0]);
 }
 if(tokens.length>112)fail('Biểu thức quá phức tạp. Hãy chia nhỏ phép tính.');
 const angle=mode==='DEG'?Math.PI/180:1;
 const clean=x=>Math.abs(x)<1e-15?0:x;
 const funcs={
   sin:x=>Math.abs(x*angle)>1?clean(Math.sin(x*angle)):Math.sin(x*angle),cos:x=>clean(Math.cos(x*angle)),
   tan:x=>Math.abs(Math.cos(x*angle))<1e-14?fail('Tan không xác định tại góc này.'):Math.tan(x*angle),
   asin:x=>Math.asin(x)/angle,acos:x=>Math.acos(x)/angle,atan:x=>Math.atan(x)/angle,
   ln:x=>x>0?Math.log(x):fail('Logarit cần số dương.'),
   log:x=>x>0?Math.log10(x):fail('Logarit cần số dương.'),
   exp:Math.exp,abs:Math.abs,cbrt:Math.cbrt,sqrt:x=>x>=0?Math.sqrt(x):fail('Không thể lấy căn bậc hai của số âm trong tập số thực.'),
   inv:x=>x===0?fail('Không thể chia cho 0.'):1/x
 };
 funcs.arcsin=funcs.asin;funcs.arccos=funcs.acos;funcs.arctan=funcs.atan;funcs.log10=funcs.log;
 const constants={pi:Math.PI,e:Math.E,ans};
 const operations={'+':(a,b)=>a+b,'-':(a,b)=>a-b,'*':(a,b)=>a*b,'/':(a,b)=>b===0?fail('Không thể chia cho 0.'):a/b,
 '^':(a,b)=>a===0&&b<=0?fail('Lũy thừa này không xác định.'):Math.pow(a,b)};
 const postfix={'%':n=>n/100,'°':n=>mode==='DEG'?n:n*Math.PI/180,'!':n=>{
   if(!Number.isInteger(n)||n<0||n>170)fail('Giai thừa nhận số nguyên từ 0 đến 170.');
   let y=1;for(let k=2;k<=n;k++)y*=k;return y;
 }};
 let i=0,depth=0;
 function expect(t){if(tokens[i++]!==t)fail(t===')'?'Thiếu dấu đóng ngoặc.':'Thiếu dấu '+t+'.')}
 function expr(min=0,bar=false){
   if(++depth>28)fail('Quá nhiều lớp ngoặc hoặc lũy thừa.');
   const t=tokens[i++];let left;
   if(t==='+'||t==='-'){
     const f=expr(25,bar);left=t==='-'?x=>-f(x):f;
   }else if(t==='('||t==='|'){
     left=expr(0,t==='|');expect(t==='('?')':'|');
     if(t==='|'){const f=left;left=x=>Math.abs(f(x))}
   }else if(t&&/^[\d.]/.test(t)){const n=finite(Number(t));left=()=>n}
   else if(t==='x'||t==='t'){if(!variable)fail('Biến x và t dành cho đồ thị.');left=x=>x}
   else if(Object.hasOwnProperty.call(constants,t)){left=()=>constants[t]}
   else if(t==='root'||Object.hasOwnProperty.call(funcs,t)){
     expect('(');const a=expr();
     if(t==='root'){
       expect(';');const b=expr();
       left=x=>{
         const n=a(x),v=b(x);
         if(!Number.isInteger(n)||n<1||n>999)fail('Bậc căn phải là số nguyên từ 1 đến 999.');
         if(v<0&&n%2===0)fail('Không có căn bậc chẵn của số âm trong tập số thực.');
         return finite(Math.sign(v)*Math.pow(Math.abs(v),1/n));
       };
     }else{const fn=funcs[t];left=x=>finite(fn(a(x)))}
     expect(')');
   }else fail('Thiếu toán hạng hoặc tên hàm chưa hợp lệ.');
   while(i<tokens.length){
     let op=tokens[i];const a=left;
     if(op===')'||op===';'||bar&&op==='|')break;
     if(postfix[op]){
       const fn=postfix[op];i++;left=x=>finite(fn(a(x)));continue;
     }
     const implicit=!operations[op];
     if(implicit&&/^[\d.]/.test(op)&&/^[\d.]/.test(tokens[i-1]))fail('Hai số cần có phép tính ở giữa.');
     if(implicit)op='*';
     const priority=op==='^'?30:op==='*'||op==='/'?20:10;
     if(priority<min)break;
     if(!implicit)i++;
     const b=expr(priority+(op==='^'?0:1),bar),fn=operations[op];
     left=x=>finite(fn(a(x),b(x)));
   }
   depth--;return left;
 }
 const compiled=expr();
 if(i!==tokens.length)fail('Kiểm tra dấu ngoặc hoặc dấu phân cách.');
 return x=>finite(compiled(x));
}
function fmt(n,digits=12){return Number.isFinite(n)?String(Number(n.toPrecision(digits))):'—'}
function fraction(x){
 if(!Number.isFinite(x)||Math.abs(x)>1e10||x!==0&&Math.abs(x)<1e-6)return null;
 let v=Math.abs(x),p=0,q=1,r=1,s=0;
 for(let i=0;i<30;i++){
   const a=Math.floor(v),num=a*r+p,den=a*s+q;
   if(den>1e6||!Number.isSafeInteger(num))break;
   if(Math.abs(num/den-Math.abs(x))<1e-13*Math.max(1,Math.abs(x)))return (x<0?'-':'')+num+(den>1?'/'+den:'');
   [p,q,r,s]=[r,s,num,den];v=1/(v-a);
 }return null;
}
const api={parse,fmt,fraction};if(typeof module!=='undefined')module.exports=api;else window.M52=api;
})();
