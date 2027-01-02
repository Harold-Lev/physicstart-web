import {catalog as C,worlds,groups,units,limitText,spec,meter,electric} from './catalog.mjs'
import {empty,add,find,copy,clamp,connect,network,timeline,clock,valid,limits} from './scene.mjs'
import {disk,decode,download} from './files.mjs'
import {paint} from './render.mjs'
import art from './art.mjs'
import {main,aliases,title,code,camera,model,pos,port,physical,cord,partners,plus,polar,sub,dist} from './geometry.mjs'
import {attach,detach,follow,suggest,settle} from './assemble.mjs'
import {controls} from './gesture.mjs'
import {ready,requestPaint} from './sprites.mjs'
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
const btn=(key,label)=>`<button type="button" id="${key}" aria-label="${label}">${label}</button>`
const bar=(...pairs)=>pairs.map(([id,s])=>btn(id,s)).join('')
const overlays=[null,'Mạt sắt',null,'Vận tốc','Gia tốc','Hợp lực','Thành phần lực','Quỹ đạo','Ảnh trước','Trọng tâm','Đường điện','Đường từ','Dòng điện','Electron','Nhiệt','Năng lượng']
root.innerHTML=`<div class="labtitle"><div><h1>Thí nghiệm tự do</h1></div><span id="local">Lưu trên thiết bị</span></div>
<div class="tools60 files61"><input id="name"  value="Bàn thí nghiệm 1" maxlength="80" aria-label="Tên thí nghiệm">
${bar(['new','＋ Tạo mới'],['open','Mở'],['save','Lưu của tôi'],['saveas','Lưu bản khác'],['undo','↶ Hoàn tác'],['redo','↷ Làm lại'],['import','Nhập'],['export','Xuất'],['full','Toàn màn hình'],['help','Trợ giúp'])}
<button id="extra" aria-expanded="false">Thêm ▾</button><input hidden type=file accept=".physlab" id="file"></div>
<div class="tools60 setup61"><select aria-label="Môi trường" id="world">${options(worlds)}</select>
${bar(['stock','Kho dụng cụ'],['props','Thuộc tính'],['env','Môi trường'],['layers','Hiển thị'])}
<select id="manual" aria-label="Chế độ"><option value="0">Khám phá</option><option value="1">Tự đo đạc</option></select>
<label class="tip61"><input type=checkbox id="tips" checked> Gợi ý</label>
${bar(['identify','Xác định dụng cụ'],['cycle','Đổi đích'])}</div>
<div class="desk60"><aside id="store"><div class="panelHead">Kho dụng cụ <button id="fold" aria-label="Thu gọn kho">‹</button></div><input type="search" id="query" placeholder="Tìm dụng cụ hoặc mã…" aria-label="Tìm dụng cụ">
<select id="group" aria-label="Nhóm"><option value="-1">Ưu tiên môi trường này</option><option value="-2">Tất cả dụng cụ</option><option value="-3">★ Yêu thích</option><option value="-4">Gần đây</option>${options(groups)}</select>
<div id="shelf"></div></aside>
<div class="bench60"><canvas id="board" tabindex="0" aria-label="Bàn thí nghiệm"></canvas>
<div class="float60">${bar(['out','–'],['center','100%'],['in','＋'],['multi','Chọn nhiều'],['snap','Tắt hút'],['angle15','15°'])}</div>
<div id="tooltip" hidden></div><div id="status" role="status"></div></div>
<aside id="inspector"></aside></div>
<div class="tools60 foot60">${bar(['play','▶ Chạy'],['step','Tiến 1 bước'],['reset','↺ Đặt lại'],['mark','Ghi trạng thái'],['restore','Quay lại'])}
<select id="speed" aria-label="Tốc độ">${options([.1,.25,.5,1,2,5,10].map(n=>'×'+n),[.1,.25,.5,1,2,5,10])}</select>
<b id="time"></b><label>Xem lại <input id="replay" type=range min=0 max=0 value=0></label></div>
<details id="measure"><summary>Ghi số liệu và đồ thị</summary><div id="rec"></div></details>
<details><summary>Ghi chú thí nghiệm</summary><textarea id="note" maxlength="6000" rows=4></textarea></details>
<dialog id="popup"><button id="close">Đóng ×</button><div id="modal"></div></dialog>`
const canvas=$('board'),scope=window.PS.pref.scope,store=disk(scope),key='lab60.'+scope,read=(n)=>JSON.parse(localStorage.getItem(key+n)||'[]')
let fav=read('fav'),recent=read('recent'),s=empty(),tl=timeline(),start=null,mark=null,run=false,view=[0,0,78],sel=[],multi=false,flags=[12,14],dirty=false,ghost=null,trails={},draw=true,last=0,low=false,waitSave,revision=0
const ui={snap:true,tips:!read('noTip').length,touch:matchMedia('(pointer:coarse)').matches}
let toast
const active=()=>find(s,sel[0]),say=m=>{clearTimeout(toast);$('status').textContent=m;toast=setTimeout(()=>$('status').textContent='',3400)},click=(id,fn)=>$(id).onclick=async()=>{try{await fn()}catch(e){say(e.message)}}
const rec=records($('rec'),()=>s,say,()=>touch())
const format=v=>Math.abs(v)<1e-14?0:Number(v.toPrecision(5))
function pause(v=false){run=v;$('play').textContent=run?'Ⅱ Tạm dừng':'▶ Chạy';ghost=null;draw=true}
function touch(){dirty=true;revision++;draw=true;clearTimeout(waitSave);waitSave=setTimeout(()=>autosave(),1600)}
function edit(){pause();tl.edit(s);if(!s.t)start=null;touch()}
function refresh(){draw=true;ghost=null;if(!s.links.includes(ui.wire))ui.wire=null;$('world').value=s.e.world;$('manual').value=s.e.manual;inspect();rec.update();shelf()}
function create(k,x,y,alt=false){
 let prev=copy(s)
 try{
 pause();ui.wire=null;ui.pending=null;let obj=add(s,k,x,y)
 obj.ui={}
 if(k===101)obj.p.cp=900
 if(k===62||k===63)obj.p.a=-Math.PI/2
 if(k===75)obj.p.a=Math.PI/2
 if(k===113)obj.ui.slide=1
 if([16,17].includes(k))obj.ui.fluid=.002
 if(k===18)obj.p.r=.205
 if(k===19)obj.p.l=4
 if(k===22)obj.p.a=0
 if(k===90)obj.ui.tap=.5
 if(k===31)obj.ui.span=obj.p.l
 if([24,31].includes(k))obj.ui.hooks=1
 if(k===107)obj.p.M=-Math.abs(obj.p.M)
 if(k===108)obj.fixed=true
 let m=ui.snap&&!alt&&suggest(s,obj,camera(view,canvas.clientWidth,canvas.clientHeight),ui.touch?22:12)[0]
 if(m)settle(s,obj,m)
 changed(prev)
 recent=[k,...recent.filter(v=>v!==k)].slice(0,12);localStorage.setItem(key+'recent',JSON.stringify(recent))
 sel=[obj.i];refresh();say(m?.text||C[k].tip);root.classList.remove('showstock')
 }catch(e){s=prev;refresh();say(e.message)}
}
const norm=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d')
function shelf(){
 const g=+$('group').value,q=norm($('query').value),p=$('shelf');p.textContent=''
 let matches=Object.keys(aliases).map(Number).filter(k=>q&&norm(C[k].name+' '+code(k)+(k===32?' Đệm đàn hồi':'')).includes(q))
 const relevant=k=>C[k].world===s.e.world||[5,6].includes(s.e.world)&&electric(k)
 let list=main.filter(k=>q?norm(title(k)+' '+code(k)+' '+C[k].name).includes(q)||matches.some(i=>aliases[i]===k):g===-1||g===-2||g===-3&&fav.includes(k)||g===-4&&recent.includes(k)||C[k].group===g)
 if(g===-4)list.sort((a,b)=>recent.indexOf(a)-recent.indexOf(b))
 if(g===-1)list.sort((a,b)=>Number(relevant(b))-Number(relevant(a)))
 for(let i of matches){
 let b=document.createElement('button');b.className='alias61';b.textContent=C[i].name+' → '+(redirect[i]||title(aliases[i]))
 b.onclick=()=>redirectTo(i);p.append(b)
 }
 for(let k of list){
 let d=C[k],el=document.createElement('div'),j=art[k].tile
 el.className='tool60';el.innerHTML=`<button draggable="true" data-id="${k}" aria-pressed="${ui.pending===k}"><span class="thumb" style="background-position:${j%10*100/9}% ${Math.floor(j/10)*100/9}%"></span><span class="toolname">${title(k)}</span></button><button aria-label="Yêu thích ${title(k)}">${fav.includes(k)?'★':'☆'}</button>`
 el.title=code(k)+' · '+d.model+'. '+d.tip
 el.firstChild.onclick=()=>{ui.cancel();ui.pending=k;root.classList.remove('showstock','showprops');say(title(k)+' · Chạm lên bàn để đặt.');canvas.focus({preventScroll:true});shelf()}
 el.firstChild.ondragstart=e=>{e.dataTransfer.setData('text/plain','lab'+k);e.dataTransfer.effectAllowed='copy'}
 el.lastChild.onclick=()=>{fav=fav.includes(k)?fav.filter(v=>v!==k):[k,...fav];localStorage.setItem(key+'fav',JSON.stringify(fav));shelf()}
 p.append(el)}
 if(!list.length)p.textContent='Chưa có dụng cụ phù hợp.'
}
$('group').onchange=$('query').oninput=shelf
$('world').onchange=e=>{edit();s.e.world=+e.target.value;$('group').value=-1;$('query').value='';refresh();say(limitText[s.e.world])}
$('manual').onchange=e=>{edit();s.e.manual=+e.target.value;refresh()}
function numberField(box,k,obj,setting=false,custom=null){

 let def=custom||spec[k]||{},[lo,hi]=limits[k]||[def.min,def.max],u=k==='angle'?'rad':def.unit||'',units={m:['cm',100],kg:['g',1000],rad:['°',180/Math.PI],s:['ms',1000],F:['µF',1e6],C:['µC',1e6],'m³':['L',1000],Pa:['kPa',.001],K:['°C',1],H:['mH',1e3],Ω:['kΩ',.001]}[u]
 let row=document.createElement('div'),caption=setting?{g:'g · m/s²',angle:'Hướng trọng lực',drag:'Cản · kg/s',friction:'Ma sát',density:'Mật độ · kg/m³',pressure:'Áp suất · Pa',temp:'Nhiệt độ · K',error:'Sai số ±',resolution:'Độ chia',dt:'Bước · s'}[k]:(k==='l'&&active()?.k===31?'Chiều dài tự nhiên':k==='l'&&active()?.k===83?'Khoảng hai bản':def.title)
 row.className='row60';row.innerHTML=`<label>${caption}<input type=text inputmode=decimal autocomplete=off></label>${units?'<select>'+options([u,units[0]])+'</select>':'<span>'+u+'</span>'}<input aria-label="${caption}" type=range step=any min="${lo}" max="${hi}">`
 let [f,r]=row.querySelectorAll('input'),unit=row.querySelector('select'),factor=1,offset=0
 function fill(){f.value=+(obj[k]*factor+offset).toPrecision(10);r.value=obj[k];f.min=lo*factor+offset;f.max=hi*factor+offset}
 row.dataset.param=k;row.fill=fill;if(u==='rad'){unit.value=1;factor=180/Math.PI;fill()}
 if(unit)unit.onchange=()=>{factor=+unit.value?units[1]:1;offset=+unit.value&&u==='K'?-273.15:0;fill()}
 function assign(n,remember){try{if(['on','mode','amount','N'].includes(k)&&!remember)n=Math.round(n);if(!Number.isFinite(n)||n<lo||n>hi)throw Error('Giá trị ngoài khoảng cho phép.');if(!custom)valid(k,n);if(remember)edit();else touch();obj[k]=n;if(!setting&&active()){
 let o=active();o.d={};if(['V','U','T','amount','amp','phase','C','L'].includes(k))o.s={}
 if(k==='a'&&o.ui?.parent)o.ui.da=n-find(s,o.ui.parent).p.a
 follow(s);if(electric(o.k))previewDC()
 };fill();say('Đã chỉnh '+caption)}catch(e){fill();say(e.message)}}
 f.onchange=()=>assign(f.value.trim()? (Number(f.value.replace(',','.'))-offset)/factor:NaN,true)
 let began=false;r.onpointerdown=()=>{edit();began=true};r.oninput=()=>{pause();assign(+r.value,!began)};r.onchange=r.onpointercancel=()=>began=false
 fill();box.append(row)
}
const redirect={2:'Thước thẳng · Đo hai mốc',11:'Cảm biến vị trí · Vận tốc',15:'Ghi số liệu',20:'Mặt phẳng nghiêng · Mặt ngang',26:'Ròng rọc · Di động',32:'Khối hộp · Độ đàn hồi',33:'Khối hộp · Dính sau va chạm',39:'Máng trượt · Ít ma sát',40:'Ghi số liệu · Công suất',42:'Bể · Khối lượng riêng',43:'Quả cầu · Thể tích',50:'Lò xo · Lắp ngang',51:'Lò xo · Lắp đứng',54:'Chọn nhiều con lắc đơn · Ghép',55:'Đồng hồ · Đo chu kì',56:'Cảm biến vị trí · Li độ',59:'Máy kích thích · Phát sóng',82:'Điện tích điểm · Thử',87:'Kéo cọc pin tới cọc đích',110:'Hiển thị · Mạt sắt'}
function redirectTo(i){
 root.classList.remove('showstock')
 if(i===110){if(!flags.includes(1))flags.push(1);touch();say('Đã bật Mạt sắt.');return}
 if([15,40].includes(i)){$('measure').open=true;$('measure').scrollIntoView();if(i===40&&active())rec.add(active().i+'.P');return}
 if(i===87){say(redirect[87]);return}
 ui.pending=aliases[i];say(redirect[i]+' · Chạm bàn rồi chọn trong Thuộc tính.');canvas.focus({preventScroll:true})
}
const narrow=()=>matchMedia('(max-width:980px)').matches
function toggleStock(){
 root.classList.remove('showprops')
 let closed=narrow()?!root.classList.toggle('showstock'):root.classList.toggle('folded')
 localStorage.setItem(key+'closed',JSON.stringify(closed?[1]:[]))
}
if(read('closed').length)root.classList.add('folded')
click('extra',()=>{let open=root.classList.toggle('expanded61');$('extra').textContent=open?'Thu gọn ▴':'Thêm ▾';$('extra').setAttribute('aria-expanded',String(open))})
click('stock',toggleStock);click('fold',toggleStock)
click('props',()=>{root.classList.remove('showstock');root.classList.toggle(narrow()?'showprops':'noProps')})
$('tips').checked=ui.tips
$('tips').onchange=e=>{ui.tips=e.target.checked;localStorage.setItem(key+'noTip',JSON.stringify(ui.tips?[]:[1]))}
click('identify',()=>{if(active())say(title(active().k));else {ui.identify=true;say('Chạm một dụng cụ để xem tên.')}})
click('cycle',()=>ui.cycle())
click('in',()=>{ui.zoom(1.25);touch()});click('out',()=>{ui.zoom(.8);touch()});click('center',()=>{view=[0,0,78];touch()})
click('multi',()=> $('multi').classList.toggle('yes',multi=!multi))
click('angle15',()=> $('angle15').classList.toggle('yes',ui.angle=!ui.angle))
click('snap',()=>{$('snap').classList.toggle('yes',ui.snap=!ui.snap);$('snap').textContent=ui.snap?'Tắt hút':'Bật hút'})
let stepSize=.05
function inspect(){
 const el=$('inspector'),o=active()
 el.innerHTML=`<div class="panelHead">Thuộc tính<button id="foldProps" aria-label="Đóng thuộc tính">›</button></div><select id="choose" aria-label="Chọn vật"><option value="0">Chọn vật trên bàn</option>${options(s.o.map(z=>title(z.k)+' · '+z.i),s.o.map(z=>z.i))}</select>`
 click('foldProps',()=>$('props').click())
 $('choose').value=o?.i||0;$('choose').onchange=e=>{ui.wire=null;select(+e.target.value)}
 if(ui.wire){
 let [i,u,j,v]=ui.wire;el.insertAdjacentHTML('beforeend','<h3>Dây nối</h3><p>'+title(find(s,i).k)+' · '+(u+1)+' ↔ '+title(find(s,j).k+'')+' · '+(v+1)+'</p>'+btn('cut','Tháo dây'))
 click('cut',()=>{edit();detach(s,ui.wire);ui.wire=null;previewDC();refresh()});return
 }
 if(!o){el.insertAdjacentHTML('beforeend','<h3>Lắp thí nghiệm</h3><p>Chọn một dụng cụ rồi chạm lên bàn. Bạn cũng có thể kéo thẳng từ kho.</p><p>Đưa các bộ phận lại gần nhau. Khi điểm gắn sáng lên, thả tay để lắp.</p><p>Kéo từ cọc này sang cọc khác để nối dây.</p><small>'+limitText[s.e.world]+'</small>');return}
 const d=C[o.k]
 el.insertAdjacentHTML('beforeend',`<h3>${title(o.k)} <small>· ${code(o.k)}</small></h3><div id="reading"></div><div class="tools60">${bar(['lock',o.locked?'Mở khóa':'Khóa kéo'],['fix',o.fixed?'Thả tự do':'Cố định'],['clone','Nhân bản'],['remove','Xóa'])}</div>
 <div id="modes"></div><details><summary>Vị trí và kích thước</summary>
 <label>Bước dịch (m)<input id="nudge" inputmode="decimal" value="${stepSize}"></label>
 <div class="tools60">${bar(['left','←'],['right','→'],['up','↑'],['down','↓'],['restoreOne','Mặc định'])}</div>
 <div id="scale61"></div><small>${physical(o)?'Phóng vùng nhìn bằng góc ↗. Các số đo thực giữ nguyên.':'Phóng hình bằng góc ↗.'} Đổi kích thước thật bằng thông số vật lí.</small></details>
 <details id="connections"><summary>Mối gắn và đầu đo · ${network(s)(o).length}</summary><div id="edges"></div><select aria-label="Đầu nối" id="port">${options(([85,86,92,93,94,114,116].includes(o.k)?['Dương (+)','Âm (−)']:o.k===90?['Trái','Con chạy','Phải']:['Đầu 1','Đầu 2','Đầu 3','Đầu 4']).slice(0,d.ports))}</select><select aria-label="Đích" id="dest"><option value="">Chọn đích</option></select>${btn('wire','Gắn hoặc chọn mục tiêu')}</details>
 <details><summary>Cách sử dụng</summary><p>${d.model}. ${d.tip}</p><p>Tiến một bước để xem số đo. Nhấn vào mối gắn để tháo.</p><p>${limitText[d.world<0?s.e.world:d.world]}</p></details><div id="parameters"></div>`)
 for(let t of s.o)if(t!==o&&compatible(o,t))for(let j=0;j<(electric(o.k)&&electric(t.k)?C[t.k].ports:1);j++)$('dest').add(new Option(title(t.k)+' · '+t.i+' / '+(j+1),t.i+','+j))
 click('wire',()=>{if(!$('dest').value)throw Error('Chọn đích phù hợp.');let [i,j]=$('dest').value.split(',').map(Number);let prev=copy(s);try{attach(s,o,find(s,i),+$('port').value,j);changed(prev);refresh()}catch(e){s=prev;refresh();throw e}})
 for(let l of s.links){
 let [i,u,j,v]=l;if(i!==o.i&&j!==o.i)continue
 let b=document.createElement('button');b.textContent='Tháo · '+title(find(s,i===o.i?j:i).k)+' ('+(u+1)+' ↔ '+(v+1)+')';b.onclick=()=>{edit();detach(s,l);previewDC();refresh()};$('edges').append(b)}
 if(![16,17,18,26,27,32,33,34,35,37,43,49,50,51,54,81,82,107,108,113].includes(o.k))$('fix').hidden=true
 if(!$('dest').options[1]){$('wire').disabled=true;$('dest').options[0].text='Chưa có đích phù hợp'}
 for(let k of Object.keys(o.p))if(!['x','y'].includes(k)&&!(k==='a'&&o.k===41)&&!(k==='mode'&&[103,104].includes(o.k)))numberField($('parameters'),k,o.p)
 modes(o)
 $('nudge').onchange=e=>{let f=+e.target.value.replace(',','.');if(f>0&&f<=10)stepSize=f;e.target.value=stepSize}
 for(let [id,x,y] of [['left',-1,0],['right',1,0],['up',0,1],['down',0,-1]])click(id,()=>{if(o.locked)return;edit();o.p.x+=stepSize*x;o.p.y+=stepSize*y;follow(s);refresh()})
 click('restoreOne',()=>{edit();let {x,y}=o.p;o.p={...d.values,x,y};if(o.k===107)o.p.M=-500;o.d={};o.s={};delete o.ui;follow(s);refresh()})
 click('remove',()=>{edit();for(let l of [...s.links])if(sel.includes(l[0])||sel.includes(l[2]))detach(s,l);s.o=s.o.filter(t=>!sel.includes(t.i));previewDC();sel=[];refresh()})
 click('clone',()=>{edit();let z=add(s,o.k);z.p={...o.p,x:o.p.x+.4,y:o.p.y+.4};z.fixed=o.fixed;z.ui=copy(o.ui||{});delete z.ui.parent;delete z.ui.weld;sel=[z.i];refresh()})
 for(let [id,k] of [['lock','locked'],['fix','fixed']])click(id,()=>{edit();o[k]=!o[k];refresh()})
}
function modes(o){
 let {k,p}=o,box=$('modes'),u=o.ui=o.ui||{}
 function action(text,fn){
 let b=document.createElement('button');b.textContent=text
 b.onclick=()=>{let prev=copy(s);pause();try{fn();changed(prev);refresh()}catch(e){s=prev;refresh();say(e.message)}}
 box.append(b)
 }
 function choice(caption,key,items,fn=()=>{},value=u[key]||0){
 let label=document.createElement('label');label.textContent=caption
 let sel=document.createElement('select');sel.innerHTML=options(items);sel.value=value;sel.onchange=()=>{
 let prev=copy(s);pause()
 try{u[key]=+sel.value;fn(u[key]);changed(prev);refresh()}catch(e){s=prev;refresh();say(e.message)}
 };label.append(sel);box.append(label)
 }
 function field(key,label,unit,value,min,max,where=box){
 if(u[key]==null)u[key]=value
 numberField(where,key,u,false,{title:label,unit,min,max})
 }
 if(!physical(o)&&![48,52].includes(k))field('zoom','Phóng hình','×',1,.3,4,$('scale61'))
 if([24,31,48,52].includes(k)&&k!==24){
 if(!cord(k)||!partners(s,o).slice(0,2).every(Boolean))field('span',k===31?'Khoảng hai móc':'Chiều dài','m',p.l||1.5,.02,40)
 else {let m=model(o,s);box.append('Khoảng hai móc '+format(dist(m.start,m.end))+' m ')}
 }
 if(k===1)choice('Cách đo','tape',['Thước thẳng','Đo hai mốc'])
 if(k===6)action('Trừ bì',()=>u.tare=(u.tare||0)+(o.d.read||0))
 if(k===7)field('fill','Toàn thang hiển thị','N',10,.01,1000)
 if(k===8){
 action(u.periods?'Bấm giờ':'Đo chu kì',()=>{u.periods=u.periods?0:1;o.s={}})
 if(u.periods){choice('Số chu kì','periods',['Bấm giờ',...Array.from({length:20},(_,j)=>j+1)],()=>o.s={});$('connections').open=true}
 }
 if(k===10){
 choice('Kênh đo','channel',['Vị trí','Vận tốc','Li độ có dấu'])
 field('zero','Mốc cân bằng','m',0,-20000,20000)
 action('Lấy vị trí hiện tại làm mốc',()=>{if(o.d.x===undefined)throw Error('Chọn vật và tiến một bước trước.');u.zero=o.d.x})
 }
 if(k===14)field('fill','Dung tích','m³',.005,.00001,1)
 if([16,17].includes(k)){
 field('fluid','Thể tích vật','m³',.002,.00001,10)
 field('drag','Cản trong chất lỏng','kg/s',2,0,100)
 if(k===16)choice('Màu vật','color',['Thép','Đỏ','Ngọc','Tím','Cam'])
 }
 if([16,17,18,27,32,33,43].includes(k)){
 choice('Va chạm','sticky',['Theo hệ số đàn hồi','Dính sau va chạm'],v=>{if(!v)delete u.weld},u.sticky??Number(k===33))
 action('Tháo mối dính',()=>{delete u.weld;for(let t of s.o)if(t.ui?.weld===o.i)delete t.ui.weld})
 if(u.guide)action('Bỏ dẫn hướng',()=>delete u.guide)
 }
 if(k===19){choice('Ma sát','low',['Theo môi trường','Ít ma sát']);choice('Chặn cuối','stop',['Ẩn','Hiện'],()=>{},u.stop??1)}
 if(k===21)action('Mặt ngang',()=>p.a=0)
 if(k===23||k===98)field('lift',k===23?'Độ khép':'Nhấc nắp','',0,0,1)
 function switchType(n){
 o.k=n
 o.p=Object.fromEntries(Object.entries(C[n].values).map(([j,v])=>[j,p[j]??v]))
 if(n===82)o.p.q=1e-8
 if(n===81)o.p.q=1e-6
 o.fixed=n===81;o.s={};o.d={}
 if(s.links.some(([i,,j])=>i===o.i&&!compatible(o,find(s,j))||j===o.i&&!compatible(o,find(s,i))))throw Error('Tháo liên kết không phù hợp trước khi đổi chế độ.')
 }
 if([25,26].includes(k))action(k===25?'Đổi sang di động':'Đổi sang cố định',()=>switchType(k===25?26:25))
 if(k===27)choice('Số đĩa','discs',['Chọn số đĩa','1','2','3'],v=>{if(!v)throw Error('Chọn từ 1 đến 3.');p.m=v/3},u.discs??3)
 if(k===113)choice('Hướng trượt','slide',['Dọc (6.0)','Ngang'])
 if(k===31){
 for(let vertical of [false,true])action(vertical?'Lắp đứng':'Lắp ngang',()=>{
 if(network(s)(o).length)throw Error('Hãy chọn một lò xo chưa gắn.')
 let angle=vertical?-Math.PI/2:0,span=p.l+.2
 let anchor=add(s,36,...plus(pos(o),polar(-span/2,angle))),load=add(s,16)
 let [x,y]=sub(plus(pos(anchor),polar(span,angle)),model(load,s).anchor('top'))
 load.p.x=x;load.p.y=y
 load.ui={guide:vertical?2:1,ref:vertical?x:y}
 o.p.a=angle;u.span=span;attach(s,o,anchor,0);attach(s,o,load,1);sel=[o.i]
 })
 }
 if(k===47)field('stroke','Hành trình bàn nhỏ','',0,0,1)
 if(k===49)action('Ghép các con lắc đã chọn',()=>{
 let group=sel.map(i=>find(s,i)).filter(t=>t.k===49).sort((a,b)=>a.p.x-b.p.x)
 if(group.length<2)throw Error('Bật Chọn nhiều, chọn ít nhất hai con lắc đơn.')
 for(let i=1;i<group.length;i++){
 let a=group[i-1],b=group[i];if(network(s)(a,31).some(t=>network(s)(t).includes(b)))throw Error('Đã ghép cặp này.')
 let spring=add(s,31,...pos(a));spring.p.l=clamp(dist(pos(a),pos(b)),.02,40)
 attach(s,spring,a);attach(s,spring,b,1)
 }})
 if([53,59].includes(k))action(k===53?'Phát tín hiệu sóng':'Kích cơ',()=>switchType(k===53?59:53))
 if(k===72)choice('Mặt gương','convex',['Lõm','Lồi'])
 if([81,82].includes(k))action(k===81?'Chế độ Thử':'Điện tích nguồn',()=>switchType(k===81?82:81))
 if(k===88)action(p.on?'Mở mạch':'Đóng mạch',()=>p.on=1-p.on)
 if(k===90)field('tap','Vị trí con chạy','',1,0,1)
 if(k===94)action(p.on?'Chuyển sang V':'Chuyển sang A',()=>p.on=1-p.on)
 if(k===96&&o.s.blown)action('Thay cầu chì',()=>o.s={})
 if(k===101)choice('Vật liệu','material',['Nhôm','Đồng','Sắt'],v=>p.cp=[900,385,450][v])
 if(k===104||k===103){
 let select=document.createElement('select');select.innerHTML=options(['Đẳng tích','Đẳng nhiệt','Đẳng áp','Đoạn nhiệt']);select.value=p.mode;select.onchange=()=>{edit();p.mode=+select.value;refresh()};box.append(select)
 }
 if([9,10,12,97,7,13,68].includes(k)&&!network(s)(o).length)$('connections').open=true
 let channels=Object.keys(o.d).filter(f=>!f.startsWith('_')&&(!s.e.manual||f==='read'))
 if(channels.length){
 let list=document.createElement('select'),btn=document.createElement('button')
 for(let f of channels)list.add(new Option((f==='P'?'Công suất':f==='read'?'Số đọc':f)+' · '+(f==='read'?o.unit||'':units[f]||''),f))
 list.setAttribute('aria-label','Chọn kênh đo')
 btn.textContent='＋ Thêm kênh ghi';btn.onclick=()=>{rec.add(o.i+'.'+list.value);$('measure').open=true;touch();say('Đã thêm kênh '+list.value)}
 box.append(list,btn)
 }
}

