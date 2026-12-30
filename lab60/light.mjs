const {PI,sin,cos,asin,abs,atan2,hypot,sign}=Math
export const reflect=(a,n)=>2*n+PI-a
export const refract=(a,n,n1,n2)=>{let q=sin(a-n)*n1/n2;return abs(q)>1?reflect(a,n):n+asin(q)}
export function vertices(o){
 let {k,p}=o,l=p.l/2,c=cos(p.a),u=sin(p.a)
 return (k===75?[[-.58,1],[-.58,-1],[1.15,0]]:k===76?[[-.4,1],[-.4,-1],[.4,-1],[.4,1]]:[[0,-1],[0,1]]).map(([x,y])=>[p.x+l*(x*c-y*u),p.y+l*(x*u+y*c)])
}
export function trace(s,measure=false){
 let lines=[],edges=[]
 for(let o of s.o)if(o.k>=71&&o.k<=80){
 let v=vertices(o);if(v.length>2)v.push(v[0])
 for(let i=1;i<v.length;i++)edges.push([o,...v[i-1],...v[i]])
 if(measure&&[78,80].includes(o.k))o.d.P=0
 }
 let todo=[]
 for(let {k,p} of s.o)if(k===69||k===70){
 let n=k===69?24:1
 for(let j=0;j<n;j++)todo.push([p.x,p.y,p.a+2*PI*j/n,p.wave,p.power/n,0])
 }
 while(todo.length&&lines.length<700){
 let [x,y,a,w,power,depth,grating]=todo.pop(),inside=null
 for(let i=depth;i<14;i++){
 let u=cos(a),v=sin(a),t=100,hit,n=0
 for(let [o,X,Y,L,H] of edges){
 let dx=L-X,dy=H-Y,det=u*dy-v*dx;if(abs(det)<1e-12)continue
 let r=((X-x)*dy-(Y-y)*dx)/det,f=((X-x)*v-(Y-y)*u)/det
 if(r>.000001&&r<t&&f>=0&&f<=1){t=r;hit=o;n=atan2(-dx,dy);if(cos(a-n)<0)n+=PI}}
 lines.push([x,y,x+=t*u,y+=t*v,w,power])
 if(!hit)break
 let {p,k,d}=hit,b=p.a+(cos(a-p.a)<0?PI:0),z=(y-p.y)*cos(b)-(x-p.x)*sin(b)
 if(measure){d.incidence=abs(atan2(sin(a-n),cos(a-n)));d.height=z}
 if(k===71)a=reflect(a,n)
 if(k===72)a=reflect(a,b)+(hit.ui?.convex?-1:1)*z/p.foc
 if(k===73||k===74)a=b+Math.atan(Math.tan(a-b)-(k===73?1:-1)*z/p.foc)
 if(k===75||k===76){
 let index=p.n+(k===75?.018*((550e-9/w)**2-1):0)
 a=refract(a,n,inside?index:1,inside?1:index)
 if(cos(a-n)>0)inside=inside?null:hit
 }
 if(k===77||k===79){
 let m=Math.min(k===77?3:7,Math.floor(p.gap/w))
 if(measure)d.orders=2*m+1;grating={p,k,w}
 if(!depth)for(let j=-m;j<=m;j++)if(j)todo.push([x,y,b+asin(j*w/p.gap),w,power/(2*m+1),i+1,grating])
 power/=2*m+1;a=b
 }
 if(k===78||k===80){
 if(measure){d.P+=power
 if(grating){
 let G=grating.p,D=hypot(p.x-G.x,p.y-G.y)
 if(D>.00001){d.spacing=D*w/G.gap;d._order=grating.k;d._D=D;d._ratio=G.gap/w}
 }}
 break}
 if(measure)d.a=atan2(sin(a),cos(a))
 }
 }
 return lines
}
export function light(s){if(s.o.some(o=>o.k>=69&&o.k<=80))trace(s,true)}
