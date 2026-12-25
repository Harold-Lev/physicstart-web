'use strict';
document.addEventListener('submit',event=>{
  const message=event.submitter?.dataset.confirm;
  if(message && !window.confirm(message)) event.preventDefault();
},true);
const csv=document.getElementById('csvfile');
if(csv)csv.addEventListener('change',async()=>{
  const file=csv.files[0], target=csv.form.elements.namedItem('raw');
  target.value='';
  if(!file)return;
  if(file.size>600000){alert('Tệp quá lớn. Hãy chia nhỏ CSV.');return;}
  try {target.value=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());}
  catch {alert('Hãy lưu lại CSV ở định dạng UTF-8.');}
});
const form=document.getElementById('compose');
if(form){
  const box=form.elements.namedItem('ask'), log=document.getElementById('messages');
  const recent=document.getElementById('recent'), statusLine=document.getElementById('status');
  const scroll=()=>{log.scrollTop=log.scrollHeight;};
  if(location.hash.startsWith('#msg-'))document.fonts.ready.then(()=>requestAnimationFrame(()=>document.getElementById(location.hash.slice(1))?.scrollIntoView({block:'center'})));
  const sendButton=form.querySelector('button[type=submit]');
  let busy=false;
  scroll();
  document.fonts.ready.then(scroll);
  async function send(record){
    if(busy||(!record&&!box.value.trim()))return;
    const body=new URLSearchParams(new FormData(form));
    if(record)body.set('record',record);
    busy=true;
    sendButton.disabled=true;
    box.readOnly=true;
    statusLine.textContent='Newton đang đọc…';
    try{
      const r=await fetch('/chat',{method:'POST',credentials:'same-origin',body});
      const data=await r.json();
      if(!r.ok)throw Error(data.error||'Không gửi được tin nhắn.');
      recent.insertAdjacentHTML('beforeend',data.html);
      while(recent.childElementCount>data.limit)recent.firstElementChild.remove();
      document.getElementById('versions').innerHTML=data.choices;
      box.value='';
      statusLine.textContent='';
      scroll();
    }catch(e){
      statusLine.textContent=e instanceof SyntaxError?'Hãy tải lại trang và kiểm tra đăng nhập.':e.message;
    }finally{
      busy=false;sendButton.disabled=false;box.readOnly=false;box.focus({preventScroll:true});
    }
  }
  form.addEventListener('submit',e=>{e.preventDefault();send();});
  box.addEventListener('keydown',e=>{
    if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();send();}
  });
  document.querySelector('.classroom').addEventListener('click',async e=>{
    const b=e.target.closest('button');
    if(!b)return;
    if(b.classList.contains('copy')){
      const p=b.parentElement.querySelector('p');
      try {await navigator.clipboard.writeText(p.innerText);b.textContent='Đã chép';}
      catch {window.getSelection().selectAllChildren(p);b.textContent='Chọn Sao chép';}
    }else if(b.dataset.text&&!busy){box.value=b.dataset.text;send();}
    else if(b.dataset.record){send(b.dataset.record);}
  });
}

