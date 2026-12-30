const {cos,sin,hypot}=Math
export function magnetic(s,x,y){
 let bx=0,by=0
 for(let {p,k} of s.o)if(k===107||k===108){
 let a=x-p.x,b=y-p.y,c=cos(p.a),u=sin(p.a),r2=a*a+b*b+.03,f=1e-7*p.M/r2**1.5,z=3*(a*c+b*u)/r2
 if(k===108){let t=1e-4*p.M/(1+20*(a*a+b*b)**2);bx+=c*t;by+=u*t}
 else{bx+=f*(a*z-c);by+=f*(b*z-u)}
 }
 return [bx,by]
}
export function field(s,h,net){
 for(let o of [...s.o].sort((a,b)=>a.k-b.k))if(o.k>=107&&o.k<=115){
 let {p,d,k,s:q}=o
 if([107,108].includes(k)&&!o.fixed){p.x+=p.vx*h;p.y+=p.vy*h}
 if([109,110,111,113,115].includes(k)){
 let [x,y]=magnetic(s,p.x,p.y),b=x*cos(p.a)+y*sin(p.a)
 d.a=Math.atan2(y,x);d.B=hypot(x,y)
 if(k===111){
 d.flux=p.A*b*(net(o,112)[0]?.p.gain||1)
 d.emf=-p.N*(d.flux-(q.flux??d.flux))/h;q.flux=d.flux
 }
 if(k===113){d.emf=o.fixed?0:b*p.speed*p.l;d._field=b;if(!o.fixed){if(o.ui?.slide){p.x+=p.speed*h*cos(p.a);p.y+=p.speed*h*sin(p.a)}else p.y+=p.speed*h}}
 }
 }
}
export function magneticForce(s){for(let o of s.o)if(o.k===113)o.d.F=-(o.d.I||0)*o.p.l*o.d._field}
