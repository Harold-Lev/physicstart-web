import {copy} from '../lab60/scene.mjs'
import {download} from '../lab60/files.mjs'
export const $=id=>document.getElementById(id),root=$('studio62'),q=new URLSearchParams(location.search),pref=JSON.parse(document.querySelector('meta[name=study]')?.content||'{}'),base='lab62.'+pref.scope+'.'
export const get=(k,d=null)=>JSON.parse(localStorage.getItem(base+k)||'null')??d
export function set(k,d){try{localStorage.setItem(base+k,JSON.stringify(d))}catch(e){notice('Máy đã đầy. Hãy xuất CSV hoặc .physlab trước khi rời trang.')}}
export const esc=x=>String(x??'').replace(/[&<>"']/g,a=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[a]))
export const norm=x=>String(x).normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[Đđ]/g,'d').toLowerCase().replace(/[^\da-zα-ω]+/g,' ').trim()
export const fmt=x=>Number.isFinite(x)?String(+x.toPrecision(6)).replace('.',','):'—'
export function number(x){x=String(x).trim().replace(',','.');if(!x||!Number.isFinite(+x)||Math.abs(+x)>1e16)throw Error('Hãy nhập số hợp lệ.');return +x}
export function notice(t){let e=$('note62');if(!e){e=document.createElement('div');e.id='note62';e.role='alert';document.body.append(e)}e.textContent=t;clearTimeout(e.timer);e.timer=setTimeout(()=>e.remove(),6000)}
export const run=fn=>async e=>{try{await fn(e)}catch(ex){notice(ex.message)}}
export function click(id,fn){if($(id))$(id).onclick=run(fn)}
export async function api(op,fields={},write=false){
 const body=new URLSearchParams({...fields,op,...(write?{csrf:pref.csrf}:{})})
 const res=await fetch('/lab-api'+(write?'':'?'+body),{cache:'no-store',...(write?{method:'POST',body}:{})})
 const data=await res.json()
 if(!res.ok)throw Error(data.error||'Hãy đăng nhập lại.')
 return data
}
export const href=(id,mode='observe')=>'/?p=lab&mode='+mode+'&id='+encodeURIComponent(id)
export const modes={observe:'Quan sát',practice:'Thực hành',explore:'Khám phá tự do'}
export const links=id=>Object.entries(modes).map(([m,t])=>`<a href="${href(id,m)}">${t}</a>`).join('')
export const packet=(s,name,view=[0,0,78])=>({name:name.slice(0,80),view:copy(view),scene:copy(s),note:'',schema:'physlab',version:1,data:[],channels:[],flags:[],table61:true})
export function transfer(f,back,extra=''){
 sessionStorage.setItem(base+'transfer',JSON.stringify({f,back}))
 location.href='/?p=lab&copy=1'+extra
}
export function exportFile(f){download(new Blob([JSON.stringify(f)],{type:'application/json'}),f.name+'.physlab')}
export function fail(e){root.innerHTML=`<p class="box62">${esc(e.message)} · <a href="">Thử lại</a></p>`}
export const select=(a,key)=>a.map(x=>{let [v,t]=Array.isArray(x)?x:[x,x];return `<option value="${esc(v)}" ${String(v)===String(key)?'selected':''}>${esc(t)}</option>`}).join('')
export const stateKey=(id,v)=>'session.'+id+'.'+v