// Sơ đồ Vật lí 10. Zoom is relative to the entire drawing fitted in the viewport.
;(()=>{
  const byId=id=>document.getElementById(id);
  const viewer=byId('map-viewer');
  if(!viewer)return;
  const svg=viewer.querySelector('.ps-diagram');
  const plus=byId('map-in'), minus=byId('map-out'), wide=byId('map-wide');
  const W=1600,H=1120, minZoom=.5, maxZoom=5;
  const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
  const bounded=(c,size,span)=>span>=size ? size/2 : clamp(c,span/2,size-span/2);
  let zoom=1,x=W/2,y=H/2,scale=1,expanded=false;
  const pointers=new Map();
  let start=null, moved=false;
  function paint(){
    const r=svg.getBoundingClientRect();
    if(!r.width||!r.height)return;
    scale=Math.min(r.width/W,r.height/H)*zoom;
    const w=r.width/scale,h=r.height/scale;
    x=bounded(x,W,w);
    y=bounded(y,H,h);
    svg.setAttribute('viewBox',[x-w/2,y-h/2,w,h].join(' '));
    svg.classList.toggle('pannable',zoom>1);
    const percent=Math.round(zoom*100)+'%';
    if(byId('map-percent').textContent!==percent)byId('map-percent').textContent=percent;
    plus.disabled=zoom>=maxZoom;
    minus.disabled=zoom<=minZoom;
  }
  // Screen coordinates relative to the drawing's viewport centre.
  function point(e){
    const r=svg.getBoundingClientRect();
    return {x:e.clientX-r.left-r.width/2,y:e.clientY-r.top-r.height/2};
  }
  function adjust(value,from={x:0,y:0},to=from){
    const next=clamp(value,minZoom,maxZoom);
    x+=(from.x-to.x*zoom/next)/scale;
    y+=(from.y-to.y*zoom/next)/scale;
    zoom=next;
    paint();
  }
  function fit(){x=W/2;y=H/2;zoom=1;paint();}
  plus.addEventListener('click',()=>adjust(zoom*1.25));
  minus.addEventListener('click',()=>adjust(zoom/1.25));
  byId('map-fit').addEventListener('click',fit);
  svg.addEventListener('wheel',e=>{
    if(!e.ctrlKey&&!e.metaKey)return;
    e.preventDefault();
    adjust(zoom*Math.exp(clamp(-e.deltaY*.007,-.4,.4)),point(e));
  },{passive:false});

  function gesture(){
    const [a,b]=pointers.values();
    if(!b)return {...a,d:0};
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)};
  }
  svg.addEventListener('dragstart',e=>e.preventDefault());
  svg.addEventListener('pointerdown',e=>{
    if(e.button!==0||pointers.size>=2)return;
    if(!pointers.size){start=point(e);moved=false;}
    else moved=true;
    pointers.set(e.pointerId,point(e));
    // Preserve the actual link as the target of a tap.
    e.target.setPointerCapture?.(e.pointerId);
  });
  svg.addEventListener('pointermove',e=>{
    if(!pointers.has(e.pointerId))return;
    const p=point(e);
    if(!moved&&Math.hypot(p.x-start.x,p.y-start.y)<6)return;
    moved=true;
    const before=gesture();
    pointers.set(e.pointerId,p);
    const after=gesture();
    if(pointers.size===2||zoom>1){
      svg.classList.add('dragging');
      adjust(before.d>0 ? zoom*after.d/before.d : zoom,before,after);
    }
  });
  function release(e){
    pointers.delete(e.pointerId);
    if(!pointers.size)svg.classList.remove('dragging');
  }
  for(const name of ['pointerup','pointercancel','lostpointercapture'])svg.addEventListener(name,release);

  // The native dialog keeps keyboard focus inside the enlarged viewer.
  const dialog=document.createElement('dialog');
  dialog.className='map-dialog';
  dialog.setAttribute('aria-label','Sơ đồ tư duy Vật lí 10');
  viewer.after(dialog);
  function expand(value){
    if(value===expanded)return;
    expanded=value;
    pointers.clear();
    svg.classList.remove('dragging');
    if(dialog.showModal){
      if(value){dialog.append(viewer);dialog.showModal();}
      else{dialog.close();dialog.before(viewer);}
    }
    viewer.classList.toggle('wide',value);
    document.body.classList.toggle('map-open',value);
    wide.textContent=value?'Thu gọn':'Mở rộng';
    wide.setAttribute('aria-pressed',String(value));
    wide.focus({preventScroll:true});
    paint();
  }
  wide.addEventListener('click',()=>expand(!expanded));
  dialog.addEventListener('cancel',e=>{e.preventDefault();expand(false);});
  viewer.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey)return;
    const step=65/scale;
    switch(e.key){
      case '+':case '=':adjust(zoom*1.25);break;
      case '-':adjust(zoom/1.25);break;
      case '0':fit();break;
      case 'Escape':if(!expanded)return;expand(false);break;
      case 'ArrowUp':if(zoom<=1)return;y-=step;break;
      case 'ArrowDown':if(zoom<=1)return;y+=step;break;
      case 'ArrowLeft':if(zoom<=1)return;x-=step;break;
      case 'ArrowRight':if(zoom<=1)return;x+=step;break;
      default:return;
    }
    e.preventDefault();
    paint();
  });
  function openChapter(hash){
    if(!/^#on-[1-7]$/.test(hash))return;
    const notes=byId(hash.slice(1));
    if(!notes)return;
    expand(false);
    notes.open=true;
    notes.querySelector('summary').focus({preventScroll:true});
    notes.scrollIntoView({block:'start'});
  }
  svg.addEventListener('click',e=>{
    if(moved&&e.detail){e.preventDefault();return;}
    const link=e.target.closest('.map-branch');
    if(!link)return;
    e.preventDefault();
    const hash=link.getAttribute('href');
    if(location.hash===hash)openChapter(hash);
    else{expand(false);location.hash=hash;}
  });
  window.addEventListener('hashchange',()=>openChapter(location.hash));
  if('ResizeObserver' in window)new ResizeObserver(paint).observe(viewer.querySelector('.map-stage'));
  window.addEventListener('resize',paint);
  paint();
  openChapter(location.hash);
})();
