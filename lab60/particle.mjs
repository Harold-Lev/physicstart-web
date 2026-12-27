import {random} from './scene.mjs'
function sample(s,n,p){
 if(p>=1)return n
 if(p<=0)return 0
 if(p>.5)return n-sample(s,n,1-p)
 let k=0,log=Math.log1p(-p)
 while(n>0){n-=1+Math.floor(Math.log(1-random(s))/log);if(n>=0)k++}
 return k
}
export function particle(s,h,net){
 for(let {k,p,s:q,d} of s.o)if(k===119){
 let lambda=Math.LN2/p.half,n=q.n??p.amount
 d.events=sample(s,n,-Math.expm1(-lambda*h));d.left=q.n=n-d.events
 d.expected=q.expected=(q.expected??p.amount)*Math.exp(-lambda*h)
 d.activity=d.expected*lambda
 }
 for(let o of s.o)if(o.k===120){
 let sources=net(o,119)
 if(!sources.length){o.warn='Nối mẫu ảo';continue}
 o.d.count=o.s.count=(o.s.count||0)+sample(s,sources.reduce((a,b)=>a+b.d.events,0),o.p.eff)
 }
}
