import names from './names.mjs'
export const worlds=['Cơ học và dao động','Chất lỏng','Sóng và âm thanh','Quang học','Điện trường và mạch điện','Nhiệt học và khí lí tưởng','Điện từ','Vật lí hạt nhân']
export const groups=['Đo lường','Cơ học','Năng lượng và cân bằng','Chất lỏng','Dao động','Sóng và âm','Quang học','Điện','Nhiệt học','Từ trường','Điện xoay chiều','Hạt nhân']
export const spec={}
function field(key,title,unit,value,min,max){spec[key]={title,unit,value,min,max}}
for(const line of `x Tọa_độ_X m 0 -10000 10000
y Tọa_độ_Y m 0 -10000 10000
a Góc rad 0 -6.284 6.284
vx Vận_tốc_X m/s 0 -1000 1000
vy Vận_tốc_Y m/s 0 -1000 1000
m Khối_lượng kg 1 .01 500
r Bán_kính m .22 .01 5
l Chiều_dài m 2 .02 40
w Vận_tốc_góc rad/s 0 -500 500
tau Moment N·m 0 -1000 1000
F Lực N 5 -1000 1000
fx Lực_X N 0 -500 500
fy Lực_Y N 0 -500 500
k Độ_cứng N/m 25 .01 2000
b Hệ_số_cản kg/s .2 0 100
e Độ_đàn_hồi 1 .8 0 1
speed Tốc_độ m/s 3 -100 100
rho Khối_lượng_riêng kg/m³ 1000 .1 20000
h Mức_chất_lỏng m 1 0 20
A Diện_tích m² .01 .00001 5
B Tiết_diện_ra m² .03 .00001 5
V Thể_tích m³ .002 .00001 10
f Tần_số Hz 2 .01 1000
amp Biên_độ m .2 0 5
phase Pha rad 0 -6.284 6.284
c Vận_tốc_sóng m/s 4 .1 2000
n Chiết_suất 1 1.5 1 3
foc Tiêu_cự_môđun m 1 .05 50
gap Khoảng_khe m .0001 .0000002 .1
wave Bước_sóng m 5.5e-7 3.8e-7 7.8e-7
power Công_suất W 100 0 20000
q Điện_tích C 1e-6 -.01 .01
U Điện_áp V 12 -500 500
R Điện_trở Ω 6 .0001 1e8
ri Nội_trở Ω .1 0 1000
on Đóng_1_mở_0 1 1 0 1
limit Ngưỡng_A A 2 .001 10000
C Điện_dung F .01 1e-7 100
L Độ_tự_cảm H .1 .0001 100
ratio Tỉ_số_vòng 1 2 .01 100
T Nhiệt_độ K 293.15 1 3000
cp Nhiệt_dung_riêng J/kg/K 4180 1 10000
G Dẫn_nhiệt W/K 30 0 5000
mol Lượng_khí mol .1 .0001 100
rate Tốc_độ_đổi_V m³/s .0001 -.05 .05
mode Quá_trình 1 0 0 3
M Moment_từ A·m² 500 -100000 100000
N Số_vòng vòng 100 1 10000
gain Hệ_số 1 1 .001 10000
half Chu_kì_bán_rã s 5 .01 1e6
amount Số_hạt hạt 1000 1 1000000
eff Hiệu_suất 1 .8 0 1
res Độ_chia SI .001 0 100
range Giới_hạn SI 1000 .00001 1e12`.split('\n')){
 let [k,n,u,v,a,b]=line.split(' ');field(k,n.replace(/_/g,' '),u,+v,+a,+b)
}
export const electric=k=>k>=85&&k<=96||[99,111,113,114,116,117,118].includes(k)
export const moving=k=>[16,17,18,26,27,32,33,43,81,82].includes(k)
export const meter=k=>k<=15||[40,44,55,56,66,68,80,84,92,93,94,97,105,109,114,115,120].includes(k)
export const catalog=[null]
function add(ids,params,model,tip,defaults={}){
 for(let k of ids){
 const group=[15,30,40,48,56,68,80,96,106,115,118,120].findIndex(n=>k<=n)
 let keys=('x y a '+(moving(k)?'m r vx vy fx fy e ':'')+(meter(k)?'res range ':'')+params).trim().split(/ +/)
 let values=Object.fromEntries([...new Set(keys)].map(j=>[j,defaults[j]??spec[j].value]))
 let ports=electric(k)?(k===118?4:k===90?3:2):1
 if([24,31].includes(k))ports=2
 catalog[k]={k,name:names[k],group,model,tip,values,ports,world:[-1,0,0,1,0,2,3,4,5,6,4,7][group]}
 }}
