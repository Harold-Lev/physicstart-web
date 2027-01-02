import assert from 'node:assert/strict'
import fs from 'node:fs'
import {setup,tick,readout,row,calculate} from '../lab62/model.mjs'
import {decode,validate} from '../lab60/files.mjs'
import {copy,clock} from '../lab60/scene.mjs'
import {solvers} from '../lab62/model.mjs'
const data=JSON.parse(fs.readFileSync(new URL('../lab62/seeds.json',import.meta.url)))
let cases=0
function near(a,b,t=.00001){assert.ok(Math.abs(a-b)<t,a+' vs '+b)}
function sim(d,p,seed=40){
 let a=setup(d,p,seed);while(!a.done)tick(a)
 validate(a.s)
 return a
}
for(let d of Object.values(data)){
 let before=JSON.stringify(d)
 for(let mode of ['observe','practice','explore']){
 const i=d.model,change=mode==='observe'?0:1,r=d.params[0]
 let a=sim(d,{[r.key]:r.values[change]}),t=row(a),[x,y,z,w]=t.values
 switch(i){
 case '10-01':near(y,20+x*.04905);break
 case '10-02':near(y,.1/a.p.speed);break
 case '10-03':near(y,Math.sqrt(2*x/9.81));break
 case '10-04':near(x,y);near(z,x*a.p.speed);break
 case '10-05':near(z,change?2:0);near(w,change?2:4);near(t.result,change?4:8);break
 case '11-01':near(x,y/10);break
 case '11-02':near(z/10,2*Math.PI*Math.sqrt(x/9.81),.003);break
 case '11-03':near(w/5,x*z/y*1e-3);break
 case '11-04':near(y,5/x);near(z,x/5);near(w,z+1);break
 case '11-05':near(w,change?0:6/Math.sqrt(1.1));break
 case '12-01':near(x*y,200);break
 case '12-02':near(y,x/300);near(z,100);break
 case '12-03':assert.ok(z>0);near(w,change?0:180);break
 case '12-04':assert.ok(a.series.some(r=>r[2]>0)&&a.series.some(r=>r[2]<0));near(z,0);break
 case '12-05':near(a.series[40][2],625);assert.ok(z<800&&z>450);break
 }
 if(mode==='practice'&&d.kind==='number'&&i!=='12-05')near(calculate(d,t.values),t.result,d.tolerance)
 if(mode==='explore'){
 let s=copy(a.begin);clock(s,s.e.dt,solvers);assert.ok(s.t>0)
 let f=decode(JSON.stringify({schema:'physlab',version:1,view:d.view,scene:s,name:d.title,note:'',data:[]}))
 f.scene.o[0].p.x+=1;assert.notEqual(f.scene.o[0].p.x,s.o[0].p.x)
 }
 let reset=setup(d,a.p,40);near(reset.t,0);assert.equal(JSON.stringify(d),before)
 cases++
 }
}
for(let [id,d] of Object.entries(data)){
 for(let p of d.params)for(let n of p.values){
 let a=sim(d,{[p.key]:n});assert.ok(row(a).values.every(Number.isFinite))
 if(id==='10-01')near(row(a).values[1],20+n*.04905)
 if(id==='10-02')near(row(a).values[1],.1/n)
 if(id==='12-01')near(row(a).values[1],200/n)
 if(id==='11-01')near(row(a).values[0],n/10)
 }}
let sum=0
for(let i=0;i<36;i++)sum+=row(sim(data['12-05'],{},i+5)).values[2]
near(sum/36,625,22)
console.log('matrix',cases,'seeded decay mean',sum/36)
