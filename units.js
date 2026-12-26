'use strict';
K.modules.units=async root=>{
 const {el,group,btn,field,input,select,more}=K,{data,convert}=U52,{fmt}=M52;
 const pref=await K.prefs('units',{g:6,a:'km/h',b:'m/s'}),p=pref.get();
 const g=select('Đại lượng',data.map(x=>x.title),p.g),a=select('Từ',{}),b=select('Sang',{}),v=input('Giá trị',K.recall('value52','72')),out=el('output','result52');
 const search=input('Tìm tên hoặc ký hiệu đơn vị'),hits=el('div','klist'),history=el('div','klist'),steps=el('p','steps52'),equiv=el('div','klist');
 let recent=K.recall('unitsHistory',[]),y,line,timer;
 const curr=()=>data[g.value];
 function remember(){
   if(!line)return;
   const r={g:g.value,a:a.value,b:b.value,v:v.value,line};
   recent=[r,...recent.filter(t=>t.line!==line)].slice(0,30);K.store('unitsHistory',recent);show();
 }
 function show(){history.replaceChildren(...recent.map(r=>btn(r.line,()=>{g.value=r.g;v.value=r.v;fill(r.a,r.b);update()})))}
 function fill(x,z){
   const units=curr().units;
   for(let e of [a,b]){e.replaceChildren();for(let k of Object.keys(units))e.add(new Option(k+' · '+units[k][1],k))}
   a.value=units[x]?x:curr().si;b.value=units[z]?z:Object.keys(units).find(k=>k!==a.value);
 }
 function update(save=true){
   clearTimeout(timer);equiv.replaceChildren();steps.textContent='';line='';y=null;
   const u=curr(),x=a.value,z=b.value,A=u.units[x],B=u.units[z];
   if(save){pref.set({g:+g.value,a:x,b:z});K.store('value52',v.value)}
   try{
     y=convert(u,x,z,v.value);const base=convert(u,x,u.si,v.value);
     out.textContent=fmt(y)+' '+z;out.classList.remove('bad');line=v.value+' '+x+' = '+out.textContent;
     let detail=v.value+' '+x+'\n= '+v.value+' × '+(A[3]||fmt(A[0]))+(A[2]?' + '+fmt(A[2]):'')+' ('+u.si+')\n= '+fmt(base)+' '+u.si;
     if(z!==u.si)detail+='\n= ('+fmt(base)+(B[2]?' − '+fmt(B[2]):'')+') / ('+(B[3]||fmt(B[0]))+') '+z+'\n= '+out.textContent;
     if(u.si==='m²'||u.si==='m³')detail+='\n'+(u.si==='m²'?'Diện tích là tích hai chiều dài, nên hệ số độ dài được bình phương.':'Thể tích là tích ba chiều dài, nên hệ số độ dài được lập phương.');
     if(u.si==='ΔK')detail+='\nĐổi độ chênh chỉ nhân hệ số vì mốc nhiệt độ triệt tiêu khi lấy hiệu.';
     steps.textContent=detail;
     for(let k in u.units)equiv.append(el('p','',fmt(convert(u,x,k,v.value))+' '+k));
     if(save)timer=setTimeout(remember,850);
   }catch(e){out.textContent=e.message;out.classList.add('bad')}
 }
 const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/đ/g,'d').replace(/μ/g,'µ').replace(/²/g,'2').replace(/³/g,'3');
 search.oninput=()=>{
   hits.replaceChildren();if(!search.value.trim())return;
   data.forEach((u,i)=>{for(const [k,r] of Object.entries(u.units))if(norm(k+' '+r[1]+' '+u.title).includes(norm(search.value)))hits.append(btn(k+' · '+r[1]+' · '+u.title,()=>{g.value=i;fill(k,k===u.si?null:u.si);search.value='';hits.replaceChildren();update()}))});
 };
 g.onchange=()=>{fill();update()};v.oninput=a.onchange=b.onchange=()=>update();
 const actions=group(btn('Về SI',()=>{b.value=curr().si;update()}),btn('Sao chép',()=>line&&K.copy(out.textContent)),btn('Ghi chú',()=>line&&K.note(line)));
 if(K.names.calc)actions.append(btn('Sang máy tính',()=>line&&K.open('calc',{value:y})));
 root.append(el('h2','','Chuyển đổi đơn vị'),group(search),hits,group(field('Đại lượng',g),field('Giá trị',v)),group(field('Từ',a),btn('⇄ Đảo chiều',()=>{
   if(y!==null)v.value=fmt(y,15);const t=b.value;b.value=a.value;a.value=t;update();
 }),field('Sang',b)),out,actions,more('Xem cách đổi',steps),more('Các đơn vị tương đương',equiv),more('Lịch sử chuyển đổi',history,btn('Xóa lịch sử',()=>{clearTimeout(timer);recent=[];K.store('unitsHistory',recent);show()})));
 fill(p.a,p.b);update(false);show();
};
