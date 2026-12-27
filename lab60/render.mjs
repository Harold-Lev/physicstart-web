import {catalog as C,moving,electric,meter,units} from './catalog.mjs'
import {find,network,compatible} from './scene.mjs'
import {sample,stringAt} from './waves.mjs'
import {trace,vertices} from './light.mjs'
import {magnetic} from './field.mjs'
import {electro} from './electric.mjs'
const {PI,sin,cos,hypot,atan2,abs}=Math,blue='#368fda',red='#ef6957',mint='#31b09b',sun='#f5b543',ink='#243248'
export function point(o,u,z){let n=C[o.k].ports;return [o.p.x+(n===1?0:(u%2?30:-30)/z),o.p.y+(n===1?26:n===4?(u<2?16:-16):0)/z]}
function pen(g){
 const path=(pts,color=ink,w=2,fill)=>{if(!pts.length)return;g.beginPath();for(let [x,y] of pts)g.lineTo(x,y);if(fill){g.fillStyle=fill;g.fill()}g.strokeStyle=color;g.lineWidth=w;g.stroke()}
 const line=(x,y,u,v,c,w)=>path([[x,y],[u,v]],c,w)
 const dot=(x,y,r,c,stroke=ink)=>{g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=c;g.fill();g.strokeStyle=stroke;g.lineWidth=1.6;g.stroke()}
 const rect=(x,y,w,h,c,edge=ink)=>{g.fillStyle=c;g.fillRect(x,y,w,h);g.strokeStyle=edge;g.lineWidth=1.6;g.strokeRect(x,y,w,h)}
 const label=(v,x,y,c=ink,n=12)=>{g.fillStyle=c;g.textAlign='center';g.font='600 '+n+'px system-ui';g.fillText(v,x,y)}
 const arrow=(x,y,u,v,c)=>{if(hypot(u,v)<.01)return;let a=atan2(v,u);line(x,y,x+u,y+v,c);for(let b of [a+.5,a-.5])line(x+u,y+v,x+u-6*cos(b),y+v-6*sin(b),c)}
 return {path,line,dot,rect,label,arrow}
}
const symbols='|↔|↔|⊢|µ|∠|kg|F|s|⋮|x|v|a|F|V|↝|●|■|▥|╱|━|◢|⊥|⊣|∿|⊙|⊙|kg|↗|M|✣|∿|↔|⇥|△|━|⊕|⟳|Σ|═|P|▥|ρ|⇅|p|U|H|F|→|φ|x|y|b|f|⇄|T|Δx|∿|≋|∿|≈|◉|▬|⋮|Y|◀|♪|↔|∿|☀|➜|┃|)|()|)(|△|▯|Ⅱ|┃|≡|Φ|+|q|Ⅱ|V|±|DC|—|⤴|R|R↗|×|A|V|A/V|Ⅱ|─|T|Q|R|∪|Q|❄|p|V|p|T|NS|U|N|⁙|∿|Fe|↗|G|B|∿|∩|Ⅱ|N|#'.split('|')
function glyph(g,k,p,d,scale=1){
 let {line,path,dot,rect,label,arrow}=pen(g),col=[sun,blue,mint,blue,mint,blue,sun,red,red,mint,sun,blue][C[k].group]
 g.save();g.scale(scale,scale);g.lineJoin='round';g.lineCap='round'
 if([16,32,33,43,81,82,61,69,119].includes(k)){dot(0,0,16,col);dot(-5,-6,4,'#ffffffaa','#ffffff00');if(k>=81)label(k===119?'N':p.q>0?'+':'−',0,5)}
 else if(k<=4){rect(-21,-7,42,14,'#ffe098');for(let i=-18;i<=18;i+=3)line(i,-6,i,i%6?-2:2,ink,1);if(k>=3)for(let x of [-15,8])line(x,-10,x,13,ink,3)}
 else if(k===18||k===17||k===27){rect(-16,-13,32,25,col);if(k===18)for(let x of [-10,10])dot(x,11,5,'#fff');else label(k===27?'kg':'m',0,4)}
 else if([19,20,21,34,35,39].includes(k)){if([21,34].includes(k))path([[-16,9],[16,-11],[16,9],[-16,9]],ink,2,'#95d3cf');line(-20,8,20,[21,34].includes(k)?-13:8,ink,4)}
 else if([31,50,51,54,57,58,111,117].includes(k)){path(Array.from({length:45},(_,i)=>[i-22,9*sin(i*.75)]),mint,3)}
 else if([22,23,49].includes(k)){path([[-18,15],[0,15],[0,-15],[14,-15]],ink,3);line(11,-15,15,4);dot(15,7,6,red)}
 else if([41,42,44,45,46,48,98,100,103,104].includes(k)){rect(-14,-5,28,18,'#8cd4f5');path([[-15,-15],[-15,14],[15,14],[15,-15]],ink,2);label(symbols[k],0,7)}
 else if(k===107||k===108){rect(-20,-9,20,18,red);rect(0,-9,20,18,blue);label('N',-10,4);label('S',10,4)}
 else if(k===75){path([[-17,14],[0,-16],[17,14],[-17,14]],ink,2,'#98defa')}
 else if(electric(k)){
 line(-28,0,28,0,ink)
 if(k===87||k===88){if(k===88&&!p.on){rect(-8,-3,18,6,'white','white');line(-9,0,9,-10)}dot(-17,0,3,col);dot(17,0,3,col)}
 else if([85,95].includes(k)){for(let x of [-4,4]){let h=k===95||x<0?15:8;line(x,-h,x,h,red,4)}label('+',-14,-5)}
 else if(k===91||meter(k)||k===116){dot(0,0,15,k===91&&abs(d.P||0)>.001?'#ffda45':'#fff1cc');label(symbols[k],0,5)}
 else {rect(-16,-9,32,18,'#ffceac');label(symbols[k],0,4)}
 }
 else if(meter(k)){dot(0,0,17,'#fff3d6');line(-10,-7,0,-12,red);label(symbols[k],0,7)}
 else {rect(-16,-13,32,26,col);label(symbols[k]||k,0,5)}
 g.restore()
}
export function icon(c,k){let g=c.getContext('2d');g.translate(35,30);glyph(g,k,C[k].values,{},1.28)}
export function paint(canvas,s,view,sel,flags,trails,low,join){
 let W=canvas.clientWidth,H=canvas.clientHeight,ratio=low?1:Math.min(devicePixelRatio,2)
 if(!W||!H)return
 if(canvas.width!==Math.round(W*ratio)||canvas.height!==Math.round(H*ratio)){canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio)}
 let g=canvas.getContext('2d'),{line,path,dot,rect,label,arrow}=pen(g),[cx,cy,z]=view,X=x=>W/2+(x-cx)*z,Y=y=>H/2-(y-cy)*z,on=i=>flags.includes(i),net=network(s),dark=document.documentElement.dataset.theme==='dark',paper=dark?'#152334':'#f8faf6',fg=dark?'#d2e6ec':ink
 g.setTransform(ratio,0,0,ratio,0,0);g.fillStyle=paper;g.fillRect(0,0,W,H)
 let step=z<24?5:z<55?2:z<160?1:.25
 if(on(0)){
 for(let x=X(0)%(z*step);x<W;x+=z*step){line(x,0,x,H,dark?'#26394c':'#dfe9e5',1);label(+((x-X(0))/z).toFixed(2),x,H-7,fg,10)}
 for(let y=Y(0)%(z*step);y<H;y+=z*step){line(0,y,W,y,dark?'#26394c':'#dfe9e5',1);label(+((Y(0)-y)/z).toFixed(2),14,y-3,fg,10)}
 line(X(0),0,X(0),H,'#80a5a8',1.3);line(0,Y(0),W,Y(0),'#80a5a8',1.3)}
 if(!s.o.length){label('Chọn dụng cụ để bắt đầu',W/2,H/2,fg,16);label('Kéo từ kho hoặc chạm tên dụng cụ',W/2,H/2+25,fg,12)}
 for(let n of [10,11])if(on(n)||n===11&&s.o.some(o=>o.k===110)){
 for(let x=26;x<W;x+=low?60:37)for(let y=26;y<H;y+=low?60:37){
 let [a,b]=(n===10?electro:magnetic)(s,cx+(x-W/2)/z,cy+(H/2-y)/z),m=hypot(a,b)
 if(m)arrow(x,y,13*a/m,-13*b/m,n===10?'#e47471':'#41aba6')
 }}
 for(let {k,p} of s.o)if(k===41)rect(X(p.x-p.l/2),Y(p.y+p.h),p.l*z,p.h*z,'#339ae743',blue)
 if(s.o.some(o=>o.k>=69&&o.k<=80))for(let [x,y,u,v,w,power] of trace(s))line(X(x),Y(y),X(u),Y(v),'hsl('+Math.max(0,260-(w*1e9-380)*.85)+',85%,50%)',power>.2?2:1)
 for(let [i,a,j,b] of s.links){
 let o=find(s,i),q=find(s,j),[x,y]=point(o,a,z),[u,v]=point(q,b,z),wire=electric(o.k)&&electric(q.k)
 g.setLineDash(wire?[]:[4,4]);line(X(x),Y(y),X(u),Y(v),wire?mint:'#849baf',wire?3:1);g.setLineDash([])
 if(wire){let I=(a%2?1:-1)*(o.d.I||0);if(I&&on(12)){let l=hypot(u-x,v-y)||1;arrow(X((x+u)/2),Y((y+v)/2),15*Math.sign(I)*(u-x)/l,15*Math.sign(I)*(y-v)/l,fg)}
 if(I&&on(13))for(let f=0;f<5;f++){let r=((f/5-s.t*Math.sign(I))%1+1)%1;dot(X(x+(u-x)*r),Y(y+(v-y)*r),3,blue)}}
 }
 for(let o of s.o){
 let {k,p,d,i}=o,x=X(p.x),y=Y(p.y),c=cos(p.a),a=sin(p.a),l=(p.l||0)*z*.5,selected=sel.includes(i)
 if(selected)dot(x,y,23,'#38ae9b25',mint)
 if(on(14)&&d.T)dot(x,y,26,'rgba('+(d.T>300?'245,105,65':'65,169,255')+',0.26)','#0000')
 if([6,19,20,21,34,35,39].includes(k)){l=l||z/2;line(x-l*c,y+l*a,x+l*c,y-l*a,fg,6);line(x-l*c,y+l*a-2,x+l*c,y-l*a-2,mint,3);dot(x,y,5,sun)}
 else if(k===37||k===25||k===26){dot(x,y,l||p.r*z,'#85c8cd',fg);line(x,y,x+(l||p.r*z)*c,y-(l||p.r*z)*a,fg)}
 else if(k>=71&&k<=80){let pts=vertices(o).map(([u,v])=>[X(u),Y(v)]);if(pts.length>2)pts.push(pts[0]);path(pts,k===78?fg:blue,4,'#84cefa62');dot(x,y,5,sun)}
 else if(k===83){for(let sign of [-1,1])line(x+sign*l*c-l*a,y-sign*l*a-l*c,x+sign*l*c+l*a,y-sign*l*a+l*c,sign>0?blue:red,5);dot(x,y,4,fg)}
 else if(k===60){
 let n=low?22:38,r=p.l*z/n
 for(let j=0;j<n;j++)for(let b=0;b<n;b++){let u=sample(s,p.x+(j/n-.5)*p.l,p.y+(b/n-.5)*p.l);g.fillStyle='rgba('+(u>0?'31,126,234':'30,186,156')+','+Math.min(.9,.1+abs(u)*3)+')';g.fillRect(x-l+j*r,y+l-b*r,r+1,r+1)}
 dot(x,y,4,blue)
 }
 else if([57,58,67].includes(k)&&d.f){let pts=Array.from({length:141},(_,j)=>{let v=stringAt(o,j*p.l/140,s.t)*z;return [x-l+2*l*j/140+(k===58?v:0),y-(k===58?0:v)]});path(pts,blue,2);if(k===58)for(let [u] of pts)line(u,y-8,u,y+8,mint,1);dot(x,y,5,red)}
 else if(k===62||k===63||k===9){let gap=k===63?p.gap*z/2:0;for(let f of [-1,1])line(x-f*gap*a,y-f*gap*c,x-f*l*a,y-f*l*c,k===9?red:fg,3);dot(x,y,4,sun)}
 else{
 if([59,61,64,65].includes(k)&&d.lambda){for(let j=0;j<6;j++){let r=((s.t*d.f)%1+j)*d.lambda*z;if(r<1200){g.beginPath();g.arc(x,y,r,0,7);g.strokeStyle='#279ca655';g.stroke()}}}
 if([49,50,51,54].includes(k)&&d.x!==undefined){line(x,y,X(d.x),Y(d.y),fg,2);dot(X(d.x),Y(d.y),10,red)}
 if(k===24||k===31){let ends=net(o).filter(b=>moving(b.k)||[22,23,25,36].includes(b.k));let r=ends.find(b=>[25,26].includes(b.k));if(r)ends=[...ends.filter(b=>b!==r).slice(0,1),r,...ends.filter(b=>b!==r).slice(1)]
 for(let j=1;j<ends.length;j++){let A=ends[j-1].p,B=ends[j].p;path(Array.from({length:41},(_,n)=>[X(A.x+(B.x-A.x)*n/40)+(k===31?sin(n*PI/2)*5:0),Y(A.y+(B.y-A.y)*n/40)+(k===31?sin(n*PI/2)*5:0)]),fg,2)}}
 g.save();g.translate(x,y);if(!electric(k))g.rotate(k===109?-(d.a||0):-p.a);glyph(g,k,p,d,moving(k)?Math.max(.4,p.r*z/16):1);g.restore()
 }
 if(k===78&&d._D){
 // Relative intensity for equally spaced coherent slits, normal incidence.
 let n=d._order===77?2:8
 for(let j=0;j<160;j++){
 let u=(j/159-.5)*p.l,q=PI*d._ratio*u/hypot(u,d._D)
 let intensity=abs(sin(q))<1e-9?1:(sin(n*q)/(n*sin(q)))**2
 g.globalAlpha=.1+.9*intensity
 let r=u*z;line(x-r*a-4*c,y-r*c+4*a,x-r*a+10*c,y-r*c-10*a,red,Math.max(2,p.l*z/150))
 }
 g.globalAlpha=1
 }
 if(k<=5){
 const [A,B]=net(o)
 if(A&&B){
 const u=X(A.p.x),v=Y(A.p.y),w=X(B.p.x),b=Y(B.p.y)
 if(k===5){line(x,y,u,v,sun);line(x,y,w,b,sun);g.beginPath();g.arc(x,y,22,atan2(v-y,u-x),atan2(b-y,w-x));g.strokeStyle=sun;g.stroke()}
 else{line(u,v,w,b,sun,4);let length=hypot(w-u,b-v)||1,step=Math.max(1,Math.floor(length/12))
 for(let j=0;j<=Math.min(300,step);j++){let ax=u+j*(w-u)/step,ay=v+j*(b-v)/step;line(ax,ay,ax-7*(b-v)/length,ay+7*(w-u)/length,fg,1)}}
 }}
 if(k===68&&Number.isFinite(d.read)){
 let trace=trails[i]||(trails[i]=[])
 if(!trace.length||trace[trace.length-1][1]!==s.t)trace.push([d.read,s.t])
 if(trace.length>75)trace.shift()
 let max=Math.max(.00001,...trace.map(a=>abs(a[0])))
 rect(x+21,y-18,80,36,ink,mint);path(trace.map(([v],j)=>[x+24+j,y-15*v/max]),mint,1.5)
 }
 if(k===38&&d.F!==undefined){arrow(x,y,d.F*6*cos(d.a),-d.F*6*sin(d.a),red)}
 if(k===45&&d.s!==undefined){
 let dh=Math.max(-18,Math.min(18,d.s/p.h*9))
 path([[x-16,y-26+dh],[x-16,y+18],[x+16,y+18],[x+16,y-26-dh]],blue,6)
 }
 if(k===110){
 for(let dx=-48;dx<=48;dx+=12)for(let dy=-48;dy<=48;dy+=12){
 let [u,v]=magnetic(s,p.x+dx/z,p.y-dy/z),r=hypot(u,v);if(!r)continue
 let ax=x+dx,b=y+dy;line(ax-u/r*4,b+v/r*4,ax+u/r*4,b-v/r*4,fg,1.6)
 }}
 if(k===84){let ang=Math.atan((d.U||0)/1000);for(let m of [-1,1])line(x,y+10,x+m*24*sin(ang),y+10+24*cos(ang),sun,3)}
 if(moving(k)||d.x!==undefined){
 let trail=trails[i]||(trails[i]=[]),rx=d.x??p.x,ry=d.y??p.y
 if(!trail.length||s.t-trail[trail.length-1][2]>.025)trail.push([rx,ry,s.t])
 if(trail.length>150)trail.shift()
 if(on(7))path(trail.map(([a,b])=>[X(a),Y(b)]),'#269b97aa',1.5)
 if(on(8))trail.forEach(([a,b],j)=>{if(j%10===0)dot(X(a),Y(b),3,'#438daa44',blue)})
 if(on(3)&&d.vx!==undefined)arrow(x,y,p.vx*15,-p.vy*15,blue)
 if(on(4)&&d.ay!==undefined)arrow(x,y,d.ax*7,-d.ay*7,sun)
 if(on(5)&&d._x!==undefined)arrow(x,y,d._x*6,-d._y*6,red)
 if(on(6)&&d._gx!==undefined){arrow(x,y,d._gx*6,-d._gy*6,'#9370db');arrow(x,y,(d._x-d._gx)*6,-(d._y-d._gy)*6,mint)}
 if(on(9)){line(x-6,y,x+6,y,fg);line(x,y-6,x,y+6,fg)}
 }
 if(on(1))label((o.fixed?'⊞ ':'')+'#'+i+' '+C[k].name,x,y-35,fg,11)
 let key='read'in d?'read':s.e.manual?undefined:moving(k)?'v':Object.keys(d).find(j=>!j.startsWith('_'))
 if(o.warn)label('!',x+19,y-18,red,17)
 if(on(2)&&key&&Number.isFinite(d[key])&&(!s.e.manual||meter(k)))label(key+' '+Number(d[key].toPrecision(4))+' '+(key==='read'?o.unit||'':units[key]||''),x,y+45,fg,11)
 if(on(15)&&!s.e.manual&&Number.isFinite(d.E))label(Number(d.E.toPrecision(3))+' J',x,y+60,red)
 for(let j=0;j<C[k].ports;j++){
 let [u,v]=point(o,j,z),match=join&&find(s,join.i)&&compatible(find(s,join.i),o)
 dot(X(u),Y(v),match?8:5,match?sun:paper,selected?red:mint)
 if(selected&&C[k].ports>1)label('ABCD'[j],X(u),Y(v)-9,fg,10)
 }
 }
 label(step+' m / ô',W-47,H-23,fg,10)
}
