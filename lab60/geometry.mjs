import art from './art.mjs'
import {catalog as C,electric} from './catalog.mjs'
const {cos,sin,hypot,atan2,PI}=Math
export const aliases={2:1,11:10,15:68,20:21,26:25,32:17,33:17,39:19,40:68,42:41,43:16,50:31,51:31,54:49,55:8,56:10,59:53,82:81,87:85,110:107}
export const main=Object.keys(art).filter(k=>/^\d+$/.test(k)).map(Number)
export const code=k=>String(k).padStart(3,'0')
export const title=k=>art[k]?.name||C[k].name
export const sockets={85:['positive','negative'],86:['positive','negative'],87:['left','right'],88:['left','right'],89:['a','b'],90:['left','wiper','right'],91:['b','a'],92:['positive','negative'],93:['positive','negative'],94:['redTip','blackTip'],95:['a','b'],96:['a','b'],99:['a','b'],111:['left','right'],113:['top','bottom'],114:['positive','negative'],116:['outputB','outputA'],117:['a','b'],118:['primaryA','primaryB','secondaryA','secondaryB']}
export const rotor=k=>[34,35,37].includes(k)
export const track=k=>[6,19,20,21,39].includes(k)
export const cord=k=>[24,31].includes(k)
export const physical=o=>!!o.p.r||!!o.p.l||[5,9,22,23,36,41,44,62,63,83,97,107,108].includes(o.k)||!!o.ui?.parent
export const pos=o=>[o.p.x,o.p.y], sub=(a,b)=>[a[0]-b[0],a[1]-b[1]],plus=(a,b)=>[a[0]+b[0],a[1]+b[1]]
export const rotate=([x,y],a)=>[x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)]
export const dist=(a,b)=>hypot(...sub(a,b)), polar=(r,a)=>[r*cos(a),r*sin(a)]
export function camera([x,y,z],W,H){
 return {z,W,H,to:([u,v])=>[W/2+(u-x)*z,H/2+(y-v)*z],from:([u,v])=>[x+(u-W/2)/z,y-(v-H/2)/z]}
}
export const probes={80:['dome','sensor','leadA','leadB'],106:['tip','probe','cableB','cableA'],115:['hall','probe','leadA','leadB'],120:['tip','probe','cableEnd','jack']}
const origins={5:'pivot',6:'tray',7:'hang',9:'measure',10:'axis',12:'sensor',13:'gauge',19:null,23:'rod',25:'axis',26:'axis',28:'breech',29:'pole',30:'center',34:'fulcrum',35:'middle',36:'shaft',37:'axis',38:'center',44:'membrane',49:'pivot',53:'clamp',61:'source',65:'axis',66:'mic',69:'output',70:'output',71:'center',72:'vertex',73:'center',74:'center',77:'center',78:'center',79:'center',80:'dome',84:'terminal',97:'bulb',106:'tip',108:'gap',111:'center',115:'hall',120:'tip'}
export function model(o,s){
 let {k,p,ui={}}=o,n=aliases[k]||k
 let v=({26:'moving',82:'test',101:['','copper','iron'][ui.material],72:ui.convex?'convex':'',61:s?.o.some(t=>t.k===60&&Math.max(Math.abs(p.x-t.p.x),Math.abs(p.y-t.p.y))<t.p.l/2)?'top':'',77:'side',78:'side'})[k]||''
 if([20,39].includes(k)||k===21&&Math.abs(p.a)<.001)n=19
 if([50,51,54].includes(k))n=27
 if(k===87)n=24
 let img=art[n+v]||art[n],{a,w:W,h:H}=img
 let size=({7:1.65,8:1,10:1,12:.48,22:3.8,23:1.05,30:1.2,36:.62,44:1.8,61:v?.38:1.2,68:2,80:1.5,85:1.55,86:2,89:1.5,91:1.25,94:2,97:1.7,107:2,108:1.95,111:2.1,112:2.2,115:2.4,118:1.85})[n]||1.4
 let w=size*W/Math.max(W,H),h=size*H/Math.max(W,H),[x,y]=pos(o),angle=p.a,origin=a[origins[n]]||[.5,.5]
 let start,end
 const scale=f=>{w*=f;h*=f}
 const span=(l,r,axis='x')=>{
 let A=a[l],B=a[r];if(!A||!B)return
 let len=dist([A[0]*w,A[1]*h],[B[0]*w,B[1]*h])
 scale(p.l/len);origin=[(A[0]+B[0])/2,(A[1]+B[1])/2]
 if(axis==='x')angle+=atan2((B[1]-A[1])*h,(B[0]-A[0])*w)
 }
 if(n===1){
 span('zero','end');h=.21
 if(ui.tape&&s){
 let pts=s.links.filter(([i,,j])=>i===o.i||j===o.i).map(([i,,j])=>pos(s.o.find(t=>t.i===(i===o.i?j:i))))
 if(pts.length===2){
 let [A,B]=pts
 angle=atan2(...sub(B,A).reverse());w=Math.max(.025,dist(A,B))/(a.end[0]-a.zero[0])
 ;[x,y]=plus(A,B).map(v=>v*.5)
 }}
 }
 if(n===6)span('trayL','trayR')
 if(n===9)scale(p.l/h)
 if([16,17,18,27,81].includes(n)&&p.r)scale(2*p.r/(h*(n===18?.86:.88)))
 if(n===19){span('start','end');h=.36}
 if(n===21)span('surfaceLow','surfaceHigh')
 if(n===25)scale(p.r*2/(w*(a.right[0]-a.left[0])))
 if(n===28)angle=0
 if(n===34){scale(p.l/(w*.883));origin=a['hole'+(ui.hole??6)]}
 if(n===35){scale(p.l/(w*.89));origin=a[['left','middle','right'][ui.hole??1]]}
 if(n===37)scale(p.l/(w*.88))
 if(k===41){w=p.l/(a.rimR[0]-a.rimL[0]);h=Math.max(w*H/W,(p.h+.12)/(a.floorL[1]-a.rimL[1]));origin=[.5,a.floorL[1]]}
 if(n===49){angle=p.a+(s?.e.angle??-PI/2)+PI/2;h=p.l/(a.mass[1]-a.pivot[1]);w=.52}
 if([50,51,54].includes(k)){w=.36;h=.5;x=o.d.x??x;y=o.d.y??y}
 if(n===57){span('driver','clamp');h=.44}
 if(n===58){span('left','right');h=.34}
 if(n===60)scale(p.l/(w*(a.br[0]-a.tl[0])))
 if([62,63].includes(n)){w=p.l/.89;h=.28;angle+=PI/2}
 if(n===67){scale(p.l/(w*(a.closed[0]-a.open[0])));origin=[(a.open[0]+a.closed[0])/2,a.open[1]]}
 if(n===71)span('start','end','y')
 if([72,73,74,78,113].includes(n))scale(p.l/(h*(a.bottom[1]-a.top[1])))
 if(n===75){angle-=PI/2;w=p.l/(a.right[0]-a.left[0]);h=.865*p.l/(a.left[1]-a.apex[1]);origin=[.5,a.apex[1]+(a.left[1]-a.apex[1])*2/3]}
 if(n===76){w=.4*p.l/.88;h=p.l/.88}
 if(n===77){h=p.l/.88;w=h*W/H}
 if(n===79)scale(p.l/(h*(a.br[1]-a.tl[1])))
 if(n===83){w=p.l/(a.faceR[0]-a.faceL[0]);h=p.l/.88}
 if(n===107&&p.M>=0)angle+=PI
 if(n===112&&ui.parent){w=2.22;h=.31}
 if([24,31,48,52].includes(n)){
 let len=ui.span??p.l??1.5
 if(k===87)len=.48
 let A=plus([x,y],polar(-len/2,angle)),B=plus([x,y],polar(len/2,angle))
 if(cord(k)&&s){
 let [a0,a1]=ends(s,o)
 if(a0)A=a0
 if(a1)B=a1
 if(a0&&!a1)B=plus(A,polar(len,angle))
 if(a1&&!a0)A=plus(B,polar(-len,angle))
 }
 start=A;end=B;x=(A[0]+B[0])/2;y=(A[1]+B[1])/2
 angle=atan2(B[1]-A[1],B[0]-A[0]);w=Math.max(.025,dist(A,B))/(a.right[0]-a.left[0]);h=n===31?.31:n===24?.19:.43
 }
 if(!physical(o)&&![24,31,48,52].includes(n))scale(ui.zoom||1)
 if(ui.scale62){if([1,31,24,19,57].includes(n))h*=ui.scale62;else if(!o.p.r)scale(ui.scale62)}
 let probe=[ui.probeX||0,ui.probeY||0]
 if(probes[k]){[x,y]=sub([x,y],rotate(probe,angle))}
 const local=([u,v])=>plus([x,y],rotate([(u-origin[0])*w,(origin[1]-v)*h],angle))
 const inverse=P=>{let [u,v]=rotate(sub(P,[x,y]),-angle);return [u/w+origin[0],origin[1]-v/h]}
 const anchor=key=>{
 let point=local(a[key]||[.5,.5])
 if(probes[k]&&[probes[k][0],probes[k][2],k===115?'tip':'',k===120?'window':''].includes(key))return plus(point,rotate(probe,angle))
 if(k===94){let color=key.startsWith('red')?'red':'black';if(/Tip|Cable/.test(key))return plus(point,rotate([ui[color+'X']||0,ui[color+'Y']||0],angle))}
 return point
 }
 if(p.l!=null&&!start){
 let dir=angle+([71,72,73,74,77,78,79,80,113].includes(n)?PI/2:0)
 start=plus([x,y],polar(-p.l/2,dir));end=plus([x,y],polar(p.l/2,dir))
 if(n===49){start=[x,y];end=anchor('mass')}
 if(n===21){start=anchor('surfaceLow');end=anchor('surfaceHigh')}
 if(n===1){start=anchor('zero');end=anchor('end')}
 }
 return {img,n,w,h,x,y,origin,angle,local,inverse,anchor,start,end}
}
export function port(o,u,s){
 let m=model(o,s)
 return m.anchor(sockets[o.k]?.[u])
}
export function pin(t,s,side=0){
 if(t.k===49)return model(t,s).anchor('mass')
 if([22,23,27,18,17,16,7].includes(t.k)){
 let m=model(t,s),key=({22:'high',23:'lower',27:'hook',18:side?'leftHook':'rightHook',17:side?'left':'right',16:'top',7:'hook'})[t.k]
 return m.anchor(key)
 }
 return pos(t)
}
export function partners(s,o){
 let arr=[],pulley
 for(let [i,u,j,v] of s.links){
 if(i!==o.i&&j!==o.i)continue
 let b=s.o.find(t=>t.i===(i===o.i?j:i))
 if(!b)continue
 if([25,26].includes(b.k)){pulley=b;continue}
 if(![16,17,18,22,23,27,32,33,36,43,49,81,82].includes(b.k))continue
 let key=i===o.i?u:v
 arr[arr[key]?1-key:key]=b
 }
 return [arr[0],arr[1],pulley]
}
export function ends(s,o){
 return partners(s,o).slice(0,2).map((t,i)=>t&&(o.ui?.hooks?pin(t,s,i):pos(t)))
}
export const keyOf=l=>l.join('.')
export function wirePoints(s,l){
 let [i,u,j,v]=l,A=port(s.o.find(o=>o.i===i),u,s),B=port(s.o.find(o=>o.i===j),v,s)
 let mid=plus(A,B).map(x=>x/2)
 // Spread leads on opposite sides, including configurations with level terminals.
 let delta=sub(B,A),r=dist(A,B)||1,side=(u%2?1:-1)*(delta[0]<0?-1:1)
 return [A,s.routes?.[keyOf(l)]||plus(mid,rotate(delta,PI/2).map(x=>side*x*Math.min(.26,.85/r))),B]
}
export function distanceTo(p,a,b){
 let [x,y]=sub(b,a),t=Math.max(0,Math.min(1,((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y||1)))
 return dist(p,[a[0]+t*x,a[1]+t*y])
}
