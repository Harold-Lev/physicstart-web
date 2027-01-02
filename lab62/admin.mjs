import {root,base,get,set,api,esc,$,q,run,click,select,notice,packet,exportFile,transfer,modes,norm,fail,number} from './common.mjs'
import {copy,empty,find} from '../lab60/scene.mjs'
import {decode,validate} from '../lab60/files.mjs'
import {catalog as C,spec,meter,units} from '../lab60/catalog.mjs'
import {thumbnail,draw} from './paint.mjs'
import {setup,tick,readout} from './model.mjs'
import {hitTest} from '../lab60/sprites.mjs'
import {camera} from '../lab60/geometry.mjs'
const home='/admin?tab=lab62',button=(id,t)=>`<button type="button" id="${id}">${t}</button>`
function custom(f){
 return {doc:{id:'',book:'KNTT',model:'custom',scene:f.scene,view:f.view,title:f.name,topic:'',chapter:'',difficulty:'Cơ bản',description:'',goal:'',grade:10,lessons:[],minutes:10,ask:'',solution:'',tip:'',steps:['','',''].map(text=>({text,target:f.scene.o[0]?.i||1})),params:[],hidden:[],cols:['t (s)'],refs:['time'],kind:'number',duration:5,tolerance:.05,relative:0,rule:'first',unit:'s',value:0,choices:[],minimum:1,graph:[0,0]},rev:0,version:0}
}
async function list(){
 const {items}=await api('admin')
 root.innerHTML=`<div class="row62"><a class="primary62" href="/?p=lab&blank=1">＋ Dựng bàn mới</a><label>Nhập .physlab<input type="file" id="file62" accept=".physlab"></label><a href="/?p=lab&mode=library">Mở thư viện</a></div><div class="row62"><input id="query62" type="search" placeholder="Tìm tên hoặc mã"><select id="status62">${select(['Tất cả','Nháp','Đã xuất bản','Đã ẩn'])}</select></div><div id="pub62"></div><div id="quota62"></div>`
 $('file62').onchange=run(async e=>{let f=e.target.files[0];if(f.size>4000000)throw Error('Tệp quá lớn.');let file=decode(await f.text());editor(custom(file),file)})
 function filter(){
 const out=$('pub62');out.innerHTML=''
 for(let item of items){
 const {id,rev,version:v,draft,hidden}=item,state=[hidden?'Đã ẩn':v?'Đã xuất bản':'',draft?'Nháp':''].filter(Boolean)
 if(!norm(id+' '+item.title).includes(norm($('query62').value))||$('status62').selectedIndex&&!state.includes($('status62').value))continue
 out.insertAdjacentHTML('beforeend',`<article class="box62"><small>${id} · ${state.join(' + ')} · v${v}</small><h3>${esc(item.title||'Chưa đặt tên')}</h3><div class="row62">${button('edit'+id,'Sửa / Xem trước')}${button('dup'+id,'Nhân bản')}${button('out'+id,'Xuất .physlab')}${v&&!hidden?button('hide'+id,'Ẩn'):''}${v?'<select aria-label="Phiên bản" id="ver'+id+'">'+select(Array.from({length:v},(_,i)=>[v-i,'Bản '+(v-i)]))+'</select>'+button('restore'+id,'Khôi phục và xuất bản'):''}</div></article>`)
 const edit=()=>api('edit',{id})
 click('edit'+id,async()=>editor(await edit()))
 click('dup'+id,async()=>{let {doc}=await edit();doc.id='';doc.title+=' (bản sao)';editor({doc,rev:0,version:0})})
 click('out'+id,async()=>{let {doc:d}=await edit();exportFile(packet(d.scene,d.title,d.view))})
 for(let how of ['hide','restore'])click(how+id,async()=>{if(confirm('Xác nhận '+(how==='hide'?'ẩn thí nghiệm?':'phát hành bản đã chọn?'))){await api(how,{id,rev,version:$('ver'+id).value},true);list()}})
 }
 }
 $('query62').oninput=$('status62').onchange=filter;filter()
 import('./online.mjs').then(m=>m.limits()).catch(e=>notice(e.message))
}
function editor(state,file){
 const d=state.doc,s=d.scene,built=d.model!=='custom'
 const field=(k,label,area=false)=>`<label>${esc(label)}${area?`<textarea id="d_${k}">${esc(d[k])}</textarea>`:`<input id="d_${k}" value="${esc(d[k])}">`}</label>`
 const opt=(k,label,opts)=>`<label>${label}<select id="d_${k}">${select(opts,d[k])}</select></label>`
 const objects=s.o.map(o=>[o.i,o.i+' · '+C[o.k].name])
 const props=s.o.flatMap(o=>Object.keys(o.p).map(k=>[o.i+'.'+k,o.i+' '+C[o.k].name+' / '+spec[k].title.replace(/_/g,' ')+' ('+spec[k].unit+')']))
 const channels=[['time','Thời gian (s)'],...props,...s.o.filter(o=>meter(o.k)).map(o=>['read.'+o.i,'Đọc '+C[o.k].name+' '+o.i])]
 const prop=(id,opts)=>`<select id="${id}">${select(opts)}</select>`
 root.innerHTML=`<a href="${home}">← Danh sách</a>
 <h2>${esc(d.title||'Mẫu mới')}</h2><div class="grid62"><section class="box62"><h3>1. Cảnh bắt đầu</h3>
 <canvas id="cover62" aria-label="Chọn dụng cụ để gắn với bước"></canvas><p>${objects.length} vật · ${s.links.length} liên kết · ${s.t.toFixed(2)} s</p><details><summary>Kiểm tra mối gắn</summary>${esc(s.links.map(([i,u,j,v])=>i+' ('+u+') ↔ '+j+' ('+v+')').join(' · ')||'Không có dây nối')}</details>
 <div class="row62">${button('capture','Chụp lại')}${button('test62','Chạy thử')}${!built?button('modify62','Chỉnh trên bàn')+button('frame62',d.customView?'Vừa khung tự động':'Dùng khung nhìn đã lưu'):''}${file?.start?button('initial62','Chọn lúc ban đầu'):''}</div></section>
 <section class="box62"><h3>2. Thông tin</h3>${field('title','Tên mẫu')}${field('goal','Mục tiêu')}${field('description','Mô tả',true)}
 <div class="grid62">${opt('grade','Lớp',[10,11,12])}${field('chapter','Chương')}${field('lessons','Số bài · cách nhau dấu phẩy')}${field('topic','Chủ đề')}${opt('difficulty','Độ khó',['Cơ bản','Vận dụng','Nâng cao'])}${field('minutes','Số phút')}</div></section></div>
 <section class="box62"><h3>3. Hướng dẫn</h3>${field('ask','Câu hỏi dự đoán')}<p>Chọn số bước rồi chạm vào dụng cụ trong ảnh, hoặc chọn trực tiếp từ danh sách.</p>${prop('atStep',d.steps.map((v,i)=>[i,'Bước '+(i+1)]))}
 ${d.steps.map((r,i)=>`<div class="row62"><b>${i+1}</b><input style="flex:1;min-width:160px" id="text${i}" value="${esc(r.text)}" placeholder="Thao tác…"><select id="target${i}">${select(objects,r.target)}</select></div>`).join('')}${button('addStep','Thêm bước')}${button('delStep','Bớt bước')}${field('tip','Gợi ý sau đối chiếu')}${field('solution','Giải thích',true)}</section>
 <section class="box62"><h3>4. Thực hành</h3>
 ${built?'<p>Mô hình chuẩn · '+esc(d.cols.join(' / '))+'. Để thay bàn hoặc quy tắc đo, xuất .physlab rồi nhập thành mẫu riêng.</p>':`<div class="row62">${prop('prop62',props)}${button('allow62','Cho chỉnh')}${button('mask62','Ẩn đại lượng')}</div>
 ${d.params.map((r,i)=>`<div class="row62">${esc(r.label)}${['min','max','step'].map((k,j)=>`<label>${['Từ','Đến','Bước'][j]}<input id="${k}${i}" value="${r[k]}"></label>`).join('')}${button('delParam'+i,'Bỏ')}</div>`).join('')}
 ${d.hidden.map((v,i)=>button('unmask'+i,'Hiện lại '+esc(v))).join('')}
 <h3>Bảng đo</h3><div class="row62">${prop('ref62',channels)}${button('newCol','Thêm cột')}</div>${d.refs.map((k,i)=>`<div class="row62">${esc(channels.find(x=>x[0]===k)?.[1]||k)}<input id="col${i}" aria-label="Tên và đơn vị cột" value="${esc(d.cols[i])}">${button('delCol'+i,'Xóa cột')}</div>`).join('')}
 <div class="grid62">${opt('kind','Câu hỏi',[['number','Số'],['choice','Lựa chọn'],['comment','Nhận xét']])}${opt('rule','Quy tắc tính',[['first','Cột 1'],['ratio','Cột 1 / cột 2'],['product','Cột 1 × cột 2'],['difference','Cột 1 − cột 2'],['sum','Cột 1 + cột 2'],['fixed','Cố định']])}${field('value','Đáp án cố định hoặc chỉ số lựa chọn, từ 0')}${field('choices','Các lựa chọn, cách nhau bằng |')}${field('unit','Đơn vị kết quả')}${field('duration','Thời gian chạy (s)')}</div>`}
 <div class="grid62">${field('quantity','Đại lượng cần tìm')}${field('minimum','Số lần đo tối thiểu')}${field('tolerance','Dung sai tuyệt đối')}${field('relative','Dung sai tương đối (%)')}${['X','Y'].map((x,i)=>`<label>Trục ${x}<select id="axis${i}">${select(d.cols.map((v,j)=>[j,v]),d.graph[i])}</select></label>`).join('')}</div></section>
 <section class="box62"><h3>5. Xem trước</h3><div class="row62">${Object.keys(modes).map(k=>button('view'+k,modes[k])).join('')}</div>
 <h3>6. Phát hành</h3><div class="row62">${button('changes62','Xem thay đổi')}${button('draft62','Lưu nháp')}<button id="publish62" class="primary62">Xuất bản</button></div><p id="adminNotice" role="status"></p></section>`
 const canvas=$('cover62')
 const capture=()=>thumbnail(d,canvas)
 capture().catch(e=>notice(e.message))
 click('capture',capture)
 function collect(){
 for(let e of root.querySelectorAll('[id^="d_"]')){
 let k=e.id.slice(2),x=e.value.trim()
 d[k]=k==='lessons'?x.split(/[,;\s]+/).filter(Boolean).map(number):k==='choices'?x.split('|').filter(Boolean):typeof d[k]==='number'?number(x):x
 }
 d.steps.forEach((r,i)=>Object.assign(r,{target:+$('target'+i).value,text:$('text'+i).value}))
 if(!built){
 d.cols=d.cols.map((v,i)=>$('col'+i).value)
 d.params.forEach((r,i)=>['min','max','step'].forEach(k=>r[k]=number($(k+i).value)))
 }
 d.graph=[+$('axis0').value,+$('axis1').value]
 }
 const change=fn=>()=>{let y=scrollY;collect();fn();editor(state,file);scrollTo(0,y)}
 click('addStep',change(()=>{if(d.steps.length<5)d.steps.push({target:s.o[0]?.i,text:''})}))
 click('delStep',change(()=>{if(d.steps.length>1)d.steps.pop()}))
 click('initial62',change(()=>{d.scene=copy(file.start);file.start=null}))
 click('frame62',change(()=>d.customView=!d.customView))
 click('modify62',()=>{collect();sessionStorage.setItem(base+'editor',JSON.stringify(state));transfer(packet(s,d.title,d.view),home,'&author=1')})
 click('cover62',e=>{const a=setup(d),r=canvas.getBoundingClientRect();draw(canvas,a)
 let obj=a.s.o.slice().reverse().find(o=>hitTest(o,a.s,camera(a.view,r.width,r.height),[e.clientX-r.left,e.clientY-r.top],true))
 if(obj){$('target'+$('atStep').value).value=obj.i;draw(canvas,a,1,obj.i);notice(C[obj.k].name)}})
 click('test62',()=>{collect();validate(s);let a=setup(d);for(let j=0;j<240&&!a.done;j++)tick(a);draw(canvas,a);notice('Đã chạy thử '+a.t.toFixed(2)+' s')})
 for(let k of Object.keys(modes))click('view'+k,()=>{collect();sessionStorage.setItem(base+'preview',JSON.stringify(state));sessionStorage.setItem(base+'editor',JSON.stringify(state));location.href='/?p=lab&preview=1&mode='+k})
 click('allow62',change(()=>{
 const key=$('prop62').value,[i,k]=key.split('.'),v=find(s,+i).p[k]
 if(!d.params.some(p=>p.key===key))d.params.push({key,label:$('prop62').selectedOptions[0].text,min:spec[k].min,max:spec[k].max,step:['N','amount','mode','on'].includes(k)?1:.01})
 }))
 click('mask62',change(()=>{let k=$('prop62').value;if(!d.hidden.includes(k))d.hidden.push(k)}))
 d.hidden.forEach((v,i)=>click('unmask'+i,change(()=>d.hidden.splice(i,1))))
 d.params.forEach((v,i)=>click('delParam'+i,change(()=>d.params.splice(i,1))))
 click('newCol',change(()=>{d.refs.push($('ref62').value);d.cols.push($('ref62').selectedOptions[0].text)}))
 d.cols.forEach((v,i)=>click('delCol'+i,change(()=>{d.cols.splice(i,1);d.refs.splice(i,1)})))
 click('changes62',()=>{collect();$('adminNotice').textContent='Thay đổi so với bản phát hành · '+Object.keys(d).filter(k=>JSON.stringify(d[k])!==JSON.stringify(state.published?.[k])).join(', ')})
 for(let op of ['draft','publish'])click(op+'62',async()=>{
 collect()
 if(op==='publish'&&!built){
 validate(s);let a=setup(d)
 for(let j=0;j<4800&&!a.done;j++)tick(a)
 if(!readout(a).values.every(Number.isFinite))throw Error('Bước 4 · Chưa đo được. Kiểm tra dụng cụ hoặc kênh đo.')
 }
 const png=await capture()
 let response=await api(d.id?op:'create',{doc:JSON.stringify(d),id:d.id,rev:state.rev,png},true)
 if(!d.id&&op==='publish')response=await api('publish',{doc:JSON.stringify(d),id:response.id,rev:response.rev,png},true)
 d.id=response.id;state.rev=response.rev;state.version=response.version
 if(op==='publish')state.published=copy(d)
 sessionStorage.removeItem(base+'editor')
 $('adminNotice').textContent=(op==='draft'?'Đã lưu nháp ':'Đã xuất bản v'+state.version+' · ')+d.id
 })
}
const raw=sessionStorage.getItem(base+'author'),cache=sessionStorage.getItem(base+'editor')
if(raw){
 const f=decode(raw);sessionStorage.removeItem(base+'author')
 const state=q.has('resume')&&cache?JSON.parse(cache):custom(f)
 state.doc.scene=f.scene;state.doc.view=f.view;editor(state,f)
}else if(q.has('resume')&&cache)editor(JSON.parse(cache))
else list().catch(fail)
