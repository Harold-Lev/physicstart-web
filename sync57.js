'use strict';
(()=>{
const {pref,$,all,make,toast,args}=PS;
if(!pref.scope||!pref.csrf)return;
const scope=pref.scope,prefix='ps57.'+scope+'.',docs=pref.docs||{},settings=$('#syncBody');
const paths={flash:'flashcards',pad:'drawings',graph:'graphs',calc:'calculator',units:'units'};
const ops={free:'notes',edit:'notes',bulk:'notes',folder:'notes',star:'bookmarks',profile:'profile',goals:'profile',reading:'settings',colors:'settings',mini:'settings',focus:'settings',tick:'sync'};
const id=()=>Array.from(crypto.getRandomValues(new Uint8Array(12)),x=>x.toString(16).padStart(2,'0')).join('');
const when=t=>t?new Date(t).toLocaleString('vi-VN'):'Chưa có';
const button=(name,fn)=>{const b=make('button','btn small',name);b.type='button';b.onclick=async()=>{b.disabled=true;try{await fn()}catch(e){toast(e.message,true)}finally{b.disabled=false}};return b};
function local(key,def=null){try{return JSON.parse(localStorage.getItem(prefix+key))??def}catch{return def}}
function keep(key,value){
 try{if(value==null)localStorage.removeItem(prefix+key);else localStorage.setItem(prefix+key,JSON.stringify(value));return true}
 catch{toast('Thiếu bộ nhớ thiết bị. Hãy xuất hoặc đồng bộ trước khi đóng.',true);return false}
}
const dbp=new Promise(resolve=>{
 try{const r=indexedDB.open('ps-pending-57',1);
 r.onupgradeneeded=()=>r.result.createObjectStore('jobs',{keyPath:'id'}).createIndex('owner','owner');
 r.onsuccess=()=>resolve(r.result);r.onerror=r.onblocked=()=>resolve(null)}catch{resolve(null)}
});
const memory=new Map();
async function queue(action='list',arg){
 const db=await dbp;
 if(!db){
   if(action==='put')memory.set(arg.id,arg);
   if(action==='delete')memory.delete(arg);
   return [...memory.values()];
 }
 return new Promise((ok,no)=>{
  const t=db.transaction('jobs',action==='list'?'readonly':'readwrite'),s=t.objectStore('jobs');
  const r=action==='list'?s.index('owner').getAll(scope):s[action](arg);
  t.oncomplete=()=>{ok(r.result);if(action!=='list')window.dispatchEvent(new Event('ps:queue'))};
  t.onabort=()=>no(Error('Không đủ chỗ để lưu ngoại tuyến.'));
 });
}
const jobs=async()=> (await queue()).sort((a,b)=>a.at-b.at||a.id.localeCompare(b.id));
const status=make('a','syncMark57','Đã lưu');status.href='/settings#sync57';status.setAttribute('role','status');
($('.profile')||$('#foot5'))?.prepend(status);
let running=null,retry=0,timer,pending=0,detail=false,checking=false,serial=0;
const count=async()=>{
 const rows=await jobs();pending=rows.length;
 status.textContent=!navigator.onLine?'Mất kết nối':rows.some(r=>r.status===409)?'Cần xử lý xung đột':running?'Đang lưu':pending?'Chưa đồng bộ · '+pending:'Đã đồng bộ';
 if(settings)await panel(rows);
};
async function api(path,fields){
 const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),16000);
 try{
  const r=await fetch('/api/v1/'+path,{signal:controller.signal,cache:'no-store',...(fields?{method:'POST',body:new URLSearchParams({...fields,csrf:pref.csrf,scope})}:{})});
  const x=await r.json();
  if(!r.ok)throw Object.assign(Error(x.error?.message||'Lỗi máy chủ'),{status:r.status});
  return x.data;
 }finally{clearTimeout(timeout)}
}
function job(path,fields){
 const clean={};
 for(const [k,v] of Object.entries(fields)){
  if(/csrf|pass|otp|secret|token|cookie|authorization/i.test(k))continue;
  clean[k]=String(v);
 }
 const rid=id();return {path,fields:{...clean,rid},owner:scope,id:rid,at:Date.now()+((serial++%1000)/1000)};
}
async function send(path,fields){
 const item=job(path,fields);
 if(!(await dbp)&&!navigator.onLine)throw Error('Thiết bị chặn IndexedDB. Hãy giữ trang mở và thử lại khi có mạng.');
 ++pending;status.textContent='Đang lưu';
 await queue('put',item);
 if(navigator.onLine){
   if(running)await running;
   await new Promise(ok=>setTimeout(ok,fields.op==='tick'?0:45));
   let result=(await flush())[item.id];
   if(!result&&running)result=(await running)[item.id];
   if(result?.ok)return result.data;
   if(!result&&!(await jobs()).some(x=>x.id===item.id)){
     // A concurrent tab may have drained this operation. Replay the same receipt.
     const again=await api(item.path,item.fields);
     return again;
   }
   if(result&&!result.ok)throw Error(result.error+' Mở Cài đặt → Đồng bộ và lưu trữ.');
 }
 await count();
 return {queued:true,saved:true,message:'Đã lưu trên thiết bị, đang chờ đồng bộ.'};
}
function flush(){
 if(running)return running;
 clearTimeout(timer);
 running=drain().finally(()=>{running=null;count().catch(()=>{})});
 return running;
}
async function drain(){
 const results={};
 if(!navigator.onLine)return results;
 for(let pass=0;pass<12;pass++){
  const rows=(await jobs()).filter(r=>!r.status);
  if(!rows.length)break;
  let size=0,batch=[];
  for(let r of rows){
    size+=encodeURIComponent(JSON.stringify(r.fields)).length;
    if(batch.length&&(size>2300000||batch.length===12))break;
    batch.push(r);
  }
  status.textContent='Đang lưu';
  try{
    const data=await api('sync',{op:'batch',items:JSON.stringify(batch.map(({path,fields})=>({path,fields})))});
    for(let i=0;i<batch.length;i++){
      const r=batch[i],v=data.results[i];results[r.id]=v;
      if(v.ok){await queue('delete',r.id);keep('last',Date.now())}
      else{r.status=v.status;r.error=v.error;await queue('put',r)}
    }
    retry=0;keep('error',null);
  }catch(e){
    keep('error',e.status?e.message:'Không liên lạc được với máy chủ.');
    if([400,413].includes(e.status)){
      const r=batch[0];r.status=e.status;r.error=e.message;await queue('put',r);results[r.id]={ok:false,error:e.message};
    }else if(![401,403].includes(e.status)&&retry<5)timer=setTimeout(flush,1500*2**retry++);
    break;
  }
 }
 return results;
}
async function pull(){
 if(checking||!navigator.onLine||top!==self)return;
 checking=true;
 try{
   await flush();
   let since=local('cursor',0),more=true,changed=false;
   const updates=[];
   for(let i=0;i<4&&more;i++){
     const reply=await api('sync?limit=100&since='+since);
     if(reply.scope!==scope)return;
     if(since&&reply.items.length||reply.revision>pref.revision)changed=true;
     since=reply.cursor;more=reply.more;
     if(since>local('cursor',0))keep('cursor',since);
     updates.push(...reply.items);
   }
   if(updates.length){
     window.dispatchEvent(new CustomEvent('ps:changes',{detail:updates}));
     for(const frame of all('#panes57 iframe'))frame.contentWindow?.dispatchEvent(new CustomEvent('ps:changes',{detail:updates}));
   }
   keep('last',Date.now());await count();
   if(changed){status.title='Có cập nhật · tải lại để xem';if(settings)settings.prepend(button('Có cập nhật · Tải lại',()=>location.reload()))}
 }catch(e){status.textContent='Chưa đồng bộ';keep('error',e.message)}finally{checking=false}
}
async function post(op,fields,url){
 const path=url==='/tools-data'?paths[fields.tool]:ops[op];
 return send(path,{...fields,op});
}
async function patch(key,diff,erase=false){
 let prev=docs[key]||{body:{},version:0};
 const r=await send('workspace',{op:erase?'erase':'patch',id:key,version:prev.version,base:JSON.stringify(prev.body),body:JSON.stringify(diff)});
 if(erase)delete docs[key];else docs[key]={version:r.version||prev.version+1,body:r.body||{...prev.body,...diff},stamp:Date.now()/1000};
 return r;
}
async function compare(r,node){
 const f=r.fields,tools=f.changes?JSON.parse(f.changes):null;
 let server,device=tools||f;
 if(tools){
   server=[];
   for(let i=0;i<tools.length;i+=80)server.push(...(await api(r.path+'?ids='+tools.slice(i,i+80).map(x=>x.id).join(','))).items);
 }else if(f.op==='bulk'){
   server=await Promise.all(f.ids.split(',').map(async k=>(await api('notes?id='+Number(k))).items[0]));
 }
 else if(r.path==='workspace')server=(await api('workspace')).items[f.id];
 else server=(await api('notes?id='+Number(f.id))).items[0];
 const target=make('div','resolve57','');
 if(tools){
   const diff=tools.filter(r=>r.version!==(server.find(x=>x.id===r.id)?.version||0));
   target.append(make('p','',diff.map(x=>x.title||x.kind).join(', ')+' · khác phiên bản'));
 }else if(f.note!==undefined){
   target.append(make('p','',server?.removed||!server?'Mục gốc đã xóa. Giữ nội dung sẽ tạo ghi chú tự do.':f.note!==server.note?'Nội dung ghi chú khác nhau.':'Màu hoặc vị trí đã thay đổi.'));
 }
 const box=(title,v)=>{const d=make('details','','');d.open=true;d.append(make('summary','',title),make('pre','',v?JSON.stringify(v,null,2):'Đã xóa'));return d};
 target.append(box('Trên thiết bị · '+when(r.at),device),box('Trên máy chủ · '+when((server?.stamp||server?.[0]?.stamp)*1000),server));
 const replace=async how=>{
   if(!confirm(how==='server'?'Bỏ thay đổi này trên thiết bị?':'Lưu lựa chọn này?'))return;
   if(how!=='server'){
    const next={...f};let path=r.path;
    if(tools){
     const ids={};
     for(let item of tools){
       const current=server.find(a=>a.id===item.id);
       if(item.version===(current?.version||0))continue;
       if(how==='both'&&item.kind!=='pref'&&!item.erase){
         ids[item.id]=id();item.id=ids[item.id];item.version=0;item.title=item.title.slice(0,70)+' (bản sao)';
       }else item.version=current?.version||0;
     }
     for(let item of tools)if(ids[item.body?.deck])item.body.deck=ids[item.body.deck];
     next.changes=JSON.stringify(tools.filter(x=>!x.erase||x.version));
     if(next.changes==='[]')return toast('Mục đã bị xóa. Chọn giữ bản máy chủ.');
    }else if(f.op==='bulk'){
      next.versions=JSON.stringify(Object.fromEntries(server.filter(Boolean).map(x=>[x.id,x.version])));
      next.ids=server.filter(Boolean).map(x=>x.id).join(',');
      if(!next.ids)return toast('Không còn mục trên máy chủ.');
    }else if(path==='workspace'){
      if(how==='both'){next.id='layout-'+id();next.version=0;next.body=JSON.stringify({...JSON.parse(f.base),...JSON.parse(f.body)})}
      else next.version=server?.version||0;
    }else if(how==='both'||!server||server.removed){
      if(f.op==='delete')return toast('Mục không còn. Chọn giữ bản máy chủ.');
      next.op='free';next.note=[f.note,f.quote||server?.quote].filter(Boolean).join('\n').slice(0,1500);
    }else next.version=server.version;
    await queue('put',job(path,next));
   }
   await queue('delete',r.id);await flush();await count();
 };
 target.append(button('Giữ bản máy chủ',()=>replace('server')),button('Giữ bản thiết bị',()=>replace('local')));
 if(f.op!=='bulk'&&f.op!=='delete'&&f.op!=='erase'&&!tools?.some(x=>x.erase||x.kind==='pref')&&(r.path!=='workspace'||f.id.startsWith('layout-')))target.append(button('Giữ cả hai',()=>replace('both')));
 node.append(target);
}
async function panel(rows){
 let bytes=0;
 try{
   for(let k of Object.keys(localStorage))if(k.startsWith(prefix))bytes+=new Blob([localStorage[k]]).size;
   for(let k of Object.keys(sessionStorage))if(k.startsWith('ps52.'+pref.personal+'.'))bytes+=new Blob([sessionStorage[k]]).size;
 }catch{}
 bytes+=new Blob([JSON.stringify(rows)]).size;
 const n=rows.filter(x=>x.status===409).length;
 const label=(navigator.onLine?'Trực tuyến':'Ngoại tuyến')+' · Lần gần nhất '+when(local('last'))+' · '+rows.length+' thay đổi đang chờ · '+n+' xung đột · '+(bytes/1024).toFixed(1)+' KiB bản nháp và hàng đợi';
 const refresh=async()=>{retry=0;for(const r of rows)if(r.status!==409){delete r.status;delete r.error;await queue('put',r)}await pull();await count()};
 settings.replaceChildren(make('p','',label),make('small','',local('error','')),button('Đồng bộ ngay',pull),button('Thử lại',refresh),button('Xem thay đổi đang chờ',()=>{detail=!detail;count()}));
 for(const r of rows){
   if(!detail&&!r.status)continue;
   const row=make('div','paper panel5',r.path+' · '+when(r.at)+' '+(r.error||''));
   if(detail)row.append(make('pre','',JSON.stringify(r.fields,null,2)));
   if(r.status===409)row.append(button('Giải quyết xung đột',()=>compare(r,row)));
   row.append(button('Bỏ thay đổi',async()=>{if(confirm('Bỏ vĩnh viễn thay đổi chưa đồng bộ này?')){await queue('delete',r.id);count()}}));
   settings.append(row);
 }
 const opt=(k,label,on)=>{
   const l=make('label','',label),b=document.createElement('input');b.type='checkbox';b.checked=local(k,on);
   b.onchange=()=>{keep(k,b.checked);if(!b.checked){
     keep(k==='restore'?'resume':'cards',null);
     if(k==='restore'){for(let x of ['desk','graph-draft','pad-draft','calc','study52','cards','flashform','note.new'])keep(x,null)}
   }};
   l.prepend(b);settings.append(l);
 };
 opt('restore',' Cho phép tiếp tục phiên trên máy này',true);opt('allowCards',' Giữ thẻ để ôn sau khi mở lại trên máy riêng',false);
 const a=make('a','','Quản lý bài và công cụ ngoại tuyến');a.href='/?p=downloads';
 settings.append(a,button('Xóa bản lưu ngoại tuyến',async()=>{
   if(rows.length)return toast('Hãy xử lý hàng đợi trước khi xóa.',true);
   if(!confirm('Xóa bản nháp của tài khoản trên máy và bài tải công khai dùng chung? Bản trên máy chủ vẫn còn.'))return;
   for(let k of Object.keys(localStorage))if(k.startsWith(prefix))localStorage.removeItem(k);
   for(let k of Object.keys(sessionStorage))if(k.startsWith('ps52.'+pref.personal+'.'))sessionStorage.removeItem(k);
   if(window.caches)await caches.delete('ps-public-lessons');
   count();
 }));
}
function resume(){
 if(top!==self||!local('restore',true))return;
 const past=local('resume');
 if($('#welcome5')&&past){
   const d=make('section','paper panel5','Bạn có một phiên làm việc chưa hoàn thành.');
   const info=make('details','','');info.append(make('summary','','Xem chi tiết'),make('p','',past.title+' · '+when(past.at)));
   d.append(info,button('Tiếp tục',()=>{if(/^\/\?p=(theory|tools|book|tutor|workspace)(&|$)/.test(past.url))location.assign(past.url)}),button('Bỏ qua',()=>{keep('resume',null);d.remove()}));
   $('#welcome5').after(d);
 }
 const save=()=>{
  if(!local('restore',true))return;
  const a=new URLSearchParams(location.search);
  if(!['theory','tools','book','tutor','workspace'].includes(a.get('p')))return;
  for(const k of [...a.keys()])if(!['p','b','grade','tool','ref','thread','open','item','layout'].includes(k))a.delete(k);
  a.set('resume','1');keep('resume',{url:'/?'+a,title:document.title+' '+(pref.tools[a.get('tool')]||'')+(a.get('b')?' · Bài '+a.get('b'):''),at:Date.now()});
 };
 addEventListener('pagehide',save);document.addEventListener('visibilitychange',()=>{if(document.hidden)save()});save();
}
window.Sync57={post,send,api,patch,docs,keep,local,id,button,flush,jobs,handles:(op,url)=>url==='/api'&&Object.prototype.hasOwnProperty.call(ops,op)||url==='/tools-data'&&op==='write'};
if($('#purge57')&&pref.modules.book)$('#purge57').append(button('Dọn thùng rác Sổ tay',async()=>{
 if(confirm('Xóa vĩnh viễn tất cả mục trong thùng rác Sổ tay? Không thể khôi phục.')){
 const r=await api('notes',{op:'purge',rid:id(),confirm:'purge',before:Math.floor(Date.now()/1000)});toast('Đã xóa '+r.count+' mục.');location.reload()}
}));
document.addEventListener('submit',e=>{
 if(e.target.action?.endsWith('/logout')&&(pending||memory.size)&&!confirm('Còn thay đổi chưa đồng bộ. Chọn Hủy để đồng bộ trước. OK để đăng xuất và giữ hàng đợi riêng trên máy này.'))e.preventDefault();
},true);
window.addEventListener('beforeunload',e=>{if(memory.size){e.preventDefault();e.returnValue=''}});
for(const f of all('form[data-op="free"],form[data-op="edit"]')){
 const a=f.querySelector('textarea');if(!a)continue;
 let key='note.'+(f.querySelector('[name="id"]')?.value||'new');
 if(local('restore',true)&&local(key)!=null){a.value=local(key);f.closest('details')?.setAttribute('open','')}
 a.addEventListener('input',()=>{if(local('restore',true))keep(key,a.value)});
 f.addEventListener('ps:saved',()=>keep(key,null));
}
window.addEventListener('online',pull);window.addEventListener('offline',count);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)pull()});
window.addEventListener('pageshow',e=>{if(e.persisted)pull()});
try{
 const channel=new BroadcastChannel('ps-sync-'+scope);
 channel.onmessage=()=>count();
 // Broadcast only activity, never the job body or credentials.
 window.addEventListener('ps:queue',()=>channel.postMessage(1));
}catch{}
resume();count();if(top===self)pull();
})();
