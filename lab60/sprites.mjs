import {probes,model,dist,sub,plus,polar,rotate,cord,partners,pos} from './geometry.mjs'
import {clamp,network} from './scene.mjs'
import {sample,stringAt} from './waves.mjs'
const {PI,sin,cos,hypot,abs,atan2}=Math
const images=new Map()
let redraw=()=>{}
export const requestPaint=f=>redraw=f
function bitmap(path){
 if(images.has(path))return images.get(path)
 const i=new Image()
 images.set(path,i);i.onload=()=>redraw()
 i.onerror=()=>{console.error('Thiếu PNG',path);redraw()}
 i.src='/lab60/art61/'+path+'?v=610'
 return i
}
export async function ready(){
 await Promise.all([...images.values()].map(i=>i.naturalWidth?true:i.decode().catch(()=>{throw Error("Lỗi tải lớp "+i.src)})))
}
export function stroke(g,pts,color,width=2){
 if(!pts.length)return
 g.beginPath();for(let [x,y] of pts)g.lineTo(x,y)
 g.strokeStyle=color;g.lineWidth=width;g.stroke()
}
export function circle(g,[x,y],r,fill,edge='transparent',width=1){
 g.beginPath();g.arc(x,y,r,0,2*PI);g.fillStyle=fill;g.fill();g.lineWidth=width;g.strokeStyle=edge;g.stroke()
}
function glow(g,x,y,r,a){
 let fill=g.createRadialGradient(x,y,0,x,y,r)
 fill.addColorStop(0,'rgba(255,244,105,'+a+')');fill.addColorStop(.56,'rgba(255,179,24,'+a*.6+')');fill.addColorStop(1,'rgba(255,187,66,0)')
 circle(g,[x,y],r,fill)
}
export function sprite(g,o,s,cam,hit=false,trails={},practice=false){
 const {k,d,p,ui={},s:q}=o,m=model(o,s),{img,n,origin,angle}=m,{a}=img,z=cam.z,w=m.w*z,h=m.h*z
 let at=key=>[a[key][0]*w,a[key][1]*h]
 if(k===110){
 // The legacy plate is now a field layer. It is still selectable via the object list.
 if(hit)circle(g,cam.to(pos(o)),9,'#000')
 return
 }
 if(k===87){
 let left=cam.to(m.anchor('left')),right=cam.to(m.anchor('right'))
 stroke(g,[left,right],'#344861',3);for(let t of [left,right])circle(g,t,3.5,'#db9740','#273645')
 return
 }
 if(k===24){let wheel=partners(s,o)[2];if(wheel){wrapRope(g,o,wheel,s,cam);return}}
 if([50,51,54].includes(k))stroke(g,[cam.to(pos(o)),cam.to([m.x,m.y])],'#36876f')
 if(!hit&&[59,61,64,65].includes(k)&&d.lambda)for(let j=0;j<6;j++){
 let r=((s.t*d.f)%1+j)*d.lambda*z
 if(r<1200)circle(g,cam.to(pos(o)),r,'transparent','#24a29a50')
 }
 g.save();g.translate(...cam.to([m.x,m.y]));g.rotate(-angle);g.translate(-origin[0]*w,-origin[1]*h)
 function display(key,val,width=.28,height=.14,color='#163435'){
 if(val==null||!a[key])return
 let [x,y]=at(key);g.fillStyle=color;g.textBaseline='middle';g.textAlign='center'
 g.font='bold '+Math.max(1,Math.min(h*height,w*.15))+'px monospace'
 g.fillText(typeof val==='number'?String(+val.toPrecision(4)):val,x,y,w*width)
 }
 if(img.mask.length&&!hit){
 let image=bitmap(img.mask[0])
 if(image.naturalWidth){
 const off=buffer||(buffer=document.createElement('canvas'))
 off.width=Math.max(1,Math.min(1000,Math.round(w)));off.height=Math.max(1,Math.min(1000,Math.round(h)))
 let c=off.getContext('2d'),W=off.width,H=off.height
 c.fillStyle='#48b9e383'
 function water(x,y,r){c.fillRect(x*W,y*H,r*W,(1-y)*H)}
 if(k===41)water(0,a.floorL[1]-p.h/m.h,1)
 if(n===14)water(0,.82-.69*clamp((d.read||0)/(ui.fill||.005),0,1),1)
 if(n===44)water(0,.64-.55*clamp(((d.read??s.e.pressure)-s.e.pressure)/1e5,0,1),1)
 if(n===45){let delta=clamp((d.s||0)/Math.max(.01,p.h)*.15,-.30,.30);water(0,.38+delta,.5);water(.5,.38-delta,.5)}
 if(n===46||n===48)water(0,n===46?clamp(.8-(network(s)(o,41)[0]?.p.h||0)*.21,.1,.84):.05,1)
 if(n===47){water(0,.58+(ui.stroke||0)*.16,.39);water(.39,.65-clamp(.16*(ui.stroke||0)*p.A/p.B,0,.4),.61)}
 if(n===60){
 let N=38
 for(let i=0;i<N;i++)for(let j=0;j<N;j++){
 let value=sample(s,...m.local([i/N,j/N]))
 c.fillStyle=value>0?'#167aab':'#e6ffff';c.globalAlpha=clamp(Math.abs(value)*5,0,1)
 c.fillRect(i*W/N,j*H/N,W/N+1,H/N+1)
 }
 c.globalAlpha=1
 }
 c.globalCompositeOperation='destination-in';c.drawImage(image,0,0,W,H)
 g.drawImage(off,0,0,w,h)
 }}
 for(let [key,f,u,v] of img.parts){
 let image=bitmap(f)
 if(!image.naturalWidth)continue
 g.save()
 const turn=(r,x=u,y=v)=>{g.translate(x*w,y*h);g.rotate(r);g.translate(-x*w,-y*h)}
 if(n===91&&key==='filament'&&!hit&&d.P>0)glow(g,...at('light'),.69*h,Math.min(1,Math.sqrt(d.P/8)))
 if(n===96&&key==='fuseWire'&&q.blown){g.restore();continue}
 if(n===88&&key==='blade'&&!p.on)turn(-.61)
 if(n===90&&key==='slider')g.translate(w*(.22+.56*(ui.tap??1)-a.tap[0]),0)
 if(n===92&&key==='needle')turn(2.21*clamp((d.read||0)/Math.min(p.range,10),0,1))
 if(n===94&&key==='dial')turn(p.on?1.1:0)
 if(n===114&&key==='needle')turn(1.04*clamp((d.read||0)/Math.min(p.range,1),-1,1))
 if(probes[k]){
 let [tip,part,x,y]=probes[k]
 if(key==='cable'){
 let A=at(x),B=at(y);A[0]+=z*(ui.probeX||0);A[1]-=z*(ui.probeY||0)
 g.beginPath();g.moveTo(...B);g.bezierCurveTo(B[0]+.18*w,B[1]+.16*h,A[0],A[1]+.13*h,...A);g.strokeStyle='#53697a';g.lineWidth=2.5;g.stroke()
 g.restore();continue
 }
 if(key===part)g.translate((ui.probeX||0)*z,-(ui.probeY||0)*z)
 }
 if(n===94&&key.endsWith('Probe')){
 let c=key==='redProbe'?'red':'black',delta=[(ui[c+'X']||0)*z,-(ui[c+'Y']||0)*z]
 let A=plus(at(c+'Cable'),delta),B=at(c==='black'?'common':p.on?'current':'voltage')
 g.beginPath();g.moveTo(...B);g.bezierCurveTo(B[0],B[1]+h*.36,A[0],A[1]+h*.14,...A)
 g.strokeStyle=c==='red'?'#d14744':'#374556';g.lineWidth=2.2;g.stroke();g.translate(...delta)
 }
 if(n===3&&key==='jaw')g.translate(w*(clamp((d.read??p.l*.4)/p.l,0,1)*.49-.20),0)
 if(n===4&&key!=='body')g.translate(w*(clamp((d.read??p.l*.5)/p.l,0,1)*.24-.12),0)
 if(n===7){
 let dy=clamp((d.read||0)/(ui.fill||10),0,1)*.12-.08
 if(['hook','indicator'].includes(key))g.translate(0,h*dy)
 if(key==='spring'){g.translate(0,h*v);g.scale(1,1+dy/.41);g.translate(0,-h*v)}
 }
 if(n===18&&key!=='body')turn(q.roll||0)
 if(n===19&&key==='stop'&&ui.stop===0){g.restore();continue}
 if(n===23&&key==='jaw')g.translate(0,-(ui.lift||0)*.15*h)
 if(n===25&&key==='wheel'){
 let rope=network(s)(o,24)[0]
 if(rope){let [a]=partners(s,rope);if(a)turn((o.s.travel||0)/p.r)}
 }
 if(n===27&&key.startsWith('disc')&&+key.slice(-1)>(ui.discs??3)){g.restore();continue}
 if(n===28&&key==='barrel')turn(-p.a)
 if(n===30&&key==='rotor')turn(p.F*s.t*2)
 if(n===34&&key!=='beam')turn(angle,origin[0],origin[1])
 if(n===37&&key!=='disc')turn(angle)
 if(n===47&&key!=='body'){
 let v=ui.stroke||0
 g.translate(0,h*(key==='small'?.16*v:-clamp(.16*v*p.A/p.B,0,.4)))
 }
 if(n===52&&key==='rod'){
 let L=Math.min(w,1.55*z)
 g.drawImage(image,a.right[0]*(w-L),0,L,h);g.restore();continue
 }
 if(n===53&&key==='shaft')g.translate(0,-h*.046*sin(2*PI*p.f*s.t+p.phase))
 if(n===57&&key==='string'){
 let pts=Array.from({length:120},(_,i)=>[w*(a.driver[0]+(a.clamp[0]-a.driver[0])*i/119),h*a.driver[1]-(d.f?stringAt(o,i*p.l/119,s.t)*z:0)])
 stroke(g,pts,'#17847f',2.5);g.restore();continue
 }
 if(n===58&&key==='coils'&&d.f){
 for(let i=0;i<76;i++){
 let X=j=>j*w/76+z*stringAt(o,j*p.l/76,s.t)
 g.drawImage(image,i*image.width/76,0,image.width/76,image.height,X(i),0,X(i+1)-X(i)+.5,h)
 }
 g.restore();continue
 }
 if(n===61&&key==='tip')g.translate(0,clamp((d.s||0)*z,-.08*h,.08*h))
 if(n===63){
 let right=key==='right',x=right?a.gapRight[0]:a.gapLeft[0],tip=right?.945:.055
 let L=right?.5*w+p.gap*z/2:.5*w-p.gap*z/2
 let factor=(L-tip*w)/(w*(x-tip))
 g.translate(tip*w,0);g.scale(Math.max(0,factor),1);g.translate(-tip*w,0)
 }
 if(n===65&&key==='cone'){
 let f=1+clamp(.35*(d.s||0),-.22,.22);g.translate(w*u,h*v);g.scale(f,f);g.translate(-w*u,-h*v)
 }
 if(n===77&&key!=='body'){
 let side=key==='leftSlit'?-1:1
 g.translate(0,side*(Math.max(.9,p.gap*z/2)-h*(a.right[1]-a.left[1])/2))
 }
 if(n===84&&key.startsWith('leaf'))turn((key==='leafL'?1:-1)*(.86*Math.atan(Math.abs(d.U||0)/1000)-.21))
 if(n===93&&key==='range')turn(clamp(Math.log10(p.range)/4,-2,2))
 if(n===97&&key==='column'){
 let dy=d.read===undefined?.015:clamp((d.read-253.15)/140,.01,1)*.64+.05
 g.translate(0,h*v);g.scale(1,dy/.16);g.translate(0,-h*v)
 }
 if(n===98&&key==='lid')g.translate(0,-(ui.lift||0)*.18*h)
 if(n===103&&key==='valve')turn(p.mode?.55:0)
 if(n===104&&key==='piston')g.translate(w*clamp(.29*((q.V??p.V)/p.V-1),-.28,.21),0)
 if(n===105&&key==='needle')turn(4.58*clamp((d.read||0)/Math.min(p.range,2e6),0,1))
 if(n===109&&key==='needle'&&!(d.B>1e-10)){g.restore();continue}
 if(n===109&&key==='needle')turn(d.B?angle-PI/2-d.a:0)
 if(n===119&&key==='example'){g.restore();continue}
 if(n===60&&!hit)g.globalAlpha=.5
 if(n===49){
 // Keep the suspension and the bob circular while extending only the thread.
 let bodyH=Math.min(h,w*img.h/img.w),top=a.pivot[1]*h,bottom=a.mass[1]*h
 if(key==='string')stroke(g,[[w/2,top],[w/2,bottom]],'#32445a',1.8)
 else{
 let ref=key==='bob'?a.mass[1]:a.pivot[1]
 let factor=bodyH*img.w/img.h
 g.drawImage(image,(w-factor)/2,(h-bodyH)*ref,factor,bodyH)
 }
 g.restore();continue
 }
 if(n===83){
 let face=key==='right'?a.faceR[0]:a.faceL[0],width=Math.min(w,.96*z)
 g.drawImage(image,(w-width)*face,0,width,h);g.restore();continue
 }
 if(n===1){
 // Keep the hanging hole intact. Recalibrate the scale in metres.
 let A=at('zero')[0],B=at('end')[0],right=Math.min(.165*h*img.w/img.h,.4*w)
 g.drawImage(image,0,0,img.w*.83,img.h,0,0,B,h)
 g.drawImage(image,.83*img.w,0,.17*img.w,img.h,B,0,right,h)
 g.fillStyle='#ffedc0';g.fillRect(A,.115*h,B-A,.52*h)
 let unit=z>320?.01:z>80?.05:z>22?.1:1
 for(let j=0;j<1200&&j*unit<=(B-A)/z+.00001;j++){
 let X=A+j*z*unit
 stroke(g,[[X,h*.13],[X,h*(j%5?.35:.61)]],'#263849',1)
 if(h>24&&!(j%5)){g.font='10px Arial';g.fillStyle='#202b30';g.textAlign='left';g.fillText(+(j*unit*100).toFixed(2),X+2,h*.82)}
 }
 g.restore();continue
 }
 if([19,24,31,48,57,58,62].includes(n)){
 let [L,R]=({19:[.23,.767],24:[.246,.754],31:[.184,.816],48:[.211,.789],57:[.209,.776],58:[.168,.832],62:[.164,.834]})[n]
 let [lo,hi]=({19:[a.start?.[0],a.end?.[0]],57:[a.driver?.[0],a.clamp?.[0]],62:[.055,.945]})[n]||[a.left?.[0],a.right?.[0]]
 let t=Math.min(h*img.w/img.h,(hi-lo)*w/(L-lo+hi-R+.03)),x=lo*w+(L-lo)*t,y=hi*w-(hi-R)*t
 const part=(a,b,X,Y)=>{if(Y>X)g.drawImage(image,a*img.w,0,(b-a)*img.w,img.h,X,0,Y-X,h)}
 if(key==='right'||key==='stop'){g.drawImage(image,hi*(w-t),0,t,h)}
 else if(key==='left'){g.drawImage(image,lo*(w-t),0,t,h)}
 else{
 part(0,L,x-L*t,x)
 if(n===24){
 let step=Math.max(1,(R-L)*t)
 for(let j=x;j<y;j+=step)part(L,L+(R-L)*Math.min(1,(y-j)/step),j,Math.min(y,j+step)+.4)
 }else part(L,R,x-.4,y+.4)
 part(R,1,y,y+(1-R)*t)
 }
 g.restore();continue
 }

 g.drawImage(image,0,0,w,h)
 g.restore()
 }
 if(n===86){display('displayL',d.U??p.U,.22);display('displayR',d.I,.22)}
 if(n===93)display('lcd',d.read,.56)
 if(n===94)display('screen',d.read,.31,.09)
 if(n===116)display('display',p.f)
 if(n===89&&!practice){
 let e=clamp(Math.floor(Math.log10(p.R))-1,-2,9),val=Math.min(99,Math.round(p.R/10**e))
 let colors=['#13191f','#74351c','#d72628','#fc8421','#f6d83b','#19944b','#1e6ccb','#884bac','#999','#fff']
 ;[Math.floor(val/10),val%10,e,-1].forEach((v,i)=>{g.fillStyle=colors[v]||(v===-1?'#d49c33':'#aaa');g.fillRect(w*(.32+i*.11),.12*h,.034*w,.76*h)})
 }
 if(n===6)display('display',d.read??0,.34,.2)
 if(n===8)display('display',d.read??0,.48,.13)
 if(n===16&&ui.color){circle(g,[w/2,h/2],.424*w,['','#e94c4377','#198a7677','#694eaa77','#e89f1c77'][ui.color])}
 if(n===68&&Number.isFinite(d.read)){
 let tr=trails[o.i]||(trails[o.i]=[])
 if(!tr.length||tr[tr.length-1][1]!==s.t)tr.push([d.read,s.t])
 if(tr.length>65)tr.shift()
 let max=Math.max(.001,...tr.map(row=>abs(row[0])))
 stroke(g,tr.map(([val],j)=>[w*(.12+j*.0075),h*(.43-.182*val/max)]),'#75f7b9',1.4)
 }
 if(n===78&&d._D){
 let beam=s.o.find(v=>v.k===69||v.k===70)?.p.wave||600e-9
 let tint=beam<5e-7?'#346cea':beam<5.8e-7?'#1fb361':'#ff7434'
 let count=d._order===77?2:8
 for(let j=0;j<150;j++){
 let u=(j/149-.5)*p.l,t=PI*d._ratio*u/hypot(u,d._D)
 g.globalAlpha=.08+.92*(abs(sin(t))<1e-9?1:(sin(count*t)/(count*sin(t)))**2)
 let Y=h*origin[1]+u*z;stroke(g,[[w*.2,Y],[w*.65,Y]],tint,Math.max(1,p.l*z/120))
 }
 g.globalAlpha=1
 }
 if(n===80)display('screen',d.read,.28,.14)
 if(n===81)display('center',p.q>0?'+':p.q<0?'−':'0',.4,.6)
 if(n===99&&d.P>0&&!hit)glow(g,...at('heatCenter'),.35*w,Math.min(1,d.P/30))
 if(n===106){display('set',p.T,.24,.11);display('actual',network(s)(o).find(x=>x.d.T)?.d.T,.24,.11)}
 if(n===115)display('display',d.read,.32,.115)
 if(n===119){
 let N=Math.min(p.amount,140),left=Math.round((q.n??p.amount)*N/p.amount)
 for(let i=0;i<N;i++){
 let r=.319*w*Math.sqrt((i+.5)/N)
 circle(g,plus([w*.5,h*.5],polar(r,i*2.39996)),Math.max(.6,w*.019),i<left?'#f79238':'#259890','#254257',.64)
 }}
 if(n===120){display('screen',d.read??0,.38,.13);if(network(s)(o,119).some(t=>t.d.events))circle(g,at('pulse'),.032*w,'#ff4333')}

 g.restore()
}
let buffer,test
export function hitTest(o,s,cam,P,touch=false){
 const m=model(o,s),z=cam.z,R=touch?11:5
 if(!probes[o.k]&&o.k!==94&&dist(P,cam.to([m.x,m.y]))>z*hypot(m.w,m.h)*1.2+R)return false
 if(!test){test=document.createElement('canvas');test.width=test.height=25}
 const g=test.getContext('2d',{willReadFrequently:true})
 g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,25,25);g.translate(12-P[0],12-P[1])
 sprite(g,o,s,cam,true)
 let data=g.getImageData(12-R,12-R,2*R+1,2*R+1).data
 for(let i=3;i<data.length;i+=4)if(data[i]>55)return true
 return false
}

// Tangents wrap around the far side of the pulley. The ideal constraint
// still uses a point pulley, consistent with v1.
export function wrapRope(g,rope,wheel,s,cam,preview=false){
 let m=model(rope,s),P=cam.to(pos(wheel)),r=wheel.p.r*cam.z
 let [a,b]=[m.start,m.end].map(x=>cam.to(x))
 let angle=p=>atan2(p[1]-P[1],p[0]-P[0]),beta=p=>Math.acos(clamp(r/(dist(P,p)||.01),0,1))
 let best
 for(let sign of [1,-1]){
 let t=angle(a)+sign*beta(a),end=angle(b)-sign*beta(b)
 let turn=((end-t)*sign+4*PI)%(2*PI)
 if(!best||turn<best.turn)best={turn,t,sign}
 }
 const pts=[a,...Array.from({length:40},(_,i)=>plus(P,polar(r,best.t+best.sign*best.turn*i/39))),b]
 stroke(g,pts,preview?'#29b09a':'#344251',preview?6:4)
 stroke(g,pts,preview?'#baffdf':'#dc9750',2.2)
 for(let p of [a,b])circle(g,p,4,'#d69439','#293f4d')
}
