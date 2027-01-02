import {magnetic} from "../lab60/field.mjs"
import {paint} from '../lab60/render.mjs'
import {camera,model,ends} from '../lab60/geometry.mjs'
import {ready} from '../lab60/sprites.mjs'
import {setup} from './model.mjs'
const {PI,sin,cos,abs,max,min,hypot}=Math
export function fit(s,w,h,extra=[]){
 let pts=extra.slice()
 for(let o of s.o){
 let m=model(o,s)
 for(let a of [0,1])for(let b of [0,1])pts.push(m.local([a,b]))
 if(o.k===49)pts.push([o.p.x,o.p.y-o.p.l-.18])
 }
 pts.push(...Object.values(s.routes||{}))
 if(!pts.length)return [0,0,78]
 const [x,y]=[0,1].map(i=>pts.map(p=>p[i]))
 const pad=min(100,w*.2,h*.24)
 return [(min(...x)+max(...x))/2,(min(...y)+max(...y))/2,max(5,min(600,(w-pad)/max(.05,max(...x)-min(...x)),(h-pad)/max(.05,max(...y)-min(...y))))]
}
export function draw(c,a,zoom=1,target=0,practice=false,layer=true){
 const {s,id,p}=a,W=c.clientWidth,H=c.clientHeight
 if(!W||!H)return
 let view=a.d.customView?[...a.d.view]:fit(a.begin,W,H,a.extent)
 view[2]*=zoom
 const cam=camera(view,W,H),{to,z}=cam
 a.view=view
 const g=c.getContext('2d'),dark=document.documentElement.dataset.theme==='dark',ink=dark?'#fff2cf':'#293a4b',accent=dark?'#6ee7cb':'#00675f'
 const flags=id==='12-03'&&layer?[p.layer?11:1]:[]
 paint(c,s,view,[],flags,{},false,{practice},true)
 g.save();g.setTransform(c.width/W,0,0,c.height/H,0,0);g.lineWidth=2;g.font='bold 13px system-ui';g.fillStyle=ink;g.strokeStyle=accent
 const dot=(x,y,r=3,col=accent)=>{g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,2*PI);g.fill()}
 const line=(x,y,u,v)=>{g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()}
 const obj=s.o.find(o=>o.i===target)
 if(obj){let m=model(obj,s),[x,y]=to(m.local([.5,.5]));g.save();g.strokeStyle=accent;g.setLineDash([6,4]);g.translate(x,y);g.rotate(-m.angle);g.strokeRect(-m.w*z/2-6,-m.h*z/2-6,m.w*z+12,m.h*z+12);g.restore()}
 // overlays
 const O=s.o,o=O.map(i=>i.p)
 if(id==='10-01'){
 const [A,B]=ends(s,O[2])
 g.setLineDash([4,3])
 for(let b of [A,B])line(...to(b),...to([o[4].x,b[1]]))
 }
 if(id==='10-02'){
 const [x,y]=to([o[1].x,o[1].y]);g.fillStyle=ink;g.fillRect(x-z*.05,y-z*.2,z*.1,z*.15)
 }
 if(id==='10-03'||id==='10-04'){
 let y=to([0,0])[1];g.setLineDash([5,4]);line(W*.1,y,.9*W,y)
 for(let points of a.dots)points.forEach((point,i)=>dot(...to(point),3,i?accent:'#dd6543'))
 }
 if(id==='11-03'){
 // Magnified ruler. The period follows the same small-angle wavelength and distance as the solver.
 const mm=1000*(o[2].x-o[1].x)*o[0].wave/o[1].gap
 const scale=min(W*.115,W*.72/(mm*5)),l=W*.13,y=H-64
 g.fillStyle='#142036';g.fillRect(0,y,W,64)
 for(let x=0;x<W;x++){let v=(x-l)/scale;g.globalAlpha=cos(PI*v/mm)**2;g.fillStyle=o[0].wave<5e-7?'#80caff':o[0].wave<5.8e-7?'#8afbad':'#ff9360';g.fillRect(x,y,1,24)}
 g.globalAlpha=1;g.fillStyle='#fff';g.font='12px Arial'
 let each=scale<11?5:1
 for(let i=0;i*scale<.84*W;i+=each){let x=l+i*scale;g.fillRect(x,y+25,1,8);if(i%(scale<16?each*2:each)===0)g.fillText(String(i),x-3,y+47)}
 g.fillText('mm',5,y+47)
 for(let i of [0,5])dot(l+scale*mm*i,y+3,3,'#f8ffff')
 }
 if(id==='11-04'){
 let n=2*p.freq/o[0].c,[x,y]=to([-.5,o[0].y])
 if(layer){g.setLineDash([4,3]);for(let sign of [1,-1]){
 g.beginPath();for(let i=0;i<=160;i++)g.lineTo(x+i*z/160,y+sign*z*2*o[0].amp*sin(PI*n*i/160));g.stroke()}}
 for(let i=0;i<=n;i++)dot(x+i*z/n,y,4,'#d45525')
 }
 if(id==='11-05'){
 const [X,Y]=to([0,0]),w=.25*z,h=.135*z
 g.save();g.translate(X,Y)
 const N=78,dx=2*w/N,dy=h/24
 for(let j=-24;j<24;j++)for(let i=-N/2;i<N/2;i++){
 const x=i*dx/z,y=j*dy/z
 let re=0,im=0
 for(let b of [o[1],o[2]]){
 const r=hypot(x-b.x,y-b.y),phase=2*PI*b.f*(s.t-r/b.c)+b.phase
 if(s.t*b.c>=r){re+=sin(phase)/Math.sqrt(1+r);im+=cos(phase)/Math.sqrt(1+r)}
 }
 const v=layer?hypot(re,im):re
 g.fillStyle=layer?'#006f8a':v<0?'#ec8042':'#0771b9';g.globalAlpha=abs(v)*.39;g.fillRect(i*dx,j*dy,dx+.4,dy+.4)
 }
 g.globalAlpha=1
 for(let b of [o[1],o[2]])dot(b.x*z,0,5,'#f6aa38')
 dot(0,0,4,ink);g.restore();g.fillStyle=ink;g.fillText(layer?'Biên độ':'Li độ tức thời',14,H-15)
 }
 if(id==='12-03'&&layer&&p.layer){
 g.save();g.globalAlpha=.6;g.lineWidth=1.25
 for(let k=0;k<16;k++){
 let x=o[0].x+(p.u?-.44:.91)*p.sign,y=o[0].y+(k-7.5)*.049
 g.beginPath();g.moveTo(...to([x,y]))
 for(let j=0;j<190;j++){
 let [u,v]=magnetic(s,x,y),B=hypot(u,v)
 if(B<1e-10)break
 x+=u/B*.035;y+=v/B*.035;g.lineTo(...to([x,y]))
 }
 g.stroke()
 }
 g.restore()
 }
 if(id==='12-01'||id==='12-04'||id==='12-03'){
 const hint={'12-01':'Kéo piston ↔','12-04':'Kéo nam châm khi chạy','12-03':'Kéo la bàn'}[id];g.fillStyle=ink;g.fillText(hint,12,H-13)
 }
 g.restore()
}
export async function thumbnail(d,c){
 const a=setup(d)
 draw(c,a);await ready();draw(c,a)
 const out=document.createElement('canvas');out.width=360;out.height=210
 out.getContext('2d').drawImage(c,0,0,360,210)
 return out.toDataURL().split(',')[1]
}
