'use strict';
(()=>{
if(!Element.prototype.replaceChildren)Element.prototype.replaceChildren=function(...nodes){this.textContent="";this.append(...nodes)};
const {pref,args,toast,post,$,all,make}=PS,guest=!pref.csrf;
const names=pref.tools||{calc:'Máy tính khoa học',units:'Chuyển đổi đơn vị',graph:'Vẽ đồ thị',pad:'Giấy nháp điện tử',flash:'Flashcard'};
if(!Object.keys(names).length)return;
const prefix='ps52.'+pref.personal+'.',mem={},cached={},views={},modules={},pending={};
const id=()=>Array.from(crypto.getRandomValues(new Uint8Array(12)),v=>v.toString(16).padStart(2,'0')).join('');
const clone=o=>JSON.parse(JSON.stringify(o));
function recall(k,def){
  if(k in mem)return clone(mem[k]);
  try{if(!guest)return JSON.parse(sessionStorage.getItem(prefix+k))??(window.Sync57?.local('restore',true)&&(k!=='cards'||Sync57.local('allowCards'))?Sync57.local(k,def):def)}catch{}
  return def;
}
function store(k,v){
  if(guest){mem[k]=clone(v);return}
  if(window.Sync57?.local('restore',true)&&(k!=='cards'||Sync57.local('allowCards')))Sync57.keep(k,v);
  try{sessionStorage.setItem(prefix+k,JSON.stringify(v))}
  catch{mem[k]=clone(v);toast('Thiếu chỗ lưu bản nháp. Hãy lưu vào tài khoản hoặc xuất tệp trước khi đóng.',true)}
}
window.addEventListener('beforeunload',e=>{
  if(Object.keys(mem).length>0&&(guest?Object.keys(mem).some(k=>k.endsWith('-draft')&&mem[k]?.dirty||k==='cards'&&Object.keys(mem[k]).length):true)){
    e.preventDefault();e.returnValue='';
  }
});
const el=(tag,cls='',text='')=>make(tag,cls,text);
function group(...xs){const d=el('div','kr');d.append(...xs);return d}
function btn(label,fn,cls=''){
 const b=el('button','kb '+cls,label);b.type='button';
 b.onclick=async e=>{
   if(b.dataset.busy)return;
   try{
     const promise=fn(e);
     if(promise?.then){b.dataset.busy='1';await promise}
   }catch(err){toast(err.message||'Chưa hoàn tất thao tác.',true)}
   finally{delete b.dataset.busy}
 };return b;
}
function input(title,v='',type='text',max=200){
 const e=el(type==='area'?'textarea':'input');if(type!=='area')e.type=type;
 e.setAttribute('aria-label',title);e.placeholder=title;e.maxLength=max;
 if(type==='checkbox')e.checked=!!v;else e.value=v;return e;
}
function select(title,data,value){
 const e=el('select');e.setAttribute('aria-label',title);
 for(let [k,n] of Object.entries(data))e.add(new Option(n,k));
 if(value!=null)e.value=value;return e;
}
function field(title,e){const d=el('label','kf',title);d.append(e);return d}
function more(title,...nodes){const d=el('details');d.append(el('summary','',title),...nodes);return d}
function link(text,href){const a=el('a','',text);a.href=href;return a}
async function copy(s){
 if(!s)return;
 try{await navigator.clipboard.writeText(String(s));toast('Đã sao chép.')}catch{prompt('Sao chép nội dung bên dưới',s)}
}
async function note(s){
 if(!s.trim()||guest)return toast('Cần nội dung và kết nối với tài khoản để lưu ghi chú.',true);
 if(await post('free',{note:s}))toast('Đã thêm vào Sổ tay → Ghi chú tự do.');
}
function download(name,data,type='text/csv;charset=utf-8'){
 const a=link('',URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type})));
 a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function png(canvas,name){canvas.toBlob(blob=>blob?download(name+'.png',blob):toast('Không tạo được ảnh.',true))}
