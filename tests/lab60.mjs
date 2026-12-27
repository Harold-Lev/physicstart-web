import assert from 'node:assert/strict'
import {empty,add,connect,clock,copy} from '../lab60/scene.mjs'
import {mechanics} from '../lab60/mechanics.mjs'
import {liquid} from '../lab60/liquid.mjs'
import {meters} from '../lab60/meters.mjs'
let s,o,a,b
const init=()=>s=empty(),put=(k,p={})=>{let v=add(s,k);Object.assign(v.p,p);return v},link=(a,b,u=0,v=0)=>connect(s,a,b,u,v)
function test(name,value,expected,eps=1e-8){assert.ok(Math.abs(value-expected)<=eps,name+' '+value+' expected '+expected);console.log(name,value,expected,eps)}
let solvers=[liquid,mechanics,meters]
const run=(n=1,h=1/240)=>{while(n--)clock(s,h,solvers)}
init();o=put(16);run(480);test('01',o.p.y,-19.62);test('05',o.d.E,0)
init();s.e.g=0;o=put(17,{m:2,fx:10});run();test('02',o.d.ax,5)
init();a=put(22);b=put(27,{x:1.1});o=put(31,{k:100});link(o,a);link(o,b);run();test('03',o.d.F,10)
init();s.e.g=0;a=put(16,{vx:3,m:2});b=put(16,{x:.44,vx:-1});run();test('04',a.p.vx*2+b.p.vx,5)
init();a=put(49,{a:.01});o=put(55);link(a,o);run(1500);test('06',o.d.read,2.006,.001)
init();put(41);o=put(43,{y:1});run();test('14',o.d.buoyancy,19.62)
import {electricity} from '../lab60/electric.mjs'
solvers.unshift(electricity)
function parallel(a,b){link(a,b);link(a,b,1,1)}
init();a=put(85,{ri:0});b=put(89);parallel(a,b);run();test('07',b.d.I,2)
o=put(89);parallel(a,o);run();test('08',-12/a.d.I,3);test('09',a.d.I+b.d.I+o.d.I,0)
function rc(n){init();a=put(85,{ri:0});b=put(89,{R:10});o=put(95,{C:.1});link(a,b);link(b,o,1,0);link(o,a,1,1);run(n,1/n);let U=o.d.U;a.p.U=0;run(n,1/n);test('10b',o.d.U,U/Math.E,.012);return Math.abs(U-12*(1-1/Math.E))}
let e1=rc(240),e2=rc(480);test('10a',e1,0,.012);assert.ok(e2<e1)
init();a=put(85,{ri:0});b=put(86,{ri:0,U:4});parallel(a,b);run();assert.match(a.warn,/suy biến/)
init();a=put(85);b=put(87);parallel(a,b);run();assert.match(a.warn,/Ngắn/)
import {trace,light} from '../lab60/light.mjs'
import {waves} from '../lab60/waves.mjs'
solvers.push(light,waves)
init();a=put(70,{a:.3});b=put(71,{x:1});run();test('11',b.d.a,Math.PI-.3)
b.k=76;b.p.n=1.5;let line=trace(s)[1];test('12',Math.atan2(line[3]-line[1],line[2]-line[0]),Math.asin(Math.sin(.3)/1.5))
init();a=put(61,{f:5,c:10});run();test('13',a.d.lambda*5,10)
import {thermal} from '../lab60/thermal.mjs'
import {field,magneticForce} from '../lab60/field.mjs'
import {particle} from '../lab60/particle.mjs'
solvers.unshift(field);solvers.push(thermal,particle,magneticForce)
init();a=put(98,{T:300,cp:100,G:200});b=put(101,{T:400,cp:100,G:200});link(a,b);run(1100);test('15',a.d.T,350,.001);test('15Q',a.d.Q+b.d.Q,0)
init();a=put(104);run(240);test('16',a.d.p*a.d.V,a.p.mol*8.314462618*a.p.T)
init();a=put(107,{x:-1,vx:.1});b=put(111);run(2);let em=b.d.emf;a.p.vx=-.1;run();assert.ok(em*b.d.emf<0);test('17',b.d.emf,-em)
init();a=put(119,{half:1});b=put(120,{eff:1});link(a,b);run(480);test('18',a.d.expected,250);test('18n',a.d.left+b.d.count,1000)
import {catalog,electric} from '../lab60/catalog.mjs'
import {decode} from '../lab60/files.mjs'
import {sample} from '../lab60/waves.mjs'
import {stats} from '../lab60/records.mjs'
function pack(){return JSON.stringify({schema:'physlab',version:1,scene:s,start:copy(s),name:'Phòng',view:[0,0,70],note:'',data:[]})}
solvers=[field,electricity,magneticForce,liquid,mechanics,waves,light,thermal,particle,meters]
for(let k=1;k<=120;k++){
 init()
 o=put(k);a=put(k,{x:3});assert.notEqual(a.p,o.p);assert.notEqual(a.s,o.s)
 let f=decode(pack());assert.deepEqual(f.scene,s);s.o.pop()
 const target=(j,p)=>{let v=put(j,p);link(o,v);return v}
 let check=(ok)=>assert.ok(ok,'Tool '+k+' '+JSON.stringify(o.d))
 if(k<5){target(16,{r:.01});run();check(o.d.read===.02)}
 else if(k===5){target(16,{x:1});target(17,{y:1});s.e.g=0;run();check(o.d.read===Math.PI/2)}
 else if(k===6){target(16,{y:.22});run();check(o.d.read===1)}
 else if([7,10,11,12,13,40,56].includes(k)){target(16,{x:1,vx:1,fx:1});run();check(o.d.read>0)}
 else if(k===8){run();check(o.d.read>0)}
 else if(k===9){target(16,{x:-.01,vx:1});run(5);check(Math.abs(o.d.read-.01)<1e-7)}
 else if(k===14){target(41);run();check(o.d.read===8)}
 else if(k===15||k===68){target(61);run(3);check(o.d.read>0)}
 else if([16,17,18,27].includes(k)){run();check(o.p.vy<0)}
 else if([19,20,21,39].includes(k)){a=put(18,{x:-.22*Math.sin(o.p.a),y:.22*Math.cos(o.p.a)});run();check(a.d.N>0)}
 else if([22,23,29].includes(k)){a=target(16);run();check(a.p.vy===0)}
 else if(k===24||k===31){target(22);target(16,{y:-o.p.l-(k===31?.1:0)});run();check(o.d.F>0)}
 else if(k===25||k===26){a=target(24,{l:2});link(a,put(27,{y:-1}));link(a,put(27,{y:1}));run();check(k===26?o.p.vy<0:a.d.s===0)}
 else if(k===28||k===30){a=target(16);run();check(a.p.vx>0)}
 else if(k===32||k===33){a=put(16,{x:-.44,vx:2,e:1});run();check(Math.abs(o.p.vx-(k===32?2:1))<1e-9)}
 else if([34,35,36,37].includes(k)){a=k===36?target(37):o;if(k!==36)target(36);a.p.tau=1;run();check(a.p.w>0)}
 else if(k===38){target(30);target(30,{a:Math.PI/2});run();check(o.d.F>7)}
 else if(k===41||k===42){a=k===41?o:target(41);if(k===42)o.p.rho=900;run();check(a.d.p>s.e.pressure&&a.d.rho===(k===42?900:1000))}
 else if(k===43||k===44){put(41,{y:-1});run();check(k===43?o.d.buoyancy>0:o.d.read>s.e.pressure)}
 else if(k===45){put(41,{y:-1});target(44);run();check(Math.abs(o.d.s-1)<1e-10)}
 else if(k===46||k===48){a=target(41);b=target(41,{h:.5});run();check(o.d.flow>0&&Math.abs(a.p.h+b.p.h-2.5)<1e-9)}
 else if(k===47){run();check(Math.abs(o.d.F-15)<1e-10)}
 else if([49,50,51,54].includes(k)){if(k===54)target(50,{amp:.5});run(10);check(o.d.v!==0)}
 else if(k===52||k===53){a=k===52?target(16,{vx:1}):target(50,{amp:0});run(10);check(k===52?a.p.vx<1:a.d.v>0)}
 else if(k===55){target(50);run(800);check(o.d.read>1)}
 else if([57,58,67].includes(k)){target(59,{f:3});run(8);check(o.d.f===3&&o.d.lambda>0)}
 else if([59,61,64,65].includes(k)){run(3);check(Math.abs(o.d.s)>1e-8)}
 else if(k===60||k===66){put(61);run(10);check(o.d.s>0)}
 else if(k===62||k===63){put(61,{x:-1});s.t=1.05;let v=sample(s,1,.3);o.p.x=3;check(Math.abs(sample(s,1,.3)-v)>1e-7)}
 else if(k===69||k===70){put(78,{x:1});run();check(s.o[1].d.P>0)}
 else if(k>=71&&k<=80){put(70,{x:-2,y:.25});run();check(k===78||k===80?o.d.P===1:k===77||k===79?o.d.orders>1:'a'in o.d)}
 else if(k===81||k===82||k===84){put(81,{x:1});run();check(k===84?o.d.read>0:o.d.field>0)}
 else if(k===83){a=put(82);run();check(a.p.vx>0)}
 else if(k===118){a=put(116);b=put(89);parallel(o,a);link(o,b,2,0);link(o,b,3,1);run();check(o.d.U2>0&&Math.abs(o.d.U2/o.d.U-2)<1e-9)}
 else if(electric(k)){
 if([85,86,116].includes(k)){a=put(89);parallel(o,a);run();check(a.d.I>0)}
 else if([111,113].includes(k)){put(107,{x:-1,vx:1});parallel(o,put(89));run(4);check(Math.abs(o.d.I)>0)}
 else{a=put(85);b=put(89);link(a,o);link(o,b,1,0);link(b,a,1,1);run(4);check(b.d.I>0)}
 }
 else if(k===97||k===105){target(k===97?101:103);run();check(o.d.read>0)}
 else if([98,100,101,102].includes(k)){target(101,{T:450});run();check(o.d.T>o.p.T)}
 else if(k===103||k===104){run();check(o.d.p>0)}
 else if(k===106){a=target(98,{T:280});run();check(a.d.T>280)}
 else if(k===107||k===108){a=put(109,{x:1});run();check(a.d.B>0)}
 else if(k===112){target(111);put(107,{x:1});run();check(s.o[1].d.flux>0)}
 else if([109,110,115].includes(k)){put(108);run();check(o.d.B>0)}
 else if(k===119){run();check(o.d.activity>0)}
 else if(k===120){target(119);run(100);check(o.d.count>0)}
 else assert.fail('missing '+k)
 decode(pack())
 console.log('tool',k,'OK')
}
init();put(16);const good=pack()
for(let update of [f=>f.scene.o[0].p.x=null,f=>f.scene.links=[[1,0,2,0]],f=>f.version++,f=>f.scene.e.dt=0,f=>f.scene.o[0].p.m=0,f=>f.scene.o=Array(81).fill(f.scene.o[0]),f=>f.note='x'.repeat(6100),f=>f.scene.o[0].p.r='NaN']){
 let f=JSON.parse(good);update(f);assert.throws(()=>decode(JSON.stringify(f)))}
