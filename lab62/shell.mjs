import {$,base,get,set,esc,href,pref,q,api} from './common.mjs'
const body=document.body,wrap=document.querySelector('main.wrap'),auth=document.querySelector('.auth'),pane=body.classList.contains('inPane57')
const page=q.get('p')||'home',theme=()=>document.documentElement.dataset.theme==='dark'?'dark':'light'
const pictures=[]
function art(where,id,w,h,first=false){
 const img=new Image(w,h);img.alt='';img.setAttribute('aria-hidden','true');img.className='art62 '+id
 img.onerror=()=>{img.hidden=true;img.dataset.failed=theme()}
 pictures.push([img,id]);first?where.prepend(img):where.append(img)
}
function refresh(){
 const hide=localStorage.getItem('ps62.hideArt')==='1'
 for(let [el,id] of pictures){
 el.hidden=hide||el.dataset.failed===theme()
 if(!el.hidden&&el.getBoundingClientRect().width>0&&el.dataset.last!==theme())el.dataset.last=theme(),el.src='/lab62/ui62/'+id+'-'+theme()+'.svg?v=62'
 }
}
if(auth){
 art(auth,'auth-left',320,480,true);art(auth,'auth-right',320,480)
}
if(body.classList.contains('settings')){
 const b=document.createElement('button');b.className='btn small';b.type='button'
 function show(){b.textContent=localStorage.getItem('ps62.hideArt')==='1'?'Bật tranh minh họa':'Tắt tranh minh họa'}
 show();b.onclick=()=>{localStorage.setItem('ps62.hideArt',localStorage.getItem('ps62.hideArt')==='1'?'0':'1');show();refresh()}
 document.querySelector('#appearance')?.append(b)
}
if(wrap&&!pane){
 if($('progress62')){
 body.classList.add('wide62')
 if($('resume62')){
 const list=Object.entries(get('index',{})).filter(([i,t])=>!t.complete).sort((a,b)=>b[1].stamp-a[1].stamp)
 if(list.length)api('list').then(({list:items})=>{
 const d=list.find(([id])=>items.some(j=>id===j.id))
 if(d)$('resume62').innerHTML=`<div class="ps62 box62"><small>HỌC TIẾP TRÊN THIẾT BỊ NÀY</small><h2>${esc(d[1].title)}</h2><a class="primary62" href="${esc(href(d[0],d[1].mode))}">Tiếp tục thí nghiệm →</a></div>`
 }).catch(()=>{})
 }
 }
 if(page==='theory'&&$('lesson-text')){
 body.classList.add('reading62','wide62')
 const toc=$('muc-luc'),side=document.createElement('aside'),aside=document.createElement('aside')
 side.className='left62';aside.className='right62 ps62'
 const main=document.createElement('div');main.className='center62'
 while(wrap.firstChild)main.append(wrap.firstChild)
 wrap.append(side,main,aside)
 if(toc){
 const links=[...toc.querySelectorAll('a[href^="#muc-"]')]
 let details=document.createElement('details');details.open=innerWidth>=1024;details.className='box62 ps62'
 details.innerHTML='<summary>Mục lục</summary>';details.append(toc);side.append(details)
 const update=()=>{let active=links.filter(x=>$(x.hash.slice(1))?.getBoundingClientRect().top<=140).pop()||links[0];for(let l of links)l.classList.toggle('active',l===active)}
 addEventListener('scroll',update,{passive:true});update()
 }
 let quick=document.createElement('div');quick.className='box62'
 if($('labs62'))quick.innerHTML='<h3>Thử ngay</h3>'+[...$('labs62').querySelectorAll('article')].map(e=>`<p><a href="${esc(e.querySelector('a').href)}">${esc(e.querySelector('h2').textContent)}</a></p>`).join('')
 if(pref.modules.book)quick.innerHTML+='<h3>Ghi nhanh</h3><textarea rows="4" id="jot62" aria-label="Ghi chú cục bộ"></textarea><small>Lưu trên thiết bị này</small><button id="toBook62">Thêm vào sổ tay</button>'
 quick.innerHTML+='<p><button id="style62">Kiểu đọc</button> <button id="focus62">Tập trung</button></p>'
 aside.append(quick)
 if($('jot62')){
 const key='jot.'+(q.get('grade')||10)+'.'+q.get('b')
 $('jot62').value=get(key,'');$('jot62').oninput=e=>set(key,e.target.value)
 $('toBook62').onclick=async()=>{if($('jot62').value.trim()&&await PS.post('free',{note:$('jot62').value.slice(0,1500)}))$('toBook62').textContent='Đã thêm'}
 }
 $('style62').onclick=()=>$('style5')?.click();$('focus62').onclick=()=>$('focus5')?.click()
 }
 if(page==='theory'&&!$('lesson-text')&&!q.has('ref')){
 const groups=[...wrap.querySelectorAll('.chapter-title,.future-chapter')],jumps=wrap.querySelector('.jump-chapters')
 const map={10:[null,'motion','force','energy','momentum','motion',null],11:['oscillation','waves',null,'electricity'],12:['heat','gas','magnetism','nuclear']}
 for(let g of groups){
 let i=Number(g.id.slice(7))-1,key=map[q.get('grade')||10]?.[i];if(key)art(g,'topic-'+key,320,200,true)
 }
 if(jumps){
 let grid=document.createElement('div'),side=document.createElement('aside'),main=document.createElement('div')
 grid.className='chapters62';side.className='quick62 ps62 box62';main.className='center62'
 while(jumps.nextSibling)main.append(jumps.nextSibling)
 side.innerHTML='<h3>Chọn chương</h3>';side.append(jumps)
 let form=wrap.querySelector('form.search');if(form)side.prepend(form)
 grid.append(side,main);wrap.append(grid);body.classList.add('wide62')
 }
 }
 if(['book-page','settings','help-page'].some(k=>body.classList.contains(k))){
 art(body,'margin-motion',180,360);art(body,page==='book'?'margin-wave':'margin-field',180,360)
 const sections=[...wrap.querySelectorAll('h2')].filter(x=>x.textContent.trim()).slice(0,8)
 if(sections.length>1){let n=document.createElement('nav');n.className='ps62 row62';sections.forEach((x,i)=>{if(!x.id)x.id='part62-'+i;const a=document.createElement('a');a.href='#'+x.id;a.textContent=x.textContent;n.append(a)});wrap.querySelector('h1')?.after(n)}
 }
}
if(pictures.length){refresh();new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});addEventListener('resize',refresh)}
if($('nav62')){
 let mode=q.get('mode')||'free'
 const links=$('nav62').querySelectorAll('a')
 links[mode==='free'?1:mode==='mine'?2:0]?.setAttribute('aria-current','page')
 if(location.hash==='#measure60'){let m=$('measure60');if(m){m.open=true;m.scrollIntoView()}}
}

if($('privateFind62')&&pref.modules.lab){
 ;(async()=>{const {disk}=await import('../lab60/files.mjs')
 const search=(q.get('s')||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d')
 const names=(await disk(pref.scope)('getAllKeys')).filter(n=>n!=='@'&&n.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').includes(search))
 if(names.length){
 $('privateFind62').innerHTML='<h2>Bàn riêng trên thiết bị</h2>'+names.slice(0,20).map(n=>`<a href="/?p=lab&mode=mine#${encodeURIComponent(n)}">${esc(n)}</a>`).join(' ')
 if($('emptyFind62'))$('emptyFind62').hidden=true
 }
 })().catch(()=>{})
}