function request(tool,op,data={},quiet=false){
 if(guest||!navigator.onLine&&op!=='write')return Promise.resolve(null);
 return post(op,{tool,...data},quiet,'/tools-data');
}
const status=(s,t)=>{s.textContent=t;s.classList.toggle('bad',t.startsWith('Không'))};
async function prefs(k,initial){
 const key='setting-'+k;
 let row=recall(key,{id:'pref-'+k,kind:'pref',version:0,title:names[k],body:initial});
 const remote=await request(k,'get',{ids:row.id},true);
 if(remote?.items.length&&!row.pending)row=remote.items[0];
 let busy=false,timer;
 const save=async()=>{
   if(busy||!row.pending)return;
   busy=true;
   const before=JSON.stringify(row.body),r=await request(k,'write',{changes:JSON.stringify([row])},true);
   busy=false;
   if(r?.saved){row.version++;row.pending=before!==JSON.stringify(row.body);if(row.pending)timer=setTimeout(save,900)}
   if(r?.conflict){
     const other=await request(k,'get',{ids:row.id});
     if(other?.items.length){
       if(confirm('Cài đặt đã đổi ở thiết bị khác. Dùng lựa chọn hiện tại thay thế? Hủy để giữ cài đặt máy kia.')){
         row.version=other.items[0].version;timer=setTimeout(save,500);
       }else{row=other.items[0];toast('Mở lại trang để áp dụng cài đặt đã lưu.')}
     }
   }
   store(key,row);
 };
 window.addEventListener('online',save);if(row.pending)save();
 return {get:()=>({...initial,...row.body}),set:body=>{row.body=body;row.pending=true;store(key,row);clearTimeout(timer);timer=setTimeout(save,1000)}};
}
// Named graph and pad documents. The latest draft remains local to this tab and login.
function library(k,root,blank,render){
 let doc=recall(k+'-draft',null),timer,writing=false,change=0;
 const fresh=()=>({kind:k,id:id(),version:0,title:names[k],body:blank()});
 if(!doc)doc=fresh();
 const title=input('Tên tài liệu',doc.title,'text',90),msg=el('small','sync52',''),list=el('div','klist'),host=el('div','keditor');
 msg.setAttribute('role','status');
 function persist(){clearTimeout(timer);store(k+'-draft',doc)}
 function dirty(){
   change++;doc.dirty=true;status(msg,'Chưa đồng bộ · bản nháp trong thẻ này');
   clearTimeout(timer);timer=setTimeout(persist,350);
 }
 function leave(){return !writing&&(!doc.dirty||confirm('Thay bản nháp chưa đồng bộ đang mở? Hãy hủy và lưu trước nếu cần giữ lại.'))}
 function show(item){
   doc=item;title.value=doc.title;host.replaceChildren();list.replaceChildren();status(msg,doc.dirty?'Chưa đồng bộ':doc.version?'Đã lưu':'Bản nháp mới');
   render(host,doc.body,dirty);persist();
 }
 async function save(book=false,asCopy=false){
   if(writing)return;
   if(!title.value.trim())return toast('Hãy đặt tên trước khi lưu.');
   if(asCopy){doc.id=id();doc.version=0;doc.dirty=true}
   writing=true;const stamp=change;
   doc.title=title.value.trim();doc.book=book;persist();status(msg,'Đang lưu…');
   const r=await request(k,'write',{changes:JSON.stringify([doc])});
   writing=false;
   if(r?.conflict){
     status(msg,'Chưa đồng bộ · có bản mới trên máy khác');
     if(confirm('Tài liệu đã được thay đổi hoặc xóa. Lưu riêng thành bản sao để giữ cả hai?'))return save(book,true);
   }else if(r?.saved){
     doc.version++;doc.dirty=change!==stamp;
     status(msg,r.queued?'Đã lưu trên máy · chờ đồng bộ':doc.dirty?'Chưa đồng bộ':book?'Đã lưu · Sổ tay → Nội dung đã lưu':'Đã lưu');persist();
   }else{
     doc.dirty=true;persist();status(msg,'Không thể đồng bộ · giữ bản nháp trong thẻ này');
   }
 }
 async function open(key){
   if(doc.id===key&&doc.dirty)return;
   if(!leave())return;
   const r=await request(k,'get',{ids:key});if(!r?.items[0])return toast('Chưa mở được. Kiểm tra mạng và tài liệu.',true);
   if(leave())show(r.items[0]);
 }
 async function browse(){
   const r=await request(k,'list');
   if(!r)return status(msg,'Không thể đồng bộ · cần kết nối và đăng nhập');
   const rows=r.items.filter(x=>x.kind===k);
   list.replaceChildren(el('strong','',rows.length?'Đã lưu trên tài khoản':'Chưa có tài liệu đã lưu.'));
   let i=0;
   function page(){
     next.remove();
     for(const a of rows.slice(i,i+15)){
       const row=group(btn(a.title,()=>open(a.id)),el('small','',Math.ceil(a.bytes/1024)+' KiB'),btn('Xóa',async()=>{
         if(writing||!confirm('Xóa tài liệu và mục liên kết trong sổ tay? Thao tác không thể hoàn tác.'))return;
         const r=await request(k,'write',{changes:JSON.stringify([{...a,erase:true}])});
         if(r?.saved){row.remove();if(doc.id===a.id){if(doc.dirty){doc.id=id();doc.version=0;dirty()}else show(fresh())}}
         else toast('Chưa xóa được. Hãy tải lại danh sách.',true);
       }));list.append(row);
     }
     i+=15;if(i<rows.length)list.append(next);
   }
   const next=btn('Xem thêm',page);page();
 }
 title.oninput=()=>{doc.title=title.value;dirty()};
 root.append(group(title,btn('Lưu',()=>save(),'primary'),btn('Lưu bản sao',()=>save(false,true)),btn('Mở / Xóa',browse),btn('Tạo mới',()=>{if(leave())show(fresh())}),btn('Gắn vào sổ tay',()=>save(true))),msg,list,host);
 window.addEventListener('pagehide',persist);
 show(doc);
 if(args.get('tool')===k&&/^[a-f0-9]{24}$/.test(args.get('open')))open(args.get('open'));
 return {data:()=>doc.body,dirty,save};
}
const stage=$('#stage52'),shelf=$('#shelf52'),quick=!stage,box=el('section','paper kit52'),bar=el('div','kr kbar'),slots=el('div','kslots');
let current='',seq=0;
const minimized=btn('Mở lại',()=>{minimized.hidden=true;open(current)},'kshortcut');
minimized.hidden=true;if(quick)($('.tutor .heading')||document.body).append(minimized);
const close=()=>{
 minimized.hidden=true;document.body.classList.remove('kit-mini');
 box.hidden=true;document.body.classList.remove('kit-open');box.classList.remove('kfull');
 window.activeTool57='';
 if(!quick){shelf.hidden=false;readiness();history.replaceState(null,'','/?p=tools')}
};
const full=()=>{box.classList.toggle('kfull');fit()};
const picker=select('Công cụ học tập',{'':'Chọn công cụ',...names});
picker.onchange=()=>{if(picker.value)open(picker.value);else close()};
const grip=el('strong','grip52','⠿');
grip.title='Kéo để di chuyển';
bar.append(grip,picker,btn('⛶',full),btn(quick?'Thu nhỏ':'Danh sách',()=>{
  close();
  if(quick){
    document.body.classList.add('kit-mini');minimized.hidden=false;minimized.textContent='Mở lại · '+names[current];
  }
}),btn('Đóng',close));
bar.children[2].title='Phóng to hoặc thu nhỏ';bar.children[2].setAttribute('aria-label',bar.children[2].title);
box.append(bar,slots);box.hidden=true;(stage||document.body).append(box);
let pos=recall('position',[innerWidth-596,64]);
function fit(){
 const vv=window.visualViewport,small=innerWidth<=760;
 box.style.setProperty('--vh52',(vv?.height||innerHeight)+'px');
 box.style.setProperty('--vt52',(vv?.offsetTop||0)+'px');
 if(!quick||small||box.classList.contains('kfull'))return;
 box.style.left=Math.max(0,Math.min(innerWidth-box.offsetWidth-4,pos[0]))+'px';
 box.style.top=Math.max(0,Math.min(innerHeight-box.offsetHeight-4,pos[1]))+'px';
}
window.addEventListener('resize',fit);window.visualViewport?.addEventListener('resize',fit);window.visualViewport?.addEventListener('scroll',fit);
grip.onpointerdown=e=>{
 const rect=box.getBoundingClientRect();grip.setPointerCapture(e.pointerId);
 grip.onpointermove=a=>{pos=[rect.left+a.clientX-e.clientX,rect.top+a.clientY-e.clientY];fit()};
 grip.onlostpointercapture=()=>{store('position',pos);grip.onpointermove=null};
};
const files={calc:['math52','calc'],units:['math52','unitdata','units'],graph:['math52','csv52','graph'],pad:['pad'],flash:['csv52','flash']};
async function readiness(){
 for(const b of all('[data-tool]')){
   const label=b.parentElement.querySelector('.available52');
   try{
     const paths=files[b.dataset.tool].map(x=>'/'+x+'.js?v=57');
     const ready=(await Promise.all(paths.map(p=>caches.match(p)))).every(Boolean);
     label.textContent=ready?'✓ Đã lưu để dùng ngoại tuyến':'Cần mở một lần khi có mạng';
     if(guest&&!ready)b.disabled=true;
   }catch{label.textContent='Trình duyệt chưa hỗ trợ lưu ngoại tuyến.'}
 }
}
function script(name){
 return cached[name]||(cached[name]=new Promise((resolve,reject)=>{
   const s=el('script');s.src='/'+name+'.js?v=57';s.onload=resolve;s.onerror=()=>{delete cached[name];reject(Error('Chưa tải được công cụ. Hãy kết nối mạng rồi thử lại.'))};document.head.append(s);
 }));
}
async function open(k,data){
 window.activeTool57=k;
 if(data&&args.get('pane')==='1'&&top!==self&&parent.Desk57&&current&&k!==current){
   const item={v:1,target:k,text:String(data.text??data.expr??data.value??data.back??''),...data};
   parent.Desk57.open(Route57.href(k),names[k],true,item);return;
 }
 if(!Object.hasOwnProperty.call(names,k))return toast('Công cụ đang tạm đóng.');
 document.body.classList.remove('kit-mini');minimized.hidden=true;
 const turn=++seq;current=k;picker.value=k;box.hidden=false;document.body.classList.add('kit-open');
 if(quick){if($('#mini5')&&!$('#mini5').hidden)$('[data-mini="0"]')?.click()}
 else{shelf.hidden=true;history.replaceState(null,'','/?p=tools&tool='+k)}
 fit();
 store('recent',[k,...recall('recent',[]).filter(x=>x!==k)].slice(0,3));recent();
 for(const node of slots.children)node.hidden=true;
 if(!pending[k]){
   const root=el('div','kmodule '+k+'52','Đang mở…');slots.append(root);
   views[k]={root};
   pending[k]=(async()=>{
     for(let file of files[k])await script(file);
     root.replaceChildren();views[k].api=await modules[k](root)||{};
   })().catch(e=>{root.textContent=e.message;delete pending[k];toast(e.message,true)});
 }
 views[k].root.hidden=false;
 await pending[k];
 if(seq!==turn)return;
 if(data)views[k].api?.receive?.(data);
 views[k].api?.wake?.();fit();
 if(!quick&&!args.has('pane'))box.scrollIntoView({block:'start'});
}
const recent=()=>{
 const dest=$('#recent52');if(!dest)return;
 const keys=recall('recent',[]).filter(k=>names[k]);
 if(keys.length)dest.replaceChildren(group(el('small','','Gần đây'),...keys.map(k=>btn(names[k],()=>open(k)))));
};
window.K={modules,open,el,btn,group,field,input,select,more,link,id,clone,recall,store,request,prefs,copy,note,download,png,library,full,toast,names,guest,status};
if(quick){
 const menu=el('div','paper kpick');menu.hidden=true;
 const shortcut=btn('Công cụ',()=>{
   if(!box.hidden){close();return}
   menu.hidden=!menu.hidden;
   if(!menu.hidden){
     const keys=[...new Set([...recall('recent',[]),...Object.keys(names)])].filter(k=>names[k]);
     menu.replaceChildren(...keys.map(k=>btn(names[k],()=>{menu.hidden=true;return open(k)})));
   }
 },'kshortcut kmain52');document.body.append(shortcut,menu);
 if($('.tutor .heading'))$('.tutor .heading').append(shortcut);
 if($('#mini5')){
   const mini=$('#mini5');
   const update=()=>{shortcut.hidden=!mini.hidden;menu.hidden=true};
   new MutationObserver(update).observe(mini,{attributes:true,attributeFilter:['hidden']});update();
   const inside=btn('Công cụ',()=>{$('[data-mini="0"]').click();setTimeout(()=>shortcut.click(),30)});
   mini.querySelector('.line5').append(inside);
 }
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!document.querySelector('dialog[open]')){menu.hidden=true;close()}});
 for(const container of all('[data-attach]')){
   const k=container.dataset.attach;
   if(!names[k])continue;
   const load=btn('Xem hình trong sổ tay',async()=>{
     const item=await request(k,'get',{ids:container.dataset.key});
     if(!item?.items[0])return toast('Chưa thể mở mục đã lưu.');
     for(let name of files[k])await script(name);
     const canvas=el('canvas','preview52');
     (k==='graph'?K.previewGraph:K.previewPad)(canvas,item.items[0].body);
     container.replaceChildren(canvas,btn('Thu gọn',()=>container.replaceChildren(load)));
   });
   container.append(load);
 }
 const flash=(front,back='',context={})=>open('flash',{front,back,...context});
 window.K.card=flash;
 if(names.flash){
   const attach=()=>{
     for(const a of all('.actions5:not([data-card]),.entry5:not([data-card]),[id^="formula-"]:not([data-card])')){
       a.dataset.card='1';
       const formula=a.id.startsWith('formula-'),dest=formula&&a.tagName==='TR'?a.lastElementChild:a;
       const b=btn(formula?'':'Tạo flashcard',()=>{
         if(formula)return flash('',a.innerText.trim(),{formula:a.innerText.trim()});
         const pair=a.closest('.dialog');
         if(pair)return flash(pair.querySelector('.ask p').innerText,pair.querySelector('.answer p').innerText);
         const quote=a.querySelector('blockquote').innerText,notes=a.querySelector('p.multiline').innerText;
         const origin=a.querySelector('a[href*="p=theory"]');
         return flash(notes&&quote?quote:'',notes||quote,{lesson:origin?new URL(origin.href).searchParams.get('b'):'',grade:origin?new URL(origin.href).searchParams.get('grade'):''});
       },formula?'card52':'');
       b.setAttribute('aria-label','Tạo flashcard');dest.append(b);
     }
   };
   attach();for(const chat of all('.classroom'))new MutationObserver(attach).observe(chat,{childList:true,subtree:true});
 }
}else{
 recent();readiness();
 for(const b of all('[data-tool]'))b.onclick=()=>open(b.dataset.tool);
 if(args.get('tool'))open(args.get('tool'),args.get('newcard')==='1'?{front:'',back:''}:undefined);
}
})();