import {compatible} from './scene.mjs'
function select(i){$('inspector').scrollTop=0;sel=i?[i,...(multi?sel.filter(k=>k!==i):[])]:[];inspect();draw=true}
// A stationary DC preview must not advance the clock or accumulate heat.
function previewDC(){
 if(!s.o.some(o=>[85,86].includes(o.k))||s.o.some(o=>[95,96,111,113,116,117,118].includes(o.k)))return
 let q=copy(s)
 for(let o of q.o)if(electric(o.k)){o.d={};o.warn=''}
 electricity(q,q.e.dt)
 for(let o of q.o)if(electric(o.k)){
 let t=find(s,o.i);o.d.W=t.s.W||0
 if([92,93,94,114].includes(o.k)){
 let am=o.k===94?o.p.on:o.k!==93
 t.unit=am?'A':'V'
 let val=am?o.d.I:o.d.U
 if(!s.e.noise&&Number.isFinite(val)&&Math.abs(val)<=o.p.range)o.d.read=val
 }
 t.d=o.d;t.warn=o.warn
 }
}
function changed(before){if(before){pause();tl.edit(before);if(!s.t)start=null;previewDC()}touch()}
function tip(P,t){
 let el=$('tooltip');el.hidden=!P
 if(P){el.textContent=t;el.style.left=clamp(P[0]+12,6,canvas.clientWidth-el.offsetWidth-6)+'px';el.style.top=Math.max(6,P[1]-44)+'px'}
}
requestPaint(()=>draw=true)
controls(canvas,ui,{get:()=>({s,view,sel}),pause,select,refresh,say,change:changed,paint:()=>draw=true,add:create,tip,readout(){for(let row of root.querySelectorAll('#inspector .row60'))row.fill?.()},restore(b,v){s=b;view=v}})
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
click('layers',()=>{let p=popup('Hiển thị');let info=document.createElement('p');info.textContent='Kéo nền để đổi gốc nhìn. Mũi tên xanh lam là vận tốc, vàng là gia tốc, đỏ là hợp lực, tím là trọng lực và xanh ngọc là tổng lực còn lại.';p.append(info);overlays.forEach((v,i)=>{if(!v)return;let l=document.createElement('label');l.innerHTML='<input type=checkbox> '+v;l.firstChild.checked=flags.includes(i);l.firstChild.onchange=e=>{flags=e.target.checked?[...flags,i]:flags.filter(x=>x!==i);touch()};p.append(l)})})
function begin(){if(!s.o.length)throw Error('Hãy thêm ít nhất một dụng cụ.')
 if(!start){tl.edit(s);start=copy(s);touch()}}