add([1,2,3,4],'l','Khoảng cách hai tâm hoặc đường kính 2r','Nối hai vật để đo khoảng cách hoặc một vật tròn để đo đường kính. Chỉnh tầm đo.')
add([5],'','Góc giữa hai vectơ','Nối hai vật tạo hai tia từ tâm thước.')
add([6],'l','Phản lực chia g','Nối vật đang tựa lên mặt hoặc dùng cân làm mặt đỡ.')
add([7,13],'','Độ lớn lực liên kết hoặc hợp lực','Nối lò xo, dây hoặc vật chịu lực.')
add([8],'on','Thời gian tích lũy','Đóng để đếm, mở để dừng.')
add([9],'l','Thời điểm tâm cắt tia và thời gian che','Nối vật chạy ngang qua vạch dọc trong tầm đo l. Đọc read khi tâm qua, duration khi ra khỏi cổng.')
add([10,11,12,56],'','Hình chiếu lên trục cảm biến','Nối vật chuyển động và chỉnh góc trục đo.')
add([14],'','Thể tích chiếm chỗ','Nối vật có thể tích hoặc bể chứa.')
add([15,68],'gain','Lấy mẫu tín hiệu theo thời gian','Nối đầu đo hoặc nguồn, chọn giá trị đọc trên đồ thị.')
add([16,17,18,27,32,33],'','Newton II và xung lượng','Đặt trên ray hoặc thả tự do. Mô hình va chạm dùng bán kính.',{})
add([19,20,21,39],'l','Mặt tiếp xúc hữu hạn, phản lực và ma sát','Xoay mặt, đặt tâm vật phía trên một bán kính.')
add([22,23,36],'','Điểm neo bất động','Nối với dây, lò xo hoặc vật để giữ vị trí.')
add([24],'l','Ràng buộc chiều dài tối đa','Nối hai đầu với hai vật. Có thể nối thêm một ròng rọc.')
add([25,26],'r','Chuyển hướng dây lí tưởng','Nối ròng rọc vào dây đã có hai vật. Bỏ qua bán kính ôm dây.')
add([28],'speed','Vận tốc phóng theo trục','Nối vật, chỉnh tốc độ và góc rồi chạy.')
add([29],'on','Khóa vị trí khi đóng','Nối vật rồi mở để thả rơi.')
add([30],'F','Lực đều theo hướng quạt','Nối một hay nhiều vật.')
add([31],'l k b','Hooke và cản nhớt dọc trục','Nối hai vật hoặc neo và vật. l là độ dài tự nhiên.',{l:1,b:0})
add([34,35,37],'m l w tau b','Quay quanh trục giữa, I thanh hoặc đĩa','Nối trục, có thể nối quạt để tác dụng lực ở đầu dương. l là chiều dài hoặc đường kính.',{b:0})
add([38],'','Cộng vectơ lực','Nối quạt hoặc dây, lò xo có tải. Với dây và lò xo, đặt biểu tượng theo hướng lực từ tâm bàn.')
add([40],'','Tích vô hướng F và v','Nối vật để đo công suất của hợp lực.')
add([41],'l h rho','Thủy tĩnh trong bể chữ nhật','Đặt vật 43 trong bể. Chiều sâu vuông góc màn hình là 1 m.',{l:4,h:2})
add([42],'rho','Mật độ môi chất','Nối bể để thay mật độ.')
add([43],'V b','Archimedes, phần chìm theo chiều cao','Đặt trong bể. Chỉnh m và V độc lập với kích thước vẽ.',{b:2})
add([44],'','p = p₀ + ρgh','Đặt đầu đo dưới mặt chất lỏng trong bể.',{range:1e7})
add([45],'rho h','Chênh cao cột chất lỏng','Nối hai nguồn áp suất, hoặc một nguồn so với môi trường.')
add([46,48],'A','Thông bình hoặc Torricelli lí tưởng','Nối hai bể để trao đổi thể tích qua đáy cùng cao độ.')
add([47],'A B F','Pascal, p = F/S','Chỉnh lực vào và hai tiết diện, nối vật để nâng.')
add([49],'l m w b','Con lắc phi tuyến','Kéo tâm treo, chỉnh góc lệch so với chiều xuống.',{l:1,a:.25,b:0})
add([50,51,54],'m k amp phase b','Dao động quanh cân bằng, liên kết đàn hồi','Chỉnh biên độ ban đầu. Nối 54 với một con lắc lò xo để ghép.',{b:0})
add([52],'b','Lực tỉ lệ vận tốc ngược chiều','Nối vật hoặc con lắc.')
add([53],'F f phase','Ngoại lực điều hòa','Nối con lắc lò xo. Quét tần số để tìm cộng hưởng.')
add([55],'','Đo hai lần qua cân bằng cùng chiều','Nối con lắc, đợi ít nhất hai chu kì.')
add([57,58,67],'l c amp f phase','Sóng tới và phản xạ một chiều','Nối máy phát hoặc dùng tần số riêng đã đặt. Xem dạng sóng và tần số cơ bản.',{l:4})
add([59,61,64,65],'amp f phase c','Nguồn điều hòa lan truyền tròn','Đặt cạnh nguồn khác để giao thoa. Chỉnh tần số và vận tốc.')
add([60],'l','Tổng trường sóng tại các điểm','Đặt nguồn trong vùng bể.',{l:4})
add([62,63],'l gap','Chắn theo đường thẳng hoặc khe thứ cấp','Đặt giữa nguồn và đầu đo. Khe dùng nguồn điểm xấp xỉ.',{gap:.05})
add([66],'gain','Tổng li độ tại đầu thu','Đặt cạnh các nguồn rồi nối dao động kí.')
add([69,70],'wave power','Tia sáng hình học','Chỉnh hướng và bước sóng, đặt phần tử quang trên đường tia.',{power:1})
add([71],'l','Phản xạ gương phẳng','Đặt cắt tia. Góc 0 ứng với gương đứng.')
add([72,73,74],'l foc','Tạo ảnh gần trục','Đặt trục quang theo hướng tia. Chỉnh tiêu cự dương theo độ lớn.')
add([75,76],'l n','Snell và phản xạ toàn phần','Đặt khối trên đường tia. Lăng kính có tán sắc gần đúng.')
add([77,79],'gap l','Cực đại giao thoa và nhiễu xạ','Rọi vuông góc, đặt màn song song bên phải. Chỉnh khoảng khe. Đọc spacing trên màn.')
add([78,80],'l','Đếm tia trúng và tổng công suất chùm','Đặt chắn ngang chùm tia. Màn hấp thụ tia.')
add([81,82],'q','Điện trường Coulomb và lực qE','Đặt cách nhau, cố định điện tích nguồn hoặc thả tự do.')
add([83],'U l','Điện trường đều giữa hai bản','Đặt điện tích thử giữa hai bản cách nhau l.')
add([84],'','Điện thế do điện tích điểm','Đưa gần điện tích. Góc xòe minh họa phi tuyến.',{range:1e12})
add([85,86],'U ri','Nguồn Thévenin','Nối A dương và B âm vào mạng có tải.')
add([87],'','Nút đẳng thế','Nối A và B với các cực muốn nối chung.')
add([88],'on','Đóng dẫn lí tưởng, mở ngắt mạch','Đổi trạng thái 0 hoặc 1.')
add([89,90,91,99],'R','Ohm và công suất Joule','Nối hai cực, chỉnh điện trở. Đèn coi R không đổi.')
add([92,114],'ri','Đo dòng qua shunt','Mắc nối tiếp, chiều dương A sang B.',{ri:.001})
add([93],'R','Đo điện áp UAB','Mắc song song với tải.',{R:1e7})
add([94],'on','Đồng hồ V hoặc A','Chọn 0 để đo V song song hoặc 1 để đo A nối tiếp.',{on:0})
add([95],'C U','i = C dU/dt','Đặt U ban đầu rồi nối qua điện trở.',{U:0})
add([96],'limit','Cầu chì ngắt khi quá dòng','Mắc nối tiếp và chỉnh dòng giới hạn.')
add([97],'','Nhiệt độ tiếp xúc','Nối vật có nhiệt độ.')
add([98,100,101,102],'m cp T G','Cân bằng nhiệt và chuyển pha','Nối các vật trao đổi nhiệt. Cốc và nhiệt lượng kế dùng nhiệt dung gộp.',{})
add([103,104],'mol T V rate mode','Khí lí tưởng và định luật I','Chế độ 0 đẳng tích, 1 đẳng nhiệt, 2 đẳng áp, 3 đoạn nhiệt. Nối dây đốt khi đẳng tích.')
add([105],'','Áp suất tuyệt đối','Nối bình khí.',{range:1e10})
add([106],'T power','Gia nhiệt dưới ngưỡng','Nối vật cần giữ nhiệt.')
add([107,108],'M vx vy','Lưỡng cực hoặc vùng từ trường khe','Di chuyển qua cuộn dây bằng vận tốc đặt trước.')
add([109,110,115],'','Tổng vectơ từ trường','Đặt trong trường nam châm.')
add([111],'N A R','Faraday và Lenz','Đặt gần nam châm chuyển động, nối tải qua hai cực.')
add([112],'gain','Khuếch đại từ thông tuyến tính','Nối cuộn dây.',{gain:5})
add([113],'l speed R','Suất điện động chuyển động','Đặt trong từ trường, nối tải, chỉnh tốc độ.')
add([116],'U ri f phase','Nguồn sin theo biên độ đỉnh','Mắc vào mạch, chỉnh tần số.',{f:5})
add([117],'L R','Điện cảm nối tiếp điện trở','Mắc vào mạch RL hoặc RLC.',{R:.1})
add([118],'ratio','Biến áp lí tưởng','Nối sơ cấp A B, thứ cấp C D. Tỉ số là N₂/N₁.')
add([119],'amount half','Phân rã theo xác suất mũ','Đặt số hạt và chu kì, so sánh giá trị kì vọng.')
add([120],'eff','Lấy mẫu nhị thức','Nối mẫu ảo, chỉnh hiệu suất và quan sát số đếm.',{range:1e9})
for(const [k,p] of Object.entries({1:{l:1,res:.001},2:{l:10,res:.005},3:{l:.25,res:.00002},4:{l:.025,res:.00001},21:{a:.4},32:{e:1},33:{e:0},64:{f:440,c:343},65:{f:220,c:343},82:{q:1e-8},101:{T:363,cp:400},102:{T:263,cp:2100},104:{mode:1}}))Object.assign(catalog[k].values,p)
export const units={duration:'s',spacing:'m',buoyancy:'N',height:'m',incidence:'rad',f0:'Hz',gauge:'Pa',U2:'V',I2:'A',expected:'hạt',left:'hạt',count:'xung',events:'hạt',x:'m',y:'m',vx:'m/s',vy:'m/s',ax:'m/s²',ay:'m/s²',F:'N',N:'N',W:'J',K:'J',E:'J',P:'W',I:'A',U:'V',p:'Pa',V:'m³',T:'K',B:'T',flux:'Wb',a:'rad',s:'m',v:'m/s',lambda:'m',period:'s',activity:'Bq',f:'Hz',Q:'J',torque:'N·m',w:'rad/s',field:'V/m',flow:'m³/s',rho:'kg/m³',emf:'V',mass:'kg'}
export const limitText=['Vật tròn tương đương, mặt mỏng, dây không khối lượng, trục cố định. Giảm bước khi lò xo cứng.','Bể hở 2D sâu 1 m, không nhớt, mặt thoáng phẳng, trọng lực hướng xuống.','Sóng điều hòa tuyến tính, không mô phỏng âm thực. Nguồn thứ cấp ở tâm khe.','Tia trong mặt phẳng, thấu kính mỏng gần trục. Cường độ tương đối của 2 hoặc 8 khe hẹp, chiếu vuông góc. Không tính bề rộng khe.','Phần tử tập trung tuyến tính, đo có tải, tích phân Euler lùi. Dùng ít nhất 30 bước mỗi chu kì.','Hệ tập trung cách nhiệt, khí đơn nguyên tử. Chuyển pha nước ở áp suất chuẩn.','Trường lưỡng cực làm trơn, lõi tuyến tính, không bão hòa.','Mẫu ảo độc lập. Kết quả ngẫu nhiên khác đường kì vọng.']
