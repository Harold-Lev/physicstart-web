import {meter,units} from './catalog.mjs'
import {random} from './scene.mjs'
export function meters(s,h,net){
 for(let o of s.o.filter(o=>meter(o.k)).sort((a,b)=>Number([15,68].includes(a.k))-Number([15,68].includes(b.k)))){
 let {d,p,s:q,k}=o,[a,b]=net(o),z=a?.d,t=a?.p,c=Math.cos(p.a),u=Math.sin(p.a),v,unit=''
 if(k<=4&&t){v=b?Math.hypot(t.x-b.p.x,t.y-b.p.y):2*t.r;unit='m';if(v>p.l)o.warn='Vượt chiều dài'}
 if(k===5&&b){v=Math.acos(Math.cos(Math.atan2(t.y-p.y,t.x-p.x)-Math.atan2(b.p.y-p.y,b.p.x-p.x)));unit='rad'}
 if(k===6&&s.e.g){v=(z?.N??d.N??0)/s.e.g;unit='kg'}
 if([7,13].includes(k)){v=z?.F;unit='N'}
 if(k===8){q.t=(q.t||0)+h*p.on;v=q.t;unit='s'}
 if(k===9&&t){let x=t.x-p.x;if(q.prev!==undefined&&q.prev*x<=0&&q.prev!==x&&Math.abs(t.y-p.y)<p.l/2)q.hit=s.t+h-h*x/(x-q.prev)
 let r=t.r||0
 if(q.prev!==undefined&&x!==q.prev&&Math.abs(t.y-p.y)<p.l/2){
 for(let edge of (x>q.prev?[-r,r]:[r,-r])){
 if((x-edge)*(q.prev-edge)<=0&&edge!==q.prev){
 let at=s.t+h*(edge-q.prev)/(x-q.prev)
 if(edge*(x-q.prev)<0)q.enter=at
 else if(q.enter!==undefined){q.width=at-q.enter;delete q.enter}
 }}}
 if(q.width!==undefined)d.duration=q.width
 q.prev=x;v=q.hit;unit='s';if(v===undefined)o.warn='Chưa cắt tia'}
 if(t&&[10,56].includes(k)){v=k===56&&z.s!==undefined?z.s:c*((z.x??t.x)-p.x)+u*((z.y??t.y)-p.y);unit='m'}
 if(t&&k===11){v=z.vx!==undefined?c*z.vx+u*z.vy:z.v;unit='m/s'}
 if(z&&k===12){v=c*z.ax+u*(z.ay||0);unit='m/s²'}
 if(k===14){v=z?.V;unit='m³'}
 if([15,68].includes(k)&&z){let key=['read','I','U','s','v','T','x','B','F','P','E','p','activity'].find(i=>i in z);v=z[key]*p.gain;unit=a.unit||units[key]}
 if(k===40){v=z?.P;unit='W'}
 if(k===55&&z){if(q.prev<0&&z.s>=0){let cross=s.t+h*z.s/(z.s-q.prev)*-1+h;if(q.cross!==undefined)q.period=cross-q.cross;q.cross=cross}
 q.prev=z.s;v=q.period;unit='s';if(!v)o.warn='Chờ hai lần qua cân bằng'}
 if(k===97){v=z?.T;unit='K'}
 if(k===105){v=z?.p;unit='Pa'}
 let key=({44:'p',66:'s',80:'P',84:'U',92:'I',93:'U',94:p.on?'I':'U',109:'a',114:'I',115:'B',120:'count'})[k]
 if(key){v=d[key];unit=units[key]||''}
 if(!Number.isFinite(v)){o.warn=o.warn||'Thiếu nguồn đo phù hợp';continue}
 if(Math.abs(v)>p.range){o.warn='Vượt giới hạn đo';continue}
 let step=Math.max(s.e.resolution,p.res)
 if(s.e.noise){v+=(2*random(s)-1)*s.e.error;if(step)v=Math.round(v/step)*step}
 d.read=v;o.unit=unit||''
 }
}
