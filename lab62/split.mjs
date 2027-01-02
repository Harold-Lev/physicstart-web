import {$,q,get,set,href,esc} from './common.mjs'
const key='pair.'+q.get('pair')+'.'+q.get('grade')+'.'+q.get('b')
const state=get(key,{ratio:46,reverse:false,note:'',side:0,position:0,mode:'observe'})
const host=$('pair62'),mobile=matchMedia('(max-width:860px)')
const reading='/?p=theory&pane=1&grade='+q.get('grade')+'&b='+q.get('b')
const lab=href(q.get('pair'),state.mode)+'&pane=1'
host.innerHTML=`<div class="row62"><a href="/?p=workspace">← Workspace</a><button id="readTab62">Đọc bài</button><button id="tryTab62">Thí nghiệm</button><button id="swap62">Đổi bên</button><button id="pin62">Ghim ghi chú / công thức</button></div>
<textarea id="pinned62" placeholder="Ghi công thức hoặc ghi chú trên thiết bị này…" hidden>${esc(state.note)}</textarea>
<div id="columns62"><iframe title="Lý thuyết" id="read62" src="${esc(reading)}"></iframe><button id="grip62" role="separator" aria-orientation="vertical" aria-label="Chia chiều rộng">⋮</button><iframe id="try62" title="Thí nghiệm" src="${esc(lab)}"></iframe></div>`
const read=$('read62'),labFrame=$('try62'),grip=$('grip62'),panes=$('columns62'),note=$('pinned62')
function save(){set(key,state)}
function layout(){
 let narrow=mobile.matches
 for(let [i,f] of [read,labFrame].entries()){
 f.hidden=narrow&&i!==state.side
 f.style.order=state.reverse?2-i*2:i*2
 if(f.hidden)f.contentWindow.postMessage('pause62',location.origin)
 $(i?'tryTab62':'readTab62').hidden=!narrow
 $(i?'tryTab62':'readTab62').classList.toggle('active',state.side===i)
 }
 grip.hidden=$('swap62').hidden=narrow
 panes.style.gridTemplateColumns=narrow?'100%':state.ratio+'% 16px minmax(0,1fr)'
 grip.setAttribute('aria-valuenow',state.ratio)
 note.hidden=!state.pin;save()
}
$('readTab62').onclick=()=>{state.side=0;layout()}
$('tryTab62').onclick=()=>{state.side=1;layout()}
$('swap62').onclick=()=>{state.reverse=!state.reverse;state.ratio=100-state.ratio;layout()}
$('pin62').onclick=()=>{state.pin=!state.pin;layout()}
note.oninput=()=>{state.note=note.value;save()}
function move(v){state.ratio=Math.min(72,Math.max(28,Math.round(v)));layout()}
grip.onpointerdown=e=>grip.setPointerCapture(e.pointerId)
grip.onpointermove=e=>{if(grip.hasPointerCapture(e.pointerId)){let r=panes.getBoundingClientRect();move(100*(e.clientX-r.left)/r.width)}}
grip.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){move(state.ratio+(e.key==='ArrowRight'?2:-2));e.preventDefault()}}
read.onload=()=>{
 let frame=read.contentWindow
 if(state.position)setTimeout(()=>frame.scrollTo(0,state.position),280)
 frame.addEventListener('scroll',()=>{state.position=frame.scrollY;save()},{passive:true})
 for(let link of frame.document.querySelectorAll('a[href^="/"]'))link.target='_top'
 PS.position=()=>!read.hidden&&frame.PS?.position?.()||{}
}
labFrame.onload=()=>{
 const m=new URL(labFrame.contentWindow.location.href).searchParams.get('mode')
 if(['practice','observe'].includes(m))state.mode=m
 layout()
}
mobile.addListener(layout);layout()

