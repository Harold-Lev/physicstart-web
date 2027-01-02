'use strict';
(()=>{
if(!window.Sync57)return;
const {pref,args,make,$,all,toast,post}=PS,{docs,button,patch,local,keep}=Sync57,root=document.documentElement;
const field=(text,el)=>{const l=make('label','',text);l.append(el);return l};
function select(options,value){
 const s=make('select','','');for(let [key,name] of Object.entries(options))s.add(new Option(name,key));
 if([...s.options].some(x=>x.value===String(value)))s.value=value;
 return s;
}
const on={0:'Tắt',1:'Bật'},themes={light:'Sáng',dark:'Tối',auto:'Theo thiết bị',ivory:'Giấy ngà',blue:'Xanh dịu',amoled:'AMOLED',contrast:'Tương phản cao',minimal:'Tối giản'};
const accents={base:'Gốc',sea:'Xanh biển',leaf:'Xanh lá',berry:'Đỏ mận',indigo:'Chàm'};
const fonts={ink:'Nét viết PhysicStart',sans:'Không chân · hệ thống',serif:'Có chân · hệ thống'};
const defaults={skin:'',accent:'base',font:'ink',paragraph:12,scale:100,contrast:0,motion:1};
const initial={...defaults,...docs.style?.body};
function apply(s){
 const skin=Object.prototype.hasOwnProperty.call(themes,s.skin)?s.skin:'';
 if(skin)setMode5(['contrast','amoled'].includes(skin)?'dark':'light');
 root.dataset.skin=skin;root.dataset.accent=s.accent;root.dataset.font=s.font;
 root.classList.toggle('strong57',!!+s.contrast);
 root.classList.toggle('still57',!+s.motion);
 root.style.setProperty('--paragraph57',Math.min(40,Math.max(0,+s.paragraph||0))+'px');
 root.style.setProperty('--scale57',Math.max(90,Math.min(130,+s.scale||100))/100);
}
apply(initial);
const mode=()=>pref.auto?'auto':root.dataset.theme;
const holder=$('#style57');
if(holder){
 const choices=make('div','themes57',''),sample=make('section','sample57',''),inputs=make('div','choices57','');
 let current=initial.skin||mode(),s={...initial},original=current;
 const controls={};
 const options={font:['Phông chữ',fonts],accent:['Màu nhấn',accents],paragraph:['Khoảng cách đoạn',{6:'6 px',12:'12 px',20:'20 px',28:'28 px'}],scale:['Cỡ giao diện',{90:'90%',100:'100%',110:'110%',120:'120%',130:'130%'}],contrast:['Tăng tương phản',on],motion:['Hiệu ứng',on],focus:['Tập trung khi mở bài',on],reduce:['Giảm chuyển động',on]};
 const read=$('form[data-op=reading]');
 for(let [k,[name,opts]] of Object.entries(options)){
  const sel=select(opts,s[k]??pref[k]);controls[k]=sel;inputs.append(field(name,sel));sel.onchange=preview;
 }
 function preview(){
  for(let [k,sel] of Object.entries(controls))s[k]=sel.value;
  s.skin=['dark','light','auto'].includes(current)?'':current;
  if(!s.skin)setMode5(current);
  apply(s);root.classList.toggle('reduce5',!!+s.reduce);
  for(const b of choices.children)b.setAttribute('aria-pressed',String(b.value===current));
  if(read){
   sample.style.fontSize=Math.min(34,Math.max(16,+read.elements.size.value))+'px';
   sample.style.lineHeight=Math.max(1.2,Math.min(2.6,+read.elements.line.value/10));
   sample.style.maxWidth=Math.min(1240,Math.max(520,+read.elements.width.value))+'px';
  }
 }
 for(const [k,name] of Object.entries(themes)){
  const b=button(name,()=>{current=k;preview()});b.value=k;b.className='theme57';
  const picture=make('span','preview57','');picture.dataset.look=k;picture.setAttribute('aria-hidden','true');
  picture.append(make('b','','Aa'),make('i','',''),make('i','',''),make('i','',''));
  b.prepend(picture);choices.append(b);
 }
 sample.append(make('strong','','Xem trước · Một trang vở'),make('p','','Đọc chậm, đánh dấu ý quan trọng và viết lại bằng lời của mình.'),make('p','','Giữ các ký hiệu rõ ràng · Δt, α, m/s².'));
 const save=button('Lưu giao diện',async()=>{
   preview();
   const {focus,reduce,...body}=s;
   const result=await patch('style',body);
   await Sync57.send('settings',{op:'theme',theme:s.skin?root.dataset.theme:current});
   const data=Object.fromEntries(new FormData(read));data.reduce=reduce;
   await Sync57.send('settings',{...data,op:'reading'});await Sync57.send('settings',{op:'focus',focus});
   read.elements.reduce.value=reduce;
   original=current;Object.assign(initial,s);
   syncChoices();toast(result.message||'Đã lưu giao diện.');
 });
 const reset=button('Khôi phục mặc định',()=>{
   current='light';s={...defaults};
   for(let [k,sel] of Object.entries(controls))sel.value=s[k]??0;
   for(let [k,v] of Object.entries({size:21,line:17,width:860,sepia:0,reduce:0}))read.elements[k].value=v;
   preview();toast('Đang xem mặc định. Bấm Lưu giao diện để áp dụng.');
 });
 holder.append(choices,inputs,sample,save,reset,button('Hủy xem trước',()=>location.reload()));
 function syncChoices(){for(let b of all('#appearance .theme-choice'))b.setAttribute('aria-pressed',String(b.value===original))}
 read.addEventListener('input',()=>{controls.reduce.value=read.elements.reduce.value;preview()});
 $('#appearance').addEventListener('click',e=>{
  const b=e.target.closest('button[value]');if(!b)return;
  current=b.value;preview();original=current;
  if(docs.style?.body.skin)patch('style',{skin:''}).catch(e=>toast(e.message,true));
 });
 syncChoices();preview();
}
function customize(){
 const main=$('.frame62 .center62')||$('.home main')||$('#welcome5')?.closest('main');if(!main)return;
 const tiles={},titles={hello:'Lời chào',last:'Tiếp tục học',stats:'Thống kê nhanh',goals:'Mục tiêu',recent:'Truy cập gần đây',due:'Thẻ cần ôn'};
 const add=(k,node,title)=>{if(!node)return;tiles[k]=node;node.dataset.tile=k;if(title)titles[k]=title};
 add('hello',$('#welcome5'));add('last',$('.twins5>section:first-child'));add('stats',$('.twins5>section:nth-child(2)'));
 const goals=tiles.stats?.querySelector('div');
 if(goals){const target=make('section','paper panel5','');target.append(make('h3','','Mục tiêu'),goals);add('goals',target)}
 add('recent',main.querySelector('a[href="/?p=history"]')?.closest('.panel5'));
 add('due',main.querySelector('a[href*="due=1"]')?.closest('.panel5'));
 for(const tile of all('.stack .feature')){let a=tile.querySelector('h2 a');if(a)add(new URL(a.href).searchParams.get('p'),tile,a.textContent)}
 if(tiles.workspace&&docs.resume?.body.desk?.tabs?.length){
   const a=make('a','','Mở lại phiên gần đây →');a.href='/?p=workspace&resume=1';tiles.workspace.firstElementChild.append(a);
 }
 const original=Object.keys(tiles),grid=make('div','homegrid57',''),controls=make('div','row57',''),edit=make('div','panel5 paper','');
 const customize=button('Tùy chỉnh trang chủ',()=>{edit.hidden=false;customize.hidden=true;paint(true)});
 const settings=make('a','','Cài đặt');settings.href='/settings';controls.append(customize,settings);main.prepend(controls,edit,grid);
 const featured=$('.stack .related62'),resume62=$('#resume62'),right62=$('#progress62');
 const base={order:original,hidden:[],pinned:[],compact:[],columns:2,mode:'grid',week:true,counts:true};
 const start=()=>JSON.parse(JSON.stringify({...base,...docs.home?.body}));
 let cfg=start(),drag;
 const clean=()=>{
   for(const k of ['hidden','pinned','compact','order'])cfg[k]=Array.isArray(cfg[k])?cfg[k].filter(x=>original.includes(x)):[];
   cfg.order=[...new Set([...cfg.order,...original])];cfg.order.sort((a,b)=>Number(cfg.pinned.includes(b))-Number(cfg.pinned.includes(a)));
 };
 function shift(k,index){cfg.order=cfg.order.filter(x=>x!==k);cfg.order.splice(Math.max(0,index),0,k);paint(true)}
 function toggle(arr,k){cfg[arr]=cfg[arr].includes(k)?cfg[arr].filter(a=>a!==k):[...cfg[arr],k];paint(true)}
 function paint(editing){
  clean();edit.hidden=!editing;customize.hidden=!!editing;edit.replaceChildren();
  grid.style.setProperty('--columns57',cfg.mode==='list'?1:Math.max(1,Math.min(3,+cfg.columns||2)));
  grid.classList.toggle('listMode57',cfg.mode==='list');
  if(editing){
    const row=make('div','row57','');edit.append(make('h2','','Tùy chỉnh trang chủ'),row);
    for(let [k,label,opts] of [['mode','Bố cục',{list:'Danh sách',grid:'Lưới'}],['columns','Số cột tối đa',{1:'Một',2:'Hai',3:'Ba'}],['week','Thời gian học',on],['counts','Số ghi chú và bài',on]]){
      let sel=select(opts,k==='week'||k==='counts'?Number(cfg[k]):cfg[k]);
      sel.onchange=()=>{cfg[k]=k==='week'||k==='counts'?!!+sel.value:sel.value;paint(true)};row.append(field(label,sel));
    }
    edit.append(button('Lưu thay đổi',async()=>{const result=await patch('home',cfg);paint(false);toast(result.message||'Đã lưu trang chủ.')}),button('Hủy',()=>{cfg=start();paint(false)}),button('Mặc định',()=>{cfg=JSON.parse(JSON.stringify(base));paint(true)}),make('p','tip57','Xem trước bên dưới. Các thẻ ghim luôn đứng đầu. Kéo tên hoặc bấm Lên và Xuống.'));
  }
  for(const [i,k] of cfg.order.entries()){
    const tile=tiles[k];if(right62&&['stats','goals','recent'].includes(k))right62.append(tile);else grid.append(tile);tile.hidden=cfg.hidden.includes(k);tile.classList.toggle('compact57',cfg.compact.includes(k));
    tile.classList.toggle('pin57',cfg.pinned.includes(k));
    if(!editing)continue;
    const line=make('div','row57 editline57','');line.draggable=true;line.ondragstart=()=>drag=k;line.ondragover=e=>e.preventDefault();line.ondrop=e=>{e.preventDefault();if(drag)shift(drag,i)};
    line.append(make('strong','','⋮⋮ '+titles[k]),button('Lên',()=>shift(k,i-1)),button('Xuống',()=>shift(k,i+1)),
      button(tile.hidden?'Hiện':'Ẩn',()=>toggle('hidden',k)),button(cfg.pinned.includes(k)?'Bỏ ghim':'Ghim',()=>toggle('pinned',k)),button(cfg.compact.includes(k)?'Mở rộng':'Thu gọn',()=>toggle('compact',k)));
    edit.append(line);
  }
  if(resume62)grid.prepend(resume62)
  if(featured){(tiles.last||tiles.hello||grid.firstElementChild)?.after(featured);featured.hidden=cfg.hidden.includes('lab')}
  if(tiles.stats){tiles.stats.querySelector('h3').hidden=!cfg.week;tiles.stats.querySelector('p').hidden=!cfg.counts;tiles.stats.hidden=tiles.stats.hidden||(!cfg.week&&!cfg.counts)}
 }
 paint(false);
 main.querySelector('.stack')?.remove();main.querySelector('.heading')?.remove();
 for(let row of all('.twins5'))if(!row.children.length)row.hidden=true;
}
if($('#welcome5'))customize();
const defaultsKeys={show:'Ctrl+K',tutor:'Alt+Shift+N',notepad:'Alt+Shift+G',pad:'Alt+Shift+P',calc:'Alt+Shift+M',focus:'Alt+Shift+F',save:'Alt+Shift+S',next:'Alt+Shift+J',escape:'Escape',dark:'Alt+Shift+D'};
const labels={show:'Lệnh nhanh',tutor:'Newton',notepad:'Tạo ghi chú',pad:'Giấy nháp',calc:'Máy tính',focus:'Tập trung',save:'Lưu nội dung',next:'Tab Workspace kế',escape:'Đóng cửa sổ nổi',dark:'Đổi sáng / tối'};
let keys={...defaultsKeys,...docs.keys?.body};
if($('#keys57')){
 const panel=$('#keys57'),bind={};
 const choices={'':'Tắt',Escape:'Escape','Ctrl+K':'Ctrl / Cmd + K'};
 for(let x of 'ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789')choices['Alt+Shift+'+x]='Alt + Shift + '+x;
 const group=make('div','choices57','');
 for(const [k,label] of Object.entries(labels)){bind[k]=select(choices,keys[k]);group.append(field(label,bind[k]))}
 const enable=select(on,keys.disabled?0:1);
 panel.append(field('Dùng phím tắt',enable),group,button('Lưu phím tắt',async()=>{
   const data={disabled:enable.value==='0'};
   for(let [k,s] of Object.entries(bind)){if(s.value&&Object.values(data).includes(s.value))return toast('Tổ hợp bị trùng · '+s.value,true);data[k]=s.value}
   const r=await patch('keys',data);keys=data;toast(r.message||'Đã lưu phím tắt.');
 }),button('Mặc định',()=>{for(let [k,s] of Object.entries(bind))s.value=defaultsKeys[k];enable.value=1;toast('Bấm Lưu phím tắt để xác nhận.')}));
}
function shortcut(e){
 if(keys.disabled||e.defaultPrevented||e.repeat||e.isComposing||e.target.closest?.('input,textarea,select,[contenteditable=true],[role=textbox]'))return;
 const combo=(e.ctrlKey||e.metaKey?'Ctrl+':'')+(e.altKey?'Alt+':'')+(e.shiftKey?'Shift+':'')+(e.key==='Escape'?'Escape':e.code.replace(/^(Key|Digit)/,''));
 if(!/^(Ctrl\+K|Escape|Alt\+Shift\+[A-Z1-9])$/.test(combo))return;
 const key=Object.keys(labels).find(k=>keys[k]===combo);if(!key)return;
 const w=top===self?window:parent;
 if(key==='escape'){
   const d=$('dialog[open]');if(d)d.close();else if($('.more57[open]'))$('.more57[open]').open=false;else if($('.kit52:not([hidden])'))$('.kbar button:last-child')?.click();else return;
 }else if(key==='show')w.Commands57?.show();
 else if(key==='next')w.Desk57?.next();
 else if(key==='save'){
   const b=$('.kmodule:not([hidden]) .kb.primary')||$('form[data-dirty="1"] button[type=submit]')||$('form[data-op=free] button');
   if(b)b.click();else if(w.Desk57)w.Desk57.save().catch(e=>toast(e.message,true));else toast('Chưa có nội dung mở để lưu.');
 }else w.Commands57.run(key==='dark'&&root.dataset.theme==='dark'?'light':key);
 e.preventDefault();
}
window.addEventListener('keydown',shortcut);
if(!pref.modules.book){
 for(let n of all('[data-star],.bookmark5,a[href^="/?p=book"]'))n.hidden=true;
}
const main=$('main');
if(main){main.id=main.id||'content57';main.tabIndex=-1;const skip=make('a','skip57','Bỏ qua điều hướng');skip.href='#'+main.id;document.body.prepend(skip)}
if(pref.modules.labs57&&main&&['theory','notepad','book','tutor'].includes(args.get('p'))){
 const box=make('details','speech57',''),summary=make('summary','','Đọc to'),msg=make('small','',''),voices=select({},''),rate=select({'0.75':'0,75×','1':'1×','1.25':'1,25×','1.5':'1,5×','2':'2×'},1);
 box.append(summary);($('.send57')||main).prepend(box);msg.setAttribute('role','status');
 if(!window.speechSynthesis||!window.SpeechSynthesisUtterance){box.append(make('p','','Trình duyệt này chưa hỗ trợ đọc to.'));return}
 const synth=speechSynthesis;let list=[],chosen='',utterance;
 function populate(){
   list=synth.getVoices().sort((a,b)=>((+b.localService)*2+Number(/^vi/i.test(b.lang)))-((+a.localService)*2+Number(/^vi/i.test(a.lang))));
   voices.replaceChildren();let vi=list.some(v=>/^vi/i.test(v.lang));
   list.forEach((v,i)=>voices.add(new Option(v.name+' · '+v.lang+(v.localService?' · trên máy':' · trực tuyến'),i)));
   msg.textContent=vi?'Chọn giọng và nội dung muốn nghe.':'Chưa có giọng tiếng Việt. Kiểm tra gói ngôn ngữ trên thiết bị.';
 }
 populate();synth.addEventListener?.('voiceschanged',populate);
 document.addEventListener('selectionchange',()=>{const s=getSelection();if(s?.toString().trim()&&main.contains(s.anchorNode))chosen=s.toString()});
 function speak(text){
   const voice=list[voices.value];text=text.trim();
   if(!voice||!text)return toast('Cần giọng đọc và một đoạn văn bản.',true);
   if(!voice.localService&&!confirm('Giọng trực tuyến có thể gửi nội dung này đến dịch vụ bên ngoài thiết bị. Bạn đồng ý gửi và đọc?'))return;
   synth.cancel();
   const parts=text.match(/[\s\S]{1,180}(?:\s|$)|[\s\S]{1,180}/g)||[];
   function play(){
     if(!parts.length){msg.textContent='Đã đọc xong.';return}
     const u=utterance=new SpeechSynthesisUtterance(parts.shift());u.voice=voice;u.lang=voice.lang;u.rate=+rate.value;
     u.onend=()=>{if(utterance===u)play()};u.onerror=()=>{if(utterance===u)msg.textContent='Không phát được giọng này.'};
     msg.textContent='Đang đọc…';synth.speak(u);
   }
   play();
 }
 const controls=make('div','row57','');
 controls.append(field('Giọng',voices),field('Tốc độ',rate),button('Đọc đoạn chọn',()=>speak(chosen)),button('Đọc nội dung',()=>{
   const nodes=all('#lesson-text,.entry5 .multiline,.answer p,form[data-op=free] textarea');
   speak(nodes.map(x=>x.value||x.innerText).join('\n')||main.innerText);
 }),button('Tạm dừng',()=>synth.pause()),button('Tiếp tục',()=>synth.resume()),button('Dừng',()=>{utterance=null;synth.cancel();msg.textContent='Đã dừng.'}));
 box.append(controls,msg);addEventListener('pagehide',()=>{utterance=null;synth.cancel()});
}
})();
