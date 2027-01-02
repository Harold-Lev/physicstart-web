import {download} from '../lab60/files.mjs'
import {catalog as C} from '../lab60/catalog.mjs'
import {esc,fmt,$,click} from './common.mjs'
import {draw} from './paint.mjs'
export function graph(c,d,rows,a){
 const g=c.getContext('2d')
 let [ix,iy]=d.graph,X=d.cols[ix],Y=d.cols[iy],K=d.model
 let pts=rows.filter(r=>r.values.every(Number.isFinite)).map(({values:v})=>[v[ix],v[iy]])
 if(K==='10-01'){X='Δl (m)';pts.forEach(p=>p[0]=(p[0]-20)/100)}
 if(K==='12-01'){pts=pts.filter(p=>p[0]>0);X='1/V (L⁻¹)';pts.forEach(p=>p[0]=1/p[0])}
 let second='',real=K==='12-04'||K==='12-05'
 if(real){
 pts=a.series
 if(K==='12-04'){Y='Φ (µWb)';second='I (mA)'}
 else{Y='N · mô phỏng';second='N · lí thuyết'}
 }
 c.hidden=!pts.length
 if(c.hidden)return
 c.width=800;c.height=412;g.fillStyle='#fffdf6';g.fillRect(0,0,800,412)
 g.font='21px Arial';g.lineWidth=2
 let left=108,right=second?679:757,bottom=348,top=69
 function axis(arr,b,e){
 const l=Math.min(0,...arr),h=Math.max(0,...arr),span=h-l||1
 const f=v=>b+(v-l)*(e-b)/span;f.lo=l;f.span=span;return f
 }
 const tx=axis(pts.map(p=>p[0]),left,right)
 const label=v=>String(+v.toPrecision(3)).replace('.',',')
 function line(x,y,u,v){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()}
 g.strokeStyle='#3d5160';line(left,top,left,bottom);line(left,bottom,right,bottom)
 for(let i=0;i<=4;i++){
 let x=tx.lo+tx.span*i/4
 g.fillStyle='#293845';g.textAlign='center';g.fillText(label(x),tx(x),374,110)
 }
 g.fillText(X,385,403,520)
 for(let k of second?[1,2]:[1]){
 const rightAxis=k===2,ink=rightAxis?'#a44713':'#07566a'
 let ty=axis(pts.map(p=>p[k]),bottom,top)
 if(K==='12-05')ty=axis([a.p.amount],bottom,top)
 g.strokeStyle=g.fillStyle=ink;g.textAlign=rightAxis?'right':'left'
 g.fillText(rightAxis?'– –  '+second:'●  '+Y,rightAxis?right:left,36,second?270:610)
 for(let i=0;i<=4;i++){
 let y=ty.lo+ty.span*i/4
 g.textAlign=rightAxis?'left':'right';g.fillText(label(y),rightAxis?right+10:left-10,ty(y)+7,95)
 }
 if(rightAxis)line(right,top,right,bottom)
 g.lineWidth=3;g.setLineDash(rightAxis?[10,6]:[])
 g.beginPath()
 for(let p of pts.slice().sort((a,b)=>a[0]-b[0]))g.lineTo(tx(p[0]),ty(p[k]))
 g.stroke();g.setLineDash([])
 if(!rightAxis)for(let p of pts){g.beginPath();g.arc(tx(p[0]),ty(p[k]),real?2.5:6,0,Math.PI*2);g.fill()}
 }
}
const csvField=x=>'"'+String(x??'').replace(/^[\s]*[=+@-]/,v=>typeof x==='number'?v:"'"+v).replace(/"/g,'""')+'"'
export function report(d,st,a,csv,plot=a){
 const rows=st.rows
 const headings=st.headings||d.cols
 if(csv){
 const data=[['Lần',...headings,'Cấu hình'],...rows.map((r,i)=>[i+1,...r.values,Object.entries(r.params).filter(([k])=>!((st.model||d.model)==='10-02'&&k==='speed'&&!st.feedback)).map(([k,v])=>k+'='+v).join(' ')])]
 return download(new Blob(['\ufeff'+data.map(r=>r.map(csvField).join(';')).join('\r\n')],{type:'text/csv;charset=utf-8'}),d.id+'.csv')
 }
 const el=document.createElement('section');el.id='report62';el.className='ps62'
 const tools=[...new Set(d.scene.o.map(o=>C[o.k].name))].join(', ')
 const params=d.params.map(r=>d.model==='10-02'&&!st.feedback?'Lượt '+(r.values.indexOf(a.p[r.key])+1):r.label+' · '+(r.labels?.[r.values.indexOf(a.p[r.key])]??fmt(a.p[r.key]))).join(' / ')
 const table=cols=>`<table><thead><tr><th>Lần</th>${cols.map(i=>'<th>'+esc(headings[i])+'</th>').join('')}</tr></thead><tbody>${rows.map((r,i)=>`<tr><td>${i+1}</td>${cols.map(j=>'<td>'+fmt(r.values[j])+'</td>').join('')}</tr>`).join('')}</tbody></table>`
 let tables=''
 for(let i=0;i<headings.length;i+=6)tables+=table(headings.map((_,j)=>j).slice(i,i+6))
 el.innerHTML=`<div class="row62 noPrint"><button id="closePrint">← Về thí nghiệm</button><button class="primary62" id="doPrint">In / Lưu PDF</button></div>
 <small>PHYSICSTART　/　BÁO CÁO THỰC HÀNH　·　LỚP ${d.grade}　·　BẢN ${esc(st.version)}</small>
 <h1>${esc(d.title)}</h1><label>Họ tên (tùy chọn) <input maxlength="90" placeholder=" "></label>
 <h3>Mục tiêu</h3><p>${esc(d.goal)}</p><p><b>Dụng cụ　</b>${esc(tools)}</p>
 <p><b>Thiết lập lượt hiện tại　</b>${esc(params||'Theo cảnh gốc')}</p>
 <canvas id="printScene"></canvas><h3>Bảng đo</h3>${tables}
 <canvas id="printGraph"></canvas><div class="end62"><h3>Phép tính và sai lệch</h3>
 <p>${esc(st.feedback||((d.kind==='number'&&st.answer?st.answer+' '+(st.unit||'')+'. ':'')+'Chưa đối chiếu.'))}</p>
 <h3>Nhận xét</h3><p>${esc(st.comment||'—')}</p><h3>Kết luận</h3><p>${esc(st.conclusion||'—')}</p></div>`
 document.body.append(el);document.body.classList.add('printing62')
 const before=scrollY;scrollTo(0,0)
 draw($('printScene'),a,1,0,true,false);graph($('printGraph'),d,rows,plot)
 click('closePrint',()=>{el.remove();document.body.classList.remove('printing62');scrollTo(0,before)})
 click('doPrint',()=>window.print())
}