click('play',()=>{begin();pause(!run);if(!run){inspect();rec.update();touch()}})
click('step',()=>{pause();begin();let safe=copy(s);try{clock(s,s.e.dt,solvers)}catch(e){s=safe;refresh();throw e}rec.update();rec.tick();touch();inspect()})
click('mark',()=>{mark=copy(s);say('Đã ghi trạng thái trong phiên này.')})
click('restore',()=>{if(!mark)throw Error('Hãy ghi trạng thái trước.');edit();s=copy(mark);trails={};refresh()})
click('reset',()=>{if(!start)return;edit();s=start;start=null;trails={};rec.reset();refresh()})
for(let id of ['undo','redo'])click(id,()=>{pause();s=tl.back(s,id==='redo');sel=[];ui.wire=ui.from=null;trails={};refresh();touch()})
$('speed').value=1;$('speed').onchange=touch
$('replay').oninput=e=>{pause();ghost=tl.frames()[+e.target.value];say('Xem lại · '+(ghost?.t||0).toFixed(2)+' s. Chạy để trở về hiện tại.')}
click('full',()=>document.fullscreenElement?document.exitFullscreen():root.requestFullscreen())
function packet(include=true){return {table61:true,schema:'physlab',version:1,name:$('name').value.trim()||'Chưa đặt tên',note:$('note').value,scene:s,start,view,flags,speed:+$('speed').value,channels:rec.channels(),data:include?rec.data():[]}}
async function autosave(){
 if(!dirty||new URLSearchParams(location.search).has('copy')||new URLSearchParams(location.search).has('blank'))return
 let n=revision
 try{await store('put','@',copy(packet()));if(n===revision)dirty=false;$('local').textContent='Đã lưu nháp trên máy'}catch(e){say('Chưa lưu được · '+e.message)}
}
function load(f){pause();s=f.scene;start=f.start;mark=null;view=f.view;ui.pending=null;ui.wire=ui.from=null;flags=(f.flags||[12,14]).filter(i=>i>2||i===1&&f.table61);$('speed').value=f.speed||1;$('name').value=f.name;$('note').value=f.note;tl=timeline();sel=[];ui.wire=ui.from=null;trails={};rec.load(f.data,f.channels);refresh();touch()}
async function save(other){
 let f=copy(packet()),name=other?prompt('Tên bản mới',f.name+' (2)'):f.name
 if(!name)return;name=name.trim().slice(0,80)
 if(!name||name==='@')throw Error('Tên không hợp lệ.')
 const prior=await store('get',name)
 if(prior&&!confirm('Ghi đè '+name+'?'))return
 if(prior){
 f.history62=[{at:Date.now(),scene:prior.scene,view:prior.view},...(prior.history62||[])].slice(0,5)
 while(f.history62.length&&new Blob([JSON.stringify(f)]).size>3900000)f.history62.pop()
 }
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
click('export',()=>{popup('Xuất thí nghiệm').insertAdjacentHTML('beforeend','<label><input type=checkbox id="inc" checked> Kèm dữ liệu</label>'+bar(['json','Tệp .physlab'],['png','Ảnh PNG'],['csvout','CSV']));click('json',()=>{let f=packet($('inc').checked),raw=JSON.stringify(f);decode(raw);download(new Blob([raw]),f.name+'.physlab')});click('png',async()=>{paint(canvas,s,view,[],flags,trails,false,{},true);await ready();paint(canvas,s,view,[],flags,trails,false,{},true);canvas.toBlob(b=>download(b,'ban.png'));draw=true});click('csvout',rec.csv)})
click('import',()=>$('file').click())
$('file').onchange=async e=>{let f=e.target.files[0];e.target.value='';if(!f)return;try{if(f.size>4e6)throw Error('Tối đa 4 MB');let data=decode(await f.text());if(!s.o.length||confirm('Thay bàn hiện tại?'))load(data)}catch(err){say(err.message)}}
function help(i=0){
 let p=popup('Làm quen · '+(i+1)+'/4')
 p.insertAdjacentHTML('beforeend','<p>'+['Chọn môi trường. Kéo dụng cụ vào bàn, hoặc chọn thẻ rồi chạm vị trí muốn đặt. Nhấn Enter để đặt giữa bàn.','Kéo vòng xoay, chấm vàng để đổi chiều dài, mũi tên để phóng hình. Thả vật gần vị trí sáng để gắn. Kéo giữa hai cọc để đi dây. Giữ Alt để bỏ hút, Shift để xoay 15°. Esc hủy.','Bấm Chạy, dừng rồi chọn thêm cảm biến. Đặt lại trở về trước lần chạy đầu. Bấm Ghi trạng thái để giữ một mốc trong phiên.','Mở Ghi số liệu và đồ thị. Mỗi bản lưu chỉ có trên trình duyệt này. Xuất .physlab để chuyển máy.'][i]+'</p>'+btn('next',i===3?'Bắt đầu':'Tiếp theo →')+'<p>'+limitText[s.e.world]+'</p>')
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
 paint(canvas,ghost||s,view,sel,flags,trails,low,ui);draw=false
 $('center').textContent=Math.round(view[2]/.78)+'%'
 $('time').textContent=(ghost||s).t.toFixed(3)+' s'
 let o=active(),el=$('reading')
 if(o&&el)el.textContent=(o.warn?o.warn+' · ':'')+(s.e.manual&&!meter(o.k)?'Dùng đầu đo':Object.entries(o.d).filter(([k])=>!k.startsWith('_')&&(!s.e.manual||k==='read')).map(([k,v])=>({read:'Số đo',buoyancy:'Lực nổi',count:'Số xung',duration:'Thời gian chắn',emf:'Suất điện động',a:'Góc',s:'Độ lệch',P:'Công suất'}[k]||k)+' '+format(k==='a'?v*180/Math.PI:v)+' '+(k==='read'?o.unit||'':k==='a'?'°':units[k]||'')).join(' · ')||'Chờ chạy')
 if(!ghost){$('replay').max=Math.max(0,tl.frames().length-1);$('replay').value=$('replay').max}
 lastUI=t
 }
 rec.draw(t);requestAnimationFrame(frame)
}
new ResizeObserver(()=>draw=true).observe(canvas)
window.addEventListener('pagehide',()=>{if(run)dirty=true;autosave()});
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(run)dirty=true;pause();autosave()}})
refresh();requestAnimationFrame(frame)
if(!new URLSearchParams(location.search).has('copy')&&!new URLSearchParams(location.search).has('blank'))store('get','@').then(f=>{if(f&&!dirty&&confirm('Tiếp tục phiên thí nghiệm trước trên thiết bị này?'))load(decode(JSON.stringify(f)));else if(!localStorage.getItem(key+'tour'))say('Kéo dụng cụ từ kho hoặc chọn thẻ rồi chạm lên bàn.')}).catch(e=>say(e.message))
import {base as base62,q as q62} from '../lab62/common.mjs'
import {fit as fit62} from '../lab62/paint.mjs'
const nav62=document.getElementById('nav62')
function action62(label,fn,id){let b=document.createElement('button');b.id=id;b.textContent=label;b.onclick=fn;nav62.append(b)}
if(q62.has('copy')){
 let decoded=JSON.parse(sessionStorage.getItem(base62+'transfer')||'null')
 if(decoded){
 load(decode(JSON.stringify(decoded.f)));dirty=false
 if(decoded.back?.startsWith('/?p=lab'))action62('← Về bài',()=>location.href=decoded.back,'return62')
 }
}
action62('Vừa khung',()=>{view=fit62(s,canvas.clientWidth,canvas.clientHeight);draw=true},'fitFree62')
if(nav62.querySelector('a[href^="/admin"]'))action62('Lưu thành thí nghiệm mẫu',()=>{
 pause();if(!s.o.length)return say('Thêm dụng cụ trước.')
 let f=copy(packet(false));f.note='';f.channels=[]
 sessionStorage.setItem(base62+'author',JSON.stringify(f));location.href='/admin?tab=lab62'+(q62.has('author')?'&resume=1':'')
},'author62')
if(q62.has('tool62')&&C[+q62.get('tool62')]){
 $('query').value=code(+q62.get('tool62'));shelf()
 root.classList.remove('folded');if(narrow())root.classList.add('showstock');$('store').hidden=false
}

