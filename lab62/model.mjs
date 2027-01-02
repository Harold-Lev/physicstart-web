import {empty,copy,clock,find,clamp} from '../lab60/scene.mjs'
import {ends,model} from '../lab60/geometry.mjs'
import {mechanics} from '../lab60/mechanics.mjs'
import {liquid} from '../lab60/liquid.mjs'
import {meters} from '../lab60/meters.mjs'
import {electricity} from '../lab60/electric.mjs'
import {waves,sample} from '../lab60/waves.mjs'
import {light} from '../lab60/light.mjs'
import {thermal} from '../lab60/thermal.mjs'
import {field,magnetic,magneticForce} from '../lab60/field.mjs'
import {particle} from '../lab60/particle.mjs'
export const solvers=[field,electricity,magneticForce,liquid,mechanics,waves,light,thermal,particle,meters]
const {PI,cos,sin,hypot,abs,sqrt}=Math
export function setup(d,values={},seed=1234567){
 const s=copy(d.scene),id=d.model,o=s.o.map(a=>a.p),p={}
 for(let r of d.params)p[r.key]=values[r.key]??r.values?.[0]??find(s,+r.key.split('.')[0]).p[r.key.split('.')[1]]
 const a={d,s,id,p,t:0,series:[],dots:[],seed}
 if(id==='custom')for(let [k,v] of Object.entries(p)){let [i,key]=k.split('.');find(s,+i).p[key]=v}
 if(id==='10-01')o[3].m=p.mass/1000
 // configure
 if(id==='10-02')o[1].vx=p.speed
 if(id==='10-03'){o[0].y=p.height+o[0].r;o[2].y=p.height+2*o[0].r}
 if(id==='10-04'){o[1].vx=p.speed;a.events=[]}
 if(id==='10-05'){o[0].m=p.mass;o[1].m=p.other;for(let i of [0,1]){o[i].e=1-p.soft;s.o[i].ui.sticky=p.soft}}
 if(id==='11-01')o[0].U=p.volts
 if(id==='11-02'){o[0].l=p.length;o[0].m=p.mass/1000}
 if(id==='11-03'){o[0].wave=p.wave*1e-9;o[1].gap=p.gap*.001;o[2].x=p.distance;o[3].l=p.distance;o[3].x=p.distance/2}
 if(id==='11-04')o[0].f=p.freq
 if(id==='11-05'){o[1].x=-p.sep/200;o[2].x=p.sep/200;o[2].phase=p.phase*PI/180}
 if(id==='12-01')s.o[0].s.V=p.vol*.001
 if(id==='12-02'){o[2].T=p.temp;s.o[0].s.V=o[0].V*p.temp/300;s.o[0].s.T=p.temp}
 if(id==='12-03'){
 s.o[0].k=p.u?108:107;o[0].M=500*(p.u?1:-1)*p.sign
 ;[o[1].x,o[1].y]=[[-1.65,0],[0,1.45],[1.65,0]][p.point]
 if(p.count===2){let b=copy(s.o[0]);b.i=s.next++;b.k=107;b.p.x=3.25;b.p.M=500;s.o.push(b)}
 a.extent=[[-2.2,-1.1],[2.2,2]]}
 if(id==='12-04'){o[0].M*=(p.sign);a.peak=0}
 if(id==='12-05'){s.seed=seed;o[0].amount=p.amount;o[1].eff=p.eff/100;a.series=[[0,p.amount,p.amount]];a.previous=[p.amount,0];a.aux=[0,0]}

 a.begin=copy(s)
 return a
}
export function tick(a,h=a.s.e.dt){
 const {s,p,id,d}=a,O=s.o,o=O.map(b=>b.p),t=a.t+h
 if(id==='10-01'&&!a.t){
   // A static experiment. Solve vertical force balance, then let the normal mechanics engine act.
   const [A,B]=ends(s,O[2])
   o[3].y+=A[1]-B[1]-o[2].l-o[3].m*s.e.g/o[2].k
 }
 // advance
 if(id==='10-03')o[2].on=0
 if(id==='12-04'){
 const u=t*p.speed
 let end=a.manual?a.dragX:-3+clamp(u,0,1.9)-clamp(u-2.5,0,1.9)
 if(!a.t)O[1].s.flux=magnetic(s,0,0)[0]*o[1].A
 o[0].x+=clamp(end-o[0].x,-p.speed*h,p.speed*h)
 }

 clock(s,h,solvers)
 a.t=t
 // events
 if(id==='10-02'&&O[2].d.duration)a.done=true
 if(id==='10-03'||id==='10-04'){
 const drop=id==='10-03'
 for(let i=0;i<(drop?1:2);i++){
 let b=o[i],height=b.y-b.r
 if(height<=1e-8){
 const dt=2*height/(b.vy-sqrt(b.vy*b.vy+2*s.e.g*height))
 b.y=b.r;b.x-=b.vx*dt
 if(drop){O[4].s.t=O[4].d.read=t-dt;O[4].p.on=0}
 else a.events[i]=t-dt
 b.vx=b.vy=0;a.done=true
 }}
 if(!drop&&Math.floor((t+1e-9)*10)>a.dots.length)a.dots.push(o.slice(0,2).map(v=>[v.x,v.y]))
 }
 if(id==='10-05'&&o[1].vx>0&&t>.86)a.done=true
 if(id==='11-02'&&O[1].s.period){O[1].d.read=10*O[1].s.period;a.done=true}
 if(id==='11-05')O[3].d.read=sample(s,0,0)
 if(id==='12-04'){
 const I=O[2].d.I;a.peak=Math.max(a.peak,abs(I))
 if(!a.series.length||t-a.series[a.series.length-1][0]>.02)a.series.push([t,O[1].d.flux*1e6,I*1e3])
 if(!a.manual&&t*p.speed>4.7)a.done=true
 }
 if(id==='12-05'){
 const N=O[0].d.left,C=O[1].d.count
 if(t+1e-8>=a.series.length)a.series.push([Math.round(t),N,O[0].d.expected])
 if(Math.abs(t/10-Math.round(t/10))<1e-7){a.aux=[a.previous[0]-N,C-a.previous[1]];a.previous=[N,C]}
 else a.aux=[a.previous[0]-N,C-a.previous[1]]
 }
 if(t>=d.duration-1e-8)a.done=true
 return a
}
export function readout(a){
 const {s,p,id,d}=a,O=s.o,o=O.map(b=>b.p),z=O.map(b=>b.d)
 let values,result,work
 if(id==='10-01'){
 let L=o[2].l
 values=[p.mass,100*(L+z[2].s),100*L,o[3].m*s.e.g];result=o[2].k
 }
 // readout
 if(id==='10-02'){values=[O[1].ui.flag,z[2].duration];result=p.speed}
 if(id==='10-03'){values=[p.height,a.done?z[4].read:undefined];result=s.e.g}
 if(id==='10-04'){values=[a.events[0],a.events[1],o[1].x];result=abs(a.events[0]-a.events[1])<.001?0:a.events[0]<a.events[1]?1:2}
 if(id==='10-05'){
 let u=o[0].vx,v=o[1].vx
 values=[p.mass,p.other,u,v,p.mass*u+p.other*v,8*p.mass]
 if(v>0)result=(p.mass*u*u+p.other*v*v)/2
 }
 if(id==='11-01'){values=[abs(z[2].I),abs(z[3].U)];result=o[1].R}
 if(id==='11-02'){values=[p.length,p.mass,O[1].s.period*10];result=O[1].s.period}
 if(id==='11-03'){result=z[2].spacing*1000;values=[p.wave,p.gap,p.distance,result*5]}
 if(id==='11-04'){result=z[0].lambda;let n=Math.round(o[0].l*2/result);values=[p.freq,result/2,n,n+1]}
 if(id==='11-05'){
 let r=o[2].x,amp=a.t>=r/o[2].c?abs(2*o[2].amp*cos(o[2].phase/2)/sqrt(1+r)):undefined
 values=[p.phase,p.sep,z[3].read*1000,amp<1e-10?0:amp*1000];result=amp>1e-9?0:1}
 if(id==='12-01'||id==='12-02'){
 let T=z[0].T,V=z[0].V*1000,P=z[0].p/1000
 values=id==='12-01'?[V,P,T]:[T,V,P];result=id==='12-01'?P*V:V/T}
 if(id==='12-03'){
 const B=z[1].B,angle=z[1].a
 values=[o[1].x,o[1].y,B*1e6,B<1e-10?0:angle*180/PI]
 result=B<1e-10?4:(Math.round(2*angle/PI)+4)%4}
 if(id==='12-04'){values=[a.t,z[1].flux*1e6,z[2].I*1000,a.peak*1e3];result=0}
 if(id==='12-05'){values=[a.t,p.amount,z[0].left,...a.aux];result=o[0].half}

 if(id==='custom'){
 values=d.refs.map(r=>{if(r==='time')return a.t
 let [i,k]=r.split('.');return i==='read'?find(s,+k).d.read:find(s,+i).p[k]})
 result=calculate(d,values)
 }
 return {values,result,work}
}
export function calculate(d,v){
 const [x,y,z,w]=v
 if(d.kind==='comment')return 0
 if(d.kind==='choice')return d.value??0
 return ({'10-01':()=>w/((y-z)/100),
 // formulas
 '10-02':()=>x/y,'10-03':()=>2*x/y**2,'10-05':()=>.5*(x*z*z+y*w*w),'11-01':()=>y/(x-y/1e8),
 '11-02':()=>z/10,'11-03':()=>w/5,'11-04':()=>2*y,'12-01':()=>x*y,'12-02':()=>y/x,'12-05':()=>x*Math.LN2/Math.log(y/z),
 custom:()=>({first:x,ratio:x/y,sum:x+y,product:x*y,difference:x-y,fixed:d.value}[d.rule])})[d.model]?.()
}
export function row(a){
 if(!a.t)throw Error('Bấm Bắt đầu để đo.')
 const {values,result}=readout(a)
 if(!values?.every(Number.isFinite)||!Number.isFinite(result))throw Error('Chưa đo được. Tiếp tục chạy hoặc kiểm tra liên kết.')
 return {values,result,params:copy(a.p),t:a.t}
}
