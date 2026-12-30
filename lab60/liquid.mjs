import {clamp} from './scene.mjs'
export function liquid(s,h,net){
 const tanks=s.o.filter(o=>o.k===41),g=s.e.g
 for(let o of tanks){o.d.rho=net(o,42)[0]?.p.rho||o.p.rho;o.d.V=o.p.l*o.p.h;o.d.p=s.e.pressure+o.d.rho*g*o.p.h}
 for(let o of [...s.o].sort((a,b)=>Number(a.k===45)-Number(b.k===45))){
 let {p,d,k}=o
 if(k===43||k===44||[16,17].includes(k)){
 let b=tanks.find(t=>Math.abs(t.p.x-p.x)<=t.p.l/2&&p.y>=t.p.y)
 if(!b){if(k>=43)o.warn='Đặt vào bể';continue}
 let depth=b.p.y+b.p.h-p.y
 if(k===44)d.p=s.e.pressure+Math.max(0,depth)*g*b.d.rho
 else{d.V=(p.V??o.ui?.fluid??.002)*clamp(.5+depth/(2*p.r),0,1);d._lift=g*b.d.rho*d.V;d.buoyancy=d._lift
 if(depth>0)d._lift-=(p.b??o.ui?.drag??2)*p.vy
 if(p.y<b.p.y+p.r){p.y=b.p.y+p.r;p.vy=Math.max(0,p.vy);d._lift=Math.max(p.m*g,d._lift)}}
 }
 if([46,48].includes(k)){
 let [a,b]=net(o,41);if(!b){o.warn='Cần hai bể';continue}
 if(a.p.h<b.p.h)[a,b]=[b,a]
 let diff=a.p.h-b.p.h
 let dv=Math.min(diff/(1/a.p.l+1/b.p.l),p.A*Math.sqrt(2*g*diff)*h*(k===48?.62:1))
 a.p.h-=dv/a.p.l;b.p.h+=dv/b.p.l;d.flow=dv/h
 }
 if(k===45){let [a,b]=net(o).filter(a=>a.d.p!==undefined||a.s.pressure)
 if(!a||!g){o.warn='Cần nguồn áp và trọng lực';continue}
 d.s=((a.d.p??a.s.pressure)-(b?.d.p??b?.s.pressure??s.e.pressure))/(g*p.rho)
 if(Math.abs(d.s)>2*p.h)o.warn='Vượt chiều cao cột'}
 if(k===47){d.p=p.F/p.A;d.F=d.p*p.B}
 }
}
