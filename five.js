'use strict';
(()=>{
if(!Element.prototype.replaceChildren)Element.prototype.replaceChildren=function(...nodes){this.textContent='';this.append(...nodes)};
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s)),root=document.documentElement;
const pref=JSON.parse($('meta[name=study]')?.content||'{}'),args=new URLSearchParams(location.search);
const make=(tag,cls,text)=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
const toast=(text,error=false)=>{
  $('.toast5')?.remove();
  const t=make('div','toast5 '+(error?'error':''),text);
  t.setAttribute('role','status');document.body.append(t);setTimeout(()=>t.remove(),4000);
};
const media=matchMedia('(prefers-color-scheme:dark)');
window.setMode5=mode=>{
  pref.auto=Number(mode==='auto');
  root.dataset.theme=pref.auto?(media.matches?'dark':'light'):mode;
  $('meta[name=theme-color]').content=root.dataset.theme==='dark'?'#131c2b':'#fbfaf6';
};
if(pref.auto)setMode5('auto');
media.addListener(()=>{if(pref.auto)setMode5('auto')});
root.classList.toggle('reduce5',!!pref.reduce);
const offline=make('aside','offline5','Bạn đang ngoại tuyến. Chưa thể đồng bộ thay đổi.');
document.body.append(offline);
const connection=make('span','net51','');
$('#foot5')?.append(connection);
function network(){
  offline.hidden=navigator.onLine;
  connection.textContent=navigator.onLine?' · Trực tuyến':' · Ngoại tuyến';
}
window.addEventListener('online',network);window.addEventListener('offline',network);network();
all('input[type=password]').forEach(input=>{
  if(!input.parentElement.querySelector('.reveal')||input.parentElement.querySelector('.reveal').hidden&&!$('#appearance')){
    const b=make('button','toggle5','Hiện');b.type='button';
    b.onclick=e=>{e.preventDefault();input.type=input.type==='password'?'text':'password';b.textContent=input.type==='password'?'Hiện':'Ẩn'};
    if(input.closest('.signin')){
      const wrap=document.createElement('span');wrap.className='pass62';
      input.before(wrap);wrap.append(input,b)
    }else input.insertAdjacentElement('afterend',b);
  }
  if(input.name==='password'&&input.autocomplete==='new-password'){
    let m=make('meter','meter5','');m.max=5;m.low=2;m.high=4;m.optimum=5;m.title='Độ mạnh ước tính';m.setAttribute('aria-label',m.title);
    input.parentElement.insertAdjacentElement('afterend',m);
    input.addEventListener('input',()=>{const s=input.value;m.value=s.length<10?Number(!!s.length):2+Number(s.length>=14)+Number(s.length>=18)+Number(/\d/.test(s)&&/\D/.test(s))});
  }
});
const up=make('button','btn up5','↑');up.title='Về đầu trang';up.hidden=true;
up.onclick=()=>scrollTo(0,0);document.body.append(up);
window.addEventListener('scroll',()=>{up.hidden=scrollY<560},{passive:true});
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
const post=async(op,fields={},quiet=false,url='/api')=>{
  if(window.Sync57?.handles(op,url)){
    try{return await Sync57.post(op,fields,url)}catch(e){if(!quiet)toast(e.message,true);return null}
  }
  let r;
  try{
    r=await fetch(url,{method:'POST',body:new URLSearchParams({...fields,op,csrf:pref.csrf}),keepalive:op==='tick',headers:{Accept:'application/json'}});
    if(r.redirected||!(r.headers.get('Content-Type')||'').includes('application/json'))throw Error('Hãy tải lại trang và kiểm tra đăng nhập.');
    let data=await r.json();if(!r.ok)throw Error(data.error||'Chưa lưu được.');return data;
  }catch(e){if(!quiet)toast(r?e.message:'Chưa kết nối được máy chủ.',true);return null}
};
window.PS={pref,args,post,make,toast,$,all};
// Delete drafts belonging to an earlier login in this tab. Never put credentials in storage.
try{
  for(const k of Object.keys(sessionStorage)){
    if(k.startsWith('ps52.')&&((pref.personal&&!k.startsWith('ps52.'+pref.personal+'.'))||['/login','/register','/forgot'].includes(location.pathname)))sessionStorage.removeItem(k);
  }
}catch{}
// The browser shares a session cookie across tabs. Clear stale views on a login change.
if(pref.csrf||location.pathname==='/login'){
  const marker=pref.personal||'out';
  try{
    localStorage.setItem('ps-login52',marker);
    if(pref.csrf)window.addEventListener('storage',event=>{
      if(event.key!=='ps-login52'||!event.newValue||event.newValue===marker)return;
      document.body.replaceChildren ? document.body.replaceChildren(make('p','','Phiên đăng nhập đã đổi.')) : document.body.textContent='Phiên đăng nhập đã đổi.';
      location.replace('/');
    });
  }catch{}
}
if(!pref.csrf)return;
for(const form of all('form[data-op]')){
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    let fields=Object.fromEntries(new FormData(form)),btn=form.querySelector('button:not([type=button])');
    if(form.dataset.op==='edit'){
      fields.baseNote=form.querySelector('textarea').defaultValue;
      fields.baseColor=form.querySelector('option[selected]')?.value||'';
    }
    if(form.dataset.sending)return;
    form.dataset.sending='1';
    if(btn)btn.disabled=true;
    const result=await post(form.dataset.op,fields);
    if(!result){delete form.dataset.sending;if(btn)btn.disabled=false}
    if(result){form.dispatchEvent(new Event('ps:saved'));form.dataset.dirty='';
    if(result.queued){delete form.dataset.sending;if(btn)btn.disabled=false;toast(result.message);return}toast(result.message||'Đã lưu thay đổi.');setTimeout(()=>location.assign(result.goto||location.href.split('#')[0]),420)}
  });
}
document.addEventListener('input',e=>{
  let form=e.target.closest('form[data-op],#password-form');
  if(form)form.dataset.dirty='1';
});
window.addEventListener('beforeunload',e=>{if($('form[data-dirty="1"]')){e.preventDefault();e.returnValue=''}});
document.addEventListener('submit',e=>{
  const f=e.target;
  if(e.defaultPrevented||f.method!=='post'||e.submitter?.value==='backup'||e.submitter?.name==='download')return;
  if(!navigator.onLine||f.dataset.sending){
    e.preventDefault();if(!navigator.onLine)toast('Hãy kết nối mạng rồi gửi lại. Nội dung vẫn ở đây.',true);return;
  }
  queueMicrotask(()=>{if(!e.defaultPrevented){f.dataset.dirty='';f.dataset.sending='1';setTimeout(()=>delete f.dataset.sending,12000)}});
});
document.addEventListener('click',async e=>{
  let b=e.target.closest('button[data-clear],button[data-visit],button[data-revoke]');
  if(!b)return;
  if(!confirm(b.dataset.revoke?'Bạn muốn đăng xuất thiết bị đã chọn?':'Xóa lịch sử đã chọn? Không thể hoàn tác.'))return;
  let r=b.dataset.revoke?await post('revoke',{id:b.dataset.revoke}):b.dataset.clear?await post('clear',{target:b.dataset.clear}):await post('visit',{url:b.dataset.visit});
  if(r)location.assign(r.logout?'/login':b.dataset.clear==='queries'&&args.get('p')==='find'?'/?p=find':location.href.split('#')[0]);
});
for(let t of all('.heat5 i'))t.onfocus=t.onclick=()=>{$('#heat5').textContent=t.title};
let last=Date.now(),t=last,active=0,shown=!document.hidden&&document.hasFocus();
function accrue(){
  const n=Date.now();if(shown)active+=Math.max(0,Math.min(n,last+75000)-t);t=n;
}
for(let type of ['keydown','pointerdown','touchstart','wheel','scroll','input'])window.addEventListener(type,()=>{accrue();last=t},{passive:true});
const flush=()=>{
  accrue();const seconds=Math.min(90,Math.floor(active/1000));
  if(seconds<1||top!==self&&parent.document.getElementById('pair62'))return;
  active-=seconds*1000;
  post('tick',{seconds,...(PS.position?.()||{})},true).then(r=>{if(!r)active=Math.min(90000,active+seconds*1000)});
};
function visibility(){accrue();shown=!document.hidden&&document.hasFocus();if(shown)last=t;else flush()}
document.addEventListener('visibilitychange',visibility);window.addEventListener('blur',visibility);window.addEventListener('focus',visibility);
window.addEventListener('pagehide',flush);setInterval(flush,45000);
if($('#welcome5')&&(!pref.tour||args.has('tour'))){
 if(!pref.tour)post("seen",{},true);
 const steps=[['Chào mừng đến với PhysicStart','Đây là góc học tập riêng của bạn.','#welcome5'],
 ['Chọn lớp đang học','Bạn có thể đổi lớp bất cứ lúc nào trong Hồ sơ.','#welcome5'],
 ['Trang chủ','Bấm Tiếp tục học để trở lại vị trí vừa đọc.','.twins5'],
 ['Lý thuyết','Chọn chương, bài hoặc sơ đồ tư duy.','a[href="/?p=theory"]'],
 ['Đánh dấu và ghi chú','Trong bài, bôi chọn một đoạn. Chạm vào màu hoặc viết ghi chú.','.feature'],
 ['Sổ tay của tôi','Lưu, ghim và sắp xếp ghi chú theo thư mục.','a[href="/?p=book"]'],
 ['Gia sư Newton','Hỏi về bài học hoặc nhập dãy số đo. Kiểm tra lại các câu trả lời.','a[href="/?p=tutor"]'],
 ['Chế độ tập trung','Mở một bài, chọn Tập trung để chỉnh vùng đọc và bật Pomodoro.','.feature'],
 ['Sẵn sàng học!','Bạn có thể xem lại hướng dẫn trong Cài đặt.','#welcome5']];
 const box=make('aside','paper tour5','');box.setAttribute('role','dialog');box.setAttribute('aria-label','Hướng dẫn');document.body.append(box);
 let i=0,grade=pref.grade;
 async function end(){if(await post('tour',{grade})){box.remove();$('.spot5')?.classList.remove('spot5');history.replaceState(null,'','/');pref.tour=1}}
 function show(){
   $('.spot5')?.classList.remove('spot5');
   const [title,desc,sel]=steps[i],anchor=$(sel);
   if(anchor){anchor.classList.add('spot5');anchor.scrollIntoView({block:'center'})}
   box.textContent='';box.append(make('small','',(i+1)+' / 9'),make('h3','',title),make('p','',desc));
   if(i===1){let s=make('select','','');s.setAttribute('aria-label','Chọn lớp');for(let g of [10,11,12])s.add(new Option('Lớp '+g,g));s.value=grade;s.onchange=()=>grade=s.value;box.append(s)}
   for(let [label,fn] of [['Bỏ qua',end],['Quay lại',()=>{i--;show()}],[i===8?'Hoàn thành':'Tiếp theo',i===8?end:()=>{i++;show()}]]){
     const b=make('button','btn small',label);b.onclick=fn;if(i||label!=='Quay lại')box.append(b);
   }
   box.lastChild.focus({preventScroll:true});
 }
 show();box.onkeydown=e=>{if(e.key==='Escape')end()};
}
})();

