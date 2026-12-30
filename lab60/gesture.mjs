import {catalog as C,electric} from './catalog.mjs'
import {find,clamp,copy} from './scene.mjs'
import {probes,camera,model,wirePoints,port,pos,plus,sub,rotate,polar,physical,dist,keyOf,cord,partners,distanceTo,title} from './geometry.mjs'
import {handles} from './render.mjs'
import {hitTest} from './sprites.mjs'
import {attach,detach,beginMove,suggest,settle,follow} from './assemble.mjs'
const {PI,atan2,round,hypot}=Math
const arg=([x,y])=>atan2(y,x)
const wrap=a=>atan2(Math.sin(a),Math.cos(a))
export function controls(canvas,ui,api){
 const {get,refresh,select,say,change,paint,add,readout,tip,pause,restore}=api
 const cam=()=>camera(get().view,canvas.clientWidth,canvas.clientHeight)
 const xy=e=>{let b=canvas.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top]}
 const objects=()=>get().s.o.slice().reverse()
 const under=P=>objects().find(o=>hitTest(o,get().s,cam(),P,ui.touch))
 const near=(P,exclude=null)=>{
 let {s}=get(),best=null,r=ui.touch?22:12
 for(let o of objects())if(electric(o.k)&&o!==exclude)for(let u=0;u<C[o.k].ports;u++){
 let d=dist(P,cam().to(port(o,u,s)))
 if(d<r){best={o,u};r=d}}
 return best
 }
 function wireAt(P){
 let {s}=get()
 return s.links.slice().reverse().find(l=>{
 if(!electric(find(s,l[0]).k)||!electric(find(s,l[2]).k))return false
 let [a,m,b]=wirePoints(s,l).map(cam().to)
 return Math.min(distanceTo(P,a,m),distanceTo(P,m,b))<(ui.touch?10:5)
 })
 }
 let drag=null,pinch=null,timer,points=new Map(),choices=[],idx=0
 function clear(){ui.identify=false;ui.hook=null;clearTimeout(timer);tip();ui.hide=ui.target=ui.from=ui.wire=ui.hint=ui.pointer=null;drag=pinch=null;choices=[];idx=0;paint()}
 function cancel(){
 if(drag?.moved)restore(drag.before,drag.view)
 ui.pending=null;points.clear();clear();refresh();say('')
 }
 ui.cancel=cancel
 ui.cycle=()=>{if(choices.length){ui.hint=choices[idx=(idx+1)%choices.length];say(ui.hint.text);paint()}}
 function begin(P,kind,o,extra={}){
 drag={P,kind,o,before:copy(get().s),view:[...get().view],...extra}
 if(o)drag.m=model(o,get().s)
 }
 function zoom(by,P=[cam().W/2,cam().H/2],origin=P){
 let view=get().view,base=cam().from(origin);view[2]=clamp(view[2]*by,5,600)
 let d=sub(base,cam().from(P));view[0]+=d[0];view[1]+=d[1];paint()
 }
 ui.zoom=zoom
 function finishWire(end){
 let {s}=get(),a=ui.from,b=end,old=ui.hide,before=copy(s)
 try{
 if(old)detach(s,old)
 if(!b&&old){change(before);say('Đã tháo dây.')}
 else if(!b||b.o===a.o)throw Error('Chọn cọc trên dụng cụ điện khác.')
 else{attach(s,a.o,b.o,a.u,b.u);change(before);say('Đã nối hai cọc.')}
 }catch(e){restore(before,get().view);say(e.message)}
 clear();refresh()
 }
 canvas.onpointerdown=e=>{
 if(e.button>0)return
 let P=xy(e),{s,sel}=get(),o=find(s,sel[0])
 ui.touch=e.pointerType==='touch';if(e.isTrusted)canvas.setPointerCapture(e.pointerId)
 points.set(e.pointerId,P);clearTimeout(timer);tip()
 if(points.size===2){
 let [a,b]=[...points.values()]
 if(drag?.kind==='pan'&&!under(P)){pinch=[a,b];drag=null}
 return
 }
 if(points.size>2)return
 canvas.focus({preventScroll:true})
 if(ui.identify){ui.identify=false;let obj=under(P);say(obj?title(obj.k):'Chạm vào phần thân của dụng cụ.');return}
 if(ui.pending){let k=ui.pending;ui.pending=null;add(k,...cam().from(P),e.altKey);return}
 if(ui.hook){
 let {o:rope,end}=ui.hook,b=under(P);ui.hook=null
 if(b&&rope!==b&&s.o.includes(rope)){
 let prev=copy(s)
 try{attach(s,rope,b,end,0);change(prev);refresh();say('Đã gắn đầu móc.')}catch(err){restore(prev,get().view);refresh();say(err.message)}
 return}
 }
 let q=near(P)
 if(ui.from){if(q)finishWire(q);else{clear();say('Chưa trúng cọc điện. Đã hủy nối.');tip(P,'Chạm đúng cọc điện.');timer=setTimeout(()=>tip(),1600)}return}
 if(ui.wire){
 let pts=wirePoints(s,ui.wire).map(cam().to),[i,u,j,v]=ui.wire
 for(let end of [0,2])if(dist(P,pts[end])<(ui.touch?22:12)){
 ui.from=end?{o:find(s,i),u}:{o:find(s,j),u:v};ui.pointer=P;ui.hide=ui.wire;begin(P,'wire');return
 }}
 if(o&&!o.locked)for(let [k,pt] of Object.entries(handles(o,s,cam(),ui.touch)))if(dist(pt,P)<(ui.touch?22:10)){
 pause();begin(P,k,o,{pt});return}
 ui.wire=null
 if(q){
 ui.from=q;ui.pointer=P;begin(P,'wire');select(q.o.i);say('Chạm cọc đích hoặc kéo tới cọc đó.');return
 }
 let l=wireAt(P)
 if(l){pause();select(0);ui.wire=l;begin(P,'bend',null,{link:l});refresh();say('Kéo giữa dây để uốn, kéo đầu dây để đổi cọc.');return}
 o=under(P);select(o?.i||0)
 if(o){pause();if(ui.tips)timer=setTimeout(()=>tip(P,title(o.k)),550)}
 begin(P,o?'move':'pan',o)
 }
 canvas.onpointermove=e=>{
 let P=xy(e)
 if(points.has(e.pointerId))points.set(e.pointerId,P)
 if(pinch){
 let [a,b]=[...points.values()]
 if(a&&b){let mid=(a,b)=>plus(a,b).map(x=>x/2);zoom(dist(a,b)/(dist(...pinch)||1),mid(a,b),mid(...pinch));pinch=[a,b]}
 return}
 if(points.size>1)return
 if(!drag){
 if(ui.from){ui.pointer=P;ui.target=near(P,ui.from.o);paint();return}
 clearTimeout(timer);tip()
 if(ui.tips&&e.pointerType==='mouse')timer=setTimeout(()=>{let o=under(P);if(o)tip(P,title(o.k))},530)
 return}
 let {s,sel,view}=get(),{o,kind,m,view:V,before}=drag,dx=sub(P,drag.P),delta=[dx[0]/V[2],-dx[1]/V[2]]
 if(!drag.moved&&hypot(...dx)<3)return
 if(o?.locked)return
 if(!drag.moved&&kind==='move'){beginMove(s,o,sel);pause()}
 drag.moved=true;clearTimeout(timer);tip()
 if(kind==='wire'){ui.pointer=P;ui.target=near(P,ui.from.o);paint();return}
 if(kind==='bend'){s.routes=s.routes||{};s.routes[keyOf(drag.link)]=cam().from(P);paint();return}
 if(kind==='pan'){[view[0],view[1]]=sub(V,delta);paint();return}
 let orig=find(before,o.i),p=o.p,base=orig.p,anchor=cam().to([m.x,m.y]);o.ui=o.ui||{}
 if(kind==='slit'){
 let dx=rotate(delta,-m.angle)[0]
 p.gap=clamp(base.gap+2*dx,.0000002,Math.min(.1,p.l*.98));tip(P,+(p.gap*1000).toFixed(3)+' mm')
 }else if(['probe','red','black'].includes(kind)){
 const [dx,dy]=rotate(delta,-p.a)
 o.ui[kind+'X']=clamp((orig.ui?.[kind+'X']||0)+dx,-50,50);o.ui[kind+'Y']=clamp((orig.ui?.[kind+'Y']||0)+dy,-50,50)
 if(kind==='probe'){
 ;[p.x,p.y]=plus(pos(orig),delta)
 if(o.k===120||o.k===106){
 for(let l of [...s.links])if([l[0],l[2]].includes(o.i))detach(s,l)
 choices=suggest(s,o,cam(),ui.touch?22:12);ui.hint=choices[0]
 }}
 else{
 let u=kind==='red'?0:1
 for(let l of [...s.links])if(l[0]===o.i&&l[1]===u||l[2]===o.i&&l[3]===u)detach(s,l)
 let end=near(cam().to(port(o,u,s)),o)
 ui.hint=end?{contact:end,at:port(end.o,end.u,s),end:u,text:'Chạm cọc đo'}:null
 }
 }else if(kind==='move'){
 for(let t of s.o)if(sel.includes(t.i)&&!t.locked){
 let b=find(before,t.i)
 ;[t.p.x,t.p.y]=plus(pos(b),delta)
 }
 if(o.ui.parent&&!sel.includes(o.ui.parent))delete o.ui.parent
 follow(s)
 let old=ui.hint
 choices=ui.snap&&!e.altKey?suggest(s,o,cam(),ui.touch?22:12,old):[]
 if(!choices.length||choices[0].id!==old?.id)idx=0
 ui.hint=choices[idx%choices.length]||null
 document.getElementById('cycle').classList.toggle('active',choices.length>1);if(ui.hint){say(ui.hint.text+(choices.length>1?' · Tab đổi đích':''));tip(P,ui.hint.text)}
 else say('')
 }else if(kind==='rotate'){
 if(cord(o.k)&&partners(s,o).slice(0,2).every(Boolean)){tip(P,'Tháo một đầu để xoay.');return}
 let a=base.a+arg(sub(drag.P,anchor))-arg(sub(P,anchor))
 if(e.shiftKey||ui.angle)a=round(a*12/PI)*PI/12
 p.a=wrap(a);if(o.ui.parent){let t=find(s,o.ui.parent);if(t)o.ui.da=p.a-t.p.a}
 tip(P,+(p.a*180/PI).toFixed(1)+'°')
 }else if(kind==='zoom'){
 let f=dist(P,anchor)/Math.max(1,dist(drag.P,anchor))
 if(physical(o)){view.splice(0,3,...V);zoom(f,anchor);tip(P,'Phóng vùng nhìn · '+round(view[2]/.78)+'%')}
 else{o.ui.zoom=clamp((orig.ui?.zoom||1)*f,.3,4);tip(P,'Phóng hình · '+round(o.ui.zoom*100)+'%')}
 }else{
 let first=kind==='start',fixed=first?m.end:m.start,target=plus(first?m.start:m.end,delta)
 let len=clamp(dist(target,fixed),.02,40)
 let da=arg(sub(target,fixed))-arg(sub(first?m.start:m.end,fixed))
 if(e.shiftKey||ui.angle)da=round((base.a+da)*12/PI)*PI/12-base.a
 p.a=wrap(base.a+da)
 if(cord(o.k)){
 let [a,b]=partners(s,o),t=first?a:b
 if(t)detach(s,s.links.find(([i,,j])=>i===o.i&&j===t.i||j===o.i&&i===t.i))
 }
 if([31,48,52].includes(o.k))o.ui.span=len
 else p.l=len
 let fresh=model(o,s),other=first?fresh.end:fresh.start
 ;[p.x,p.y]=plus(pos(o),sub(fixed,other))
 choices=ui.snap&&!e.altKey?suggest(s,o,cam(),ui.touch?22:12,ui.hint,first?0:1):[]
 ui.hint=choices[idx%choices.length]||null
 tip(P,ui.hint?.text||+len.toFixed(4)+' m')
 }
 follow(s);readout(o);paint()
 }
 canvas.onpointerup=e=>{
 points.delete(e.pointerId)
 if(pinch){pinch=null;change();return}
 if(!drag)return
 clearTimeout(timer);tip()
 let {moved,before,kind,o}=drag
 if(kind==='wire'){
 if(moved||ui.hide)finishWire(near(xy(e),ui.from.o))
 else drag=null
 return}
 if(!moved&&o&&cord(o.k)&&['start','end'].includes(kind)){
 ui.hook={o,end:kind==='start'?0:1};say('Chạm ngàm hoặc tải để gắn đầu này.')
 }
 if(moved){
 try{
 if(ui.hint?.contact){
 let h=ui.hint,c=h.contact,s=get().s,[x,y]=rotate(sub(h.at,port(o,h.end,s)),-o.p.a)
 o.ui[kind+'X']+=x;o.ui[kind+'Y']+=y
 attach(s,o,c.o,h.end,c.u)
 }else if(ui.hint)settle(get().s,o,ui.hint)
 follow(get().s);change(['pan','zoom'].includes(kind)&&(!o||physical(o))?null:before)
 }catch(err){restore(before,drag.view);say(err.message)}
 refresh()
 }
 document.getElementById('cycle').classList.remove('active');ui.hint=null;choices=[];drag=null;paint()
 }
 canvas.onpointercancel=cancel
 canvas.onpointerleave=()=>{if(!drag){clearTimeout(timer);tip()}}
 canvas.onwheel=e=>{e.preventDefault();if(!drag){zoom(e.deltaY>0?.9:1.1,xy(e));change()}}
 canvas.ondragover=e=>e.preventDefault()
 canvas.ondrop=e=>{e.preventDefault();let m=/^lab(\d+)$/.exec(e.dataTransfer.getData('text/plain'));if(m&&C[+m[1]]){clear();ui.pending=null;add(+m[1],...cam().from(xy(e)),e.altKey)}}
 window.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]')||e.target.matches('input,select,textarea,[contenteditable=true]'))return
 if(e.key==='Escape'){cancel();return}
 if(drag){if(e.key==='Tab'){e.preventDefault();ui.cycle()}return}
 if(e.key==='Enter'&&ui.pending){e.preventDefault();add(ui.pending,...get().view.slice(0,2));ui.pending=null;return}
 let key=(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'?(e.shiftKey?'redo':'undo'):(e.ctrlKey||e.metaKey)&&e.key==='y'?'redo':({Delete:ui.wire?'cut':'remove',ArrowLeft:'left',ArrowUp:'up',ArrowRight:'right',ArrowDown:'down'})[e.key]
 if(key&&document.getElementById(key)&&document.activeElement.closest('#lab60')){e.preventDefault();document.getElementById(key).click()}
 },true)
}
