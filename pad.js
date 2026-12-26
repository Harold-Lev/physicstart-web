'use strict';
(()=>{
const W=1100,H=760,types={pen:'Bút viết',mark:'Highlight',erase:'Tẩy nét',pick:'Chọn / di chuyển',pan:'Di chuyển giấy',line:'Đường thẳng',segment:'Đoạn thẳng',dash:'Nét đứt',arrow:'Mũi tên',vector:'Vectơ',rect:'Chữ nhật',circle:'Hình tròn',triangle:'Tam giác',axes:'Hệ trục',text:'Văn bản'};
const papers={white:'Giấy trắng',grid:'Ô vuông',rule:'Kẻ ngang',dots:'Chấm',dark:'Nền tối'};
const page=()=>({paper:'grid',items:[]});
const empty=()=>({pages:[page()],index:0});
function bounds(o){
 let l=Infinity,t=Infinity,r=-Infinity,b=-Infinity;
 for(const [x,y] of o.points){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
 if(o.type==='circle'){
   const [x,y]=o.points[0],p=o.points[o.points.length-1],rad=Math.hypot(x-p[0],y-p[1]);
   l=x-rad;r=x+rad;t=y-rad;b=y+rad;
 }
 if(o.type==='text'){r+=o.label.length*(20+o.width)*.65;t-=25+o.width;b+=5}
 return [l,t,r-l,b-t];
}
function draw(ctx,o,chosen){
 ctx.save();const [x,y]=o.points[0],[a,b]=o.points[o.points.length-1],k=o.type;
 const [l,t,w,h]=bounds(o);
 const u=l+w/2,v=t+h/2;
 ctx.translate(u+o.dx,v+o.dy);ctx.rotate(o.rotation*Math.PI/180);ctx.scale(o.scale,o.scale);ctx.translate(-u,-v);
 ctx.strokeStyle=ctx.fillStyle=o.color;ctx.lineCap=ctx.lineJoin='round';ctx.lineWidth=o.width;ctx.font=(20+o.width)+'px sans-serif';
 function line(x,y,a,b){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.stroke()}
 function arrow(x,y,a,b){
   line(x,y,a,b);const rad=Math.atan2(b-y,a-x),length=14+o.width;
   for(const j of [-.48,.48])line(a,b,a-length*Math.cos(rad+j),b-length*Math.sin(rad+j));
 }
 if(k==='pen'||k==='mark'){
   if(k==='mark'){
     ctx.globalAlpha=.34;ctx.lineWidth=o.width*4;
     ctx.beginPath();ctx.moveTo(x,y);for(let q of o.points)ctx.lineTo(q[0],q[1]);ctx.stroke();
   }else{
     for(let i=0;i<o.points.length;i++){
       const p=o.points[Math.max(0,i-1)],q=o.points[i];ctx.lineWidth=o.width*q[2];line(p[0],p[1],q[0],q[1]);
     }
   }
 }else if(k==='text')ctx.fillText(o.label,x,y);
 else if(k==='circle'){ctx.beginPath();ctx.arc(x,y,Math.hypot(a-x,b-y),0,2*Math.PI);ctx.stroke()}
 else if(k==='triangle'){line(x,b,a,b);line(x,b,u,y);line(u,y,a,b)}
 else if(k==='rect')ctx.strokeRect(x,y,a-x,b-y);
 else if(k==='axes'){arrow(l,v,l+w,v);arrow(u,t+h,u,t);ctx.fillText('x',l+w-10,v+30);ctx.fillText('y',u+14,t+20)}
 else if(k==='arrow'||k==='vector'){arrow(x,y,a,b);if(k==='vector')ctx.fillText(o.label,u+6,v-10)}
 else if(k==='line'){const factor=2000/(Math.hypot(a-x,b-y)||1);line(x-(a-x)*factor,y-(b-y)*factor,x+(a-x)*factor,y+(b-y)*factor)}
 else{if(k==='dash')ctx.setLineDash([15,11]);line(x,y,a,b)}
 if(chosen){
   ctx.globalAlpha=1;ctx.strokeStyle='#e64e3b';ctx.setLineDash([8,6]);ctx.lineWidth=2/o.scale;ctx.strokeRect(l-8,t-8,w+16,h+16);
 }
 ctx.restore();
}
function paint(canvas,p,selected=-1,zoom=1,pan=[0,0]){
 if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
 const c=canvas.getContext('2d'),k=p.paper;
 c.fillStyle=k==='dark'?'#192437':'#fffefa';c.fillRect(0,0,W,H);
 c.save();c.translate(...pan);c.scale(zoom,zoom);
 c.strokeStyle='#cddfea';c.fillStyle='#9bb5c8';
 for(let i=0;i<=W;i+=25){
   if(k==='dots'){for(let j=0;j<H;j+=25)c.fillRect(i-1,j-1,2.5,2.5)}
   if(k==='grid'||k==='rule'){
     c.beginPath();c.moveTo(0,i);c.lineTo(W,i);
     if(k==='grid'){c.moveTo(i,0);c.lineTo(i,H)}c.stroke();
   }
 }
 p.items.forEach((o,i)=>draw(c,o,i===selected));c.restore();
}
K.previewPad=(canvas,doc)=>paint(canvas,doc.pages[doc.index]);
// Write a self-contained, multi-page PDF using canvas JPEG streams, one page at a time.
async function pdf(pages){
 const pieces=[],at=[0],encoder=new TextEncoder();let size=0;
 const add=s=>{const bytes=typeof s==='string'?encoder.encode(s):s;pieces.push(bytes);size+=bytes.length};
 const obj=(i,body)=>{at[i]=size;add(i+' 0 obj\n'+body+'\nendobj\n')};
 add('%PDF-1.4\n');obj(1,'<< /Type /Catalog /Pages 2 0 R >>');
 obj(2,'<< /Type /Pages /Count '+pages.length+' /Kids ['+pages.map((p,i)=>(3+3*i)+' 0 R').join(' ')+'] >>');
 const canvas=document.createElement('canvas');
 for(let i=0;i<pages.length;i++){
   paint(canvas,pages[i]);const num=i*3+3,cmd='q 792 0 0 547 0 0 cm /Pic Do Q\n';
   const blob=await new Promise(r=>canvas.toBlob(r,'image/jpeg',.94));
   obj(num,'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 792 547] /Resources << /XObject << /Pic '+(num+2)+' 0 R >> >> /Contents '+(num+1)+' 0 R >>');
   obj(num+1,'<< /Length '+cmd.length+' >>\nstream\n'+cmd+'endstream');
   at[num+2]=size;
   add((num+2)+' 0 obj\n<< /Type /XObject /Subtype /Image /Width '+W+' /Height '+H+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+blob.size+' >>\nstream\n');
   add(new Uint8Array(await blob.arrayBuffer()));add('\nendstream\nendobj\n');
 }
 const xref=size;add('xref\n0 '+at.length+'\n0000000000 65535 f \n');
 for(let offset of at.slice(1))add(String(offset).padStart(10,'0')+' 00000 n \n');
 add('trailer\n<< /Root 1 0 R /Size '+at.length+' >>\nstartxref\n'+xref+'\n%%EOF\n');
 K.download('Giay-nhap.pdf',new Blob(pieces,{type:'application/pdf'}));
}
K.modules.pad=async root=>{
 const {btn,el,group,input,select,field,more,toast}=K;
 const pref=await K.prefs('pad',{color:'#2051a4',width:4,snap:false});
 let receive;
 K.library('pad',root,empty,(host,d,dirty)=>{
   const defaults=pref.get(),mode=select('Công cụ vẽ',types,'pen'),color=input('Màu',defaults.color,'color'),width=input('Độ dày',defaults.width,'range'),snap=input('Căn lưới',defaults.snap,'checkbox');
   width.min=1;width.max=20;
   const label=input('Nhãn vectơ hoặc văn bản','','text',160),paper=select('Nền giấy',papers),canvas=el('canvas','sketch52'),info=el('small'),pages=select('Trang giấy',{}),editor=el('div');
   let undo=[],redo=[],zoom=1,pan=[0,0],active=null,selected=-1,frame;
   const current=()=>d.pages[d.index],items=()=>current().items;
   function show(){
     paint(canvas,current(),selected,zoom,pan);
     editor.hidden=selected<0;pages.value=d.index;paper.value=current().paper;
     info.textContent=items().length+' đối tượng · '+Math.round(zoom*100)+'% · '+width.value+' px';
   }
   function schedule(){cancelAnimationFrame(frame);frame=requestAnimationFrame(show)}
   function history(stack){
     stack.push(JSON.stringify(d));let bytes=0;
     for(let i=stack.length-1;i>=0;i--){bytes+=stack[i].length;if(stack.length-i>30||bytes>2200000){stack.splice(0,i+1);break}}
   }
   function before(){history(undo);redo=[]}
   function update(){
     pages.replaceChildren(...d.pages.map((_,i)=>new Option('Trang '+(i+1),i)));schedule();dirty();
   }
   function back(src,to){if(!src.length)return;history(to);Object.assign(d,JSON.parse(src.pop()));selected=-1;update()}
   function position(e){
     const r=canvas.getBoundingClientRect(),round=x=>snap.checked?Math.round(x/25)*25:Math.round(x*10)/10;
     return [round(((e.clientX-r.left)*W/r.width-pan[0])/zoom),round(((e.clientY-r.top)*H/r.height-pan[1])/zoom),e.pointerType==='pen'&&e.pressure?Math.round((.3+e.pressure*1.4)*100)/100:1];
   }
   function find([x,y]){
     let fallback=-1;
     for(let i=items().length-1;i>=0;i--){
       const o=items()[i],[l,t,w,h]=bounds(o),a=x-o.dx-l-w/2,b=y-o.dy-t-h/2,r=-o.rotation*Math.PI/180;
       const u=(a*Math.cos(r)-b*Math.sin(r))/o.scale+w/2,v=(a*Math.sin(r)+b*Math.cos(r))/o.scale+h/2;
       if(u< -14||v< -14||u>w+14||v>h+14)continue;
       if(o.type==='pen'||o.type==='mark'){
         const ex=u+l,ey=v+t;
         for(let j=0;j<o.points.length;j++){
           const [m,n]=o.points[j],[q,s]=o.points[Math.max(0,j-1)],dx=q-m,dy=s-n;
           const z=Math.max(0,Math.min(1,((ex-m)*dx+(ey-n)*dy)/(dx*dx+dy*dy||1)));
           if(Math.hypot(ex-m-z*dx,ey-n-z*dy)<14+o.width)return i;
         }
       }else if(fallback===-1)fallback=i;
     }return fallback;
   }
   function create(type,points,text=label.value){
     if(items().length>=1500){toast('Trang đã đầy. Hãy tạo trang khác.');return}
     const o={type,points,label:text,color:color.value,width:+width.value,dx:0,dy:0,scale:1,rotation:0};
     items().push(o);return o;
   }
   canvas.onpointerdown=e=>{
     if(active||e.button!==0)return;
     const p=position(e),m=mode.value;
     if(m==='text'&&!label.value.trim())return toast('Nhập văn bản trước khi chạm lên giấy.');
     e.preventDefault();canvas.setPointerCapture(e.pointerId);
     active={id:e.pointerId,p,m,x:e.clientX,y:e.clientY,pan};
     selected=-1;
     if(m==='pan')return;
     if(m==='pick'||m==='erase'){
       const i=find(p);
       if(i>=0){
         before();
         if(m==='erase')items().splice(i,1);
         else{selected=i;const o=items()[i];active.x=o.dx;active.y=o.dy;color.value=o.color;label.value=o.label;width.value=o.width}
       }
     }else{
       before();active.o=create(m,[p,p]);
     }
     schedule();
   };
   canvas.onpointermove=e=>{
     if(!active||active.id!==e.pointerId)return;
     const p=position(e),{m,o}=active;
     if(m==='pan')pan=[active.pan[0]+(e.clientX-active.x)*W/canvas.clientWidth,active.pan[1]+(e.clientY-active.y)*H/canvas.clientHeight];
     else if(m==='pick'&&selected>=0){
       items()[selected].dx=active.x+p[0]-active.p[0];items()[selected].dy=active.y+p[1]-active.p[1];
     }else if(o&&(m==='mark'||m==='pen')){
       const last=o.points[o.points.length-1];if(o.points.length<4000&&Math.hypot(p[0]-last[0],p[1]-last[1])>=1)o.points.push(p);
     }else if(o&&m!=='text')o.points[1]=p;
     schedule();
   };
   canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{
     if(!active||active.id!==e.pointerId)return;
     if(active.m!=='pan')dirty();active=null;schedule();
   };
   const edit=fn=>{if(selected<0)return;before();fn(items()[selected]);update()};
   const scale=k=>{let next=Math.max(.4,Math.min(5,zoom*k));pan=pan.map((x,i)=>(x-(i?H:W)/2)*next/zoom+(i?H:W)/2);zoom=next;show()};
   editor.append(group(btn('Xoay 15°',()=>edit(o=>o.rotation+=15)),btn('Lớn hơn',()=>edit(o=>o.scale=Math.min(8,o.scale*1.2))),btn('Nhỏ hơn',()=>edit(o=>o.scale=Math.max(.1,o.scale/1.2))),
     btn('Áp dụng màu, nét và nhãn',()=>edit(o=>{o.color=color.value;o.width=+width.value;o.label=label.value})),
     btn('Nhân bản',()=>edit(o=>{if(items().length<1500){items().push({...K.clone(o),dx:o.dx+30,dy:o.dy+30});selected=items().length-1}})),
     btn('Xóa đối tượng',()=>edit(()=>{items().splice(selected,1);selected=-1}))));
   pages.onchange=()=>{selected=-1;d.index=+pages.value;zoom=1;pan=[0,0];update()};
   paper.onchange=()=>{before();current().paper=paper.value;update()};
   color.onchange=width.onchange=snap.onchange=()=>{pref.set({color:color.value,width:+width.value,snap:snap.checked});schedule()};
   mode.onchange=()=>{selected=-1;show()};
   const s=el('label');s.append(snap,' Căn lưới');
   const symbols=more('Ký hiệu và nhãn',group(...['α','β','θ','π','Δ','λ','μ','Ω','±','≈','→','²','³','√','v⃗','F⃗','a⃗','°'].map(ch=>btn(ch,()=>{label.value+=ch;label.focus()}))));
   const nav=group(pages,btn('＋ Trang',()=>{if(d.pages.length===20)return toast('Tối đa 20 trang.');before();d.index=d.pages.push(page())-1;selected=-1;update()}),
    paper,s,btn('Xóa hết trang này',()=>{if(confirm('Xóa mọi đối tượng trên trang này?')){before();current().items=[];selected=-1;update()}}));
   const savePNG=()=>{const c=el('canvas');paint(c,current());K.png(c,'Giay-nhap')};
   host.append(nav,group(mode,color,width,btn('Hoàn tác',()=>back(undo,redo)),btn('Làm lại',()=>back(redo,undo))),
    group(label,btn('＋',()=>scale(1.25)),btn('−',()=>scale(.8)),btn('100%',()=>{pan=[0,0];zoom=1;show()}),btn('Toàn màn hình',K.full)),
    symbols,editor,canvas,group(info,btn('Xuất PNG',savePNG),btn('Xuất PDF',()=>pdf(K.clone(d.pages)))),
    more('Cách dùng',el('p','','Chọn một nét rồi kéo để di chuyển. Nhập nhãn trước khi đặt vectơ hoặc chữ. Tẩy xóa cả đối tượng. Đổi sang bút sáng khi dùng giấy tối. Bản nháp được giữ trong thẻ trình duyệt. Nhấn Lưu để đồng bộ.')));
   pages.replaceChildren(...d.pages.map((_,i)=>new Option('Trang '+(i+1),i)));show();
   receive=({text})=>{before();create('text',[[80,100+items().length%13*46,1]],String(text).slice(0,160));update()};
 });
 return {receive:d=>receive(d)};
};
})();
