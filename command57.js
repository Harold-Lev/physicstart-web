'use strict';
(()=>{
if(!window.Sync57)return;
const {pref,args,$,all,make,toast,post}=PS,{button,local,keep}=Sync57,{href,sources}=Route57;
const M=pref.modules,desk=window.Desk57,inside=top!==self&&document.body.classList.contains('inPane57');
const navigate=url=>location.assign(url);
function open(k,data){
 if(!Object.prototype.hasOwnProperty.call(sources,k))return toast('Mục này đang tạm đóng.');
 if(desk)return desk.open(href(k),sources[k],true,data);
 if(pref.tools[k]&&window.K&&k!=='flash')return K.open(k,data);
 navigate(href(k)+(data?.target==='flash'?'&newcard=1':''));
}
const readAction=kind=>{
 if($('#reader5')){
  if(kind==='focus')$('#focus5').click();
  else{$('#clock5').hidden=false;if($('#run5').textContent!=='Tạm dừng')$('#run5').click()}
 }else navigate(href('last')+'&start='+kind);
};
if($('#reader5')&&['focus','timer'].includes(args.get('start')))readAction(args.get('start'));
const commands=[];
function add(key,name,fn){commands.push({key,name,fn})}
for(const [k,title] of Object.entries(sources))add(k,k==='notepad'?'Tạo ghi chú':k==='flash'?'Mở bộ thẻ Flashcard':'Mở '+title,()=>open(k));
if(M.workspace){
 add('workspace','Mở Workspace',()=>navigate('/?p=workspace'));
 add('split','Chia đôi màn hình',()=>desk?desk.split():navigate('/?p=workspace&layout=sample0'));
}
if(pref.tools.flash)add('newcard','Tạo flashcard',()=>open('flash',{target:'flash',text:''}));
if(M.theory){add('focus','Chế độ tập trung · Focus',()=>readAction('focus'));add('timer','Bắt đầu Pomodoro',()=>readAction('timer'))}
for(const [key,name,url] of [['profile','Hồ sơ','/?p=profile'],['history','Lịch sử','/?p=history'],['settings','Cài đặt','/settings'],['help','Trợ giúp','/?p=help'],['sync','Đồng bộ và lưu trữ','/settings#sync57']])add(key,'Mở '+name,()=>navigate(url));
for(const [k,v] of [['dark','tối'],['light','sáng']])add(k,'Chuyển giao diện '+v,async()=>{
 await Sync57.send('settings',{op:'theme',theme:k});setMode5(k);
 if(Sync57.docs.style?.body.skin){await Sync57.patch('style',{skin:''});document.documentElement.removeAttribute('data-skin')}
});
const dialog=make('dialog','paper','');dialog.id='palette57';dialog.setAttribute('aria-label','Thanh lệnh nhanh');
const input=make('input','',''),list=make('div','list57',''),hint=make('div','tip57','');
input.type='search';input.setAttribute('aria-label','Tìm lệnh');input.placeholder='Gõ lệnh, ví dụ “may tinh”';input.autocomplete='off';
const find=button('Tìm trong nội dung',()=>navigate('/?p=find&s='+encodeURIComponent(input.value)));
const topbar=make('div','row57','');topbar.append(make('strong','','Lệnh nhanh'),button('Đóng · Esc',()=>dialog.close()));
dialog.append(topbar,input,hint,list,find);document.body.append(dialog);
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').trim();
function score(name,q){
 const s=norm(name);if(s.includes(q))return 4;
 if(q.split(/\s+/).every(w=>s.includes(w)))return 3;
 let j=0;for(const x of s)if(x===q[j])j++;
 if(j===q.length)return 2;
 if(q.length>=4&&Array.from(q,(_,i)=>q.slice(0,i)+q.slice(i+1)).some(w=>s.includes(w)))return 1;
 return 0;
}
let index=0,visible=[];
function highlight(i){
 if(!visible.length)return;
 index=(i+visible.length)%visible.length;
 [...list.children].forEach((b,j)=>b.setAttribute('aria-selected',String(index===j)));
 list.children[index].scrollIntoView({block:'nearest'});
}
async function run(command){
 if(!command)return;
 dialog.close();
 const recent=local('commands',{}),entry=recent[command.key]||{};
 recent[command.key]={at:Date.now(),uses:(entry.uses||0)+1};keep('commands',recent);
 try{await command.fn()}catch(e){toast(e.message,true)}
}
function filter(){
 const q=norm(input.value),recent=local('commands',{}),rank=c=>score(c.name,q)*100+Math.min(40,recent[c.key]?.uses||0)+(Date.now()-(recent[c.key]?.at||0)<86400000?30:0);
 visible=commands.filter(c=>(q||!c.key.startsWith('lab62-'))&&score(c.name,q)).sort((a,b)=>rank(b)-rank(a)||(recent[b.key]?.at||0)-(recent[a.key]?.at||0));
 list.replaceChildren(...visible.map(c=>button(c.name,()=>run(c))));
 hint.textContent=q?visible.length+' lệnh phù hợp':'Gần đây và thường dùng · ↑ ↓ chọn · Enter mở';
 find.hidden=!q||!M.find;find.textContent='Tìm trong nội dung · '+input.value.trim();
 highlight(0);
}
let indexed62=false;
async function labs62(){
 if(indexed62||!M.lab||document.body.classList.contains('tutor'))return;
 indexed62=true;
 try{
 const {api}=await import('/lab62/common.mjs'),{catalog}=await import('/lab60/catalog.mjs'),{disk}=await import('/lab60/files.mjs');
 const data=await api('list');
 const go=(title,u)=>add('lab62-'+commands.length,title,()=>navigate(u));
 for(const d of data.list)go('Thí nghiệm · Lớp '+d.grade+' · Bài '+d.lessons.join(', ')+' · '+d.title,'/?p=lab&mode=observe&id='+d.id);
 if(M.theory&&data.books[10]?.[33])go('Lý thuyết · Lớp 10 · Bài 33 · Lò xo · '+data.books[10][33],'/?p=theory&b=33');
 for(const o of catalog.slice(1))go('Dụng cụ · '+String(o.k).padStart(3,'0')+' '+o.name,'/?p=lab&tool62='+o.k);
 for(let name of await disk(pref.scope)('getAllKeys'))if(name!=='@')go('Bàn riêng · '+name,'/?p=lab&mode=mine#'+encodeURIComponent(name));
 if(dialog.open)filter()
 }catch{indexed62=false}
}
function show(){if(dialog.open)return;labs62();input.value='';dialog.showModal();filter();input.focus()}
input.oninput=filter;input.onkeydown=e=>{
 if(['ArrowDown','ArrowUp','Enter'].includes(e.key)){e.preventDefault();if(e.key==='Enter'){if(visible.length)run(visible[index]);else if(!find.hidden)find.click()}else highlight(index+(e.key==='ArrowDown'?1:-1))}
};
if(!inside){
 const trigger=button('Lệnh ⌘ K',show);trigger.className='cmdBtn57';trigger.title='Lệnh nhanh · Ctrl hoặc Cmd + K';trigger.setAttribute('aria-label',trigger.title);
 $('.profile')?.prepend(trigger);
}
function payload(text,target){
 const m=$('#margins')?.dataset;
 return {v:1,target,text:String(text).trim().slice(0,1500),grade:m?.grade||'',lesson:m?.num||''};
}
function receive(raw){
 const k=raw?.target,text=String(raw?.text??'').slice(0,1500);
 if(!['notepad','flash','pad','calc','graph'].includes(k)||!sources[k])return;
 if(k==='notepad'){
  const area=$('form[data-op=free] textarea');
  if(area){
   const suffix=(area.value?'\n':'')+text;
   if(area.value.length+suffix.length>1500)return toast('Ghi chú quá dài. Lưu rồi mở ghi chú mới.',true);
   area.value+=suffix;area.dispatchEvent(new Event('input',{bubbles:true}));area.focus();
  }else post('free',{note:text}).then(r=>{if(r)toast(r.message||'Đã ghi vào Sổ tay.')});
  return;
 }
 if(!window.K)return;
 const src={front:String(raw.front||'').slice(0,4000),back:text};
 if(/^1[012]$/.test(raw.grade)&&/^\d{1,4}$/.test(raw.lesson))Object.assign(src,{grade:raw.grade,lesson:raw.lesson});
 K.open(k,k==='flash'?src:k==='pad'?{text}:k==='graph'?{expr:text,mode:raw.mode==='DEG'?'DEG':'RAD'}:{value:text});
}
function transfer(item){
 if(!item.text)return;
 if(inside&&parent.Desk57)return parent.Desk57.open(href(item.target),sources[item.target],true,item);
 receive(item);
}
function menu(text){
 const d=make('dialog','modal57','');d.setAttribute('aria-label','Gửi tới');
 d.append(make('h2','','Gửi tới…'),make('p','',text.slice(0,140)));
 const row=make('div','row57','');
 for(let k of ['notepad','flash','pad','graph','calc'])if(sources[k]&&(Kavailable()||k==='notepad'))row.append(button(sources[k],()=>{d.close();transfer(payload(text,k))}));
 row.append(button('Hủy',()=>d.close()));d.append(row);document.body.append(d);d.onclose=()=>d.remove();d.showModal();
}
function Kavailable(){return !!window.K||inside}
const article=$('#lesson-text')||$('.classroom')||$('.book-page main')||$('.tools-page main')||$('.theory main');
if(article){
 const bar=make('div','send57','');let selected='';
 const send=button('Gửi tới…',()=>{const s=selected||getSelection().toString();if(s.trim())menu(s.trim());else toast('Hãy bôi chọn một đoạn trước.')});
 bar.append(send);article.before(bar);
 document.addEventListener('selectionchange',()=>{let s=getSelection();if(s?.toString().trim()&&article.contains(s.anchorNode))selected=s.toString().slice(0,1500)});
 document.addEventListener('dragstart',e=>{
   const node=e.target.closest('mark,.equation,.law,.answer p,blockquote,.calc52 output,.units52 output,[id^=formula-]');
   let s=getSelection().toString()||node?.innerText;
   if(s&&e.dataTransfer){e.dataTransfer.setData('text/plain',s);e.dataTransfer.setData('application/x-physicstart',JSON.stringify(payload(s,'')))}
 });
 const decorate=()=>{for(let n of all('mark,.equation,.law,.answer p,blockquote,.calc52 output,.units52 output,[id^=formula-]'))if(!n.draggable)n.draggable=true};
 decorate();new MutationObserver(decorate).observe(article,{childList:true,subtree:true});
}
document.addEventListener('dragover',e=>{if(e.dataTransfer.types.includes('text/plain')&&e.target.closest('.pad52,.flash52,.calc52,.graph52,form[data-op=free]'))e.preventDefault()});
document.addEventListener('drop',e=>{
 const dest=e.target.closest('.pad52,.flash52,.calc52,.graph52,form[data-op=free]');if(!dest)return;
 e.preventDefault();let raw;try{raw=JSON.parse(e.dataTransfer.getData('application/x-physicstart'))}catch{}
 const k=['pad','flash','calc','graph'].find(x=>dest.classList.contains(x+'52'))||'notepad';
 const s=e.dataTransfer.getData('text/plain');if(s)receive({...raw,target:k,text:s});
});
window.Commands57={show,run:key=>run(commands.find(c=>c.key===key)),receive,menu};
})();
