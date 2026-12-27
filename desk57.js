'use strict';
(()=>{
if(!window.Sync57)return;
const {$,all,pref,args,make,toast}=PS,{local,keep,id,button,patch,docs}=Sync57,M=pref.modules;
const sources={};
if(M.theory)Object.assign(sources,{theory:'Lý thuyết',last:'Bài gần nhất',si:'Công thức và SI',map:'Sơ đồ tư duy'});
if(M.book)Object.assign(sources,{notepad:'Ghi chú nhanh',book:'Sổ tay'});
if(M.tutor)sources.tutor='Gia sư Newton';
Object.assign(sources,pref.tools);
function href(k){
 const last=pref.last||[10,1];
 return pref.tools[k]?'/?p=tools&tool='+k:({last:'/?p=theory&grade='+last[0]+'&b='+last[1]+'&resume=1',si:'/?p=theory&ref=si',map:'/?p=theory&grade=10#so-do'})[k]||'/?p='+k;
}
function valid(raw){
 try{
  const u=new URL(raw,location.origin),q=u.searchParams,p=q.get('p');
  if(u.origin!==location.origin||u.pathname!=='/'||!['theory','book','tutor','tools','notepad'].includes(p))return;
  if(p==='tools'&&!Object.prototype.hasOwnProperty.call(pref.tools,q.get('tool')))return;
  for(let k of ['b','grade','item','thread'])if(q.has(k)&&!/^\d{1,10}$/.test(q.get(k)))return;
  if(p!=='tools'&&!sources[p])return;
  for(let key of [...q.keys()])if(!['p','b','grade','ref','resume','open','item','tab','thread','message','tool','newcard','due'].includes(key))q.delete(key);
  return u.pathname+u.search+u.hash;
 }catch{}
}
window.Route57={href,sources,valid};
if(top!==self&&document.body.classList.contains('inPane57')){
 const host=parent.Desk57;
 document.addEventListener('click',e=>{
   const a=e.target.closest('a[href]');if(!a||e.defaultPrevented||a.hasAttribute('download')||a.getAttribute('href').startsWith('#'))return;
   if(a.origin!==location.origin)return;
   e.preventDefault();const path=valid(a.href);
   if(path&&host)host.link(frameElement,path,a.innerText);else if(a.protocol==='https:')top.location.assign(a.href);
 });
 document.addEventListener('focusin',()=>host?.activate(frameElement));
 document.addEventListener('pointerdown',()=>host?.activate(frameElement));
 window.addEventListener('load',()=>host?.ready(frameElement));
 return;
}
const root=$('#desk57');if(!root)return;
const panes=$('#panes57'),grip=$('#grip57'),tabs=$('#tabs57'),select=$('#sources57'),layouts=$('#layouts57'),state=$('#state57');
const samples=[['Đọc và ghi chú','last','notepad'],['Đọc và hỏi Newton','last','tutor'],['Máy tính và giấy nháp','calc','pad'],['Đồ thị và ghi chú','graph','notepad'],['Ôn tập Flashcard','flash','book'],['Không gian trống']];
let model,selected='',closed=[],frames=new Map(),dataToSend=new Map(),dragged,delay;
const mobile=matchMedia('(max-width:760px)'),current=()=>model.tabs.find(x=>x.key===model.slots[model.side]);
const named=()=>Object.keys(docs).filter(k=>k.startsWith('layout-')).sort((a,b)=>Number(!!docs[b].body.pin)-Number(!!docs[a].body.pin)||docs[b].stamp-docs[a].stamp);
const build=(url,name)=>({key:id(),url,name:String(name||'Tài liệu').trim().slice(0,39),pin:false});
for(let [k,label] of Object.entries(sources))select.add(new Option(label,k));
function options(){
 layouts.replaceChildren(new Option('Chọn bố cục…',''));
 for(let k of named())layouts.add(new Option((k===docs.resume?.body.default?'★ ':'')+(docs[k].body.pin?'◆ ':'')+String(docs[k].body.name||'Bố cục'),k));
 for(let [i,[name,...keys]] of samples.entries())if(keys.every(k=>sources[k]))layouts.add(new Option('Mẫu · '+name,'sample'+i));
 layouts.value=selected;
}
function clean(a){
 const seen=new Set(),items=[];
 for(const t of (Array.isArray(a?.tabs)?a.tabs:[]).slice(0,6)){
   const url=valid(t?.url);
   if(!url||seen.has(url)||!/^[0-9a-f]{24}$/.test(t.key)||items.some(x=>x.key===t.key))continue;
   seen.add(url);items.push({...build(url,t.name),key:t.key,pin:!!t.pin});
 }
 const slots=[0,1].map(i=>items.find(t=>t.key===a?.slots?.[i])?.key||'');
 if(slots[0]===slots[1])slots[1]='';
 if(!slots[0]&&!slots[1]&&items.length)slots[0]=items[0].key;
 return {tabs:items,slots,ratio:Math.max(20,Math.min(80,parseInt(a?.ratio)||50)),vertical:!!a?.vertical,side:a?.side===1?1:0,solo:!!a?.solo};
}
function dirty(frame){
 try{const w=frame.contentWindow;return w.document.querySelector('form[data-dirty="1"]')||w.K?.recall('pad-draft')?.dirty||w.K?.recall('graph-draft')?.dirty||w.document.querySelector('.flash52 textarea')||w.document.querySelector('#compose textarea')?.value}catch{return true}
}
function canLeave(){return ![...frames.values()].some(dirty)||confirm('Có nội dung chưa lưu. Đóng bố cục này?')}
function load(key,init=false){
 if(!init&&!canLeave()){options();return}
 for(const frame of frames.values())frame.remove();frames.clear();closed=[];
 selected=key;model=clean();
 if(key==='recent'){model=clean(local('desk',docs.resume?.body.desk));selected=''}
 else if(docs[key])model=clean(docs[key].body.desk);
 else{
   const keys=(samples[Number(key.slice(6))]||samples[0]).slice(1).filter(k=>sources[k]);
   for(let k of keys){const t=build(href(k),sources[k]);model.slots[model.tabs.length]=t.key;model.tabs.push(t)}
   if(!keys.length&&key!=='sample5')state.textContent='Mẫu tạm thiếu nguồn. Hãy thêm tab khác.';
 }
 options();draw();
}
function layout(){
 const stack=mobile.matches||model.vertical||panes.clientWidth<710,split=model.slots.every(Boolean)&&!model.solo;
 panes.classList.toggle('stack57',stack);panes.classList.toggle('single57',!split);
 const min=stack?20:Math.min(50,Math.ceil(34800/Math.max(1,panes.clientWidth)));
 const ratio=Math.max(min,Math.min(100-min,model.ratio));
 panes.style.setProperty('--ratio57',ratio+'%');
 grip.hidden=!split;grip.setAttribute('aria-orientation',stack?'horizontal':'vertical');grip.setAttribute('aria-valuenow',ratio);
 for(const [k,f] of frames){
   const index=model.slots.indexOf(k);
   f.hidden=index<0||!split&&index!==model.side;
   f.style.gridArea=split?(index===0?'a':'b'):'a';
   f.classList.toggle('selected57',index===model.side);
 }
 $('#solo57').textContent=model.solo?'Hiện cả hai':'Phóng to';
}
function remember(){
 if(local('restore',true))keep('desk',model);
 clearTimeout(delay);delay=setTimeout(async()=>{
   if(!local('restore',true)||JSON.stringify(docs.resume?.body.desk)===JSON.stringify(model))return;
   try{let r=await patch('resume',{desk:model});state.textContent=r.queued?'Chờ đồng bộ':'Đã lưu phiên'}catch(e){state.textContent=e.message}
 },1600);
}
function move(key,pos){
 const t=model.tabs.find(x=>x.key===key);if(!t)return;
 model.tabs.splice(model.tabs.indexOf(t),1);model.tabs.splice(Math.max(0,pos),0,t);draw();
}
function draw(){
 if(!model.slots[model.side])model.side=model.slots[0]?0:model.slots[1]?1:0;
 const alive=new Set(model.tabs.map(t=>t.key));
 // Release inactive read-only panes on small devices, preserving unfinished work.
 if(mobile.matches&&frames.size>=3)for(const [key,frame] of frames){
   if(!model.slots.includes(key)&&!dirty(frame)&&frame.contentDocument?.body?.classList.contains('theory')){frame.remove();frames.delete(key)}
 }
 for(const [k,f] of frames)if(!alive.has(k)){f.remove();frames.delete(k)}
 tabs.replaceChildren();model.tabs.sort((a,b)=>Number(b.pin)-Number(a.pin));
 for(const [i,t] of model.tabs.entries()){
   const b=button((t.pin?'◆ ':'')+t.name,()=>pick(t));b.setAttribute('aria-pressed',String(t===current()));b.draggable=true;
   b.ondragstart=e=>{dragged=t.key;e.dataTransfer.setData('text/x-tab',t.key)};
   b.ondragover=e=>e.preventDefault();b.ondrop=e=>{e.preventDefault();if(e.dataTransfer.getData('text/x-tab')===dragged)move(dragged,i)};
   tabs.append(b);
   if(!model.slots.includes(t.key)||frames.has(t.key))continue;
   const frame=make('iframe','','');frame.title=t.name;frame.dataset.key=t.key;frame.setAttribute('allow','fullscreen');
   const u=new URL(t.url,location.origin);u.searchParams.set('pane','1');frame.src=u.href;
   frames.set(t.key,frame);panes.append(frame);
 }
 if(!model.tabs.length)tabs.append(make('p','','Chọn một nguồn bên dưới để mở tab đầu tiên.'));
 layout();remember();
}
function pick(t,side=model.side){
 const index=model.slots.indexOf(t.key);if(index>=0)side=index;
 model.slots[side]=t.key;model.side=side;draw();
}
function open(url,name,other=false,data){
 url=valid(url);if(!url)return toast('Nguồn đang đóng. Hãy chọn mục khác.',true);
 const key=u=>{let q=new URL(u,location.origin).searchParams;return q.get('p')==='tools'?q.get('tool'):q.get('b')?'b'+(q.get('grade')||10)+'/'+q.get('b'):u};
 let t=model.tabs.find(t=>key(t.url)===key(url));
 if(!t){
   if(model.tabs.length>=6)return toast('Tối đa 6 tab. Đóng một tab trước khi mở thêm.',true);
   t=build(url,name);model.tabs.push(t);
 }
 if(data)dataToSend.set(t.key,data);
 if(other)model.solo=false;
 pick(t,other?1-model.side:model.side);ready(frames.get(t.key));
}
function ready(frame){
 const key=frame?.dataset.key,payload=dataToSend.get(key),w=frame?.contentWindow;
 if(payload&&w?.Commands57){dataToSend.delete(key);w.Commands57.receive(payload)}
}
function close(){
 const t=current();if(!t)return;
 if((t.pin||dirty(frames.get(t.key)))&&!confirm('Tab được ghim hoặc còn nội dung chưa lưu. Đóng tab?'))return;
 closed.push(t);closed=closed.slice(-6);model.tabs=model.tabs.filter(x=>x!==t);
 model.slots[model.side]=model.tabs.find(x=>!model.slots.includes(x.key))?.key||'';
 model.solo=false;draw();
}
function swap(){model.slots.reverse();model.side=1-model.side;draw()}
function active(frame){
 const side=model.slots.indexOf(frame.dataset.key);
 if(side>=0&&model.side!==side){model.side=side;layout();[...tabs.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(model.tabs[i]===current())))}
}
function next(){if(model.tabs.length)pick(model.tabs[(model.tabs.indexOf(current())+1)%model.tabs.length])}
function split(){
 model.solo=false;
 if(!model.slots.some(Boolean))open(href(select.value),sources[select.value]);
 const other=Object.keys(sources).find(k=>href(k)!==current()?.url);
 if(other&&!model.slots.every(Boolean))open(href(other),sources[other],true);else draw();
}
window.Desk57={open,ready,activate:active,next,split,link:(f,url,name)=>{active(f);open(url,name)},save:()=>save(false),current};
layouts.onchange=()=>{if(layouts.value)load(layouts.value)};
$('#add57').onclick=()=>open(href(select.value),sources[select.value]);
$('#other57').onclick=()=>open(href(select.value),sources[select.value],true);
$('#solo57').onclick=()=>{model.solo=!model.solo;draw()};
$('#swap57').onclick=swap;
$('#new57').onclick=()=>load('sample5');
if(!root.requestFullscreen)$('#full57').hidden=true;
$('#full57').onclick=()=>document.fullscreenElement?document.exitFullscreen():root.requestFullscreen().catch(()=>toast('Không mở được toàn màn hình.'));
function tools(selector,actions){
 for(const [label,fn] of Object.entries(actions))$(selector).append(button(label,()=>{
   $(selector).parentElement.open=false;return fn();
 }));
}
async function save(copy=false,rename=false){
 let key=docs[selected]&&!copy?selected:'layout-'+id(),name=docs[key]?.body.name;
 if(!name||rename)name=prompt('Tên Workspace',name||'Góc tự học');
 if(!name?.trim())return;
 let result=await patch(key,{name:name.trim().slice(0,60),desk:model});
 selected=key;options();state.textContent=result.message||'Đã lưu bố cục';
}
$('#save57').onclick=()=>save().catch(e=>toast(e.message,true));
function namedOnly(fn){return ()=>docs[selected]?fn():toast('Hãy lưu bố cục trước.')}
tools('#manage57',{'Đổi tên':namedOnly(()=>save(false,true)),'Nhân bản':()=>save(true),'Ghim / bỏ ghim':namedOnly(async()=>{await patch(selected,{pin:!docs[selected].body.pin});options()}),
 'Đặt mặc định':namedOnly(async()=>{await patch('resume',{default:selected});options()}),'Gần đây':()=>load('recent'),
 'Xóa bố cục':namedOnly(async()=>{if(confirm('Xóa bố cục đã lưu? Tài liệu gốc vẫn còn.')){await patch(selected,{},true);selected='';options()}})});
tools('#tabtools57',{'Đổi tên':()=>{let t=current();if(!t)return;t.name=prompt('Đặt tên tab',t.name)?.trim().slice(0,39)||t.name;draw()},
 'Ghim / bỏ ghim':()=>{if(current()){current().pin=!current().pin;draw()}},'Sang trái':()=>move(current()?.key,model.tabs.indexOf(current())-1),
 'Sang phải':()=>move(current()?.key,model.tabs.indexOf(current())+1),'Chuyển vùng':swap,'Tab kế':next,'Đóng tab':close,
 'Mở lại tab vừa đóng':()=>{let t=closed.pop();if(t)open(t.url,t.name);else toast('Chưa có tab vừa đóng.')}});
tools('#split57',{'Trái / phải':()=>{model.vertical=false;split()},'Trên / dưới':()=>{model.vertical=true;split()},'30 / 70':()=>ratio(30),'50 / 50':()=>ratio(50),'70 / 30':()=>ratio(70),'Thu gọn phía kia':()=>{model.solo=true;draw()},'Đóng vùng hiện tại':close,'Về mặc định':()=>load(docs[docs.resume?.body.default]?docs.resume.body.default:'sample0')});
function ratio(n){model.ratio=Math.max(20,Math.min(80,Math.round(n)));model.solo=false;layout();remember()}
grip.onkeydown=e=>{if(/^Arrow/.test(e.key)){e.preventDefault();ratio(model.ratio+(/Up|Left/.test(e.key)?-5:5))}};
grip.onpointerdown=e=>{
 grip.setPointerCapture(e.pointerId);panes.classList.add('drag57');
 grip.onpointermove=ev=>{let r=panes.getBoundingClientRect();ratio(100*(panes.classList.contains('stack57')?(ev.clientY-r.y)/r.height:(ev.clientX-r.x)/r.width))};
 grip.onlostpointercapture=()=>{grip.onpointermove=null;panes.classList.remove('drag57')};
};
root.addEventListener('click',e=>{for(let d of root.querySelectorAll('details[open]'))if(!d.contains(e.target))d.open=false});
window.addEventListener('resize',layout);
let start=args.get('layout')||((args.has('resume')||!docs[docs.resume?.body.default])&&(local('desk')||docs.resume?.body.desk)?'recent':docs.resume?.body.default);
load(start||'sample0',true);
})();
