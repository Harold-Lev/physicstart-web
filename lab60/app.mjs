import {catalog as C,worlds,groups,units,limitText,spec,meter,electric} from './catalog.mjs'
import {empty,add,find,copy,clamp,connect,network,timeline,clock,valid,limits} from './scene.mjs'
import {disk,decode,download} from './files.mjs'
import {paint,icon,point} from './render.mjs'
import {records} from './records.mjs'
import {mechanics} from './mechanics.mjs'
import {liquid} from './liquid.mjs'
import {meters} from './meters.mjs'
import {electricity} from './electric.mjs'
import {waves} from './waves.mjs'
import {light} from './light.mjs'
import {thermal} from './thermal.mjs'
import {field,magneticForce} from './field.mjs'
import {particle} from './particle.mjs'
const solvers=[field,electricity,magneticForce,liquid,mechanics,waves,light,thermal,particle,meters]
const root=document.getElementById('lab60'),$=id=>root.querySelector('#'+id)
const options=(list,values=list.map((x,i)=>i))=>list.map((v,i)=>`<option value="${values[i]}">${v}</option>`).join('')
const btn=(key,label)=>`<button type="button" id="${key}">${label}</button>`
const bar=(...pairs)=>pairs.map(([id,s])=>btn(id,s)).join('')
const overlays=['Lưới','Nhãn','Số đo','Vận tốc','Gia tốc','Hợp lực','Thành phần lực','Quỹ đạo','Ảnh trước','Trọng tâm','Đường điện','Đường từ','Dòng điện','Electron','Nhiệt','Năng lượng']
root.innerHTML=`<div class="labtitle"><div><small>PHYSICSTART　 /　 PHÒNG THÍ NGHIỆM</small><h1>Thí nghiệm tự do</h1></div><div>Thí nghiệm theo SGK · Đang phát triển</div></div>
<div class="tools60"><input id="name" value="Bàn thí nghiệm 1" maxlength="80" aria-label="Tên thí nghiệm">
${bar(['new','＋ Tạo mới'],['open','Mở'],['save','Lưu'],['saveas','Lưu bản khác'],['undo','↶ Hoàn tác'],['redo','↷ Làm lại'],['import','Nhập'],['export','Xuất'],['full','Toàn màn hình'],['help','Trợ giúp'])}
<input hidden type=file accept=".physlab" id="file"></div>
<div class="tools60"><select aria-label="Môi trường" id="world">${options(worlds)}</select>
${bar(['stock','Kho dụng cụ'],['props','Thuộc tính'],['env','Môi trường'],['layers','Hiển thị'])}
<select id="manual" aria-label="Chế độ"><option value="0">Khám phá</option><option value="1">Tự đo đạc</option></select>
<span id="local">Lưu trên thiết bị · Chưa đồng bộ</span></div>
<div class="desk60"><aside id="store"><input type="search" id="query" placeholder="Tìm trong 120 dụng cụ…" aria-label="Tìm dụng cụ">
<select id="group" aria-label="Nhóm"><option value="-1">Phù hợp với môi trường</option><option value="-2">Tất cả dụng cụ</option><option value="-3">★ Yêu thích</option><option value="-4">Gần đây</option>${options(groups)}</select>
<div id="shelf"></div></aside>
<div class="bench60"><canvas id="board" tabindex="0" aria-label="Bàn thí nghiệm"></canvas>
<div class="float60">${bar(['out','–'],['center','1:1'],['in','＋'],['multi','Chọn nhiều'],['snap','Căn lưới'])}</div>
<div id="status" role="status"></div></div>
<aside id="inspector"></aside></div>
<div class="tools60 foot60">${bar(['play','▶ Chạy'],['step','Tiến 1 bước'],['reset','↺ Đặt lại'],['mark','Ghi trạng thái'],['restore','Quay lại'])}
<select id="speed" aria-label="Tốc độ">${options([.1,.25,.5,1,2,5,10].map(n=>'×'+n),[.1,.25,.5,1,2,5,10])}</select>
<b id="time"></b><label>Xem lại <input id="replay" type=range min=0 max=0 value=0></label></div>
<details id="measure"><summary>Bảng đo & đồ thị</summary><div id="rec"></div></details>
<details><summary>Ghi chú thí nghiệm</summary><textarea id="note" maxlength="6000" rows=4></textarea></details>
<dialog id="popup"><button id="close">Đóng ×</button><div id="modal"></div></dialog>`
const canvas=$('board'),scope=window.PS.pref.scope,store=disk(scope),key='lab60.'+scope,read=(n)=>JSON.parse(localStorage.getItem(key+n)||'[]')
let fav=read('fav'),recent=read('recent'),s=empty(),tl=timeline(),start=null,mark=null,run=false,view=[0,0,78],sel=[],drag=null,join=null,snap=false,multi=false,flags=[0,1,2,7,12,14],dirty=false,ghost=null,trails={},draw=true,last=0,low=false,waitSave,revision=0
const active=()=>find(s,sel[0]),say=m=>{$('status').textContent=m},click=(id,fn)=>$(id).onclick=async()=>{try{await fn()}catch(e){say(e.message)}}
const rec=records($('rec'),()=>s,say,()=>touch())
const format=v=>Math.abs(v)<1e-14?0:Number(v.toPrecision(5))
function pause(v=false){run=v;$('play').textContent=run?'Ⅱ Tạm dừng':'▶ Chạy';ghost=null;draw=true}
function touch(){dirty=true;revision++;draw=true;clearTimeout(waitSave);waitSave=setTimeout(()=>autosave(),1600)}
function edit(){pause();tl.edit(s);if(!s.t)start=null;touch()}
function refresh(){draw=true;ghost=null;join=null;$('world').value=s.e.world;$('manual').value=s.e.manual;inspect();rec.update();shelf()}
function create(k,x,y){
 edit();let obj=add(s,k,x??view[0]+(s.o.length%4-1.5)*.85,y??view[1]+.8-Math.floor(s.o.length/4)%3*.8)
 recent=[k,...recent.filter(v=>v!==k)].slice(0,12);localStorage.setItem(key+'recent',JSON.stringify(recent))
 sel=[obj.i];refresh();say(C[k].tip);root.classList.remove('showstock')
}
const norm=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d')
function shelf(){
 const g=+$('group').value,q=norm($('query').value),p=$('shelf');p.textContent=''
 let list=C.slice(1).filter(d=>q?norm(d.name+' '+d.k).includes(q):g===-1?d.world<0||d.world===s.e.world||s.e.world===1&&d.world===0||[5,6].includes(s.e.world)&&electric(d.k):g===-2||g===-3&&fav.includes(d.k)||g===-4&&recent.includes(d.k)||d.group===g)
 list.sort((a,b)=>g===-4?recent.indexOf(a.k)-recent.indexOf(b.k):Number(b.world===s.e.world)-Number(a.world===s.e.world))
 for(let d of list){
 let el=document.createElement('div');el.className='tool60';el.innerHTML=`<button draggable="true" data-id="${d.k}"><canvas width="70" height="60"></canvas>${d.name}</button><button aria-label="Yêu thích">${fav.includes(d.k)?'★':'☆'}</button>`
 el.title=d.model+'. '+d.tip;icon(el.querySelector('canvas'),d.k)
 el.firstChild.onclick=()=>{try{create(d.k)}catch(e){say(e.message)}};el.firstChild.ondragstart=e=>e.dataTransfer.setData('text/plain','lab'+d.k)
 el.lastChild.onclick=()=>{fav=fav.includes(d.k)?fav.filter(v=>v!==d.k):[d.k,...fav];localStorage.setItem(key+'fav',JSON.stringify(fav));shelf()}
 p.append(el)}
 if(!list.length)p.textContent='Chưa có dụng cụ phù hợp.'
}
$('group').onchange=$('query').oninput=shelf
$('world').onchange=e=>{edit();s.e.world=+e.target.value;$('group').value=-1;$('query').value='';refresh();say(limitText[s.e.world])}
$('manual').onchange=e=>{edit();s.e.manual=+e.target.value;refresh()}
function numberField(box,k,obj,setting=false){
 let def=spec[k]||{},[lo,hi]=limits[k]||[def.min,def.max],u=def.unit||'',units={m:['cm',100],kg:['g',1000],rad:['°',180/Math.PI],s:['ms',1000],F:['µF',1e6],C:['µC',1e6],'m³':['L',1000],Pa:['kPa',.001],K:['°C',1],H:['mH',1e3],Ω:['kΩ',.001]}[u]
 let row=document.createElement('div'),caption=setting?{g:'g · m/s²',angle:'Hướng g · rad',drag:'Cản · kg/s',friction:'Ma sát',density:'Mật độ · kg/m³',pressure:'Áp suất · Pa',temp:'Nhiệt độ · K',error:'Sai số ±',resolution:'Độ chia',dt:'Bước · s'}[k]:def.title
 row.className='row60';row.innerHTML=`<label>${caption}<input type=number step=any></label>${units?'<select>'+options([u,units[0]])+'</select>':'<span>'+u+'</span>'}<input aria-label="${caption}" type=range step=any min="${lo}" max="${hi}">`
 let [f,r]=row.querySelectorAll('input'),unit=row.querySelector('select'),factor=1,offset=0
 function fill(){f.value=+(obj[k]*factor+offset).toPrecision(10);r.value=obj[k];f.min=lo*factor+offset;f.max=hi*factor+offset}
 if(unit)unit.onchange=()=>{factor=+unit.value?units[1]:1;offset=+unit.value&&u==='K'?-273.15:0;fill()}
 function assign(n,remember){try{if(['on','mode','amount','N'].includes(k)&&!remember)n=Math.round(n);valid(k,n);if(remember)edit();else touch();obj[k]=n;if(!setting&&active()){active().s={};active().d={}};fill();say('Đã chỉnh '+caption)}catch(e){fill();say(e.message)}}
 f.onchange=()=>assign((f.valueAsNumber-offset)/factor,true);r.onpointerdown=()=>edit();r.oninput=()=>{pause();assign(+r.value,false)}
 fill();box.append(row)
}
function inspect(){
 let el=$('inspector'),o=active()
 el.innerHTML=`<select id="choose" aria-label="Chọn vật"><option value="0">Chọn vật trên bàn</option>${options(s.o.map(z=>'#'+z.i+' '+C[z.k].name),s.o.map(z=>z.i))}</select>`
 $('choose').value=o?.i||0;$('choose').onchange=e=>select(+e.target.value,0)
 if(!o){el.insertAdjacentHTML('beforeend','<h3>Bắt đầu từ đâu?</h3><p>Chọn dụng cụ ở kho rồi kéo đến vị trí mong muốn. Chạm hai chấm tròn để nối.</p><p>Kéo nền để di chuyển. Dùng ＋ và − để đổi tỉ lệ.</p><small>'+limitText[s.e.world]+'</small>');return}
 const d=C[o.k],net=network(s)
 el.insertAdjacentHTML('beforeend',`<h3>${d.name} · ${o.i}</h3><div id="reading"></div><div class="tools60">${bar(['lock',o.locked?'Mở khóa':'Khóa kéo'],['fix',o.fixed?'Thả tự do':'Cố định'],['clone','Nhân bản'],['remove','Xóa'])}</div>
 <details open><summary>Kết nối</summary><div id="edges"></div><select id="port">${options(['A','B','C','D'].slice(0,d.ports))}</select><select id="dest"><option value="">Chọn đích và cổng</option></select>${btn('wire','Nối')}</details>
 <details><summary>Cách sử dụng</summary><p>${d.model}. ${d.tip}</p><p>Đặt tâm bằng X, Y. Nếu cần nối, chọn cổng, chọn đích rồi bấm Nối. Tiến một bước để cập nhật số liệu. ${meter(o.k)?'Đọc giá trị read ở đầu bảng. Nếu vượt thang, kiểm tra đơn vị và giới hạn.':'Chạm dấu × để tháo liên kết. Dấu ! báo cần kiểm tra.'}</p><p>${limitText[d.world<0?s.e.world:d.world]}</p></details><div id="parameters"></div>`)
 for(let other of s.o)if(other!==o&&compatible(o,other))for(let j=0;j<C[other.k].ports;j++)$('dest').add(new Option('#'+other.i+' '+C[other.k].name+' · '+'ABCD'[j],other.i+','+j))
 click('wire',()=>{if(!$('dest').value)throw Error('Chọn đích tương thích.');let [i,j]=$('dest').value.split(',').map(Number);link(o,find(s,i),+$('port').value,j)})
 s.links.forEach(([i,u,j,v],n)=>{if(i!==o.i&&j!==o.i)return;let b=document.createElement('button');b.textContent=`#${i}${'ABCD'[u]} ↔ #${j}${'ABCD'[v]} ×`;b.onclick=()=>{edit();s.links.splice(n,1);refresh()};$('edges').append(b)})
 if(![16,17,18,26,27,32,33,34,35,37,43,49,50,51,54,81,82,107,108,113].includes(o.k))$('fix').hidden=true
 if(!$('dest').options[1]){$('wire').disabled=true;$('dest').options[0].text='Chưa có đích phù hợp'}
 for(let k of Object.keys(o.p))numberField($('parameters'),k,o.p)
 click('remove',()=>{edit();s.links=s.links.filter(([i,,j])=>!sel.includes(i)&&!sel.includes(j));s.o=s.o.filter(t=>!sel.includes(t.i));sel=[];refresh()})
 click('clone',()=>{edit();let z=add(s,o.k);z.p={...o.p,x:o.p.x+.4,y:o.p.y+.4};z.fixed=o.fixed;sel=[z.i];refresh()})
 for(let [id,k] of [['lock','locked'],['fix','fixed']])click(id,()=>{edit();o[k]=!o[k];refresh()})
}
import {compatible} from './scene.mjs'
function link(a,b,u,v){try{edit();connect(s,a,b,u,v);refresh();say('Đã nối. Chạm liên kết trong Thuộc tính để tháo.')}catch(e){say(e.message)}join=null}
function select(i,u){
 if(join&&i&&join.i!==i){link(find(s,join.i),find(s,i),join.u,u);return}
 sel=i?[i,...(multi?sel.filter(k=>k!==i):[])]:[];join=null;inspect();draw=true
}
const coord=e=>{let b=canvas.getBoundingClientRect();return [view[0]+(e.clientX-b.left-b.width/2)/view[2],view[1]-(e.clientY-b.top-b.height/2)/view[2]]}
canvas.ondragover=e=>e.preventDefault()
canvas.ondrop=e=>{e.preventDefault();let m=/^lab(\d+)$/.exec(e.dataTransfer.getData('text/plain'));if(m&&C[+m[1]])try{create(+m[1],...coord(e))}catch(err){say(err.message)}}
canvas.onpointerdown=e=>{
 let [x,y]=coord(e),z=view[2],obj=null
 for(let o of s.o.slice().reverse()){
 for(let u=0;u<C[o.k].ports;u++){
 let [a,b]=point(o,u,z)
 if(Math.hypot(a-x,b-y)*z<10){
 if(join)link(find(s,join.i),o,join.u,u);else{select(o.i,u);join={i:o.i,u};say('Chọn điểm nối thứ hai hoặc chạm nền để hủy.')}return}}
 if(!obj&&Math.hypot(o.p.x-x,o.p.y-y)<Math.max(18/z,o.p.r||.22))obj=o
 }
 if(join&&obj){select(obj.i,0);return}
 select(obj?.i,0);canvas.setPointerCapture(e.pointerId)
 drag={obj,x:e.clientX,y:e.clientY,moved:false}
}
canvas.onpointermove=e=>{
 if(!drag)return;let dx=(e.clientX-drag.x)/view[2],dy=(drag.y-e.clientY)/view[2]
 if(!drag.moved){if(Math.hypot(dx,dy)*view[2]<2)return;if(drag.obj)edit();drag.moved=true}
 drag.x=e.clientX;drag.y=e.clientY
 if(drag.obj){for(let o of s.o)if(sel.includes(o.i)&&!o.locked){o.p.x+=dx;o.p.y+=dy}}
 else{view[0]-=dx;view[1]-=dy}draw=true
}
canvas.onpointerup=canvas.onpointercancel=()=>{if(drag?.moved){if(snap&&drag.obj)for(let i of sel){let o=find(s,i);if(o&&!o.locked)for(let k of ['x','y'])o.p[k]=Math.round(o.p[k]*4)/4}touch();inspect()}drag=null}
function zoom(by){view[2]=clamp(view[2]*by,5,600);touch()}
canvas.onwheel=e=>{e.preventDefault();zoom(e.deltaY>0?.9:1.1)}
click('in',()=>zoom(1.2));click('out',()=>zoom(1/1.2));click('center',()=>{view=[0,0,78];touch()})
click('multi',()=> $('multi').classList.toggle('yes',multi=!multi))
click('snap',()=> $('snap').classList.toggle('yes',snap=!snap))
click('stock',()=>{root.classList.remove('showprops');root.classList.toggle('showstock')})
click('props',()=>{root.classList.remove('showstock');root.classList.toggle('showprops')})
function popup(title){pause();$('modal').innerHTML='<h2>'+title+'</h2>';if(!$('popup').open)$('popup').showModal();return $('modal')}
click('close',()=>$('popup').close())
click('env',()=>{
 let el=popup('Môi trường'),w=s.e.world
 if([0,1].includes(w)){
 let q=document.createElement('select');q.innerHTML=options(['Tùy chỉnh','Trái Đất','Mặt Trăng','Sao Hỏa','Sao Mộc','Không trọng lực']);el.append(q)
 q.onchange=()=>{if(+q.value){edit();s.e.g=[0,9.81,1.62,3.71,24.79,0][+q.value];$('env').click()}}
 }
 let keys=[['g','angle','friction','drag','density'],['g','pressure','drag','density'],['temp'],[],[],['temp','pressure'],[],[]][w]
 for(let k of [...keys,'dt','resolution','error'])numberField(el,k,s.e,true)
 el.insertAdjacentHTML('beforeend','<label><input type=checkbox id="noise"> Đo có sai số</label><p>'+limitText[w]+'</p>')
 $('noise').checked=!!s.e.noise;$('noise').onchange=e=>{edit();s.e.noise=+e.target.checked}
})
click('layers',()=>{let p=popup('Hiển thị');let info=document.createElement('p');info.textContent='Kéo nền để đổi gốc nhìn. Mũi tên xanh lam là vận tốc, vàng là gia tốc, đỏ là hợp lực, tím là trọng lực và xanh ngọc là tổng lực còn lại.';p.append(info);overlays.forEach((v,i)=>{let l=document.createElement('label');l.innerHTML='<input type=checkbox> '+v;l.firstChild.checked=flags.includes(i);l.firstChild.onchange=e=>{flags=e.target.checked?[...flags,i]:flags.filter(x=>x!==i);touch()};p.append(l)})})
function begin(){if(!s.o.length)throw Error('Hãy thêm ít nhất một dụng cụ.')
 if(!start){tl.edit(s);start=copy(s);touch()}}
