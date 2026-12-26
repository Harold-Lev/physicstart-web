'use strict';
// [quantity, SI symbol, units] with [scale to SI, name, optional offset, optional scale formula].
(()=>{
const data=[];
function add(title,si,units){data.push({title,si,units})}
const prefixes={'p':[1e-12,'picô'],'n':[1e-9,'nanô'],'µ':[1e-6,'micrô'],m:[.001,'mili'],c:[.01,'xăngti'],d:[.1,'đềxi'],'':[1,''],da:[10,'đềca'],h:[100,'héctô'],k:[1e3,'kilô'],M:[1e6,'mêga'],G:[1e9,'giga']};
function family(u,name,list='n µ m _ k M',pow=1){
 const out={};for(let p of list.split(' ')){
   if(p==='_')p='';const [f,n]=prefixes[p];out[p+u]=[f**pow,n+name,0,pow>1?'('+f+')^'+pow:''];
 }return out;
}
const length='n µ m c d _ da h k';
add('Chiều dài','m',family('m','mét',length));
add('Diện tích','m²',{...family('m²','mét vuông',length,2),ha:[10000,'héc ta']});
add('Thể tích','m³',{...family('m³','mét khối',length,3),L:[.001,'lít'],mL:[.000001,'mililít']});
add('Khối lượng','kg',{'µg':[1e-9,'micrôgam'],mg:[1e-6,'miligam'],g:[.001,'gam'],kg:[1,'kilôgam'],t:[1000,'tấn']});
add('Khối lượng riêng','kg/m³',{'kg/m³':[1,'kilôgam trên mét khối'],'g/cm³':[1000,'gam trên xăngtimét khối',0,'0.001 / (0.01)^3'],'g/L':[1,'gam trên lít']});
add('Thời gian','s',{...family('s','giây','n µ m _'),min:[60,'phút'],h:[3600,'giờ'],d:[86400,'ngày']});
add('Tốc độ, vận tốc','m/s',{'m/s':[1,'mét trên giây'],'km/h':[1/3.6,'kilômét trên giờ',0,'1000 / 3600'],'km/s':[1000,'kilômét trên giây'],'cm/s':[.01,'xăngtimét trên giây']});
add('Gia tốc','m/s²',{'m/s²':[1,'mét trên giây bình phương'],'cm/s²':[.01,'xăngtimét trên giây bình phương'],'km/h²':[1000/3600**2,'kilômét trên giờ bình phương',0,'1000 / 3600^2'],'g₀':[9.80665,'gia tốc trọng trường chuẩn']});
add('Góc','rad',{rad:[1,'radian'],'°':[Math.PI/180,'độ',0,'π / 180'],rev:[2*Math.PI,'vòng']});
add('Tốc độ góc','rad/s',{'rad/s':[1,'radian trên giây'],'°/s':[Math.PI/180,'độ trên giây'],rpm:[Math.PI/30,'vòng trên phút',0,'2π / 60'],'rev/s':[2*Math.PI,'vòng trên giây']});
add('Tần số','Hz',family('Hz','héc','m _ k M G'));
add('Lực','N',family('N','niutơn'));
add('Momen lực','N·m',{'N·m':[1,'niutơn mét'],'N·cm':[.01,'niutơn xăngtimét'],'kN·m':[1000,'kilôniutơn mét']});
add('Động lượng','kg·m/s',{'kg·m/s':[1,'kilôgam mét trên giây'],'g·m/s':[.001,'gam mét trên giây'],'N·s':[1,'niutơn giây']});
add('Năng lượng, công','J',{...family('J','jun'),Wh:[3600,'oát giờ'],kWh:[3600000,'kilôoát giờ',0,'1000 × 3600'],eV:[1.602176634e-19,'electron vôn']});
add('Công suất','W',family('W','oát','µ m _ k M G'));
add('Áp suất','Pa',{...family('Pa','pascal','m _ h k M G'),bar:[1e5,'bar'],atm:[101325,'átmốtphe tiêu chuẩn']});
add('Nhiệt độ','K',{K:[1,'kelvin'],'°C':[1,'độ C',273.15],'°F':[5/9,'độ F',273.15-32*5/9,'5 / 9']});
add('Chênh lệch nhiệt độ','ΔK',{'ΔK':[1,'chênh lệch kelvin'],'Δ°C':[1,'chênh lệch độ C'],'Δ°F':[5/9,'chênh lệch độ F',0,'5 / 9']});
for(const [title,u,n] of [['Điện tích','C','culông'],['Cường độ dòng điện','A','ampe'],['Hiệu điện thế','V','vôn'],['Điện trở','Ω','ôm'],['Điện dung','F','fara'],['Cảm ứng từ','T','tesla']])add(title,u,family(u,n,'p n µ m _ k M'));
function convert(g,a,b,v){
 const one=g.units[a],two=g.units[b];if(!Array.isArray(one)||!Array.isArray(two))throw Error('Chọn hai đơn vị cùng đại lượng.');
 const x=String(v).trim().replace(',','.').replace(/\s*[×*]\s*10\^/,'e').replace(/−/g,'-');
 if(!/^[+-]?(?:\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(x)||!Number.isFinite(+x))throw Error('Nhập một số, ví dụ 1,25 hoặc 2e-3.');
 let base=+x*one[0]+(one[2]||0);
 if(g.si==='K'&&base<0){if(base< -1e-10)throw Error('Nhiệt độ không được dưới 0 K.');base=0}
 const y=a===b?+x:(base-(two[2]||0))/two[0];
 if(!Number.isFinite(y))throw Error('Giá trị quá lớn.');
 return g.si==='K'&&Math.abs(y)<1e-12?0:y;
}
if(typeof module!=='undefined')module.exports={data,convert};else window.U52={data,convert};
})();
