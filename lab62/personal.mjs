import {controls,shared,cloudList} from './online.mjs'
import {root,base,pref,q,click,$,esc,select,run,notice,exportFile,transfer,get,set,norm,packet} from './common.mjs'
import {decode,disk} from '../lab60/files.mjs'
import {paint} from '../lab60/render.mjs'
import {fit} from './paint.mjs'
import {ready} from '../lab60/sprites.mjs'
const home='/?p=lab&mode=mine'
const store=disk(pref.scope)
const meta=name=>get('meta.'+name,{})
const update=(name,fields)=>set('meta.'+name,{...meta(name),...fields})
export async function saveCopy(f,title=f.name){
 let keys=await store('getAllKeys'),name=title.slice(0,76)||'Bàn riêng',i=2
 if(name==='@')name='Phiên riêng'
 while(keys.includes(name))name=title.slice(0,72)+' ('+(i++)+')'
 f.name=name;await store('put',name,f);return name
}
async function preview(c,f){
 const go=()=>paint(c,f.scene,fit(f.scene,c.clientWidth,c.clientHeight),[],[],{},false,{},true)
 go();await ready();go()
}
export async function mine(){
 if(q.get('mode')==='shared')return shared(saveCopy)
 const names=(await store('getAllKeys')).filter(n=>n!=='@')
 const folders=[...new Set(names.map(n=>meta(n).folder).filter(Boolean))]
 root.innerHTML=`<div class="heading62"><h1>Thí nghiệm của tôi</h1><small>Lưu trên thiết bị này · ${names.length} bàn</small></div><div class="row62">
 <input type="search" id="mineQuery" placeholder="Tìm trong bàn riêng"><select id="folders62" aria-label="Thư mục">${select([['','Mọi thư mục'],...folders])}</select>
 <button id="fav62">☆ Yêu thích</button><label>Nhập .physlab<input type="file" id="mineFile" accept=".physlab"></label><a href="/?p=lab">Mở bàn</a></div>
 <div id="cloud62"></div><section class="grid62 mine62" id="mineList"></section>`
 $('mineQuery').value=decodeURIComponent(location.hash.slice(1))
 let stars=false,renderN=0
 $('mineFile').onchange=run(async e=>{let f=e.target.files[0];if(f.size>4000000)throw Error('Tệp vượt 4 MB.');await saveCopy(decode(await f.text()));mine()})
 async function filter(){
 const current=++renderN,box=$('mineList');box.textContent=''
 const list=names.filter(n=>norm(n).includes(norm($('mineQuery').value))&&(!stars||meta(n).fav)&&(!$('folders62').value||meta(n).folder===$('folders62').value))
 if(!list.length)box.innerHTML='<div class="box62">Chưa có bàn phù hợp. Mở bàn tự do, lắp dụng cụ rồi chọn Lưu của tôi.</div>'
 for(let [i,name] of list.entries()){
 const f=await store('get',name);if(current!==renderN)return
 if(!f)continue
 let m=meta(name),id='mine'+i,b=(k,t)=>`<button id="${id+k}">${t}</button>`
 box.insertAdjacentHTML('beforeend',`<article class="card62"><canvas id="${id}"></canvas><small>${esc(m.folder||'Chưa xếp thư mục')}　·　${f.scene.o.length} dụng cụ</small>
 <h2>${esc(name)}</h2><div class="row62">${b('open','Mở')+b('fav',m.fav?'★ Đã thích':'☆ Thích')+b('folder','Thư mục')+b('rename','Đổi tên')+b('copy','Nhân bản')+b('export','Xuất')+b('delete','Xóa')}</div>
 <div id="${id}cloud" class="row62"></div><details><summary>Mốc đã lưu (${f.history62?.length||0}/5)</summary>${(f.history62||[]).map((v,j)=>b('old'+j,'Khôi phục bản sao · '+new Date(v.at).toLocaleString('vi-VN'))).join('')}</details></article>`)
 preview($(id),f).catch(()=>{})
 click(id+'open',()=>transfer(f,home))
 click(id+'copy',async()=>{await saveCopy(f);mine()})
 click(id+'fav',()=>{m.fav=!m.fav;update(name,{fav:m.fav});if(stars)filter();else $(id+'fav').textContent=m.fav?'★ Đã thích':'☆ Thích'})
 click(id+'folder',()=>{let n=prompt('Thư mục mới hoặc đang có. Để trống để bỏ khỏi thư mục.',m.folder||'');if(n!==null){update(name,{folder:n.trim().slice(0,60)});mine()}})
 click(id+'rename',async()=>{let n=prompt('Đổi tên',name)?.trim().slice(0,80);if(!n||n===name)return
 if(n==='@'||await store('get',n))throw Error('Tên đã dùng.')
 f.name=n;await store('put',n,f);set('meta.'+n,m);await store('delete',name);localStorage.removeItem(base+'meta.'+name);mine()})
 click(id+'export',()=>{const {history62,...file}=f;exportFile(file)})
 click(id+'delete',async()=>{if(confirm('Xóa bản trên máy và các mốc của '+name+'?')){await store('delete',name);localStorage.removeItem(base+'meta.'+name);mine()}})
 ;(f.history62||[]).forEach((v,j)=>click(id+'old'+j,async()=>{await saveCopy(packet(v.scene,name+' · phục hồi',v.view));mine()}))
 controls(settings,id,f,m,update,mine)
 }
 }
 $('mineQuery').oninput=$('folders62').onchange=run(filter)
 click('fav62',()=>{stars=!stars;$('fav62').classList.toggle('active',stars);filter()})
 let settings=null;await filter();try{settings=await cloudList(saveCopy,mine)}catch{$('cloud62').textContent='Đang dùng bản cục bộ.'}
 if(settings?.sync||settings?.share)await filter()
}
