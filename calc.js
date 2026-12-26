'use strict';
K.modules.calc=async root=>{
 const {el,group,btn,field,input,select,more,link,store,recall,toast}=K;
 const {fmt,parse,fraction}=M52;
 const constants=[
 ['Gia tốc trọng trường gần đúng thường dùng','g','9.8','m/s²'],['Gia tốc trọng trường gần đúng thường dùng','g','10','m/s²'],
 ['Gia tốc trọng trường tiêu chuẩn','g₀','9.80665','m/s²'],['Tốc độ ánh sáng trong chân không','c','299792458','m/s'],
 ['Hằng số hấp dẫn','G','6.67430e-11','m³/(kg·s²)'],['Điện tích nguyên tố','e','1.602176634e-19','C'],
 ['Hằng số Planck','h','6.62607015e-34','J·s'],['Hằng số Avogadro','Nₐ','6.02214076e23','mol⁻¹'],
 ['Hằng số Boltzmann','k','1.380649e-23','J/K'],['Khối lượng electron','mₑ','9.1093837139e-31','kg'],
 ['Khối lượng proton','mₚ','1.67262192595e-27','kg']];
 const pref=await K.prefs('calc',{mode:'DEG',digits:12}),o=pref.get();
 const s=recall('calc',{text:'',ans:0,m:0,history:[]});
 const mode=select('Đơn vị góc',{DEG:'DEG',RAD:'RAD'},o.mode),digits=input('Chữ số có nghĩa',o.digits,'number');
 digits.min=1;digits.max=15;
 const text=input('Nhập biểu thức',s.text),out=el('output','result52'),mem=el('small'),keys=el('div','keys52'),history=el('div','klist');
 out.setAttribute('aria-live','polite');text.autocomplete='off';text.spellcheck=false;
 let frac=false;
 function save(){s.text=text.value;store('calc',s);mem.textContent='M = '+fmt(s.m)+'   ·   ANS = '+fmt(s.ans)}
 function result(){
   const val=fmt(s.ans,Math.max(1,Math.min(15,Math.floor(+digits.value||12))));
   out.textContent=frac?fraction(s.ans)||val:val;
   out.classList.remove('bad');
 }
 function insert(v,offset=0){
   if(text.value.length-text.selectionEnd+text.selectionStart+v.length>200)return toast('Tối đa 200 ký tự.');
   text.setRangeText(v,text.selectionStart,text.selectionEnd,'end');
   const p=text.selectionStart-offset;text.setSelectionRange(p,p);text.focus();save();
 }
 function recent(){
   history.replaceChildren(...s.history.map(([q,a,m])=>btn(q+' = '+fmt(a)+' · '+m,()=>{mode.value=m;text.value=q;s.ans=a;save();result()})));
 }
 function compute(){
   try{
     s.ans=parse(text.value,mode.value,s.ans)();s.history.unshift([text.value,s.ans,mode.value]);s.history.length=Math.min(s.history.length,30);
     frac=false;result();save();recent();return true;
   }catch(e){out.textContent=e.message;out.classList.add('bad');return false}
 }
 function key(k){
   if(k==='=')return compute();
   if(k==='AC'){text.value='';save();out.textContent='0';return}
   if(k==='⌫'){if(text.selectionStart===text.selectionEnd)text.selectionStart=Math.max(0,text.selectionStart-1);return insert('')}
   if(k==='MC'){s.m=0;return save()}
   if(k==='MR')return insert('('+s.m+')');
   if(k==='M+'||k==='M−'){
     if(text.value.trim()&&!compute())return;
     const m=s.m+(k==='M+'?s.ans:-s.ans);if(!Number.isFinite(m))return toast('Vượt giới hạn bộ nhớ.');
     s.m=m;return save();
   }
   const f={'√':'sqrt','∛':'cbrt','ⁿ√':'root','1/x':'inv','|x|':'abs'}[k]||k;
   if(f==='root')return insert('root(;)',2);
   if(/^[a-z]+$/.test(f)&&f!=='e')return insert(f+'()',1);
   insert(k);
 }
 for(const k of ['MC','MR','M+','M−','⌫','AC','sin','cos','tan','asin','acos','atan','ln','log','exp','√','∛','ⁿ√','(',')','^','²','³','1/x','7','8','9','÷','π','e','4','5','6','×','!','%','1','2','3','−','|x|','°','0','.','ANS','+','×10^','=']){
   keys.append(btn(k,()=>key(k),k==='='?'primary':''));
 }
 text.oninput=save;text.onkeydown=e=>{if(e.key==='Enter'||e.key==='='){e.preventDefault();compute()}};
 mode.onchange=digits.onchange=()=>{digits.value=Math.floor(Math.min(15,Math.max(1,+digits.value||12)));pref.set({mode:mode.value,digits:+digits.value});result()};
 const constantsBox=more('Hằng số Vật lý',el('p','fine','Chọn một dòng để chèn giá trị số. So sánh đơn vị trước khi tính.'),
  ...constants.map(([name,symbol,v,u])=>btn(name+' · '+symbol+' = '+v+' '+u,()=>insert('('+v+')'))),
  link('Nguồn số liệu · NIST, CODATA 2022','https://physics.nist.gov/cuu/Constants/Table/allascii.txt'));
 const actions=group(btn('Phân số ⇄ Thập phân',()=>{frac=!frac;if(frac&&!fraction(s.ans))toast('Chưa tìm được phân số đơn giản.');result()}),
   btn('Chép biểu thức',()=>K.copy(text.value)),btn('Chép kết quả',()=>K.copy(out.textContent)),
   btn('Ghi chú',()=>compute()&&K.note(text.value+' = '+out.textContent+' ('+mode.value+')')));
 if(K.names.pad)actions.append(btn('Sang nháp',()=>text.value.trim()&&compute()&&K.open('pad',{text:out.textContent})));
 if(K.names.graph)actions.append(btn('Vẽ đồ thị',()=>K.open('graph',{expr:text.value.replace(/ans/ig,'('+s.ans+')'),mode:mode.value})));
 root.append(el('h2','','Máy tính khoa học'),group(field('Góc',mode),field('Chữ số có nghĩa',digits),mem),text,out,keys,actions,
 constantsBox,more('Lịch sử trên thẻ này',history,btn('Xóa lịch sử',()=>{s.history=[];save();recent()})),
 more('Cách nhập',el('p','','Ví dụ 2,5×10^3 và root(3;27). Dùng / cho phân số. 12% bằng 0,12. Phím e là số Euler. Chọn điện tích nguyên tố trong kho hằng số. ANS là kết quả lần trước.')));
 recent();result();save();
 return {receive:({value})=>{text.value=String(value);compute()}};
};
