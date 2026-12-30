import assert from 'node:assert/strict'
import {camera,main,model,port,dist,plus,pos,sub,partners,ends,sockets} from '../lab60/geometry.mjs'
import {empty,add,clock,copy,network,connect,find,timeline} from '../lab60/scene.mjs'
import {attach,detach,suggest,settle,follow,beginMove} from '../lab60/assemble.mjs'
import {catalog as C,electric} from '../lab60/catalog.mjs'
import {mechanics} from '../lab60/mechanics.mjs'
import {meters} from '../lab60/meters.mjs'
import {liquid} from '../lab60/liquid.mjs'
import {electricity,electro} from '../lab60/electric.mjs'
import {thermal} from '../lab60/thermal.mjs'
import {magnetic,field} from '../lab60/field.mjs'
import {light} from '../lab60/light.mjs'
import {decode} from '../lab60/files.mjs'
import art from '../lab60/art.mjs'
const eq=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,a+' != '+b)
let s,cam
const run=(n=1)=>{while(n--)clock(s,s.e.dt,[field,electricity,liquid,mechanics,thermal,light,meters])}
const fix=(o,b,type)=>{
 let choices=suggest(s,o,cam,12),h=choices.find(h=>h.b===b&&h.type===type)
 assert.ok(h,'missing '+type+' '+choices.map(x=>x.type));settle(s,o,h)
}
const packet=s=>({schema:'physlab',version:1,scene:s,start:copy(s),name:'Thử',note:'',view:[0,0,78],channels:[],data:[]})
assert.equal(main.length,100)
for(let z of [39,78,156])for(let a of [0,Math.PI/2]){
 cam=camera([1,-.2,z],800,500)
 for(let k of main){
 s=empty();let o=add(s,k,.23,-1.8);o.p.a=a
 let m=model(o,s);assert.ok(m.w>0&&m.h>0,k)
 for(let t of Object.values(m.img.a))eq(dist(t,m.inverse(cam.from(cam.to(m.local(t))))),0)
 if(electric(k))for(let j=0;j<C[k].ports;j++){
 assert.ok(m.img.a[sockets[k][j]],k);eq(dist(port(o,j,s),m.anchor(sockets[k][j])),0)}
 }
 s=empty();let x=add(s,85),y=add(s,91);x.p.a=y.p.a=a;x.p.ri=0
 attach(s,x,y);attach(s,x,y,1,1);run();eq(y.d.I,2)
 s=decode(JSON.stringify(packet(s))).scene;detach(s,s.links[0]);run();eq(s.o[1].d.I,0)
 s=empty();let rail=add(s,19),cart=add(s,18,0,.22);fix(cart,rail,'plane')
 let A=add(s,12);let [dx,dy]=sub(model(cart,s).anchor('load'),model(A,s).anchor('base'));A.p.x+=dx;A.p.y+=dy
 fix(A,cart,'sensor');cart.p.vx=.8;run(15);assert.ok(cart.p.x>0);eq(cart.p.y,cart.p.r);eq(dist(model(A,s).anchor('base'),model(cart,s).anchor('load')),0)
 s=empty();let stand=add(s,22),cl=add(s,23,...model(stand,s).anchor('high'));fix(cl,stand,'rack')
 let spring=add(s,31,...model(cl,s).anchor('lower'));spring.p.k=100
 fix(spring,cl,'hang')
 let end=model(spring,s).end,load=add(s,27);[dx,dy]=sub(end,model(load,s).anchor('hook'));load.p.x+=dx;load.p.y+=dy-.04;fix(load,spring,'hook')
 load.p.y-=.1;run();eq(spring.d.F,10)
 let prev=cl.p.x;stand.p.x+=.5;follow(s);eq(cl.p.x,prev+.5);assert.ok(!load.fixed&&load.p.vy!==0)
 s=empty();let beam=add(s,35);beam.p.a=a;let ax=add(s,36,...model(beam,s).anchor('left'));fix(ax,beam,'pivot');beam.p.tau=2;run(20);eq(dist(model(beam,s).anchor('left'),pos(ax)),0);assert.ok(beam.p.w>0)
 s=empty();let string=add(s,24),pulley=add(s,25);fix(string,pulley,'pulley')
 let left=add(s,27,-.6,-.75),right=add(s,27,.6,-.75);attach(s,string,left);attach(s,string,right,1);right.p.m=2
 string.p.l=ends(s,string).reduce((d,p)=>d+dist(p,pos(pulley)),0);run();assert.ok(string.d.F>0&&right.p.vy<0)
 s=empty();let tank=add(s,41),ball=add(s,16,0,1);run();eq(ball.d.buoyancy,19.62)
 s=empty();let metal=add(s,101),sensor=add(s,97);fix(sensor,metal,'temp');run();eq(sensor.d.read,metal.p.T);beginMove(s,sensor,[sensor.i]);sensor.p.y+=3;run();assert.equal(sensor.d.read,undefined)
 console.log('Geometry, contacts, circuit, sensors, joints OK',z,a)
}
import {readFileSync} from 'node:fs'
const old=readFileSync(new URL('legacy61.physlab',import.meta.url),'utf8')
assert.deepEqual(decode(old),JSON.parse(old))
s=decode(old).scene;run();decode(JSON.stringify(packet(s)))
s=empty()
let mainCharge=add(s,81),before=electro(s,1,1),test=add(s,82,.5,.75)
assert.deepEqual(before,electro(s,1,1))
let plusCharge=add(s,81,-1)
run();assert.ok(test.d.field>0)
s=empty();let a=add(s,16),b=add(s,17,.42)
a.ui={sticky:1};a.p.vx=1;s.e.g=0;run(2);b.p.fx=2;run(48)
eq(a.p.vx,b.p.vx);eq(b.p.x-a.p.x,.44);assert.ok(a.p.vx>.5)
s=empty();let a1=add(s,16),b1=add(s,17,.42)
a1.p.e=0;a1.p.vx=1;s.e.g=0;run(2);b1.p.fx=2;run(48)
assert.ok(b1.p.x-a1.p.x>.44)
s=empty();let left=add(s,49,-1),right=add(s,49,1),sp=add(s,31)
left.p.a=-.08;right.p.a=0;sp.p.l=2;attach(s,sp,left);attach(s,sp,right,1)
run(60);assert.ok(Math.abs(right.p.w)>1e-4)
s=empty();let pend=add(s,49),timer=add(s,8)
timer.ui={periods:2};attach(s,timer,pend);run(1800);assert.ok(Math.abs(timer.d.read-2.014)<.005)
s=empty();let A=add(s,10),body=add(s,18,1,1);body.p.vx=-2;body.p.fx=1;attach(s,A,body)
A.ui={channel:1,zero:2};s.e.g=0;run();eq(A.d.v,body.p.vx);eq(A.d.read,body.p.vx);assert.ok(A.d.s<0&&body.d.P<0)
s=empty();let src=add(s,85),r1=add(s,89),r2=add(s,89);src.p.ri=0
for(let r of [r1,r2]){attach(s,src,r);attach(s,src,r,1,1)}
run();eq(src.d.I,-4);eq(r1.d.I,2);eq(r2.d.I,2)
s=empty();src=add(s,85);src.p.ri=0;let rheo=add(s,90)
rheo.ui={tap:.5};attach(s,src,rheo);attach(s,src,rheo,1,1);run();eq(rheo.d.I,4)
s=empty();let block=add(s,17),slope=add(s,21)
Object.assign(block.p,{x:-Math.sin(slope.p.a)*block.p.r,y:Math.cos(slope.p.a)*block.p.r})
fix(block,slope,'plane');run(8);assert.ok(block.p.vx<0&&block.d.N>0);assert.equal(s.links.length,0)
s=empty();let laser=add(s,70,-2,.27),lens=add(s,73),screen=add(s,78,1,0)
run();eq(screen.d.P,1);assert.ok(lens.d.a<0)
s=empty();let mag=add(s,107,-1,0),coil=add(s,111);mag.p.M=-500;mag.p.vx=.2
run(2);assert.ok(Math.abs(coil.d.emf)>0);assert.ok(magnetic(s,1,0)[0]<0)
s=empty();let U=add(s,108);eq(magnetic(s,0,0)[0],.05);U.p.a=Math.PI/2;eq(magnetic(s,0,0)[1],.05)
s=empty();let tip=add(s,115);tip.p.a=Math.PI/2;tip.ui={probeX:1.2,probeY:-.4};eq(dist(model(tip,s).anchor('hall'),pos(tip)),0)
let data=packet(s);data.scene.o[0].ui.probeX=100;assert.throws(()=>decode(JSON.stringify(data)))
console.log('v1, modes, fields, power, circuits, Hooke, refraction and input guards OK')
