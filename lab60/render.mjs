import {catalog as C,electric,moving} from './catalog.mjs'
import {find,network} from './scene.mjs'
import {trace} from './light.mjs'
import {magnetic} from './field.mjs'
import {electro} from './electric.mjs'
import {probes,camera,model,wirePoints,port,pos,plus,sub,polar,physical,dist,keyOf,cord,partners} from './geometry.mjs'
import {sprite,wrapRope,stroke,circle} from './sprites.mjs'
const {hypot,cos,sin,atan2,PI}=Math
export function handles(o,s,cam,touch=false){
 let m=model(o,s),to=(u,v)=>cam.to(m.local([u,v]))
 let [x,y]=to(.5,.5),a=m.angle,r=touch?32:19
 let pt=(u,v)=>[x+u*cos(a)+v*sin(a),y-u*sin(a)+v*cos(a)]
 let set={rotate:pt(0,-Math.max(touch?54:33,m.h*cam.z/2+r)),zoom:pt(Math.max(touch?40:26,m.w*cam.z*.5+r*.6),Math.max(touch?40:26,m.h*cam.z*.5+r*.6))}
 if(m.start&&m.end&&![3,4,9,60,75,76].includes(o.k)){
 let A=cam.to(m.start),B=cam.to(m.end),len=dist(A,B)||1,extra=Math.max(0,((touch?64:34)-len)/2)
 set.start=plus(A,sub(A,B).map(x=>x*extra/len));set.end=plus(B,sub(B,A).map(x=>x*extra/len))
 }
 if(o.k===63)set.slit=cam.to(plus(pos(o),polar(o.p.gap/2,m.angle)))
 if(probes[o.k])set.probe=cam.to(m.anchor(probes[o.k][0]))
 if(o.k===94)for(let c of ['red','black']){
 let A=m.anchor(c+'Tip'),B=m.anchor(c+'Cable')
 set[c]=cam.to(plus(A,sub(B,A).map(v=>v*.57)))
 }
 if(touch)for(let k of Object.keys(set)){
 let p=set[k]
 for(let j of Object.keys(set))if(k!==j&&dist(p,set[j])<44&&['rotate','zoom'].includes(k))p[0]+=k==='rotate'?-46:46
 }
 return set
}
export function paint(canvas,s,view,sel,flags,trails,low,ui={},clean=false){
 let W=canvas.clientWidth,H=canvas.clientHeight,ratio=Math.min(devicePixelRatio,3)
 if(!W||!H)return
 if(canvas.width!==Math.round(W*ratio)||canvas.height!==Math.round(H*ratio)){canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio)}
 const g=canvas.getContext('2d'),cam=camera(view,W,H),{to,from,z}=cam,net=network(s),on=i=>flags.includes(i)
 const dark=document.documentElement.dataset.theme==='dark',fg=dark?'#dfedea':'#263954',teal=dark?'#53dec8':'#007b70'
 g.setTransform(ratio,0,0,ratio,0,0);g.lineJoin=g.lineCap='round'
 g.fillStyle=dark?'#333c43':'#f8f4e9';g.fillRect(0,0,W,H)
 g.strokeStyle=dark?'#ffffff1a':'#aa845738';g.lineWidth=3;g.strokeRect(1,1,W-2,H-2)
 const line=(a,b,c,w)=>stroke(g,[a,b],c,w)
 const arrow=(x,y,a,b,c)=>{let t=atan2(b,a);if(hypot(a,b)<1)return;let q=[x+a,y+b];line([x,y],q,c);for(let i of [-.5,.5])line(q,plus(q,polar(-6,t+i)),c)}
 for(let n of [10,11,0])if(n?on(n):on(1)||s.o.some(o=>o.k===110)){
 let gap=n?(low?58:37):17
 for(let x=13;x<W;x+=gap)for(let y=13;y<H;y+=gap){
 let P=n?[x,y]:[x+12*sin(x*y*9),y+12*cos(x*y*11)]
 let [a,b]=(n===10?electro:magnetic)(s,...from(P)),r=hypot(a,b)
 if(!r)continue
 if(n)arrow(...P,13*a/r,-13*b/r,n===10?'#e47471':'#41aba6')
 else if(r>1e-7){
 let intensity=Math.min(1,(r/1e-4)**.32)
 g.globalAlpha=intensity
 line(P,plus(P,[7*a/r,-7*b/r]),fg+'ad',1.4)
 g.globalAlpha=1
 }
 }}
 let order=s.o.slice().sort((a,b)=>Number([41,60,98,100].includes(b.k))-Number([41,60,98,100].includes(a.k)))
 for(let o of order){
 let {k,i,p,d}=o,[x,y]=to(pos(o))
 if(on(14)&&d.T)circle(g,[x,y],.45*z,d.T>300?'#f5694133':'#41a9ff33')
 sprite(g,o,s,cam,false,trails,ui.practice)
 if(moving(k)||d.x!==undefined&&k>=49&&k<=54){
 let tr=trails[i]||(trails[i]=[]),rx=d.x??p.x,ry=d.y??p.y
 if(!tr.length||s.t-tr[tr.length-1][2]>.025)tr.push([rx,ry,s.t])
 if(tr.length>150)tr.shift()
 if(on(7))stroke(g,tr.map(to),'#269b97aa',1.6)
 if(on(8))tr.forEach((v,j)=>{if(j%10===0)circle(g,to(v),3,'#438daa55')})
 if(on(3))arrow(x,y,p.vx*15,-p.vy*15,'#368fda')
 if(on(4))arrow(x,y,d.ax*7,-d.ay*7,'#f0a023')
 if(on(5))arrow(x,y,d._x*6,-d._y*6,'#ef6957')
 if(on(6)&&d._gx!=null){arrow(x,y,d._gx*6,-d._gy*6,'#9370db');arrow(x,y,(d._x-d._gx)*6,-(d._y-d._gy)*6,teal)}
 if(on(9)){line([x-6,y],[x+6,y],fg);line([x,y-6],[x,y+6],fg)}
 if(on(15)&&Number.isFinite(d.E))circle(g,[x,y],Math.min(38,Math.sqrt(Math.abs(d.E))*2),'transparent',teal,2)
 }
 if(k===38&&d.F)arrow(x,y,d.F*6*cos(d.a),-d.F*6*sin(d.a),fg)
 }
 if(s.o.some(o=>o.k===69||o.k===70))for(let [x,y,u,v,w,power] of trace(s))line(to([x,y]),to([u,v]),'hsl('+Math.max(0,Math.min(275,260-(w*1e9-400)*1.15))+',85%,44%)',power>.2?2:1)
 let counts={}
 for(let l of s.links){
 let [i,u,j,v]=l,A=find(s,i),B=find(s,j)
 if(!electric(A.k)||!electric(B.k)||ui.hide===l)continue
 let pts=wirePoints(s,l).map(to),selected=ui.wire===l&&!clean
 for(let k of [i+'.'+u,j+'.'+v])counts[k]=(counts[k]||0)+1
 let red=[85,86,92,93,94,116].includes(A.k)?!u:[85,86,92,93,94,116].includes(B.k)?!v:i%2
 stroke(g,pts,dark?'#10161e':'#fff',5.8);stroke(g,pts,selected?teal:red?'#d24337':dark?'#80b3cf':'#274866',3.3)
 let I=(u%2?1:-1)*(A.d.I||0)
 if(Math.abs(I)>1e-10)for(let n=0;n<2;n++){
 let [x,y]=pts[n],[a,b]=sub(pts[n+1],pts[n]),r=hypot(a,b)||1
 if(on(12)&&r>25)arrow(x+a/2,y+b/2,12*Math.sign(I)*a/r,12*Math.sign(I)*b/r,fg)
 if(on(13))for(let f=0;f<3;f++){let t=((f/3-s.t*Math.sign(I))%1+1)%1;circle(g,[x+t*a,y+t*b],2.6,'#53c6ff')}
 }
 if(selected)for(let q of pts)circle(g,q,6,'white',teal,2)
 }
 for(let o of s.o.filter(o=>electric(o.k)))for(let u=0;u<C[o.k].ports;u++){
 let P=to(port(o,u,s)),n=counts[o.i+'.'+u]
 if(n)circle(g,P,n>1?5:3,fg,'white')
 if(!clean&&(ui.from||sel.includes(o.i)))circle(g,P,6,'#ffffff33',ui.target?.o===o&&ui.target.u===u?'#ffa023':teal,2)
 }
 if(clean)return
 for(let i of sel){
 let o=find(s,i);if(!o)continue
 let m=model(o,s)
 stroke(g,[[0,0],[1,0],[1,1],[0,1],[0,0]].map(t=>to(m.local(t))),teal+'bc',1.25)
 if(o.locked||i!==sel[0])continue
 let hs=handles(o,s,cam,ui.touch)
 line(to(m.local([.5,0])),hs.rotate,teal,1)
 for(let [k,p] of Object.entries(hs)){
 circle(g,p,ui.touch?10:8,'#fdfefd',teal,1.6)
 if(k==='zoom'){line(plus(p,[-4,4]),plus(p,[4,-4]),teal);stroke(g,[plus(p,[-2,-4]),plus(p,[4,-4]),plus(p,[4,2])],teal)}else if(k==='rotate'){g.textAlign='center';g.textBaseline='middle';g.fillStyle='#086254';g.font='bold 14px Arial';g.fillText(k==='rotate'?'↻':'↗',...p)}
 else circle(g,p,3,'#e19425')
 }
 }
 if(ui.from){
 let P=to(port(ui.from.o,ui.from.u,s)),Q=ui.target?to(port(ui.target.o,ui.target.u,s)):ui.pointer||P
 stroke(g,[P,Q],teal,3);circle(g,Q,8,'#ffcb4880',teal,2)
 }
 if(ui.hint){let h=ui.hint;circle(g,to(h.at),11,'#39cc9250',teal,2)
 if(h.wheel)wrapRope(g,h.rope,h.wheel,s,cam,true);if(h.preview){g.save();g.globalAlpha=.42;sprite(g,h.preview,s,cam,true);g.restore()}}
}
