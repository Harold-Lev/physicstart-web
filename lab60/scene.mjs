import {catalog as C,spec,electric,moving,meter} from './catalog.mjs'
export const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),copy=x=>JSON.parse(JSON.stringify(x))
export function empty(){return {o:[],links:[],e:{world:0,g:9.81,angle:-Math.PI/2,friction:.2,drag:0,density:1.2,temp:293,pressure:101325,noise:0,error:.01,resolution:.001,manual:0,dt:1/240},t:0,next:1,seed:1234567}}
export function add(s,k,x=0,y=0){
 if(s.o.length>=80)throw Error('Tối đa 80 dụng cụ.')
 let o={i:s.next++,k,p:{...C[k].values,x,y},s:{},d:{},fixed:k===81,locked:false}
 s.o.push(o);return o
}
export const find=(s,i)=>s.o.find(o=>o.i===i)
export const electrical=(a,b)=>electric(a.k)&&electric(b.k)
export function compatible(a,b){
 let x=a.k,y=b.k
 if(electrical(a,b))return true
 return [[x,y],[y,x]].some(([k,j])=>k<=5||k===23&&j===22||k===31&&j===49||k===8&&[49,50,51,54].includes(j)||[15,68].includes(k)||([7,13,9,10,11,12,40,56,6,22,23,24,28,29,30,31,47,52,53].includes(k)&&moving(j))||
 ([7,13].includes(k)&&[24,31,38,47].includes(j))||([24,31].includes(k)&&[22,23,25,36,49].includes(j))||
 ([34,35,37].includes(k)&&[36,30].includes(j))||k===38&&[30,31,24].includes(j)||[14,42,46,48].includes(k)&&j===41||k===14&&j===43||
 k===45&&[44,103,104,105].includes(j)||[52,53,54,55,56,10,11,12].includes(k)&&[49,50,51,54].includes(j)||
 [57,58,67].includes(k)&&[59,64,65].includes(j)||[97,98,99,100,101,102,106].includes(k)&&[98,100,101,102,103,104].includes(j)||
 k===105&&[103,104].includes(j)||k===111&&j===112||k===119&&j===120)
}
export function connect(s,a,b,u=0,v=0){
 if(!a||!b||a===b||!compatible(a,b))throw Error('Cặp này không có liên kết trực tiếp. Với trường, ánh sáng và tiếp xúc, hãy thay đổi vị trí.')
 for(let [o,q] of [[a,b],[b,a]]){
 const near=network(s)(o)
 if([24,31].includes(o.k)&&(moving(q.k)||[22,23,25,36,49].includes(q.k))){
 let pulley=k=>k===25||k===26
 if(pulley(q.k)?o.k===31||near.some(v=>pulley(v.k)):near.filter(t=>!pulley(t.k)&&(moving(t.k)||[22,23,36,49].includes(t.k))).length>=2)throw Error('Hai đầu dây và tối đa một ròng rọc. Lò xo nối trực tiếp.')
 }
 if([1,2,3,4,5,45,46,48].includes(o.k)&&near.length>=2&&!meter(q.k))throw Error('Đã đủ hai đầu.')
 }
 if(![u,v].every((p,i)=>Number.isInteger(p)&&p>=0&&p<C[[a,b][i].k].ports)||s.links.length>=180)throw Error('Cổng hoặc số nối không hợp lệ.')
 if(s.links.some(([i,j,k,l])=>i===a.i&&j===u&&k===b.i&&l===v||k===a.i&&l===u&&i===b.i&&j===v))throw Error('Đã có liên kết.')
 s.links.push([a.i,u,b.i,v])
}
export function network(s){
 let map=new Map(s.o.map(o=>[o.i,o])),m=new Map(s.o.map(o=>[o,[]]))
 for(let [i,,j] of s.links){m.get(map.get(i)).push(map.get(j));m.get(map.get(j)).push(map.get(i))}
 return (o,...keys)=>m.get(o).filter(x=>!keys.length||keys.includes(x.k))
}
export const limits={world:[0,7],g:[0,100],angle:[-7,7],friction:[0,3],drag:[0,50],density:[0,2e4],pressure:[0,1e8],temp:[1,3000],noise:[0,1],error:[0,1e6],resolution:[0,1e4],manual:[0,1],dt:[1/4800,1/120]}
export const integer=k=>['on','mode','amount','N','manual','noise','world'].includes(k)
export function valid(k,n,rule=spec[k]){
 let [a,b]=limits[k]||[rule.min,rule.max]
 if(!Number.isFinite(n)||n<a||n>b||integer(k)&&!Number.isInteger(n))throw Error('Ngoài giới hạn '+k+' ('+a+' … '+b+')')
 return n
}
export function random(s){s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0;return s.seed/4294967296}
export function clock(s,h,solvers){
 let net=network(s)
 for(let o of s.o){o.d={};o.warn=''}
 for(let fn of solvers)fn(s,h,net)
 for(let o of s.o)for(let box of [o.p,o.s,o.d])for(let v of Object.values(box))if(typeof v==='number'&&(!isFinite(v)||Math.abs(v)>1e16))throw Error('Mất ổn định. Giảm bước thời gian hoặc giảm biên độ.')
 s.t+=h
}
export function timeline(){
 let past=[],future=[],history=[],acc=0
 return {edit(s){past.push(copy(s));if(past.length>35)past.shift();future=[];history=[]},
 back(s,redo){let [a,b]=redo?[future,past]:[past,future];if(!a.length)return s;b.push(copy(s));history=[];return a.pop()},
 history,clear(){acc=0;history.length=0},frames(){return history},
 advance(s,seconds,solve){acc+=Math.min(.4,seconds);let n=0
 while(acc>=s.e.dt&&n++<150){let t=s.t;clock(s,s.e.dt,solve);acc-=s.e.dt
 if(Math.floor(t*10)!==Math.floor(s.t*10)){history.push(copy(s));if(history.length>100)history.shift()}}
 if(n>=150)acc=0}}
}
export {moving}
