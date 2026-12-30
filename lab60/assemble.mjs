import {pos,sub,plus,rotate,polar,model,port,partners,cord,track,rotor,pin,dist,keyOf} from './geometry.mjs'
import {find,network,connect,clamp} from './scene.mjs'
import {electric,moving} from './catalog.mjs'
export function detach(s,l){
 const i=s.links.indexOf(l);if(i<0)return
 s.links.splice(i,1)
 if(s.routes)delete s.routes[keyOf(l)]
 for(let [a,b] of [[l[0],l[2]],[l[2],l[0]]]){
 let o=find(s,a)
 if(o?.ui?.parent===b)delete o.ui.parent
 }
}
function mount(o,b){
 let [dx,dy]=rotate(sub(pos(o),pos(b)),-b.p.a)
 o.ui={...o.ui,parent:b.i,dx,dy,da:o.p.a-b.p.a}
}
const thermal=k=>[98,100,101,102,103,104].includes(k)
const occupied=(s,o,b)=>s.links.some(([i,,j])=>i===o.i&&j===b.i||j===o.i&&i===b.i)
const aim=(o,P,a=o.p.a)=>{o.p.x=P[0];o.p.y=P[1];o.p.a=a}
const sensor=(s,o,b)=>{
 if(o.k===23&&b.k===22){
 let M=model(b,s),[u,v]=M.inverse(pos(o))
 aim(o,M.local([M.img.a.high[0],clamp(v,M.img.a.high[1],M.img.a.low[1])]),b.p.a)
 }else if(o.k===12&&b.k===18){
 o.p.a=b.p.a
 aim(o,plus(pos(o),sub(model(b,s).anchor('load'),model(o,s).anchor('base'))))
 }else if(o.k===112&&b.k===111)aim(o,pos(b),b.p.a)
 else return false
 return true
}
export function attach(s,o,b,u=0,v=0){
 let electrical=electric(o.k)&&electric(b.k)
 if(!electrical&&occupied(s,o,b))throw Error('Đã có mối gắn này.')
 for(let [a,t,end] of [[o,b,u],[b,o,v]]){
 if(cord(a.k)&&[16,17,18,22,23,27,32,33,36,43,49,81,82].includes(t.k)&&partners(s,a)[end])throw Error('Đầu này đã gắn. Hãy chọn đầu còn lại.')
 if((a.k===23&&t.k===22||a.k===12&&t.k===18||a.k===112&&t.k===111)&&a.ui?.parent)throw Error('Tháo ngàm cũ trước.')
 if(rotor(a.k)&&t.k===36&&network(s)(a).some(p=>p.k===36))throw Error('Đã có trục quay.')
 if(a.k===97&&network(s)(a).some(p=>thermal(p.k)))throw Error('Đã có mẫu đo.')
 }
 connect(s,o,b,u,v)
 for(let [a,t] of [[o,b],[b,o]]){
 if(sensor(s,a,t))mount(a,t)
 if(rotor(a.k)&&t.k===36)aim(a,pos(t))
 if(cord(a.k))a.ui={...a.ui,hooks:1}
 }
 follow(s)
}
export function follow(s){
 for(let o of s.o)if(o.ui?.parent){
 let {parent,dx,dy,da}=o.ui,b=find(s,parent)
 if(b&&Number.isFinite(dx+dy+da)&&occupied(s,o,b))aim(o,plus(pos(b),rotate([dx,dy],b.p.a)),b.p.a+da)
 }
 for(let o of s.o)if(rotor(o.k)){
 let b=network(s)(o,36)[0];if(b)aim(o,pos(b))
 }
}
export function beginMove(s,o,group){
 for(let l of [...s.links]){
 if(![l[0],l[2]].includes(o.i))continue
 let b=find(s,l[0]===o.i?l[2]:l[0]);if(group.includes(b.i))continue
 if(o.ui?.parent===b.i||[97,106].includes(o.k)&&thermal(b.k)||[97,106].includes(b.k)&&thermal(o.k)||rotor(o.k)&&b.k===36||o.k===112&&b.k===111)detach(s,l)
 }
}
export function suggest(s,o,cam,range,old=null,which=null){
 let list=[],P=pos(o),M=model(o,s),{k,p}=o,net=network(s)
 function offer(b,type,at,source,text,opts={}){
 let id=[b.i,type,opts.end,opts.hole].join('-'),d=dist(source,at)*cam.z
 if(d>range*(id===old?.id?1.55:1))return
 let preview={...o,p:{...p}},to=opts.to||plus(P,sub(at,source))
 aim(preview,to,opts.angle??p.a)
 if(type==='rack'||type==='sensor'||type==='core')sensor(s,preview,b)
 list.push({id,d:d-(id===old?.id?range*.4:0),b,type,at,text,preview,...opts})
 }
 for(let b of s.o)if(o!==b){
 let B=model(b,s),q=b.p,t=b.k
 if(moving(k)&&k<81&&track(t)){
 let [x,y]=rotate(sub(P,pos(b)),-q.a)
 if(Math.abs(x)<=q.l/2&&y>=0){
 let at=plus(pos(b),polar(x,q.a))
 offer(b,'plane',at,plus(P,polar(-p.r,q.a+Math.PI/2)),'Đặt lên mặt đỡ',{angle:q.a})
 }}
 if(k===23&&t===22){
 let [x,y]=B.inverse(P)
 offer(b,'rack',B.local([B.img.a.high[0],clamp(y,B.img.a.high[1],B.img.a.low[1])]),P,'Trượt kẹp trên cột')
 }
 if(k===12&&t===18)offer(b,'sensor',B.anchor('load'),M.anchor('base'),'Gắn cảm biến lên xe')
 if(k===112&&t===111)offer(b,'core',pos(b),P,'Lắp lõi vào cuộn')
 if(k===36&&rotor(t)||rotor(k)&&t===36){
 let beam=k===36?b:o,axis=k===36?o:b,g=model(beam,s)
 if(!net(beam,36).length){
 let keys=beam.k===34?Array.from({length:13},(_,i)=>'hole'+i):beam.k===35?['left','middle','right']:['axis']
 keys.forEach((key,hole)=>{
 let H=g.anchor(key)
 offer(b,'pivot',k===36?H:pos(axis),k===36?P:H,'Gắn chốt quay',{hole})
 })
 }}
 if(cord(k)&&[16,17,18,22,23,27,36,43,49].includes(t)||cord(t)&&[16,17,18,22,23,27,36,43,49].includes(k)){
 let spring=cord(k)?o:b,load=spring===o?b:o,shape=spring===o?M:B,[first,last]=partners(s,spring)
 if(first===load||last===load)continue
 for(let end of [0,1]){
 if((end?last:first)||which!==null&&which!==end)continue
 let A=end?shape.end:shape.start,L=pin(load,s,end)
 let arm=spring===o
 offer(b,'hook',arm?L:A,arm?A:L,'Gắn vào móc',{end})
 if(which===null&&arm&&[22,23].includes(t)&&!first&&!last&&end===0){
 offer(b,'hang',L,P,'Treo dọc từ ngàm',{end,angle:-Math.PI/2,to:plus(L,[0,-(o.ui?.span??p.l)*.5])})
 }}
 }
 if(k===24&&[25,26].includes(t)||t===24&&[25,26].includes(k)){
 let rope=k===24?o:b,wheel=k===24?b:o,g=model(rope,s)
 if(!partners(s,rope)[2]){
 let v=sub(g.end,g.start),w=sub(pos(wheel),g.start),f=clamp((v[0]*w[0]+v[1]*w[1])/(v[0]**2+v[1]**2||1),0,1)
 let H=plus(g.start,v.map(a=>a*f)),R=dist(H,pos(wheel)),rim=plus(pos(wheel),polar(wheel.p.r,Math.atan2(H[1]-wheel.p.y,H[0]-wheel.p.x)))
 let d=R<wheel.p.r?H:rim
 offer(b,'pulley',rope===o?d:H,rope===o?H:d,'Vắt dây qua vành',{to:P,rope,wheel})
 }}
 if([97,106].includes(k)&&thermal(t)||[97,106].includes(t)&&thermal(k)){
 let sensor=[97,106].includes(k)?o:b,Y=sensor===o?B:M,[u,v]=Y.inverse(pos(sensor))
 if(u>.12&&u<.88&&v>.11&&v<.89)offer(b,'temp',pos(sensor),pos(sensor),'Đo nhiệt độ mẫu',{to:P})
 }
 if(k===120&&t===119)offer(b,'count',pos(b),P,'Đặt đầu dò vào mẫu')
 if(k===29&&t===16||t===29&&k===16)offer(b,'hold',t===16?B.anchor('top'):pos(b),k===16?M.anchor('top'):P,'Giữ bi tại cực')
 if(k===9&&moving(t)||t===9&&moving(k)){
 let gate=k===9?o:b,body=k===9?b:o
 if(!net(gate).length&&dist(pos(gate),pos(body))<gate.p.l/2)offer(b,'measure',P,P,'Đo khi vật đi qua')
 }
 if(k===10&&moving(t)&&!net(o).length)offer(b,'measure',pos(b),P,'Chọn mục tiêu đo',{to:P})
 }
 return list.sort((a,b)=>a.d-b.d)
}
export function settle(s,o,h){
 const {b,type,preview,end}=h
 if(o.locked)throw Error('Dụng cụ đang khóa.')
 aim(o,pos(preview),preview.p.a)
 if(type==='plane')return
 if(type==='pivot'){
 let a=rotor(o.k)?o:b
 a.ui={...a.ui,hole:h.hole}
 }
 if(type==='hook'||type==='hang'){
 let rope=cord(o.k)?o:b
 let [a,c]=partners(s,rope)
 if(!a&&!c&&type==='hang')rope.p.a=-Math.PI/2
 if(rope===o)attach(s,o,b,end,0)
 else attach(s,b,o,end,0)
 return
 }
 attach(s,o,b)
}
