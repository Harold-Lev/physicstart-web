const assert=require('node:assert/strict'),{parse,fraction}=require('../math52.js'),{data,convert}=require('../unitdata.js');
const close=(n,w)=>assert(Math.abs(n-w)<=1e-11*Math.max(1,Math.abs(w)),n+' != '+w);
for(const [s,v] of Object.entries({'2 + 3 × 4':14,'(2+3)*4':20,'2^3^2':512,'-2^2':-4,'(-2)^2':4,'sin(30°)':.5,'cos(60°)':.5,'log10(1000)':3,'sqrt(144)':12,'5!':120,'1/3+1/6':.5,'3,2×10^-3':.0032,'1e4':10000,'root(3;-27)':-3,'|-2|+50%':2.5,'2^-2':.25,'2π':2*Math.PI,'asin(1)':Math.PI/2}))close(parse(s)(),v);
close(parse('sin(30)','DEG')(),.5);assert.equal(fraction(1/3),'1/3');
for(const s of ['','sin()','tan(90°)','1/0','ln(0)','sqrt(-1)','171!','2..1','1,2.3','(2+1','__proto__','a.b','2+','1e999','0^0','|1','(-2)^0.5','1+'.repeat(120)+'2'])assert.throws(()=>parse(s)());
for(const [x,a,y,b] of [[72,'km/h',20,'m/s'],[1,'m²',10000,'cm²'],[1,'m³',1e6,'cm³'],[1,'g/cm³',1e3,'kg/m³'],[1,'kWh',3.6e6,'J'],[0,'°C',273.15,'K'],[100,'°C',212,'°F'],[1,'MPa',1e6,'Pa'],[1,'mA',.001,'A'],[10,'Δ°C',18,'Δ°F']]){
 const g=data.find(g=>g.units[a]);close(convert(g,a,b,x),y);close(convert(g,b,a,y),x);
}
for(let g of data)for(let k in g.units)close(convert(g,g.si,k,convert(g,k,g.si,32)),32);
assert.throws(()=>convert(data[0],'m','kg',1));assert.throws(()=>convert(data[17],'°C','K',-274));
console.log('PASS math, units',data.length,'groups');
