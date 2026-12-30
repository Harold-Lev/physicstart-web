import {meter,units,catalog} from './catalog.mjs'
import {download} from './files.mjs'
export function stats(xs,ys,err=0){
 let avg=a=>a.reduce((x,y)=>x+y,0)/a.length,x=avg(xs),y=avg(ys),dev=avg(ys.map(v=>Math.abs(v-y))),xx=0,xy=0,yy=0
 xs.forEach((v,i)=>{xx+=(v-x)**2;xy+=(v-x)*(ys[i]-y);yy+=(ys[i]-y)**2})
 return {mean:y,dev,error:dev+err,percent:y?(dev+err)*100/Math.abs(y):null,slope:xx?xy/xx:null,R2:xx&&yy?xy**2/(xx*yy):null}
}
export function records(el,get,say,touch){
 const $=k=>el.querySelector('#'+k),format=n=>Number.isFinite(n)?Number(n.toPrecision(5)):'—'
 el.innerHTML=`<div class="tools60"><input id="series" value="Lần 1" maxlength=60 aria-label="Tên lần đo"><label><input type=checkbox id="auto"> Tự ghi</label><select id="hz">${[1,5,10,20,50,100].map(n=>'<option value="'+n+'">'+n+' Hz</option>')}</select><button id="sample">Ghi điểm</button><button id="nextRun">Lần mới</button><label><input type=checkbox checked id="keep"> Giữ sau đặt lại</label><button id="clearRows">Xóa dữ liệu</button></div>
 <div class="tools60"><label>X <select id="axis"></select></label><label>Y · Chọn nhiều cột <select id="fields" multiple size=4></select></label>
 <button id="more">＋</button><button id="less">−</button><button id="csv">CSV</button><button id="plotPng">PNG</button></div>
 <small>Chạy hoặc tiến một bước để hiện kênh đo. Dùng Ctrl hoặc Cmd để chọn nhiều kênh. So sánh các đường cùng đơn vị.</small>
 <canvas id="chart" width=900 height=300></canvas><output id="tip"></output><div id="stat"></div><div style="overflow:auto;max-height:260px"><table id="rows"></table></div>`
 let rows=[],channels=[],dirty=true,last=-1,timer=0,zoom=1,points=[],autoKeys=[],count=1
 const name=k=>k==='t'?'t (s)':k+' '+(k.endsWith('.read')?get().o.find(o=>o.i===parseInt(k))?.unit||'':units[k.split('.')[1]]||'')
 function update(){
 let s=get(),opts=[]
 for(let o of s.o)for(let k of Object.keys(o.d))if(!k.startsWith('_')&&(!s.e.manual||meter(o.k)&&k==='read'))opts.push(o.i+'.'+k)
 opts.sort((a,b)=>Number(!a.endsWith('.read'))-Number(!b.endsWith('.read'))||Number(!a.endsWith('.y'))-Number(!b.endsWith('.y')))
 let arr=[...new Set([...channels,...opts,...rows.flatMap(r=>Object.keys(r).filter(k=>!['t','run'].includes(k)))])]
 if(s.e.manual)arr=arr.filter(k=>k.endsWith('.read'))
 let axis=$('axis').value
 channels=channels.filter(k=>arr.includes(k));if(!channels.length)channels=arr.slice(0,1)
 $('fields').textContent='';$('axis').textContent='';$('axis').add(new Option('t (s)','t'))
 for(let k of arr){$('fields').add(new Option(name(k),k,false,channels.includes(k)));$('axis').add(new Option(name(k),k))}
 if(arr.includes(axis))$('axis').value=axis;dirty=true
 }
 $('fields').onchange=()=>{channels=Array.from($('fields').selectedOptions,x=>x.value).slice(0,8);dirty=true}
 $('axis').onchange=()=>dirty=true
 function record(h=0){
 if(rows.length>=5000){$('auto').checked=false;say('Đã đủ 5.000 điểm. Hãy xuất CSV.');return}
 let s=get(),r={run:$('series').value||'Lần đo',t:s.t+h}
 for(let k of channels){let [i,f]=k.split('.'),o=s.o.find(t=>t.i===+i)
 if(o&&Number.isFinite(o.d[f])&&(!s.e.manual||meter(o.k)&&f==='read'))r[k]=o.d[f]}
 if(Object.keys(r).length>2){rows.push(r);dirty=true;last=r.t;if(!h)touch()}
 else if(!h)say('Chạy trước rồi chọn kênh Y.')
 }
 function tick(h=0){if(last<0&&!channels.length&&$('auto').checked){update();last=0}
 if($('auto').checked&&get().t+h-last>=1/+$('hz').value-1e-9)record(h)}
 function next(){last=-1;$('series').value='Lần '+(++count)}
 function clear(){if(!rows.length||confirm('Xóa toàn bộ số đo?')){rows=[];dirty=true;touch()}}
 $('clearRows').onclick=clear;$('nextRun').onclick=next;$('sample').onclick=()=>record()
 $('more').onclick=()=>{zoom=Math.min(32,zoom*2);dirty=true};$('less').onclick=()=>{zoom=Math.max(1,zoom/2);dirty=true}
 let chart=$('chart'),g=chart.getContext('2d')
 function csv(){
 let keys=[...new Set(rows.flatMap(r=>Object.keys(r)))]
 let line=a=>a.map(v=>'"'+String(v??'').replace(/"/g,'""')+'"').join(',')
 download(new Blob(['\ufeff'+[line(keys.map(k=>k==='run'?'Lần đo':name(k))),...rows.map(r=>line(keys.map(k=>k==='run'?"'"+r[k]:r[k])))].join('\r\n')],{type:'text/csv;charset=utf-8'}),'do.csv')
 }
 $('csv').onclick=csv;$('plotPng').onclick=()=>chart.toBlob(b=>download(b,'do-thi.png'))
 chart.onpointermove=e=>{let b=chart.getBoundingClientRect(),x=900*(e.clientX-b.left)/b.width,y=300*(e.clientY-b.top)/b.height,dist=Infinity
 for(let [u,v,n] of points){let d=(u-x)**2+(v-y)**2;if(d<dist){dist=d;$('tip').textContent=n}}}
 function draw(t){
 if(!el.parentElement.open||t-timer<180)return
 if(!channels.length&&get().o.some(o=>Object.keys(o.d).length))update()
 if(!dirty)return;dirty=false;timer=t
 let axis=$('axis').value||'t',series=new Map(),xs=[],ys=[]
 for(let r of rows)for(let k of channels)if(Number.isFinite(r[axis])&&Number.isFinite(r[k])){
 let id=r.run+' · '+name(k);if(!series.has(id))series.set(id,[])
 series.get(id).push([r[axis],r[k]]);xs.push(r[axis]);ys.push(r[k])
 }
 g.fillStyle='#fcfdfb';g.fillRect(0,0,900,300);g.fillStyle='#213646';g.font='14px system-ui'
 let max=xs.length?Math.max(...xs):1,min=max-(max-(xs.length?Math.min(...xs):0)||1)/zoom,y0=ys.length?Math.min(...ys):0,dy=(ys.length?Math.max(...ys)-y0:1)||1
 for(let j=0;j<=5;j++){let x=73+157*j,y=255-42*j;g.fillText(format(min+j*(max-min)/5),x,275);g.fillText(format(y0+dy*j/5),5,y);g.fillStyle='#e1e7ec';g.fillRect(72,y,785,1);g.fillStyle='#213646'}
 g.fillText(name(axis),400,296)
 points=[];let n=0;$('stat').textContent=''
 for(let [title,pts] of series){
 let color=['#067b72','#d3473a','#2869be','#a65aaa','#a86a1e'][n%5]
 g.beginPath();g.strokeStyle=g.fillStyle=color;g.lineWidth=2;if(n<4)g.fillText(title,72+n*210,22,200);n++
 let stride=Math.ceil(pts.length/1200)
 for(let i=0;i<pts.length;i+=stride){let [x,y]=pts[i];if(x<min)continue
 let u=73+785*(x-min)/(max-min),v=255-210*(y-y0)/dy;g.lineTo(u,v);g.fillRect(u-1,v-1,3,3);points.push([u,v,title+' · '+format(x)+' → '+format(y)])}
 g.stroke()
 let {mean,dev,error,percent,slope,R2}=stats(pts.map(a=>a[0]),pts.map(a=>a[1]),get().e.noise?get().e.error:0)
 let p=document.createElement('p');p.textContent=title+' · n = '+pts.length+' · TB '+format(mean)+' · Độ lệch TB '+format(dev)+' · Sai số ±'+format(error)+' ('+format(percent)+'%) · Hệ số góc '+format(slope)+' · R² '+format(R2);$('stat').append(p)
 }
 let table=$('rows');table.textContent=''
 for(let a of [['Lần đo',name('t'),...channels.map(name)],...rows.slice(-40).reverse().map(r=>[r.run,format(r.t),...channels.map(k=>format(r[k]))])]){let tr=table.insertRow();for(let v of a)tr.insertCell().textContent=v}
 }
 return {add(k){channels=[...new Set([k,...channels])].slice(0,8);update()},channels:()=>channels,data:()=>rows,load:(r,c)=>{rows=r;channels=c||[];last=-1;count=new Set(r.map(x=>x.run)).size;next();update()},update,tick,draw,csv,reset(){if(!$('keep').checked)clear();next()}}
}