(()=>{
const {$,all,post,make,toast,args}=PS;
if($('#bulk5')){
  const selected=()=>all('.pick5:checked').map(x=>x.value).join(',');
  $('#all5').onchange=e=>all('.pick5').forEach(b=>b.checked=e.target.checked);
  $('#bulk5').onclick=async()=>{
    let ids=selected(),action=$('[name=batch]').value;
    if(!ids)return toast('Hãy chọn ít nhất một mục.');
    if(action==='trash'&&!confirm('Chuyển các mục đã chọn vào thùng rác?'))return;
    const versions=Object.fromEntries(all('.pick5:checked').map(x=>[x.value,x.closest('article').dataset.version]));
    const r=await post('bulk',{ids,action,versions:JSON.stringify(versions),folder:$('[name=dest]').value});
    if(r?.queued)toast(r.message);else if(r)location.reload();
  };
  for(let b of all('[data-remove-folder]'))b.onclick=async()=>{
    if(confirm('Xóa thư mục này? Các ghi chú sẽ chuyển sang Chưa phân loại.')&&await post('folder',{folder:b.dataset.removeFolder,remove:1}))location.reload();
  };
  $('#print5').onclick=()=>{
    if(!selected())return toast('Chọn ghi chú muốn in.');
    all('.pick5').forEach(i=>i.closest('article').classList.toggle('skip5',!i.checked));window.print();
  };
  window.addEventListener('afterprint',()=>all('.skip5').forEach(x=>x.classList.remove('skip5')));
  if($('#pdf5'))$('#pdf5').onclick=()=>window.print();
}
if($('#keys5')&&PS.pref.modules?.book!==0){
  const saved=JSON.parse($('#keys5').dataset.keys),m=$('#margins')?.dataset;
  const add=(el,key)=>{
    const b=make('button','bookmark5','');b.dataset.star=key;
    b.setAttribute('aria-pressed',String(saved.includes(key)));b.setAttribute('aria-label','Đánh dấu hoặc bỏ lưu');b.title='Lưu / Bỏ lưu';
    el.append(b);
  };
  if(m)add($('.reader h1'),'lesson/'+m.grade+'/'+m.num+'/0');
  if($('#so-do'))add($('#so-do h2')||$('#so-do'),'map');
  const formulas=all('#lesson-text .equation,#lesson-text .law,.reference tbody tr').filter(e=>!e.parentElement.closest('.equation'));
  formulas.forEach((e,i)=>{
    e.id='formula-'+i;add(e.tagName==='TR'?e.lastElementChild:e,'formula/'+(m?m.grade+'/'+m.num:'10/0')+'/'+i);
  });
  const id=location.hash.slice(1);
  if(/^(formula-|on-)\d+$/.test(id)){
    let el=document.getElementById(id);if(el){el.open=true;document.fonts.ready.then(()=>el.scrollIntoView({block:'center'}))}
  }
  if(m&&/^clip-\d+$/.test(id)){
    let index=Number(id.slice(5)),w=document.createTreeWalker($('#lesson-text'),NodeFilter.SHOW_TEXT),n;
    while((n=w.nextNode())){if(index<Array.from(n.data).length){let el=n.parentElement;document.fonts.ready.then(()=>el.scrollIntoView({block:'center'}));break}index-=Array.from(n.data).length}
  }
}
document.addEventListener('click',async e=>{
  const b=e.target.closest('button[data-star]');if(!b)return;
  e.preventDefault();b.disabled=true;const r=await post('star',{source:b.dataset.star,desired:b.getAttribute('aria-pressed')==='true'?'0':'1'});b.disabled=false;
  if(r?.queued)return toast(r.message);if(r){b.setAttribute('aria-pressed',String(r.saved));toast(r.saved?'Đã lưu vào sổ tay.':'Đã bỏ lưu.')}
});
})();
(()=>{
 const {$,all,args}=PS;
 if($('#faq5'))$('#faq5').oninput=e=>{
   const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/đ/g,'d');
   all('.panel5 details').forEach(d=>d.hidden=!clean(d.textContent).includes(clean(e.target.value)));
 };
 for(let a of all('a[href="/?p=feedback"]')){
   const p=location.pathname==='/settings'?'settings':args.get('p')||'home';
   if(p==='feedback')continue;
   let dest=new URL(a.href);dest.searchParams.set('from',p);
   if(p==='theory'&&args.get('b')){dest.searchParams.set('grade',args.get('grade')||10);dest.searchParams.set('b',args.get('b'))}
   a.href=dest;
 }
})();

