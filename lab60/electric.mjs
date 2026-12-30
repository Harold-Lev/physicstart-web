import {electric,catalog} from './catalog.mjs'
import {find} from './scene.mjs'
export function solve(A){
 let n=A.length
 for(let i=0;i<n;i++){
 let j=i;for(let k=i+1;k<n;k++)if(Math.abs(A[k][i])>Math.abs(A[j][i]))j=k
 if(Math.abs(A[j][i])<1e-13)return null
 ;[A[i],A[j]]=[A[j],A[i]]
 for(let k=i+1;k<n;k++){let v=A[k][i]/A[i][i];if(v)for(let q=i;q<=n;q++)A[k][q]-=v*A[i][q]}
 }
 let x=[]
 for(let i=n-1;i>=0;i--){let u=A[i][n];for(let j=i+1;j<n;j++)u-=A[i][j]*x[j];x[i]=u/A[i][i]}
 return x
}
export function electro(s,x,y,skip){
 let ex=0,ey=0,U=0
 for(let a of s.o)if(a!==skip){
 let {p,k}=a,dx=x-p.x,dy=y-p.y
 if(k===81){let r=Math.max(.02,Math.hypot(dx,dy)),v=8.9875517923e9*p.q/r;ex+=v*dx/r**2;ey+=v*dy/r**2;U+=v}
 if(k===83){let c=Math.cos(p.a),u=Math.sin(p.a),t=dx*c+dy*u
 if(Math.abs(t)<=p.l/2&&Math.abs(dy*c-dx*u)<=p.l/2){ex+=c*p.U/p.l;ey+=u*p.U/p.l;U-=p.U*t/p.l}}
 }
 return [ex,ey,U]
}
const sets=()=>{let a=new Map();function root(i){if(!a.has(i))a.set(i,i);if(a.get(i)!==i)a.set(i,root(a.get(i)));return a.get(i)}
return [root,(i,j)=>a.set(root(i),root(j))]}
export function electricity(s,h){
 for(let o of s.o)if(o.k>=81&&o.k<=84){
 let [x,y,U]=electro(s,o.p.x,o.p.y,o);Object.assign(o.d,{field:Math.hypot(x,y),U,_ex:x*(o.p.q||0),_ey:y*(o.p.q||0)})
 if(o.k===83)o.d.field=Math.abs(o.p.U/o.p.l)
 }
 let list=s.o.filter(o=>electric(o.k))
 if(!list.length)return
 const id=(o,j)=>o.i*4+j,[node,wire]=sets(),[group,union]=sets()
 let linked=new Set()
 for(let [i,u,j,v] of s.links){let a=find(s,i),b=find(s,j)
 if(electric(a.k)&&electric(b.k)){wire(id(a,u),id(b,v));linked.add(id(a,u));linked.add(id(b,v))}}
 let branches=[]
 for(let o of list){
 let {p,k,s:q,d}=o
 if(!linked.has(id(o,0))||!linked.has(id(o,1)))o.warn='Cực chưa nối · mạch hở'
 if(k===88&&p.on){wire(id(o,0),id(o,1));continue}
 if(k===88||k===96&&q.blown){o.warn=k===96?'Đã đứt cầu chì':'Công tắc mở';d.I=0;continue}
 let R=k===87?0:(p.R??p.ri??.0001),E=0
 if([85,86,116].includes(k))E=k===116?p.U*Math.sin(2*Math.PI*p.f*(s.t+h)+p.phase):p.U
 if(k===116&&h*p.f>1/30)o.warn='Giảm bước thời gian cho AC'
 if(k===94)R=p.on?.001:1e7
 if(k===95){R=h/p.C;E=q.u??p.U}
 if(k===117){R+=p.L/h;E=-(q.i||0)*p.L/h}
 if([111,113].includes(k))E=d.emf||0
 if(k===90){
 // Preserve A to B (wiper) on two-terminal v1 files. Optional third end.
 let f=o.ui?.tap??1
 branches.push({o,R:R*f,E,pair:[0,1]})
 if(linked.has(id(o,2)))branches.push({o,R:R*(1-f),E:0,pair:[1,2],tail:true})
 }else branches.push({o,R,E})
 }
 let ref=new Set(),idx=new Map()
 for(let b of branches){
 let {o}=b;b.nodes=b.pair?b.pair.map(j=>node(id(o,j))):Array.from({length:catalog[o.k].ports},(_,j)=>node(id(o,j)))
 let [a,c,d,e]=b.nodes;union(a,c);if(o.k===118)union(d,e)
 if((a===c||branches.some(t=>t.o.k===87&&node(id(t.o,0))!==node(id(t.o,1))&&[a,c].includes(node(id(t.o,0)))&&[a,c].includes(node(id(t.o,1)))))&&[85,86,116].includes(o.k))o.warn='Ngắn mạch nguồn'
 }
 for(let b of branches)for(let n of b.nodes)if(!ref.has(group(n))&&!idx.has(n)){ref.add(group(n))}
 for(let b of branches)for(let n of b.nodes)if(n!==group(n)&&!idx.has(n))idx.set(n,idx.size)
 let N=idx.size+branches.length,A=Array.from({length:N},()=>new Float64Array(N+1))
 branches.forEach(({o,nodes,R,E},j)=>{
 let m=j+idx.size,t=o.k===118,coeff=t?[-o.p.ratio,o.p.ratio,1,-1]:[1,-1]
 nodes.forEach((n,i)=>{let k=idx.get(n);if(k!==undefined){A[k][m]+=coeff[i];A[m][k]+=coeff[i]}})
 A[m][m]=t?0:-R;A[m][N]=E})
 let x=solve(A)
 if(!x){for(let o of list)o.warn='Mạng suy biến hoặc nguồn lí tưởng xung đột. Kiểm tra dây và nội trở.';return}
 let voltage=n=>x[idx.get(n)]||0
 branches.forEach(({o,nodes:[a,b,c,d],tail},j)=>{
 let U=voltage(a)-voltage(b),I=x[idx.size+j]
 if(tail){o.d.I2=I;o.d.U2=U;return}
 if(o.k===118){if(!list.some(t=>[116,111,113].includes(t.k)))o.warn='Biến áp chỉ xét với nguồn biến thiên';o.d.U2=voltage(c)-voltage(d);o.d.I2=I;I*=-o.p.ratio}
 Object.assign(o.d,{I,U,P:I*U,W:(o.s.W||0)+I*U*h});o.s.W=o.d.W
 if(o.k===95)o.s.u=U
 if(o.k===117)o.s.i=I
 if(o.k===96&&Math.abs(I)>o.p.limit){o.s.blown=true;o.warn='Đứt cầu chì'}
 if([85,86,116].includes(o.k)&&Math.abs(I)<1e-11&&!o.warn)o.warn='Không có dòng · kiểm tra mạch hở'
 if([92,94,114].includes(o.k)&&Math.abs(I)>100)o.warn='Dòng rất lớn · kiểm tra cách mắc'
 })
}