for(let t of ['Infinity','NaN','{','{"__proto__":{}}','['.repeat(20)+']'.repeat(20),'x'.repeat(4000001)])assert.throws(()=>decode(t))
let r=stats([0,1,2],[1,3,5],.05);assert.equal(r.R2,1);assert.equal(r.slope,2)
console.log('PASS schema and stats')
init();a=put(116,{f:5,U:6,ri:0});b=put(89,{R:3});parallel(a,b);run(12);test('AC peak',b.d.I,2)
init();a=put(86,{U:10,ri:0});b=put(117,{L:1,R:10});parallel(a,b);run(100,1/1000);test('RL',b.d.I,1-Math.exp(-1),.002)
init();a=put(85,{U:12,ri:0});b=put(99);parallel(a,b);o=put(100,{cp:100});link(b,o);run(240);test('heating',o.d.T,293.39)
init();a=put(85,{ri:0});b=put(89);o=put(93);parallel(a,b);parallel(a,o);run();test('V',o.d.read,12)
init();a=put(85,{ri:0});b=put(89);o=put(92);link(a,b);link(b,o,1,0);link(o,a,1,1);run();test('A',o.d.read,12/6.001)
import {refract} from '../lab60/light.mjs'
test('TIR',refract(Math.PI/3,0,1.5,1),2*Math.PI/3)
init();o=put(16);s.e.noise=1;a=put(11);link(a,o);run(2);assert.notEqual(o.d.vx,a.d.read)
console.log('PASS additional')
init();a=put(9);s.e.g=0;b=put(16,{x:-.5,vx:1,r:.1});link(a,b);run(180);test('Gate',a.d.duration,.2)
init();a=put(87);b=put(85,{ri:0});o=put(89);link(b,a);link(a,o,1,0);link(o,b,1,1);run();test('Wire',a.d.I,2)
init();a=put(70,{x:-1,wave:5e-7});put(77,{gap:.0001});b=put(78,{x:2});run();test('Young',b.d.spacing,.01)
