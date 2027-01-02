import {$,api,pref,q,esc,fmt,root,links,href,get,set,norm,select,click,fail} from './common.mjs'
import {catalog as C} from '../lab60/catalog.mjs'
export async function library(){
 const {list,books}=await api('list')
 let filters=get('filters',{}),log=get('index',{})
 let fields={grade:'Lớp',chapter:'Chương',topic:'Chủ đề',difficulty:'Độ khó'}
 root.innerHTML=`<div class="heading62"><h1>Thí nghiệm theo bài học</h1><small>KẾT NỐI TRI THỨC　/　<span id="count62"></span></small></div>
 <div class="shelf62"><aside class="box62 filters62"><label>Tìm thí nghiệm<input type="search" id="find62" placeholder="Lò xo, 031, Bài 33…" value="${esc(filters.find)}"></label>${Object.keys(fields).map(k=>`<label>${fields[k]}<select id="${k}62">${select([['','Tất cả'],...[...new Set(list.map(d=>d[k]))].sort()],filters[k])}</select></label>`).join('')}<button id="clear62">Xóa bộ lọc</button></aside><div id="cards62" class="grid62"></div><aside id="detail62" hidden class="box62"></aside></div>`
 function show(){
 filters={find:$('find62').value}
 for(let k in fields)filters[k]=$(k+'62').value
 set('filters',filters)
 const result=list.filter(d=>Object.keys(fields).every(k=>!filters[k]||filters[k]===String(d[k]))&&norm(filters.find).split(' ').every(w=>norm([d.title,d.id,d.topic,d.goal,'lớp '+d.grade,'chương '+d.chapter,...d.lessons.map(n=>'bài '+n),...d.tools.map(i=>C[i].name+' '+String(i).padStart(3,'0'))].join(' ')).includes(w)))
 result.sort((a,b)=>(log[b.id]?.stamp||0)-(log[a.id]?.stamp||0))
 $('count62').textContent=result.length+' mẫu'
 $('cards62').innerHTML=result.map(d=>{
 let id=d.id,j=log[id],b=d.available.find(n=>books[d.grade]?.[n])
 return `<article class="card62"><img loading="lazy" width="360" height="210" src="/lab-api?op=cover&id=${id}&v=${d.version}" alt="Cảnh ban đầu"><small>LỚP ${d.grade}　·　BÀI ${d.lessons.join(', ')}　·　${esc(d.difficulty)}</small><h2>${esc(d.title)}</h2><p>${esc(d.goal)}</p><small>${d.tools.length} loại dụng cụ · ${d.minutes} phút · ${!j?'Chưa học':j.version!==d.version?'Có bản mới':j.complete?'Đã đối chiếu':'Đang học'}</small>
 <div class="row62">${j?`<a class="primary62" href="${href(id,j.mode)}">Tiếp tục thí nghiệm</a>`:''}${links(id)}${b?`<a href="/?p=theory&grade=${d.grade}&b=${b}">Xem lý thuyết</a>`:''}<button data-view="${id}">Chi tiết</button></div></article>`
 }).join('')||'<p>Không tìm thấy thí nghiệm phù hợp.</p>'
 $('detail62').hidden=true
 for(let b of root.querySelectorAll('[data-view]'))b.onclick=()=>{const d=list.find(a=>a.id===b.dataset.view),e=$('detail62');e.hidden=false;e.innerHTML=`<button id="close62">Đóng</button><h2>${esc(d.title)}</h2><p>${esc(d.description)}</p><p>${esc(d.tools.map(i=>C[i].name).join(', '))}</p>`;click('close62',()=>e.hidden=true);e.scrollIntoView({block:'nearest'})}
 }
 root.querySelector('.filters62').oninput=show
 click('clear62',()=>{for(let e of root.querySelectorAll('input,select'))e.value='';show()})
 show()
 requestAnimationFrame(()=>scrollTo(0,get('scroll',0)))
 window.addEventListener('pagehide',()=>set('scroll',scrollY))
}
if(q.get('mode')==='library')library().catch(fail)
else import('./personal.mjs').then(m=>m.mine()).catch(fail)
