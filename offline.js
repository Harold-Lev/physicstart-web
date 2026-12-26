'use strict';
(()=>{
const box=document.querySelector('#local5'),button=document.querySelector('#download5'),cacheKey='ps-public-lessons';
if(!document.querySelector('meta[name=study]')&&matchMedia('(prefers-color-scheme:dark)').matches)document.documentElement.dataset.theme='dark';
if(!('serviceWorker' in navigator)||!window.isSecureContext||!('caches' in window)){
  if(box)box.textContent='Cần HTTPS và trình duyệt có bộ nhớ ngoại tuyến.';
  if(button)button.disabled=true;return;
}
const controlled=navigator.serviceWorker.controller;
if(controlled)navigator.serviceWorker.addEventListener('controllerchange',()=>{
  const btn=document.createElement('button');
  btn.className='btn update51';btn.textContent='Có bản mới · Tải lại';
  btn.onclick=()=>location.reload();document.body.append(btn);
});
const ready=navigator.serviceWorker.register('/sw.js',{updateViaCache:'none'}).then(()=>navigator.serviceWorker.ready);
ready.catch(()=>{if(box)box.textContent='Không thể khởi động chế độ ngoại tuyến.'});
const notice=text=>window.PS?.toast(text);
if(button)button.onclick=async()=>{
  button.disabled=true;
  try{
    if(!confirm('Lưu bản bài học không kèm ghi chú vào thiết bị? Mọi người dùng trình duyệt này đều có thể đọc bản công khai.'))return;
    const {grade,num}=document.querySelector('#margins').dataset;
    await Promise.race([ready,new Promise((_,reject)=>setTimeout(reject,7000))]);
    const response=await fetch('/edition?grade='+grade+'&b='+num,{cache:'no-store',redirect:'error'});
    if(!response.ok||response.headers.get('X-PhysicStart')!=='public-lesson')throw Error();
    const html=await response.text();
    const c=await caches.open(cacheKey);
    await c.put('/saved-'+grade+'-'+num+'.html',new Response(html,{headers:{'Content-Type':'text/html; charset=utf-8',
      'Content-Security-Policy':"default-src 'none'; img-src data:; style-src 'self' 'unsafe-inline'; font-src 'self'; script-src 'self'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'",
      'X-Title':encodeURIComponent(document.querySelector('.reader h1').textContent)}}));
    notice('Đã lưu bài trên thiết bị.');
  }catch{notice('Tải chưa thành công. Kiểm tra mạng và dung lượng thiết bị.')}
  finally{button.disabled=false}
};
async function list(){
  const c=await caches.open(cacheKey),items=await c.keys();
  box.textContent=items.length?'Các bài công khai trên thiết bị':'Thiết bị chưa lưu bài nào.';
  let size=0;
  for(let req of items){
    const row=document.createElement('div'),a=document.createElement('a'),del=document.createElement('button');
    row.className='line5';const r=await c.match(req);
    size+=(await r.blob()).size;
    a.textContent=decodeURIComponent(r.headers.get('X-Title'));a.href=req.url;
    del.className='plain';del.textContent='Xóa';
    del.onclick=async()=>{if(confirm('Xóa bài khỏi thiết bị?')){await c.delete(req);list()}};
    row.append(a,del);box.append(row);
  }
  const p=document.createElement('p');p.textContent='Bản bài học · '+(size/1048576).toFixed(2)+' MiB';box.append(p);
  if(items.length){
    const clear=document.createElement('button');clear.className='btn';clear.textContent='Xóa tất cả bài đã tải';
    clear.onclick=async()=>{if(confirm('Xóa mọi bản bài học ngoại tuyến trên trình duyệt này?')){await caches.delete(cacheKey);list()}};
    box.append(clear);
  }
  const tools=['calc','units','graph','pad','flash'];
  const labels=['Máy tính','Đơn vị','Đồ thị','Giấy nháp','Flashcard'];
  const active=(await caches.keys()).find(k=>k.startsWith('ps-shell-5.2.'));
  if(active){
    const shell=await caches.open(active),group=document.createElement('div');
    for(const [i,k] of tools.entries()){
      const path='/'+k+'.js?v=52';
      if(!await shell.match(path))continue;
      const b=document.createElement('button');b.className='btn small';
      b.textContent='Gỡ '+labels[i];b.onclick=async()=>{
        if(confirm('Gỡ mô-đun ngoại tuyến? Dữ liệu tài khoản vẫn được giữ.')){await shell.delete(path);list()}
      };
      group.append(b);
    }
    if(group.children.length){
      group.className='line5';
      const all=document.createElement('button');all.className='btn small';all.textContent='Gỡ tất cả công cụ ngoại tuyến';
      all.onclick=async()=>{
        if(!confirm('Gỡ các mô-đun công cụ đã tải trên thiết bị này?'))return;
        for(const name of tools.concat(['csv52','unitdata','math52']))await shell.delete('/'+name+'.js?v=52');
        list();
      };
      group.append(all);box.append(group);
    }
  }
  if(navigator.storage?.estimate){
    const {usage,quota}=await navigator.storage.estimate();
    if(quota)p.textContent+=' · Dung lượng trang trên thiết bị '+(usage/1048576).toFixed(1)+' / '+Math.floor(quota/1048576)+' MiB';
  }
}
if(box)list().catch(()=>box.textContent='Trình duyệt đang chặn bộ nhớ ngoại tuyến.');
})();
