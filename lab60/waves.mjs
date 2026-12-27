const {PI,sin,cos,hypot,sqrt}=Math
export function sample(s,x,y){
 let total=0
 for(let {k,p} of s.o)if([59,61,64,65].includes(k)){
 let dx=x-p.x,dy=y-p.y,r=hypot(dx,dy),gain=1,c=p.c*(k===64||k===65?sqrt(s.e.temp/293):1)
 for(let o of s.o)if(o.k===62||o.k===63){
 let w=o.p,u=cos(w.a),v=sin(w.a),t=((w.x-p.x)*u+(w.y-p.y)*v)/(dx*u+dy*v)
 if(!(t>0&&t<1))continue
 let b=(p.y+dy*t-w.y)*u-(p.x+dx*t-w.x)*v
 if(Math.abs(b)>w.l/2)continue
 if(o.k===62){gain=0;break}
 let q=hypot(x-w.x,y-w.y);r=hypot(p.x-w.x,p.y-w.y)+q
 let phase=PI*w.gap*p.f*((y-w.y)*u-(x-w.x)*v)/(c*(q||1))
 gain*=phase?sin(phase)/phase:1
 }
 if(r<=s.t*c)total+=p.amp*gain*sin(2*PI*p.f*(s.t-r/c)+p.phase)/sqrt(1+r)
 }
 return total
}
export function stringAt(o,x,t){let {p,d}=o,q=2*PI*d.f
 return d._amp*(sin(q*(t-x/p.c)+d._phase)-sin(q*(t-(2*p.l-x)/p.c)+d._phase))*d._gain}
export function waves(s,h,net){
 for(let o of s.o){
 let {k,p,d}=o
 if([57,58,67].includes(k)){
 let a=net(o,59,64,65)[0]?.p||p
 d.f=a.f;d.lambda=p.c/a.f;d.f0=p.c/(2*p.l);d._phase=a.phase;d._amp=a.amp
 d._gain=k===67?1/Math.sqrt(.04+Math.sin(PI*d.f/d.f0)**2):1
 d.s=stringAt(o,.5*p.l,s.t)
 }else if([59,61,64,65].includes(k)){
 d.s=p.amp*sin(2*PI*p.f*s.t+p.phase);d.lambda=p.c*(k>=64?sqrt(s.e.temp/293):1)/p.f;d.f=p.f
 }else if([60,66].includes(k))d.s=sample(s,p.x,p.y)*(p.gain||1)
 if(d.f*h>.1)o.warn='Lấy mẫu thưa. Giảm bước thời gian.'
 }
}