click('play',()=>{begin();pause(!run);if(!run){inspect();rec.update();touch()}})
click('step',()=>{pause();begin();let safe=copy(s);try{clock(s,s.e.dt,solvers)}catch(e){s=safe;refresh();throw e}rec.update();rec.tick();touch();inspect()})
click('mark',()=>{mark=copy(s);say('Đã ghi trạng thái trong phiên này.')})
click('restore',()=>{if(!mark)throw Error('Hãy ghi trạng thái trước.');edit();s=copy(mark);trails={};refresh()})
click('reset',()=>{if(!start)return;edit();s=start;start=null;trails={};rec.reset();refresh()})
for(let id of ['undo','redo'])click(id,()=>{pause();s=tl.back(s,id==='redo');sel=[];join=null;trails={};refresh();touch()})
$('speed').value=1;$('speed').onchange=touch
$('replay').oninput=e=>{pause();ghost=tl.frames()[+e.target.value];say('Xem lại · '+(ghost?.t||0).toFixed(2)+' s. Chạy để trở về hiện tại.')}
click('full',()=>document.fullscreenElement?document.exitFullscreen():root.requestFullscreen())
function packet(include=true){return {schema:'physlab',version:1,name:$('name').value.trim()||'Chưa đặt tên',note:$('note').value,scene:s,start,view,flags,speed:+$('speed').value,channels:rec.channels(),data:include?rec.data():[]}}
async function autosave(){
 if(!dirty)return
 let n=revision
 try{await store('put','@',copy(packet()));if(n===revision)dirty=false;$('local').textContent='Đã lưu nháp trên máy · Chưa đồng bộ'}catch(e){say('Chưa lưu được · '+e.message)}
}
function load(f){pause();s=f.scene;start=f.start;mark=null;view=f.view;flags=f.flags||[0,1,2,7,12,14];$('speed').value=f.speed||1;$('name').value=f.name;$('note').value=f.note;tl=timeline();sel=[];join=null;trails={};rec.load(f.data,f.channels);refresh();touch()}
async function save(other){
 let f=copy(packet()),name=other?prompt('Tên bản mới',f.name+' (2)'):f.name
 if(!name)return;name=name.trim().slice(0,80)
 if(!name||name==='@')throw Error('Tên không hợp lệ.')
 if(await store('get',name)&&!confirm('Ghi đè '+name+'?'))return
 f.name=name;await store('put',name,f);$('name').value=name;say('Đã lưu '+name+' trên máy này.');touch()
}
click('save',()=>save(false));click('saveas',()=>save(true))
click('open',async()=>{
 let p=popup('Bàn trên thiết bị'),list=await store('getAllKeys')
 for(let k of list){
 let row=document.createElement('p');p.append(row)
 for(let text of [k==='@'?'Bản nháp':k,...(k==='@'?[]:['Đổi tên']),'Xóa']){
 let b=document.createElement('button');b.textContent=text;row.append(b);b.onclick=async()=>{
 try{
 if(b===row.firstChild){let f=await store('get',k);load(decode(JSON.stringify(f)));$('popup').close();return}
 if(text==='Đổi tên'){let n=prompt('Tên mới',k)?.trim().slice(0,80);if(!n||list.includes(n)||n==='@')return;let f=await store('get',k);f.name=n;await store('put',n,f)}
 else if(!confirm('Xóa vĩnh viễn bản lưu '+k+'?'))return
 await store('delete',k);row.remove();$('open').click()
 }catch(e){say(e.message)}}}}
 if(!list.length)p.append('Chưa có bản lưu.')
})
$('note').oninput=$('name').oninput=touch
click('new',()=>{if(s.o.length&&!confirm('Thay bàn đang mở và bản nháp? Hãy lưu riêng trước nếu cần.'))return;load({scene:empty(),view:[0,0,78],name:'Bàn mới',note:'',data:[],start:null})})
click('export',()=>{popup('Xuất thí nghiệm').insertAdjacentHTML('beforeend','<label><input type=checkbox id="inc" checked> Kèm dữ liệu</label>'+bar(['json','Tệp .physlab'],['png','Ảnh PNG'],['csvout','CSV']));click('json',()=>{let f=packet($('inc').checked),raw=JSON.stringify(f);decode(raw);download(new Blob([raw]),f.name+'.physlab')});click('png',()=>canvas.toBlob(b=>download(b,'ban.png')));click('csvout',rec.csv)})
click('import',()=>$('file').click())
$('file').onchange=async e=>{let f=e.target.files[0];e.target.value='';if(!f)return;try{if(f.size>4e6)throw Error('Tối đa 4 MB');let data=decode(await f.text());if(!s.o.length||confirm('Thay bàn hiện tại?'))load(data)}catch(err){say(err.message)}}
function help(i=0){
 let p=popup('Làm quen · '+(i+1)+'/4')
 p.insertAdjacentHTML('beforeend','<p>'+['Chọn môi trường rồi bấm tên dụng cụ hoặc kéo vào bàn. Thử thêm một quả cầu.','Mở Thuộc tính để đặt vị trí, góc và vận tốc. Nối bằng hai chấm tròn hoặc chọn hai cổng trong bảng. Chạm nền để hủy.','Bấm Chạy, dừng rồi chọn thêm cảm biến. Đặt lại trở về trước lần chạy đầu. Bấm Ghi trạng thái để giữ một mốc trong phiên.','Mở Bảng đo & đồ thị. Mỗi bản lưu chỉ có trên trình duyệt này. Xuất .physlab để chuyển máy.'][i]+'</p>'+btn('next',i===3?'Bắt đầu':'Tiếp theo →')+'<p>'+limitText[s.e.world]+'</p>')
 localStorage.setItem(key+'tour','1');click('next',()=>i===3?$('popup').close():help(i+1))
}
click('help',()=>help())
let lastUI=0,lastSave=0,slow=0
function frame(t){
 let dt=Math.min(.1,(t-last)/1000);last=t
 if(run)try{
 tl.advance(s,dt*Number($('speed').value),[(state,h,net)=>{for(let f of solvers)f(state,h,net);rec.tick(h)}])
 draw=true;if(t-lastSave>4000){dirty=true;autosave();lastSave=t}
 if(dt>.04&&++slow>12)low=true
 }catch(e){pause();s=copy(tl.frames().slice(-1)[0]||start);refresh();say(e.message)}
 if(draw&&(!run||!low||t-lastUI>30)){
 paint(canvas,ghost||s,view,sel,flags,trails,low,join);draw=false
 $('time').textContent=(ghost||s).t.toFixed(3)+' s'
 let o=active(),el=$('reading')
 if(o&&el)el.textContent=(o.warn?o.warn+' · ':'')+(s.e.manual&&!meter(o.k)?'Dùng đầu đo':Object.entries(o.d).filter(([k])=>!k.startsWith('_')&&(!s.e.manual||k==='read')).map(([k,v])=>k+' '+format(v)+' '+(k==='read'?o.unit||'':units[k]||'')).join(' · ')||'Chờ chạy')
 if(!ghost){$('replay').max=Math.max(0,tl.frames().length-1);$('replay').value=$('replay').max}
 lastUI=t
 }
 rec.draw(t);requestAnimationFrame(frame)
}
new ResizeObserver(()=>draw=true).observe(canvas)
window.addEventListener('pagehide',()=>{if(run)dirty=true;autosave()});
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(run)dirty=true;pause();autosave()}})
refresh();requestAnimationFrame(frame)
store('get','@').then(f=>{if(f&&!dirty&&confirm('Tiếp tục phiên thí nghiệm trước trên thiết bị này?'))load(decode(JSON.stringify(f)));else if(!localStorage.getItem(key+'tour'))help()}).catch(e=>say(e.message))
