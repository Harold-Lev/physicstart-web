import {partners,ends,model,sub,rotate,dist,plus,polar} from './geometry.mjs'
import {follow} from './assemble.mjs'
import {moving,clamp} from './scene.mjs'
const {sin,cos,hypot,abs,PI}=Math
export function mechanics(s,h,net){
 follow(s)
 let {g,angle,friction,drag,density}=s.e, bodies=s.o.filter(o=>moving(o.k)),planes=s.o.filter(o=>[6,19,20,21,39].includes(o.k))
 let gx=Math.abs(cos(angle))<1e-14?0:g*cos(angle),gy=g*sin(angle)
 function force(o,x,y){
 if(o?.k===49){
 let a=angle+o.p.a
 o.d._couple=(o.d._couple||0)+y*cos(a)-x*sin(a)
 }
 if(o&&moving(o.k)){o.d._x+=x;o.d._y+=y}}
 for(let o of bodies){
 let {p,d,k}=o,air=drag+.5*density*PI*p.r*p.r*hypot(p.vx,p.vy)*(k===43?.5:0)+net(o,52).reduce((v,a)=>v+a.p.b,0)
 d._free=!(o.fixed||net(o,22,23,36).length||net(o,29).some(a=>a.p.on))
 d._gx=k>=81?0:p.m*gx;d._gy=k>=81?0:p.m*gy
 d._x=p.fx+d._gx-air*p.vx+(d._ex||0);d._y=p.fy+d._gy-air*p.vy+(d._lift||0)+(d._ey||0);d.N=0
 for(let b of net(o,30,47,53)){let a=b.p,F=b.k===47?b.d.F:b.k===53?a.F*sin(2*PI*a.f*s.t+a.phase):a.F;force(o,F*cos(a.a),F*sin(a.a))}
 for(let b of net(o,28))if(!b.s.fired){p.vx=b.p.speed*cos(b.p.a);p.vy=b.p.speed*sin(b.p.a);b.s.fired=true}
 }
 for(let o of [...s.o].sort((a,b)=>Number(a.k===49)-Number(b.k===49))){
 let {p,k,d,s:q}=o
 if([24,31].includes(k)){
 let [a,b,pulley]=partners(s,o)
 if(!a||!b){o.warn='Cần hai đầu nối cơ học';continue}
 let [A,B]=ends(s,o),T=pulley?[pulley.p.x,pulley.p.y]:B
 const dir=(a,b)=>{let x=b[0]-a[0],y=b[1]-a[1],l=hypot(x,y)||1e-9;return [x/l,y/l,l]}
 let [x,y,l]=dir(A,T),[u,v,r]=pulley?dir(B,T):[-x,-y,0]
 d.s=l+r-p.l
 let rate=-(x*(a.p.vx||0)+y*(a.p.vy||0)+u*(b.p.vx||0)+v*(b.p.vy||0))+(x+u)*(pulley?.p.vx||0)+(y+v)*(pulley?.p.vy||0)
 if(k===31){
 let f=p.k*d.s+p.b*rate;force(a,x*f,y*f);force(b,u*f,v*f);d.F=Math.abs(f);d.E=.5*p.k*d.s**2
 }else{
 let mass=a=>a?.d._free?1/a.p.m:0
 let J=mass(a)+mass(b)+mass(pulley)*((x+u)**2+(y+v)**2)
 let proj=(a,x,y)=>mass(a)?mass(a)*(x*a.d._x+y*a.d._y):0
 let acc=proj(pulley,x+u,y+v)-proj(a,x,y)-proj(b,u,v)
 let curvature=(p,q,x,y,L)=>{let du=(p.p.vx||0)-(q.p.vx||0),dv=(p.p.vy||0)-(q.p.vy||0);return (du*y-dv*x)**2/Math.max(L,.001)}
 acc+=curvature(a,pulley||b,x,y,l)+(pulley?curvature(b,pulley,u,v,r):0)
 let f=J?Math.max(0,(acc+rate/h+Math.min(.2*d.s,d.s<0?d.s:Infinity)/h**2)/J):0
 if(!J&&d.s>0)o.warn='Dây ngắn hơn khoảng cách hai neo'
 force(a,x*f,y*f);force(b,u*f,v*f);force(pulley,-(x+u)*f,-(y+v)*f);d.F=f;if(pulley){pulley.d.F=f*hypot(x+u,y+v);pulley.s.travel=(pulley.s.travel||0)+h*(x*((a.p.vx||0)-(pulley.p.vx||0))+y*((a.p.vy||0)-(pulley.p.vy||0)))}
 }}
 if([34,35,37].includes(k)){
 let pivot=net(o,36)[0];if(!pivot){o.warn='Thiếu trục quay';continue}
 p.x=pivot.p.x;p.y=pivot.p.y
 let offset=k===37?0:(.5-model(o,s).origin[0])*model(o,s).w
 let I=p.m*p.l**2/(k===37?8:12)+p.m*offset**2
 d.torque=p.tau-p.b*p.w+net(o,30).reduce((v,f)=>v+f.p.F*p.l*.5*sin(f.p.a-p.a),0)
 if(!o.fixed){p.w+=d.torque/I*h;p.a=(p.a+p.w*h)%(2*PI)}
 d.w=p.w;d.K=.5*I*p.w**2;d.v=p.w*p.l/2
 }
 
 if([49,50,51,54].includes(k)){
 let b=p.b+net(o,52).reduce((v,z)=>v+z.p.b,0),drive=net(o,53).reduce((v,z)=>v+z.p.F*sin(2*PI*z.p.f*s.t+z.p.phase),0)
 if(k===49){
 let acc=-g/p.l*sin(p.a)-b*p.w/p.m+(drive+(d._couple||0))/(p.m*p.l)
 if(!o.fixed){p.w+=acc*h;p.a=(p.a+p.w*h)%(2*PI)}
 d.s=p.a*p.l;d.v=p.w*p.l;d.ax=acc*p.l;d.E=p.m*(d.v**2/2+g*p.l*(1-cos(p.a)))
 d.x=p.x+p.l*cos(angle+p.a);d.y=p.y+p.l*sin(angle+p.a)
 }else{
 if(q.z===undefined){q.z=p.amp*cos(p.phase);q.v=-p.amp*sin(p.phase)*Math.sqrt(p.k/p.m)}
 for(let a of net(o,50,51,54))if(a.k===54||k===54)drive+=.25*(a.k===54?a.p.k:p.k)*((a.s.z??a.p.amp*cos(a.p.phase))-q.z)
 let acc=(drive-p.k*q.z-b*q.v)/p.m
 if(!o.fixed){q.v+=acc*h;q.z+=q.v*h}
 d.s=q.z;d.v=q.v;d.ax=acc;d.x=p.x+(k===51?0:q.z);d.y=p.y+(k===51?q.z:0);d.E=.5*(p.m*q.v**2+p.k*q.z**2)
 }}
 }
 for(let o of s.o)if(o.k===38){
 let x=0,y=0
 for(let a of net(o,30,31,24)){
 let f=a.k===30?a.p.F:a.d.F||0,angle=a.k===30?a.p.a:Math.atan2(a.p.y-o.p.y,a.p.x-o.p.x)
 x+=f*cos(angle);y+=f*sin(angle)}
 o.d.F=hypot(x,y);o.d.a=Math.atan2(y,x)
 }
 for(let o of bodies){
 let {p,d}=o
 if(!d._free){p.vx=p.vy=0;d._x=d._y=0}
 else{
 for(let b of planes){
 let t=b.p,c=cos(t.a),a=sin(t.a),x=p.x-t.x,y=p.y-t.y,dist=y*c-x*a-p.r,vn=p.vy*c-p.vx*a
 if(abs(x*c+y*a)>(t.l||1)/2||dist< -2*p.r||dist+Math.min(0,vn*h)>1e-5)continue
 let N=Math.max(0,a*d._x-c*d._y),vt=c*p.vx+a*p.vy,mu=b.k===39||b.ui?.low ? .002 : friction
 let fr=clamp(-vt*p.m/h-c*d._x-a*d._y,-N*mu,N*mu)
 force(o,fr*c-N*a,fr*a+N*c);d.N+=N;b.d.N=(b.d.N||0)+N
 let kick=vn<0?-vn*(1+(vn<-.15?p.e:0)):0
 p.vx-=kick*a;p.vy+=kick*c;p.x+=a*dist;p.y-=c*dist
 }}
 if(o.ui?.guide===1){p.y=o.ui.ref;p.vy=0;d._y=0}
 if(o.ui?.guide===2){p.x=o.ui.ref;p.vx=0;d._x=0}
 let ax=d._x/p.m,ay=d._y/p.m
 p.x+=(p.vx+.5*h*ax)*h;p.y+=(p.vy+.5*h*ay)*h;p.vx+=ax*h;p.vy+=ay*h
 if(o.k===18)o.s.roll=((o.s.roll||0)+h*(p.vx*cos(p.a)+p.vy*sin(p.a))/(.63*p.r))%(2*PI)
 Object.assign(d,{ax,ay,F:hypot(d._x,d._y),P:d._x*p.vx+d._y*p.vy})
 }
 for(let i=0;i<bodies.length;i++)for(let b of bodies.slice(i+1)){
 let a=bodies[i];if(a.k>=81||b.k>=81)continue
 let p=a.p,q=b.p,x=q.x-p.x,y=q.y-p.y,l=hypot(x,y),z=p.r+q.r-l,ma=a.d._free?1/p.m:0,mb=b.d._free?1/q.m:0
 if(z<0||!(ma+mb))continue
 if(!l){a.warn='Hai tâm trùng nhau';continue}
 x/=l;y/=l;let e=[a.k,b.k].includes(33)?0:[a.k,b.k].includes(32)?1:Math.min(p.e,q.e),j=Math.max(0,(1+e)*((p.vx-q.vx)*x+(p.vy-q.vy)*y)/(ma+mb))
 if(([a.k,b.k].includes(33)||a.ui?.sticky||b.ui?.sticky)&&ma&&mb){
 if(!b.ui?.weld&&!a.ui?.weld)b.ui={...b.ui,weld:a.i,wx:x*(p.r+q.r),wy:y*(p.r+q.r)}
 let vx=(p.m*p.vx+q.m*q.vx)/(p.m+q.m),vy=(p.m*p.vy+q.m*q.vy)/(p.m+q.m)
 p.vx=q.vx=vx;p.vy=q.vy=vy;j=0
 }
 for(let [t,m] of [[p,-ma],[q,mb]]){t.x+=m*x*z/(ma+mb);t.y+=m*y*z/(ma+mb);t.vx+=m*j*x;t.vy+=m*j*y}
 }
 // A sticky impact maintains a centre separation, even after the contact impulse.
 for(let o of bodies)if(o.ui?.weld){
 let a=bodies.find(t=>t.i===o.ui.weld)
 if(!a||!Number.isFinite(o.ui.wx+o.ui.wy)){delete o.ui.weld;continue}
 let p=a.p,q=o.p,f=!o.d._free?1:!a.d._free?0:q.m/(q.m+p.m)
 for(let k of ['x','y']){
 let dx=o.ui['w'+k],v='v'+k
 p[k]+=f*(q[k]-dx-p[k]);q[k]=p[k]+dx
 p[v]=q[v]=p[v]+f*(q[v]-p[v])
 }}
 follow(s)
 for(let {p,d} of bodies){
 Object.assign(d,{x:p.x,y:p.y,vx:p.vx,vy:p.vy,v:hypot(p.vx,p.vy),K:p.m*(p.vx**2+p.vy**2)/2})
 d.E=d.K-p.x*d._gx-p.y*d._gy
 }
}