(()=>{
 const {$,all,make}=PS;
 document.addEventListener('submit',e=>{
   if(e.defaultPrevented||e.target.dataset.op||e.target.id==='compose'||e.target.id==='avatar-form'||e.target.id==='appearance'||e.submitter?.name==='download'||e.submitter?.value==='backup')return;
   const b=e.submitter;
   setTimeout(()=>{
     if(e.defaultPrevented||!b)return;
     const busy=make('span','busy5','Đang xử lý…');busy.setAttribute('role','status');
     b.insertAdjacentElement('afterend',busy);
     setTimeout(()=>busy.remove(),15000);
   },250);
 });
 const choices=$('[name=batch]'),dest=$('[name=dest]');
 if(choices&&dest){const reflect=()=>dest.hidden=choices.value!=='move';choices.addEventListener('change',reflect);reflect()}
 if($('body.tutor')&&$('#compose textarea')?.value)$('#compose textarea').focus();
 const heat=all('.heat5 i');
 heat.forEach((cell,i)=>{
   cell.tabIndex=i===heat.length-1?0:-1;
   cell.onkeydown=e=>{
     const n=i+({ArrowUp:-1,ArrowDown:1,ArrowLeft:-7,ArrowRight:7}[e.key]||0);
     if(n!==i&&heat[n]){e.preventDefault();cell.tabIndex=-1;heat[n].tabIndex=0;heat[n].focus()}
   };
 });
 if(heat.length)$('.heat5').scrollLeft=$('.heat5').scrollWidth;
})();
