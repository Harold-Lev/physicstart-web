import {setup,tick,row,readout,calculate} from './model.mjs'
import {draw} from './paint.mjs'
import {requestPaint} from '../lab60/sprites.mjs'
import {camera} from '../lab60/geometry.mjs'
import {copy,clamp} from '../lab60/scene.mjs'
import {catalog as C} from '../lab60/catalog.mjs'
import {$,root,q,get,set,base,api,esc,fmt,number,run,click,select,href,packet,transfer,notice,stateKey,fail} from './common.mjs'
import {report,graph} from './report.mjs'
const id=q.get('id'),preview=q.has('preview'),mode=q.get('mode'),practice=mode==='practice'
async function start(){
 const {doc:d,version}=preview?JSON.parse(sessionStorage.getItem(base+'preview')):await api('get',{id})
 const key=stateKey(id,version)
 const last=get('index',{})[id]
 const initial=()=>({rows:[],step:0,values:{},comment:'',conclusion:'',seed:Math.floor(Math.random()*4294967295)})
 let st=preview?initial():get(key)||initial()
 const K=d.model,link=m=>preview?'/?p=lab&preview=1&mode='+m:href(id,m)+(q.has('pane')?'&pane=1':'')
 let a=setup(d,st.values,st.seed),playing=false,zoom=1,layer=K!=='12-03',dirty=true,prev=0,acc=0
 if(st.sim){Object.assign(a,st.sim);a.d=d}
 function save(){
 if(preview)return
 const {s,t,done,series,dots,peak,events,previous,aux,manual,dragX}=a
 st.headings=d.cols;st.version=version;st.model=K
 st.sim={s,t,done,series,dots,peak,events,previous,aux,manual,dragX}
 set(key,st)
 const log=get('index',{})
 if(!log[id]||log[id].version<=version){log[id]={version,title:d.title,mode:mode==='explore'?'observe':mode,stamp:Date.now(),complete:!!st.complete};set('index',log)}
 }
 function explore(current){
  const config=current?a.s:d.scene
  transfer(packet(config,d.title+' · riêng',current&&a.view?[...a.view.slice(0,2),clamp(a.view[2],5,600)]:d.view),link(practice?'practice':'observe'),'&explore=1')
 }
 if(mode==='explore'){
 root.innerHTML=`<div class="box62"><h1>${esc(d.title)}</h1><p>Tạo bản riêng trên bàn tự do. Bảng thực hành vẫn ở phiên học.</p><div class="row62"><button id="original62">Cấu hình gốc</button><button id="current62">Trạng thái đang quan sát</button><a href="${link('observe')}">Về bài</a></div></div>`
 click('original62',()=>explore(false));click('current62',()=>explore(true));return
 }
 const tools=[...new Set(d.scene.o.map(o=>C[o.k].name))]
 const oldNames=Object.keys(localStorage).filter(k=>k.startsWith(base+'session.'+id+'.')&&+k.split('.').pop()<version)
 const older=oldNames.length?get(stateKey(id,Math.max(...oldNames.map(k=>+k.split('.').pop())))):null
 root.innerHTML=`<div class="heading62"><div><small>${preview?'XEM TRƯỚC · ':''}LỚP ${d.grade}　/　BÀI ${esc(d.lessons.join(', '))}　·　Bản ${version}</small><h1>${esc(d.title)}</h1></div>
 <div class="row62 modes62"><a class="${practice?'':'active'}" href="${link('observe')}">Quan sát</a><a class="${practice?'active':''}" href="${link('practice')}">Thực hành</a><a href="${link('explore').replace('&pane=1','')}" target="_top">Khám phá tự do ↗</a></div></div>
 ${older?'<div class="box62" id="old62">Đã có phiên bản mới. Số liệu cũ được giữ riêng. <button id="oldCsv">Xuất CSV cũ</button> <button id="fresh">Bắt đầu bản mới</button></div>':''}
 <div class="guide62"><div class="work62"><div class="scene62"><canvas id="canvas62" tabindex="0" aria-label="Bàn thí nghiệm"></canvas>
 <div class="row62 floats62"><button id="minus62" aria-label="Thu nhỏ">−</button><button id="fit62">Vừa khung</button><button id="plus62" aria-label="Phóng to">+</button></div></div>
 <div id="live62" class="row62"></div>
 <div class="row62 transport62"><button class="primary62" id="play62">▶ Bắt đầu</button><button id="again62">↺ Chạy lại</button><button id="record62">＋ Ghi số đo</button><button id="next62">Bước tiếp theo →</button>
 <button id="single62">Bước đơn</button><select id="speed62" aria-label="Tốc độ">${select([.1,.25,.5,1,2,5].map(x=>[x,'× '+fmt(x)]),['10-04','10-05','11-04'].includes(K)?.25:1)}</select>
 <output id="time62"></output></div></div>
 <aside class="box62 lesson62"><div class="row62 tabs62"><button data-tab="steps">Hướng dẫn</button><button data-tab="params">Thông số</button><button data-tab="table">Số liệu</button></div>
 <section id="steps62"><p>${esc(d.goal)}</p><h3>Dự đoán</h3><p>${esc(d.ask)}</p><div id="predict62"></div><div id="step62"></div><div class="row62"><button id="back62">← Lùi</button><button id="advance62">Tiếp →</button></div>
 <details><summary>Dụng cụ và mô tả</summary>${esc(tools.join(', '))}<p>${esc(d.description)}</p></details>
 ${practice?'':'<details><summary>Giải thích</summary>'+esc(d.solution)+'</details>'}</section>
 <section id="params62"><h3>Có thể thay đổi</h3><div id="inputs62"></div></section>
 <section id="table62"><h3>${practice?'Thực hành':'Bảng đo'}</h3><p>${esc(d.ask)}</p><div id="rows62"></div><button id="manual62">Nhập tay</button>
 ${d.kind==='choice'?`<label>Chọn kết luận<select id="answer62">${select([['','Chọn…'],...d.choices.map((c,i)=>[i,c])],st.answer)}</select></label>`:d.kind==='number'?`<label>${esc(d.quantity||'Kết quả')}<input id="answer62" inputmode="decimal" value="${esc(st.answer)}"></label><label>Đơn vị dự kiến · ${esc(d.unit)}<input id="unit62" value="${esc(st.unit)}"></label>`:''}
 <label>Nhận xét<textarea id="comment62">${esc(st.comment)}</textarea></label><label>Kết luận<textarea id="conclusion62">${esc(st.conclusion)}</textarea></label>
 <div class="row62"><button class="primary62" id="compare62">Đối chiếu</button><button id="retry62">Thử lại</button></div><p id="feedback62" role="status"></p></section>
 <small>${preview?'Xem trước, không ghi tiến độ':'Lưu trên thiết bị này'}</small>
 <details><summary>Tệp và báo cáo</summary><div class="row62"><button id="csv62">Xuất CSV</button><button id="print62">Xem trước / PDF</button><button id="reset62">Làm lại toàn bộ</button></div></details></aside></div>`
 const canvas=$('canvas62')
 function plotState(){return !a.t&&st.rows.length&&st.lastSeries?{...a,p:st.rows[st.rows.length-1].params,series:st.lastSeries}:a}
 function tab(name){dirty=true;for(let b of root.querySelectorAll('[data-tab]')){b.classList.toggle('active',b.dataset.tab===name);$(b.dataset.tab+'62').hidden=b.dataset.tab!==name}}
 root.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab))
 function step(n){
 st.step=clamp(n,0,d.steps.length-1)
 $('step62').innerHTML=`<div class="step62"><small>Bước ${st.step+1} / ${d.steps.length}</small><p>${esc(d.steps[st.step].text)}</p></div>`
 dirty=true
 }
 function next(){if(st.step+1===d.steps.length)tab('table');else{step(st.step+1);tab('steps')}save()}
 click('next62',next);click('advance62',next);click('back62',()=>{step(st.step-1);save()})
 function pause(play=false){playing=play;$('play62').textContent=playing?'Ⅱ Tạm dừng':a.done?'▶ Chạy mới':a.t?'▶ Tiếp tục':'▶ Bắt đầu';dirty=true;if(!playing)save()}
 function reset(random=false){
 if(random&&K==='12-05')st.seed=Math.floor(Math.random()*4294967295)
 a=setup(d,st.values,st.seed);acc=0;pause();dirty=true
 }
 function inputs(){
 $('inputs62').innerHTML=d.params.map((r,i)=>`<label>${esc(practice&&K==='10-02'?'Chọn lượt chạy':r.label)}${r.values?`<select id="param${i}">${select(r.values.map((v,j)=>[v,practice&&K==='10-02'?'Lượt '+(j+1):r.labels?.[j]??fmt(v)]),a.p[r.key])}</select>`:`<input id="param${i}" value="${fmt(a.p[r.key])}" inputmode="decimal"><small>${fmt(r.min)} – ${fmt(r.max)} · bước ${fmt(r.step)}</small>`}</label>`).join('')||'<p>Mẫu này giữ thông số cố định.</p>'
 d.params.forEach((r,i)=>$('param'+i).onchange=run(e=>{
 let n=number(e.target.value);if(!r.values&&(n<r.min||n>r.max||absErr((n-r.min)/r.step)>1e-5)){inputs();throw Error('Kiểm tra giới hạn và bước chỉnh.')}
 st.values[r.key]=n;reset();inputs()}))
 if(['11-04','11-05','12-03'].includes(K)){
 $('inputs62').insertAdjacentHTML('beforeend','<button id="layer62">'+({'11-04':'Đường bao','11-05':'Biên độ / Li độ','12-03':'Hiện / Ẩn trường'})[K]+'</button>')
 click('layer62',()=>{if(K==='12-03'&&!predicted())return;layer=!layer;dirty=true})
 }
 }
 const absErr=x=>Math.abs(x-Math.round(x))
 function predicted(){if(K!=='12-03'||st.pred?.every(Boolean)&&st.pred.length===3)return true;tab('steps');notice('Dự đoán hướng Bắc ở cả ba vị trí trước.');return false}
 if(K==='12-03'){
 st.pred=st.pred||['','','']
 $('predict62').innerHTML=['Trái','Trên','Phải'].map((v,i)=>`<label>${v}<select id="pred${i}">${select(['','←','↑','→','↓','Không xác định'],st.pred[i])}</select></label>`).join('')
 st.pred.forEach((v,i)=>$('pred'+i).onchange=e=>{st.pred[i]=e.target.value;save()})
 }
 click('play62',()=>{if(!predicted())return;if(a.done)reset(true);pause(!playing)})
 click('again62',()=>reset(true))
 click('single62',()=>{if(predicted()&&!a.done){tick(a);pause()}})
 for(let [k,m] of [['minus',.8],['plus',1.25],['fit',0]])click(k+'62',()=>{zoom=m?clamp(zoom*m,.4,4):1;dirty=true})
 function invalidate(){st.feedback='';st.complete=false;$('feedback62').textContent=''}
 function rows(){
 const names=d.cols
 $('rows62').innerHTML=`<div class="scroll62"><table><thead><tr>${names.map(x=>'<th>'+esc(x)+'</th>').join('')}<th></th></tr></thead><tbody>${st.rows.map((r,i)=>`<tr>${r.values.map((v,j)=>`<td><input aria-label="${esc(names[j])} lần ${i+1}" data-pos="${i},${j}" value="${v==null?'':fmt(v)}"></td>`).join('')}<td><button data-del="${i}" aria-label="Xóa hàng">×</button></td></tr>`).join('')}</tbody></table></div><canvas id="graph62" width="640" height="340"></canvas>`
 $('rows62').querySelectorAll('[data-pos]').forEach(el=>el.onchange=run(()=>{let [i,j]=el.dataset.pos.split(',');let n=number(el.value);st.rows[i].values[j]=n;invalidate();rows();save()}))
 $('rows62').querySelectorAll('[data-del]').forEach(el=>el.onclick=()=>{if(+el.dataset.del===st.rows.length-1)delete st.lastSeries;st.rows.splice(+el.dataset.del,1);invalidate();rows();save()})
 graph($('graph62'),d,st.rows,plotState())
 }
 function record(manual){
 if(st.rows.length>=200)throw Error('Đã có 200 hàng, hãy xuất bảng.')
 let r=row(a);if(['12-04','12-05'].includes(K))st.lastSeries=copy(a.series);if(manual)r.values=r.values.map(()=>null)
 st.rows.push(r);invalidate();pause();tab('table');rows()
 if(manual){for(let input of $('rows62').querySelectorAll('tr:last-child input'))input.value=''}
 $('rows62').querySelector('.scroll62').scrollTop=1e5
 }
 click('record62',()=>record(false));click('manual62',()=>record(true))
 for(let k of ['answer','unit','comment','conclusion'])if($(k+'62'))$(k+'62').oninput=e=>{st[k]=e.target.value;if(['answer','unit'].includes(k))invalidate();save()}
 click('compare62',()=>{
 const r=st.rows.at?st.rows.at(-1):st.rows[st.rows.length-1]
 if(st.rows.length<d.minimum||st.rows.some(x=>!x.values.every(Number.isFinite)))throw Error('Cần đủ '+d.minimum+' lần đo và điền hết ô trống.')
 let msg='',ok=true
 if(d.kind==='comment'){if(!st.comment.trim())throw Error('Hãy viết nhận xét trước.');msg='Tự đối chiếu nhận xét với giải thích.'}
 else{
 if(st.answer==null||st.answer==='')throw Error('Chưa nhập kết quả.')
 if(d.kind==='number'&&st.unit?.trim()!==d.unit)throw Error('Kiểm tra đơn vị. Hãy dùng '+d.unit+'.')
 let diff=Math.abs(number(st.answer)-r.result),tol=Math.max(d.tolerance,Math.abs(r.result)*d.relative/100)
 ok=diff<=tol
 let from=calculate(d,r.values)
 msg=d.kind==='choice'?'Kết luận tham khảo · '+d.choices[r.result]:`Lần cuối · ${Number.isFinite(from)?'Từ bảng '+fmt(from)+' '+d.unit+'. ':''}Tham chiếu ${fmt(r.result)} ${d.unit}. Sai lệch ${fmt(diff)} ${d.unit}. Dung sai ±${fmt(tol)} ${d.unit}.`
 if(K==='12-05'){msg='Ước lượng thống kê. '+msg;ok=true}
 }
 st.complete=ok;st.feedback=(ok?'Đã đối chiếu. ':'Hãy thử lại. ')+msg+' '+d.solution+' '+d.tip
 $('feedback62').textContent=st.feedback;save()
 })
 click('retry62',()=>{invalidate();if($('answer62'))$('answer62').value='';st.answer='';save()})
 click('reset62',()=>{if(confirm('Xóa số liệu, tiến độ và nhận xét của phiên này?')){st=initial();reset();location.reload()}})
 for(let [k,csv] of [['csv',true],['print',false],['oldCsv',true]])click(k==='oldCsv'?k:k+'62',()=>{pause();report(d,k==='oldCsv'?older:st,a,csv,plotState())})
 click('fresh',()=>{$('old62').remove();save()})
 function render(){
 draw(canvas,a,zoom,d.steps[st.step].target,practice,layer)
 $('time62').textContent=fmt(+a.t.toFixed(3))+' s'
 let out=a.t?readout(a).values:[]
 $('live62').innerHTML=out.map((v,j)=>`<span>${esc(d.cols[j])} <b>${fmt(v)}</b></span>`).join('')||'<span>Chọn <b>Thông số</b> để đổi cấu hình rồi bấm Bắt đầu.</span>'
 dirty=false
 }
 function frame(now){
 const dt=Math.min(.15,(now-prev)/1000);prev=now
 if(playing){
 try{
 acc+=dt*Number($('speed62').value)
 while(acc>=a.s.e.dt&&!a.done){tick(a);acc-=a.s.e.dt}
 if(a.done)pause()
 dirty=true
 }catch(e){pause();notice(e.message)}
 }
 if(dirty){render();if(['12-04','12-05'].includes(K)&&!$('table62').hidden)graph($('graph62'),d,st.rows,plotState())}
 requestAnimationFrame(frame)
 }
 // interactions
 let pointer=null
 function drag(e){
 if(pointer!==e.pointerId)return
 const box=canvas.getBoundingClientRect(),cam=camera(a.view,box.width,box.height)
 let [x,y]=cam.from([e.clientX-box.left,e.clientY-box.top])
 if(K==='12-03'&&predicted()){
 const b=a.s.o[1];b.p.x=clamp(x,-3,4);b.p.y=clamp(y,-2.6,2.6);a.done=false;tick(a);pause()
 }else if(K==='12-01'){
 let vol=d.params[0].values.reduce((v,u)=>Math.abs(x-pointerX-(u-pointerV)*.34)<Math.abs(x-pointerX-(v-pointerV)*.34)?u:v)
 st.values.vol=vol;reset();tick(a);inputs();pause()
 }else if(K==='12-04'){
 if(!playing){notice('Nhấn Bắt đầu rồi kéo nam châm.');return}
 a.manual=true;a.dragX=clamp(x,-3,-.85)
 }
 dirty=true
 }
 let pointerX,pointerV
 canvas.onpointerdown=e=>{
 if(!['12-01','12-03','12-04'].includes(K))return
 pointer=e.pointerId;canvas.setPointerCapture(pointer)
 const box=canvas.getBoundingClientRect()
 pointerX=camera(a.view,box.width,box.height).from([e.clientX-box.left,0])[0];pointerV=a.p.vol
 if(K!=='12-01')drag(e)
 }
 canvas.onpointermove=drag
 canvas.onpointerup=canvas.onpointercancel=()=>{pointer=null}

 requestPaint(()=>dirty=true)
 new ResizeObserver(()=>dirty=true).observe(canvas)
 window.addEventListener('pagehide',()=>pause())
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
 window.addEventListener('message',e=>{if(e.origin===location.origin&&e.data==='pause62')pause()})
 inputs();rows();step(st.step);tab('steps');$('feedback62').textContent=st.feedback||''
 if(preview){let e=document.createElement('a');e.href='/admin?tab=lab62&resume=1';e.textContent='← Về biên soạn';$('nav62').prepend(e)}if(q.has('pane')){const links=document.querySelectorAll('#nav62 a');for(let link of links)link.target='_top'}if(!older)save()
 requestAnimationFrame(frame)
}
start().catch(fail)
