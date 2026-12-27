'use strict';
(()=>{
const math=typeof module!=='undefined'?require('./math52.js'):M52;
const {fmt,parse}=math;
function curve(c,mode){
 const f=parse(c.expr.replace(/^\s*[ysv]\s*=\s*/i,''),mode,0,true);
 const lo=c.lo===''?-Infinity:decimal(c.lo),hi=c.hi===''?Infinity:decimal(c.hi);
 if(lo>=hi)throw Error('Miền xác định cần cận dưới nhỏ hơn cận trên.');
 return x=>{if(x<lo||x>hi)return NaN;try{return f(x)}catch{return NaN}};
}
function decimal(x){
 const n=Number(String(x).replace(',','.'));
 if(!String(x).trim()||!isFinite(n)||Math.abs(n)>1e12)throw Error('Kiểm tra giá trị số, tối đa 10¹².');
 return n;
}
function regression(p){
 if(p.length<2)return null;
 const n=p.length,m=p.reduce((a,[x])=>a+x/n,0),l=p.reduce((a,[,y])=>a+y/n,0);
 let xx=0,xy=0,yy=0;
 for(let [x,y] of p){xx+=(x-m)**2;xy+=(x-m)*(y-l);yy+=(y-l)**2}
 if(!xx||!isFinite(xx+yy))return null;
 const a=xy/xx,b=l-a*m;return {a,b,r:yy?Math.min(1,xy/xx*xy/yy):null};
}
// Check intermediate samples to break lines at poles and invalid intervals.
function segment(f,x,y,u,v,tol){
 if(!Number.isFinite(y)||!Number.isFinite(v))return false;
 const mid=f((x+u)/2);
 if(!isFinite(mid)||Math.abs(mid-(y+v)/2)>tol)return false;
 return true;
}
function slope(p,q){
 const dx=q[0]-p[0],dy=q[1]-p[1];return {dx,dy,m:dx?dy/dx:null};
}
function tangent(f,x){
 const h=Math.max(1,Math.abs(x))*1e-5,y=f(x),l=(y-f(x-h))/h,r=(f(x+h)-y)/h;
 if(!isFinite(l+r)||Math.abs(l-r)>1e-3*(1+Math.abs(l+r)))return null;
 return (l+r)/2;
}
function analysis(f,a,b,other=null){
 if(!(b>a&&b-a>=1e-8))throw Error('Cần cận dưới nhỏ hơn cận trên.');
 const n=2400,dx=(b-a)/n,roots=[],start=Date.now();
 const eq=other?x=>f(x)-other(x):f;
 let integral=0,area=0,valid=true,prev=eq(a),y=f(a),prev2=NaN,zeroes=0;
 function add(x){if(roots.length<30&&(!roots.length||Math.abs(roots[roots.length-1]-x)>dx*.1))roots.push(x)}
 if(prev===0)add(a);
 for(let i=1;i<=n;i++){
   if(!(i%64)&&Date.now()-start>350)throw Error('Tính quá lâu. Hãy rút ngắn biểu thức.');
   const x=a+dx*i,v=f(x),q=eq(x);
   if(!segment(f,x-dx,y,x,v,Math.max(.01,.08*Math.max(Math.abs(v),Math.abs(y)))))valid=false;
   if(valid){integral+=(v+y)*dx/2;area+=(Math.abs(v)+Math.abs(y))*dx/2}
   if(isFinite(q)&&isFinite(prev)){
     if(q===0){add(x);zeroes++}
     else if(q*prev<0){
       let left=x-dx,right=x;
       for(let j=0;j<50;j++){const mid=(left+right)/2;if(eq(mid)*prev>0)left=mid;else right=mid}
       if(Math.abs(eq(right))<1e-7)add(right);
     }else if(Math.abs(prev)<Math.min(Math.abs(q),Math.abs(prev2))){
       let l=x-2*dx,r=x;
       for(let j=0;j<36;j++){
         const u=(2*l+r)/3,w=(l+2*r)/3;
         if(Math.abs(eq(u))<Math.abs(eq(w)))r=w;else l=u;
       }
       if(Math.abs(eq((l+r)/2))<1e-10)add((l+r)/2);
     }
   }
   prev2=prev;prev=q;y=v;
 }
 return {roots,integral,area,valid:valid&&isFinite(area),flat:zeroes===n};
}
if(typeof module!=='undefined'){module.exports={analysis,curve,tangent,slope,segment,regression};return}
const colors=['#2475c0','#df5245','#198862','#a26acd','#e28d11','#1d9da5'];
const newCurve=(expr='',i=0)=>({expr,lo:'',hi:'',color:colors[i],visible:true});
const blank=()=>({curves:[newCurve('x²')],rows:[],mode:'func',angle:'RAD',grid:true,line:false,fit:false,
 xr:'x',yr:'y',limits:[-6,6,-3,12],pins:[],range:['-2','2'],target:0,second:1});
function painter(canvas,d,report){
 const w=960,h=560,ctx=canvas.getContext('2d');
 canvas.width=w;canvas.height=h;
 const dark=document.documentElement.dataset.theme==='dark',ink=dark?'#e7eaf1':'#293343';
 ctx.fillStyle=dark?'#141f31':'#fffefa';ctx.fillRect(0,0,w,h);
 const [a,b,c,e]=d.limits,sx=w/(b-a),sy=h/(e-c),X=x=>(x-a)*sx,Y=y=>(e-y)*sy;
 const ln=(x,y,u,v,col,width=2)=>{
   ctx.strokeStyle=col;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();
 };
 function dot(x,y,col,size=6){ctx.beginPath();ctx.arc(X(x),Y(y),size,0,7);ctx.fillStyle=col;ctx.fill()}
 function label(s,x,y){ctx.font=(canvas.clientWidth&&canvas.clientWidth<490?'30':'20')+'px sans-serif';ctx.fillStyle=ink;ctx.fillText(s,x,y)}
 for(let i=0;i<2;i++){
   const l=i?c:a,r=i?e:b,raw=(r-l)/(i?7:10),unit=10**Math.floor(Math.log10(raw)),step=[1,2,5,10].find(n=>n*unit>=raw)*unit;
   for(let j=0;j<24;j++){
     const t=(Math.ceil(l/step)+j)*step;if(t>=r)break;
     const col=getComputedStyle(document.documentElement).getPropertyValue('--graph57').trim()||(dark?'#35485d':'#dbe1e4');
     if(d.grid)i?ln(0,Y(t),w,Y(t),col,1):ln(X(t),0,X(t),h,col,1);
     if(t)label(fmt(t,4),i?7:X(t)+3,i?Y(t)-4:h-8);
   }
 }
 ln(X(0),0,X(0),h,ink);ln(0,Y(0),w,Y(0),ink);label(d.xr,w-145,30);label(d.yr,12,28);
 const deadline=Date.now()+180;
 if(d.mode==='func'){
   d.curves.forEach((item,index)=>{
     if(!item.visible||!item.expr.trim())return;
     let f;try{f=curve(item,d.angle)}catch(err){report?.('Hàm '+(index+1)+' · '+err.message);return}
     const color=item.color;let x=a,y=f(x);
     ctx.strokeStyle=color;ctx.lineWidth=3;ctx.beginPath();
     for(let i=1;i<=w;i++){
       if(i%64===0&&Date.now()>deadline){report?.('Vượt thời gian vẽ, hãy giảm số hàm.');break}
       const u=a+i/sx,v=f(u);
       if(segment(f,x,y,u,v,8/sy)){
         if(d.shade&&index===d.target&&u>=d.shade[0]&&u<=d.shade[1]){
           ctx.fillStyle=color+'46';ctx.fillRect(i-1,Y(0),1,Y(v)-Y(0));
         }
         ctx.moveTo(i-1,Y(y));ctx.lineTo(i,Y(v));
       }
       x=u;y=v;
     }
     ctx.stroke();
     if(d.tan!=null&&index===d.target){
       const m=tangent(f,d.tan),y=f(d.tan);
       if(m!=null){ctx.setLineDash([10,6]);ln(0,Y(y+m*(a-d.tan)),w,Y(y+m*(b-d.tan)),ink);ctx.setLineDash([]);dot(d.tan,y,ink)}
     }
   });
 }else{
   d.rows.forEach(([x,y],i)=>{
     if(d.line&&i)ln(X(d.rows[i-1][0]),Y(d.rows[i-1][1]),X(x),Y(y),colors[0]);
     dot(x,y,colors[0]);
   });
   const r=regression(d.rows);
   if(d.fit&&r)ln(0,Y(r.a*a+r.b),w,Y(r.a*b+r.b),colors[1],3);
 }
 if(d.pins.length===2){const [[x,y],[u,v]]=d.pins;ln(X(x),Y(y),X(u),Y(v),colors[2])}
 d.pins.forEach(([x,y])=>dot(x,y,colors[2],9));
}
K.previewGraph=painter;
K.modules.graph=async root=>{
 const {btn,el,input,field,select,group,more,toast}=K;
 let receive;
 const pref=await K.prefs('graph',{angle:'RAD',grid:true});
 const lib=K.library('graph',root,()=>({...blank(),...pref.get()}),(host,d,dirty)=>{
   const canvas=el('canvas','graphpaper'),coord=el('output'),info=el('p','bad'),pins=el('p'),res=el('p','steps52'),reg=el('p'),panel=el('div'),table=el('div','klist'),func=el('div');
   const mode=select('Chế độ',{func:'Hàm số',table:'Bảng số liệu'},d.mode);
   const angle=select('Góc',{RAD:'RAD',DEG:'DEG'},d.angle);
   const target=select('Hàm chính',{}),second=select('Hàm thứ hai',{});
   let frame,page=0;
   function paint(){
     info.textContent='';painter(canvas,d,m=>info.textContent=m);
     pins.textContent=d.pins.map(([x,y],i)=>(i?'B':'A')+' ('+fmt(x,6)+'; '+fmt(y,6)+')').join(' · ');
     if(d.pins.length===2){
       const {dx,dy,m}=slope(...d.pins);
       pins.textContent+=' · Δx ≈ '+fmt(dx,6)+' · Δy ≈ '+fmt(dy,6)+' · Độ dốc '+(m==null?'không xác định':'≈ '+fmt(m,6));
     }
     const fit=d.fit&&d.mode==='table'&&regression(d.rows);
     reg.textContent=fit?'Hồi quy y ≈ '+fmt(fit.a,7)+'x '+(fit.b<0?'− ':'+ ')+fmt(Math.abs(fit.b),7)+(fit.r==null?' · R² không xác định':' · R² ≈ '+fmt(fit.r,7)):d.mode==='table'&&d.fit?'Cần ít nhất hai hoành độ khác nhau.':'';
   }
   function change(){dirty();cancelAnimationFrame(frame);frame=requestAnimationFrame(paint)}
   function clear(){d.shade=d.tan=null;res.textContent='';change()}
   function check(label,key){
     const e=input(label,d[key],'checkbox');e.onchange=()=>{d[key]=e.checked;if(key==='grid')pref.set({grid:d.grid,angle:d.angle});change()};const l=el('label');l.append(e,' '+label);return l;
   }
   function text(label,obj,key){
     const e=input(label,obj[key]);e.oninput=()=>{obj[key]=e.value;clear()};return e;
   }
   function curves(){
     func.replaceChildren();target.replaceChildren();second.replaceChildren();
     d.curves.forEach((f,i)=>{
       const col=input('Màu hàm '+(i+1),f.color,'color'),show=input('Hiện hàm '+(i+1),f.visible,'checkbox');
       col.oninput=()=>{f.color=col.value;change()};show.onchange=()=>{f.visible=show.checked;change()};
       const name='f'+(i+1);target.add(new Option(name,i));second.add(new Option(name,i));
       const expr=text('Hàm '+(i+1),f,'expr');expr.className='expr52';
       const row=group(show,name,col,expr,btn('Xóa',()=>{d.curves.splice(i,1);d.target=0;curves();clear()}));
       const range=more('Miền '+name,group(text('Từ x',f,'lo'),text('Đến x',f,'hi')));
       func.append(row,range);
     });
     d.target=Math.min(d.target,Math.max(0,d.curves.length-1));d.second=Math.min(d.second,Math.max(0,d.curves.length-1));
     target.value=d.target;second.value=d.second;
   }
   const add=expr=>{if(d.curves.length>=6)return toast('Tối đa 6 hàm.');d.curves.push(newCurve(expr,d.curves.length));d.second=d.curves.length-1;curves();clear()};
   const limits=d.limits.map((n,i)=>input(['x nhỏ nhất','x lớn nhất','y nhỏ nhất','y lớn nhất'][i],n));
   function set(l){
     if(!l.every(x=>isFinite(x)&&Math.abs(x)<=1e12)||l[1]-l[0]<1e-7||l[3]-l[2]<1e-7)return toast('Kiểm tra cận trục hoặc mức phóng.');
     d.limits=l;limits.forEach((e,i)=>e.value=fmt(l[i]));change();
   }
   function zoom(f){
     const [a,b,c,e]=d.limits,x=(b-a)*(f-1)/2,y=(e-c)*(f-1)/2;set([a-x,b+x,c-y,e+y]);
   }
   function auto(){
     let rows=d.rows;
     if(d.mode==='func'){
       rows=[];
       for(const item of d.curves.filter(c=>c.visible&&c.expr)){
         const f=curve(item,d.angle),a=item.lo===''?-6:decimal(item.lo),b=item.hi===''?6:decimal(item.hi);
         for(let i=0;i<=240;i++){const x=a+(b-a)*i/240,y=f(x);if(isFinite(y))rows.push([x,y])}
       }
     }
     if(!rows.length)return toast('Chưa có điểm hợp lệ.');
     const span=v=>{const a=Math.min(...v),b=Math.max(...v),p=(b-a)*.12||1;return [a-p,b+p]};
     set([...span(rows.map(p=>p[0])),...span(rows.map(p=>p[1]))]);
   }
   function renderRows(){
     table.replaceChildren();page=Math.max(0,Math.min(page,Math.ceil(d.rows.length/20)-1));
     d.rows.slice(page*20,page*20+20).forEach((p,i)=>{
       const row=p.map((v,j)=>{
         const e=input(j?'y':'x',v);
         e.onchange=()=>{try{p[j]=decimal(e.value);change()}catch(err){toast(err.message,true);e.value=p[j]}};
         return e;
       });
       table.append(group(String(page*20+i+1),...row,btn('Xóa',()=>{d.rows.splice(page*20+i,1);renderRows();change()})));
     });
     table.append(group(btn('Trước',()=>{page--;renderRows()}),String(page+1)+' / '+(Math.ceil(d.rows.length/20)||1),btn('Sau',()=>{page++;renderRows()})));
   }
   const paste=input('Dán hai cột từ Excel hoặc CSV','','area',524288),file=input('CSV','','file');file.accept='.csv,.txt';
   function load(s){
     const rows=CSV52.points(s);if(d.rows.length&&!confirm('Thay bảng hiện tại bằng dữ liệu vừa nhập?'))return;
     d.rows=rows;page=0;renderRows();change();auto();
   }
   file.onchange=async()=>{try{load(await CSV52.read(file.files[0]))}catch(e){toast(e.message,true)}finally{file.value=''}};
   panel.append(group(check('Nối điểm','line'),check('Hồi quy tuyến tính','fit'),btn('Thêm hàng',()=>{
     if(d.rows.length>=1000)return toast('Tối đa 1.000 điểm.');
     d.rows.push([0,0]);page=Math.floor((d.rows.length-1)/20);renderRows();change();table.scrollTop=table.scrollHeight;
   })),table,paste,group(btn('Nhập bảng',()=>load(paste.value)),file));
   const editor=el('div');editor.append(func,group(btn('+ Hàm',()=>add('')),angle));
   function view(){editor.hidden=d.mode!=='func';panel.hidden=!editor.hidden;analysisBox.hidden=editor.hidden}
   mode.onchange=()=>{d.mode=mode.value;d.pins=[];view();clear()};
   angle.onchange=()=>{d.angle=angle.value;pref.set({grid:d.grid,angle:d.angle});clear()};
   target.onchange=()=>{d.target=+target.value;clear()};second.onchange=()=>{d.second=+second.value;clear()};
   const point=input('x tiếp xúc','1');
   function primary(){const item=d.curves[d.target];if(!item||!item.visible)throw Error('Chọn hàm đang hiển thị.');return curve(item,d.angle)}
   function analyze(cross){
     if(cross&&(d.second===d.target||!d.curves[d.second]?.visible))throw Error('Chọn hai hàm khác nhau đang hiển thị.');
     const a=decimal(d.range[0]),b=decimal(d.range[1]),f=primary();
     const r=analysis(f,a,b,cross?curve(d.curves[d.second],d.angle):null);
     const roots=r.roots.map(x=>cross?'('+fmt(x,7)+'; '+fmt(f(x),7)+')':fmt(x,7));
     res.textContent=(cross?'Giao điểm':'Nghiệm')+' gần đúng · '+(r.flat?'Trùng trên các mẫu':roots.join(' · ')||'Chưa tìm thấy');
     d.shade=null;
     if(!cross){
       res.textContent+=r.valid?'\nTích phân có dấu ≈ '+fmt(r.integral,8)+'\nDiện tích hình học ≈ '+fmt(r.area,8):'\nKhông tính tích phân vì có vùng không xác định hoặc biến đổi quá nhanh.';
       if(r.valid)d.shade=[a,b];
     }
     change();
   }
   const analysisBox=more('Phân tích gần đúng',group(field('Hàm chính',target),field('Hàm thứ hai',second)),
     group(field('Cận dưới',text('Cận dưới',d.range,0)),field('Cận trên',text('Cận trên',d.range,1)),btn('Nghiệm và diện tích',()=>analyze(false)),btn('Giao điểm',()=>analyze(true))),
     group(point,btn('Tiếp tuyến',()=>{
       const x=decimal(point.value),m=tangent(primary(),x);d.tan=m===null?null:x;res.textContent=m===null?'Chưa xác định được tiếp tuyến.':'Hệ số góc gần đúng ≈ '+fmt(m,8);change();
     }),btn('Bỏ vùng tô',clear)),res,el('small','','Tích phân cộng có dấu. Diện tích cộng cả phần dưới trục với dấu dương. Lấy mẫu 2.400 khoảng, hiển thị tối đa 30 nghiệm. Có thể bỏ sót nghiệm hoặc điểm gián đoạn hẹp.'));
   const axes=more('Trục, đơn vị và giới hạn',group(text('Trục ngang, đơn vị',d,'xr'),text('Trục đứng, đơn vị',d,'yr')),
     group(...limits.map(e=>field(e.placeholder,e)),btn('Áp dụng trục',()=>set(limits.map(e=>decimal(e.value))))));
   function xy(e){
     const r=canvas.getBoundingClientRect(),[a,b,c,t]=d.limits;
     return [a+(b-a)*(e.clientX-r.left)/r.width,t-(t-c)*(e.clientY-r.top)/r.height];
   }
   let drag;
   canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,l:d.limits}};
   canvas.onpointermove=e=>{
     const [x,y]=xy(e);coord.textContent='x ≈ '+fmt(x,6)+' · y ≈ '+fmt(y,6);
     if(!drag)return;
     const [a,b,c,t]=drag.l,u=(e.clientX-drag.x)*(b-a)/canvas.clientWidth,v=(e.clientY-drag.y)*(t-c)/canvas.clientHeight;
     if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>4)drag.moved=true;
     if(drag.moved)set([a-u,b-u,c+v,t+v]);
   };
   canvas.onpointercancel=()=>drag=null;
   canvas.onpointerup=e=>{
     if(drag&&!drag.moved){
       const p=xy(e);if(d.pins.length===2)d.pins=[];
       d.pins.push(p);coord.textContent='Điểm đã ghim';point.value=fmt(p[0]);change();
     }drag=null;
   };
   function csv(){
     const rows=d.mode==='table'?d.rows:[];
     let header=['x','y'];
     if(d.mode==='func'){
       const cs=d.curves.filter(c=>c.visible&&c.expr),fs=cs.map(c=>curve(c,d.angle));
       header=['x',...cs.map((_,i)=>'y'+(i+1))];
       for(let j=0;j<=400;j++){const x=d.limits[0]+(d.limits[1]-d.limits[0])*j/400;rows.push([x,...fs.map(f=>{const y=f(x);return isFinite(y)?y:''})])}
     }
     if(!rows.length)throw Error('Chưa có số liệu.');
     K.download('Do-thi.csv',CSV52.output([header,...rows]));
   }
   host.append(group(mode,check('Lưới','grid')),editor,panel,info,canvas,coord,pins,reg,
     group(btn('＋',()=>zoom(.67)),btn('−',()=>zoom(1.5)),btn('Ban đầu',()=>set(blank().limits)),btn('Tự căn',auto),btn('Bỏ ghim',()=>{d.pins=[];change()}),btn('PNG',()=>{paint();K.png(canvas,'Do-thi')}),btn('CSV',csv)),
     axes,analysisBox,more('Cách vẽ',el('p','','Dùng x hoặc t, ví dụ s = 5t + 2t². Kéo để di chuyển, chạm hai điểm để đo độ dốc. Bảng nhận hai cột x, y. Chọn dấu chấm phẩy hoặc tab nếu dùng dấu phẩy thập phân.')));
   curves();renderRows();view();paint();
   receive=({expr,mode})=>{d.mode='func';angle.value=d.angle=mode;host.querySelector('select').value='func';view();add(expr)};
 });
 return {receive:data=>receive(data)};
};
})();
