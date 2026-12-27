const R=8.314462618,T0=273.15,L=334000,H=2256000
export function thermal(s,h,net){
 let bodies=s.o.filter(o=>[98,100,101,102,103,104].includes(o.k))
 function water(o,E){
 let {s:q,d}=o
 d.melt=Math.max(0,Math.min(1,E/L));d.steam=Math.max(0,Math.min(1,(E-L-418000)/H))
 return E<0?T0+E/o.p.cp:E<L?T0:E<L+418000?T0+(E-L)/4180:T0+100+Math.max(0,E-L-418000-H)/2000
 }
 for(let o of bodies){
 let {p,k,d,s:q}=o
 d.T=q.T??p.T;d._C=k>=103?1.5*p.mol*R:p.m*p.cp;d._Q=0
 if(k===102&&q.E===undefined)q.E=p.m*(p.T<=T0?p.cp*(p.T-T0):L+4180*(p.T-T0))
 for(let b of net(o,99,106)){
 let P=b.k===99?Math.max(0,b.d.P||0):d.T<b.p.T?b.p.power:0
 d._Q+=P*h/net(b,98,100,101,102,103,104).length
 }
 }
 for(let a of bodies)for(let b of net(a,98,100,101,102))if(a.i<b.i&&a.k<103){
 let c=1/(1/a.d._C+1/b.d._C),heat=c*(a.d.T-b.d.T)*(1-Math.exp(-Math.min(a.p.G,b.p.G)*h/c))
 a.d._Q-=heat;b.d._Q+=heat
 }
 for(let o of bodies){
 let {k,p,s:q,d}=o,Q=d._Q
 if(k>=103){
 let r=p.mol*R,V=q.V??p.V,v=Math.max(1e-8,V+(p.mode?p.rate:0)*h),t=d.T
 d.T=[t+Q/d._C,t,t*v/V,t*(V/v)**(2/3)][p.mode]
 let work=[0,r*t*Math.log(v/V),r*t*(v/V-1),d._C*(t-d.T)][p.mode]
 d.W=q.W=(q.W||0)+work;Q=d._C*(d.T-t)+work;d.V=q.V=v;d.p=q.pressure=r*d.T/v;d.gauge=d.p-s.e.pressure
 if(p.mode&&d._Q)o.warn='Ràng buộc quá trình ưu tiên hơn dây đốt'
 }else if(k===102){q.E+=Q;d.T=water(o,q.E/p.m)}
 else d.T+=Q/d._C
 d.Q=q.Q=(q.Q||0)+Q;q.T=d.T
 }
}
