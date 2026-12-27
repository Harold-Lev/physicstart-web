'use strict';
(()=>{
const DAY=86400,OFFSET=7*3600,now=()=>Math.floor(Date.now()/1000);
const day=t=>Math.floor((t+OFFSET)/DAY);
const at=d=>d*DAY-OFFSET;
const date=t=>new Date((t+OFFSET)*1000).toISOString().slice(0,10).split('-').reverse().join('/');
const levels=['Mới','Chưa nhớ','Khó','Đã nhớ','Rất dễ'];
function plan(c,n,t=now()){
 const old=c.gap||0;
 const gap=Math.min(3650,[0,0,Math.max(1,Math.ceil(old*1.2)),old?Math.ceil(old*2):2,old?Math.ceil(old*3):4][n]);
 return {due:n===1?t+600:at(day(t)+gap),gap};
}
function rate(c,n,t=now()){
 const days={...c.days};days[day(t)]=(days[day(t)]||0)+1;
 for(let key in days)if(+key<day(t)-30)delete days[key];
 return {...c,...plan(c,n,t),days,state:n,last:t,count:(c.count||0)+1,miss:(c.miss||0)+Number(n===1)};
}
const fields={front:'Mặt trước',back:'Mặt sau',hint:'Gợi ý',formula:'Công thức',comment:'Chú thích',keys:'Từ khóa',grade:'Lớp',chapter:'Chương',lesson:'Bài'};
const keys=Object.keys(fields),headers=['bo_the','mat_truoc','mat_sau','goi_y','cong_thuc','chu_thich','tu_khoa','lop','chuong','bai'];
const normalize=s=>String(s||'').trim().toLowerCase().normalize('NFC').replace(/\s+/g,' ');
function preview(table,existing){
 const [header,...rows]=table;
 if(!header||!headers.slice(0,3).every(k=>header.includes(k))||!rows.length||rows.length>150)throw Error('Cần cột bo_the, mat_truoc, mat_sau và từ 1 đến 150 thẻ.');
 const seen=new Set(existing.map(([name,front,back])=>JSON.stringify([name,front,back].map(normalize))));
 return rows.map((r,i)=>{
   const values=headers.map(k=>r[header.indexOf(k)]||'');
   const [title,...rest]=values,key=JSON.stringify(values.slice(0,3).map(normalize));
   const body=Object.fromEntries(keys.map((k,i)=>[k,rest[i]]));
   const error=r.length!==header.length||!title||!body.front||!body.back?'Thiếu hoặc lệch cột':title.length>90||rest.some(x=>x.length>4000)||JSON.stringify(body).length>8500?'Quá dài':seen.has(key)?'Thẻ trùng':'';
   seen.add(key);return {title,body,error,line:i+2};
 });
}
if(typeof module!=='undefined'){module.exports={day,at,rate,plan,preview};return}
K.modules.flash=async root=>{
 const {id,el,btn,group,field,input,more,select,request,toast,recall,store,status}=K;
 let items=recall('cards',{}),session=recall('study52',null),busy=false,queued=false,showing=false,flipped=false,index=0,deckId='',editing='',query='',state='all';
 const sync=el('small','sync52'),stats=el('div'),controls=el('div'),form=el('div'),results=el('div'),learn=el('div'),importer=el('div');
 const pref=await K.prefs('flash',{shuffle:false,reverse:false}),settings=pref.get();
 const storeNow=()=>{store('cards',items);store('study52',session)};
 const decks=()=>Object.values(items).filter(x=>x.kind==='deck');
 const cards=()=>Object.values(items).filter(x=>x.kind==='card');
 const live=()=>cards().filter(x=>!x.body.trash);
 const deckNames=()=>Object.fromEntries(decks().map(r=>[r.id,r.title]));
 const newItem=(kind,title,body)=>({id:id(),kind,version:0,title,body});
 function put(item){
   item.modified=(item.modified||0)+1;items[item.id]=item;status(sync,'Chưa đồng bộ');
 }
 function deck(title,body={}){const r=newItem('deck',title,{color:'#2475bf',folder:'',description:'',...body});put(r);return r.id}
 function ensure(){if(!decks().length)deckId=deck('Thẻ của tôi');return deckId||decks()[0].id}
 function card(obj){
   const r=newItem('card',obj.front.slice(0,80).trim()||'Thẻ',obj);put(r);return r.id;
 }
 async function pull(){
   if(busy)return false;
   const data=await request('flash','list',{},true);
   if(!data){status(sync,'Không thể đồng bộ · dữ liệu trong thẻ này');return false}
   const need=data.items.filter(r=>r.kind!=='pref'&&!items[r.id]?.modified&&items[r.id]?.version!==r.version);
   for(let i=0;i<need.length;i+=80){
     const r=await request('flash','get',{ids:need.slice(i,i+80).map(a=>a.id).join(',')},true);
     if(!r){status(sync,'Không thể đồng bộ');return false}
     for(let item of r.items)if(!items[item.id]?.modified)items[item.id]=item;
   }
   storeNow();status(sync,'Đã lưu');return true;
 }
 async function push(){
   storeNow();
   if(busy){queued=true;return}
   const changes=Object.values(items).filter(r=>r.modified);
   if(!changes.length)return;
   busy=true;queued=false;status(sync,'Đang lưu…');
   const batch=[];let length=0;
   for(let item of changes.sort((a,b)=>Number(b.kind==='deck')-Number(a.kind==='deck'))){
     const n=encodeURIComponent(JSON.stringify(item)).length;
     if(batch.length&&(length+n>1800000||batch.length>=220))break;
     length+=n;batch.push(K.clone(item));
   }
   const result=await request('flash','write',{changes:JSON.stringify(batch)});
   busy=false;
   if(result?.conflict){
     status(sync,'Chưa đồng bộ · có thay đổi từ thiết bị khác');
     if(!confirm('Đã có phiên bản mới trên máy khác. Giữ bản của bạn thành bản sao và tải bản kia? Hủy để giữ nguyên bản nháp.'))return;
     for(let key of result.conflict){
       const r=items[key],newKey=id();delete items[key];
       if(r.kind==='deck'){
         r.title=r.title.slice(0,75)+' (bản sao)';
         for(const c of cards().filter(x=>x.modified&&x.body.deck===key))c.body.deck=newKey;
       }else r.body.comment=((r.body.comment||'')+' · Bản sao').slice(0,4000);
       r.id=newKey;r.version=0;put(r);
     }
     await pull();render();return push();
   }
   if(!result?.saved){status(sync,'Không thể đồng bộ · nhấn Đồng bộ để thử lại');return}
   for(const saved of batch){
     const r=items[saved.id];r.version++;if(r.modified===saved.modified)delete r.modified;
   }
   storeNow();status(sync,result.queued?'Đã lưu trên máy · chờ đồng bộ':'Đã lưu');
   if(queued||changes.length>batch.length)return push();
 }
 function changed(){storeNow();render();push()}
 async function refresh(){await push();if(!Object.values(items).some(x=>x.modified))await pull();render()}
 const opt=group();
 const shuffle=input('Xáo trộn',settings.shuffle,'checkbox'),reverse=input('Đảo chiều',settings.reverse,'checkbox');
 for(const e of [shuffle,reverse]){
   const l=el('label');l.append(e,' '+e.placeholder);opt.append(l);
   e.onchange=()=>pref.set({shuffle:shuffle.checked,reverse:reverse.checked});
 }
 function summary(){
   const all=live(),today=day(now()),count=fn=>all.filter(x=>fn(x.body)).length;
   const data=[[all.length,'thẻ'],[decks().length,'bộ'],[count(c=>!c.count),'mới'],[count(c=>c.due&&c.due<=now()),'đến hạn'],[count(c=>c.last&&day(c.last)===today),'đã ôn hôm nay'],[count(c=>c.state===1),'cần học lại']];
   const tiles=el('div','ktiles');
   for(const [n,text] of data){const tile=el('div');tile.append(el('strong','',n),el('small','',text));tiles.append(tile)}
   function chart(next){
     const box=el('div','week52'),list=[];
     for(let j=1;j<=7;j++){
       const d=today+(next?j:j-7);
       list.push([date(at(d)).slice(0,5),next?count(c=>c.due&&day(c.due)===d):all.reduce((s,r)=>s+(r.body.days?.[d]||0),0)]);
     }
     for(let [label,n] of list){
       const b=el('div'),bar=el('i');bar.style.height=(2+55*n/Math.max(1,...list.map(x=>x[1])))+'px';b.append(String(n),bar,label);box.append(b);
     }
     return box;
   }
   stats.replaceChildren(tiles,more('Hoạt động và dự báo',el('h3','','Lượt ôn 7 ngày qua'),chart(false),el('h3','','Thẻ đến hạn trong 7 ngày tới'),chart(true),
    el('p','','Theo giờ Việt Nam. Chưa nhớ sẽ ôn lại sau 10 phút. Khó tăng khoảng cách 1,2 lần, tối thiểu 1 ngày. Đã nhớ và Rất dễ bắt đầu sau 2 và 4 ngày, rồi tăng gấp 2 và 3. Hẹn theo ngày làm tròn lên, tối đa 10 năm.')));
 }
 const filter=select('Bộ thẻ',{}),search=input('Tìm thẻ, từ khóa hoặc thư mục'),which=select('Trạng thái',{all:'Tất cả thẻ',new:'Mới',due:'Đến hạn',weak:'Chưa nhớ',hard:'Khó',known:'Đã nhớ',easy:'Rất dễ',trash:'Đã xóa'});
 const filters=['grade','chapter','lesson'].map(k=>input(fields[k]));
 function filtered(){
   return cards().filter(r=>{
     const c=r.body,deck=items[c.deck];
     if(deckId&&c.deck!==deckId||Boolean(c.trash)!==(state==='trash'))return false;
     if(state==='due'&&!(c.due&&c.due<=now())||state==='weak'&&c.state!==1||state==='new'&&c.count||state==='hard'&&c.state!==2||state==='known'&&c.state!==3||state==='easy'&&c.state!==4)return false;
     if(!normalize([...keys.map(k=>c[k]),deck?.title,deck?.body.folder].join(' ')).includes(normalize(query)))return false;
     return filters.every((e,i)=>!e.value.trim()||normalize(c[['grade','chapter','lesson'][i]])===normalize(e.value));
   });
 }
 function list(){
   const rows=filtered();index=Math.min(index,Math.max(0,Math.ceil(rows.length/12)-1));
   results.replaceChildren();
   if(!rows.length)results.append(el('p','fine','Chưa có thẻ phù hợp. Tạo thẻ hoặc thay đổi bộ lọc.'));
   for(const row of rows.slice(index*12,index*12+12)){
     const c=row.body,d=items[c.deck],box=el('div','cardrow'),title=el('h3','',c.front);
     box.style.borderLeftColor=d?.body.color||'#2475bf';
     const details=more('Xem mặt sau',el('p','steps52',c.back),el('p','',[c.formula,c.comment,c.keys].filter(Boolean).join(' · ')));
     if(/^\d{1,4}$/.test(c.lesson)&&['10','11','12'].includes(c.grade))details.append(K.link('Mở bài học gốc','/?p=theory&grade='+c.grade+'&b='+c.lesson));
     const next=c.due?date(c.due)+(c.state===1?' '+new Date((c.due+OFFSET)*1000).toISOString().slice(11,16):''):'chưa đặt';
     box.append(el('small','',[(d?.body.folder||''),d?.title,levels[c.state||0],'Ôn '+(c.count||0)+' lần','Hẹn '+next].filter(Boolean).join(' · ')),title,details);
     if(c.trash)box.append(btn('Khôi phục',()=>{c.trash=false;put(row);changed()}));
     else box.append(group(btn('Sửa / Chuyển bộ',()=>edit(row)),btn('Sao chép',()=>{const obj=K.clone(c);for(let k of ['state','count','days','miss','due','gap','last'])delete obj[k];card(obj);changed()}),btn('Xóa',()=>{
       if(confirm('Chuyển thẻ vào mục Đã xóa?')){c.trash=true;put(row);changed()}
     })));
     results.append(box);
   }
   if(rows.length>12)results.append(group(btn('Trước',()=>{index=Math.max(0,index-1);list()}),(index+1)+' / '+Math.ceil(rows.length/12),btn('Sau',()=>{index++;list()})));
 }
 function reset(){index=0;list()}
 filter.onchange=()=>{deckId=filter.value;render()};
 which.onchange=()=>{state=which.value;reset()};
 search.oninput=()=>{query=search.value;reset()};filters.forEach(e=>e.oninput=reset);
 const desc=el('p','fine'),resume=btn('Tiếp tục phiên',()=>{showing=true;review()});
 function render(){
   summary();filter.replaceChildren(new Option('Tất cả bộ thẻ',''));
   for(const d of decks())filter.add(new Option([d.body.folder,d.title].filter(Boolean).join(' / '),d.id));
   filter.value=deckId;which.value=state;desc.textContent=items[deckId]?.body.description||'';
   resume.hidden=!session;list();
 }
 function clearForm(){form.replaceChildren();store('flashform',null);editing=''}
 function editDeck(r){
   const title=input('Tên bộ thẻ',r?.title||'','text',90),description=input('Mô tả',r?.body.description||'','area',800),folder=input('Thư mục',r?.body.folder||'','text',80),color=input('Màu bộ thẻ',r?.body.color||'#3682b9','color');
   form.replaceChildren(el('h3','',r?'Sửa bộ thẻ':'Bộ thẻ mới'),group(title,color,folder),description,
     group(btn('Lưu bộ thẻ',()=>{
       if(!title.value.trim())return toast('Nhập tên bộ thẻ.');
       const body={description:description.value,folder:folder.value.trim(),color:color.value};
       if(r){r.title=title.value.trim();r.body=body;put(r)}else deckId=deck(title.value.trim(),body);
       clearForm();changed();
     },'primary'),btn('Hủy',clearForm)));
   title.focus();
 }
 function edit(r,src={}){
   const obj=r?{...r.body,...src}:src;
   editing=r?.id||'';
   const choices=select('Bộ thẻ đích',{'':'＋ Thẻ của tôi',...deckNames()},obj.deck||deckId||decks()[0]?.id||'');
   const controls=keys.map(k=>input(fields[k],obj[k]||'',k==='front'||k==='back'?'area':'text',4000));
   const value=()=>Object.fromEntries(keys.map((k,i)=>[k,controls[i].value.trim()]));
   const draft=()=>store('flashform',{id:editing,body:{...value(),deck:choices.value}});
   controls.forEach(e=>e.oninput=draft);choices.onchange=draft;
   const submit=btn('Lưu thẻ',()=>{
     const data=value();if(!data.front||!data.back)return toast('Cần nội dung cả hai mặt.',true);
     data.deck=choices.value||ensure();deckId=data.deck;
     if(r){r.body={...r.body,...data};r.title=data.front.slice(0,80);put(r)}else card(data);
     state='all';clearForm();changed();
   },'primary');
   form.replaceChildren(el('h3','',r?'Chỉnh sửa thẻ':'Thẻ mới'),choices,controls[0],controls[1],group(...controls.slice(2,6)),group(...controls.slice(6)),group(submit,btn('Hủy',clearForm)));
   draft();controls[0].focus();
 }
 function start(){
   let ids=filtered().filter(r=>!r.body.trash).map(r=>r.id);
   if(!ids.length)return toast('Chưa có thẻ để học trong bộ lọc này.');
   if(shuffle.checked)for(let i=ids.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[ids[i],ids[j]]=[ids[j],ids[i]]}
   session={ids,i:0,reverse:reverse.checked};showing=true;review();
 }
 function review(){
   learn.replaceChildren();flipped=false;
   while(session&&session.i<session.ids.length&&(!items[session.ids[session.i]]||items[session.ids[session.i]].body.trash))session.i++;
   if(session&&session.i>=session.ids.length){session=null;showing=false;toast('Đã hoàn thành phiên ôn.')}
   storeNow();resume.hidden=!session;
   for(const box of [stats,controls,form,results,importer])box.hidden=showing;
   if(!showing){render();return}
   const r=items[session.ids[session.i]],c=r.body,face=btn('',flip,'face52'),ratings=group(),extra=el('p','steps52');
   const faces=session.reverse?[c.back,c.front]:[c.front,c.back];
   function flip(){
     flipped=!flipped;face.textContent=faces[+flipped];face.classList.toggle('turned',flipped);
     ratings.hidden=!flipped;extra.textContent=flipped?[c.formula,c.comment].filter(Boolean).join('\n'):'';
   }
   for(let i=1;i<=4;i++){
     const due=plan(c,i).due;
     ratings.append(btn(i+' · '+levels[i]+' · '+(i===1?'10 phút':date(due)),()=>{
       if(!flipped)return;
       r.body=rate(c,i);put(r);session.i++;review();push();
     }));
   }
   ratings.hidden=true;ratings.classList.add('ratings52');face.textContent=faces[0];
   learn.append(group(el('h3','',(session.i+1)+' / '+session.ids.length),btn('Tạm dừng',()=>{showing=false;review()})),el('small','','Chạm hoặc nhấn phím cách để lật. Dùng 1–4 để đánh giá.'),face,extra,ratings);
   if(c.hint)learn.append(more('Gợi ý',el('p','',c.hint)));
   face.focus({preventScroll:true});
 }
 window.addEventListener('keydown',e=>{
   if(!showing||!root.getClientRects().length||e.repeat||e.target.matches('input,textarea,select'))return;
   if(e.key===' '||e.key==='ArrowRight'){e.preventDefault();learn.querySelector('.face52').click()}
   if(flipped&&/^[1-4]$/.test(e.key)){e.preventDefault();learn.querySelectorAll('.ratings52 button')[+e.key-1].click()}
 });
 const file=input('Nhập CSV UTF-8','','file'),previewBox=el('div');file.accept='.csv';
 file.onchange=async()=>{
   previewBox.replaceChildren();
   try{
     const text=await CSV52.read(file.files[0]);
     const rows=preview(CSV52.rows(text),live().map(r=>[items[r.body.deck]?.title,r.body.front,r.body.back]));
     const good=rows.filter(r=>!r.error),summary=el('div','klist');
     for(const r of rows)summary.append(el('p',r.error?'bad':'',r.line+' · '+r.title+' · '+r.body.front.slice(0,70)+' → '+r.body.back.slice(0,70)+' · '+(r.error||'Hợp lệ')));
     previewBox.append(summary);
     if(good.length)previewBox.append(btn('Nhập '+good.length+' thẻ hợp lệ',()=>{
       for(const r of good){
         const key=decks().find(a=>normalize(a.title)===normalize(r.title))?.id||deck(r.title);
         card({...r.body,deck:key});
       }
       state='all';deckId='';previewBox.replaceChildren();changed();
     },'primary'));
   }catch(e){toast(e.message,true)}finally{file.value=''}
 };
 function exportCards(){
   const rows=filtered().map(r=>[items[r.body.deck]?.title,...keys.map(k=>r.body[k]||'')]);
   if(!rows.length)return toast('Chưa có thẻ để xuất.');
   K.download('Flashcard.csv',CSV52.output([headers,...rows]));
 }
 importer.append(more('Nhập và xuất CSV',el('p','','Tối đa 150 thẻ mỗi lần nhập. Xem trước và bỏ qua thẻ trùng. Khi xuất, áp dụng bộ lọc hiện tại.'),file,previewBox,btn('Xuất CSV',exportCards)));
 controls.append(group(filter,btn('＋ Bộ thẻ',()=>editDeck()),btn('Sửa bộ',()=>items[deckId]?editDeck(items[deckId]):toast('Chọn một bộ cụ thể.')),btn('＋ Thẻ',()=>edit(null),'primary')),desc,
    group(search,which),more('Lọc theo bài học',group(...filters)),opt,group(btn('Ôn tập',start,'primary'),resume));
 root.append(group(el('h2','','Flashcard'),btn('Đồng bộ',refresh),sync),learn,stats,controls,form,importer,results);
 await refresh();
 const draft=recall('flashform',null);
 if(draft)edit(items[draft.id],draft.body);
 if(PS.args.get('due')==='1'){state='due';render();start()}
 window.addEventListener('online',refresh);
 window.addEventListener('ps:changes',async e=>{
   if(busy||showing||editing||form.children.length)return;
   const ids=e.detail.filter(x=>x.kind==='flash'&&items[x.ref]&&!items[x.ref].modified).map(x=>x.ref);
   for(let i=0;i<ids.length;i+=80){
     const remote=await request('flash','get',{ids:ids.slice(i,i+80).join(',')},true);
     for(const x of remote?.items||[])if(!items[x.id]?.modified&&x.version>items[x.id].version)items[x.id]=x;
   }
   if(ids.length){storeNow();render()}
 });
 return {receive:src=>{
   if(form.children.length&&!confirm('Thay nội dung thẻ đang soạn bằng đoạn vừa chọn?'))return;
   showing=false;review();
   const m=document.querySelector('#margins')?.dataset;
   edit(null,{grade:m?.grade||'',lesson:m?.num||'',...src});
 }};
};
})();
