// Run in repository root with Node. Regenerates seed data without touching live accounts.
import {writeFileSync} from 'node:fs'
import {catalog as C,spec} from '../lab60/catalog.mjs'
import {empty,add,connect,limits,compatible} from '../lab60/scene.mjs'
import {validate} from '../lab60/files.mjs'
import {pin,model} from '../lab60/geometry.mjs'
const rules={ui:{scale62:[.01,4],flag:[.001,5],zoom:[.3,4],span:[.02,40],tap:[0,1],hooks:[0,1],parent:[1,1e9],dx:[-100,100],dy:[-100,100],da:[-50,50],hole:[0,12],convex:[0,1],material:[0,2],color:[0,4],sticky:[0,1],low:[0,1],fluid:[.00001,10],drag:[0,100],periods:[0,100],zero:[-20000,20000],channel:[0,2],tape:[0,1],stop:[0,1],discs:[1,3],lift:[0,1],couple:[0,1],guide:[0,2],ref:[-1e4,1e4],weld:[1,1e9],wx:[-100,100],wy:[-100,100],tare:[-1e6,1e6],stroke:[0,1],fill:[.00001,1000],slide:[0,1],probeX:[-50,50],probeY:[-50,50],redX:[-50,50],redY:[-50,50],blackX:[-50,50],blackY:[-50,50]},catalog:C,spec,limits,pairs:C.map(a=>a&&C.filter(b=>b&&compatible(a,b)).map(b=>b.k))}
const data={}
const topics=['Biến dạng của vật rắn','Động học','Động lượng','Dòng điện','Dao động','Sóng','Khí lí tưởng','Từ trường','Vật lí hạt nhân']
const chapter=['VII','II','V','IV','I','II','II','III','IV']
function make(id,world,topic,lessons,title,goal,ask,steps,solution,cols,unit,tolerance,params,duration,graph,choices=[]){
 const s=empty();s.e.world=world;s.e.friction=0
 const doc=data[id]={id,model:id,book:'KNTT',grade:+id.slice(0,2),lessons,title,goal,ask,steps:steps.split('|').map(t=>({target:+t.split(' ')[0],text:t.slice(t.indexOf(' ')+1)})),solution,description:goal+' '+ask,tip:steps.split('|').pop().slice(2),cols:cols.split('|'),unit,tolerance,params,duration,graph,choices,topic:topics[topic],chapter:chapter[topic],difficulty:duration>=3?'Vận dụng':'Cơ bản',minutes:8+params.length*3,scene:s,view:[0,0,78],hidden:[],kind:choices.length?'choice':'number',minimum:1,relative:0}
 return {doc,s,put:(k,x,y,p={},ui={})=>{let a=add(s,k,x,y);Object.assign(a.p,p);a.ui=ui;return a},link:(i,j,u=0,v=0)=>connect(s,s.o[i-1],s.o[j-1],u,v)}
}
const v=(label,key,values)=>({label,key,values})
const {PI}=Math
{
 const {s,put,link,doc}=make('10-01',0,0,[33],'Định luật Hooke','Tìm độ cứng của lò xo bằng tải treo.','Tăng khối lượng lên gấp đôi thì độ giãn thay đổi thế nào?','3 Đọc chiều dài tự nhiên 20 cm.|4 Chọn tải, chạy để đặt hệ ở cân bằng tĩnh.|5 Ghi chiều dài mới, tính độ giãn rồi đổi tải.|3 Vẽ F theo Δl. Tìm độ dốc của đường thẳng.','Ở cân bằng, F = mg = k(l − l₀). Chia lực cho độ giãn theo mét. Lò xo lí tưởng không tự tắt dao động, ở đây ta đặt tải vào đúng vị trí cân bằng.','m (g)|l (cm)|l₀ (cm)|F (N)','N/m',.6,[v('Tải (g)','mass',[50,100,150,200])],1,[1,3])
 let stand=put(22,-.4,0,{}, {scale62:.17}),clamp=put(23,...model(stand,s).anchor('high'),{},{scale62:.2})
 let [x,y]=pin(clamp,s)
 put(31,x,y-.1,{l:.2,k:20},{hooks:1,scale62:.16})
 let m=put(27,x,y-.2,{m:.05,r:.032},{guide:2,ref:x})
 let [a,b]=pin(m,s);m.p.x+=x-a;m.p.y+=y-.2-b;m.ui.ref=m.p.x
 put(1,x+.11,y-.2,{a:-PI/2,l:.4},{scale62:.16})
 link(1,2);link(3,2);link(3,4,1)
 doc.hidden=['3.k']
}
// more
{
 const {put,link,doc}=make('10-02',0,1,[6],'Đo tốc độ bằng cổng quang','Tìm tốc độ từ thời gian bản chắn đi qua tia.','Tốc độ tăng thì thời gian che tia thay đổi thế nào?','2 Chọn lượt chạy trên ray 3 m.|3 Đợi bản chắn rộng 10 cm đi qua cổng tại 1,5 m.|3 Ghi thời gian, chia bề rộng cho thời gian chắn sáng.','v = d/Δt. Hai cạnh bản chắn cắt cùng tia. Dùng mét và giây, không đo chiều dài cả xe.','d (m)|Δt (s)','m/s',.09,[v('Tốc độ đặt (m/s)','speed',[2,1,4])],3,[1,0])
 put(19,1.5,0,{l:3},{scale62:.52});put(18,0,.12,{vx:2,r:.12},{flag:.1});put(9,1.5,.12,{l:.9});link(3,2);doc.hidden=['2.vx']
}
{
 const {put,link,doc}=make('10-03',0,1,[10,11],'Đo gia tốc rơi tự do','Xác định gia tốc từ thời gian rơi của bi 100 g.','Tăng độ cao gấp bốn thì thời gian rơi tăng bao nhiêu lần?','1 Đổi độ cao từ điểm thấp nhất của bi tới mốc đích.|3 Bắt đầu để ngắt nam châm và đồng thời khởi động đồng hồ.|5 Ghi thời gian tự dừng ở mốc. Tính g.','Từ nghỉ và bỏ cản, h = gt²/2 nên g = 2h/t². Trong cả hai lần đọc đều dùng đáy bi.','h (m)|t (s)','m/s²',.07,[v('Độ cao (m)','height',[2,.5,1,1.5])],1,[1,0])
 put(16,0,2.085,{r:.085,m:.1});put(22,-.63,1.14,{}, {scale62:.8});put(29,0,2.17,{}, {scale62:.35});put(1,.35,1,{a:-PI/2,l:2},{scale62:.5});put(8,1,1);put(10,0,0,{}, {scale62:.45});link(3,1);link(6,1);doc.hidden=['g']
}
{
 const {put}=make('10-04',0,1,[12],'Ném ngang và thả rơi','So sánh chuyển động thẳng đứng của hai quả cầu.','Quả nào chạm đất trước?','1 So sánh độ cao hai bi và chọn vận tốc ngang.|2 Nhả cùng lúc. Mỗi chấm quỹ đạo cách nhau 0,1 s.|2 Ghi hai thời gian và tầm xa tính từ chỗ phóng.','Hai chuyển động theo phương đứng như nhau vì vận tốc đầu thẳng đứng đều bằng 0. t = √(2h/g), tầm xa x = v₀t.','t rơi (s)|t ném (s)|x (m)','',0,[v('Vận tốc ngang (m/s)','speed',[4,2,6])],1.2,[0,2],['Cùng lúc','Bi thả rơi trước','Bi ném ngang trước'])
 put(16,-1,5.16,{r:.16,m:.1},{color:1});put(16,0,5.16,{r:.16,m:.1,vx:4},{color:2});put(19,2.5,-.08,{l:8})
}
{
 const {put}=make('10-05',0,2,[28,29],'Va chạm đàn hồi và mềm','So sánh động lượng và động năng của hai xe trước và sau va chạm.','Động năng sau va chạm bằng bao nhiêu?','1 Giữ xe thứ hai đứng yên, xe thứ nhất chạy 4 m/s.|2 Chạy đàn hồi rồi ghi vận tốc có dấu.|3 Chọn va chạm mềm. Ghi lại và so sánh với lần đầu.','p = m₁v₁ + m₂v₂ được bảo toàn. K = (m₁v₁² + m₂v₂²)/2. Ban đầu với 1 kg mỗi xe, p = 4 kg·m/s và K = 8 J. Ghép dính làm giảm động năng.','m₁ (kg)|m₂ (kg)|v₁ (m/s)|v₂ (m/s)|p (kg·m/s)|K₀ (J)','J',.05,[{...v('Va chạm','soft',[0,1]),labels:['Đàn hồi','Mềm · dính']},v('Khối lượng xe 1 (kg)','mass',[1,2,.5]),v('Khối lượng xe 2 (kg)','other',[1,.5,2])],1.4,[2,3])
 put(18,-2,.19,{r:.19,vx:4,e:1});put(18,0,.19,{r:.19,e:1});put(19,0,0,{l:7})
}
{
 const {put,link,doc}=make('11-01',4,3,[23],'Định luật Ohm','Tìm điện trở từ độ dốc của đồ thị U theo I.','Điện áp tăng gấp đôi thì dòng điện thay đổi ra sao?','1 Đặt điện áp nguồn một chiều.|3 Đọc ampe kế nối tiếp và vôn kế song song.|2 Lặp với nhiều điện áp, tính R và kiểm tra độ dốc.','R = U/I. Nguồn và ampe kế lí tưởng. Vôn kế có điện trở 100 MΩ, dòng qua nó rất nhỏ. Trừ U/10⁸ A khỏi dòng tổng nếu cần.','I (A)|U (V)','Ω',.08,[v('Điện áp (V)','volts',[2,4,6,8,10,12])],1,[0,1])
 put(86,-2,0,{U:2,ri:0});put(89,1,0,{R:10});put(92,0,1.6,{ri:0});put(93,1,-1.6,{R:1e8})
 link(1,3);link(3,2,1,0);link(2,1,1,1);link(4,2);link(4,2,1,1);doc.hidden=['2.R']
}
{
 const {put,link}=make('11-02',0,4,[1,2],'Chu kì con lắc đơn','Đo chu kì ở góc nhỏ 5° bằng mười dao động.','Khối lượng có làm đổi chu kì khi giữ chiều dài?','1 Đặt chiều dài đến tâm quả nặng và khối lượng.|2 Chạy nhanh ×5, chờ 10 lần trở lại cùng vị trí, cùng chiều sau mốc đầu.|1 Chia tổng thời gian cho 10 rồi lặp với dây khác.','T = t₁₀/10. Khi góc nhỏ, T ≈ 2π√(l/g), gần như không phụ thuộc khối lượng. Góc lớn cho chu kì dài hơn.','l (m)|m (g)|t₁₀ (s)','s',.01,[v('Chiều dài (m)','length',[1,.5]),v('Khối lượng (g)','mass',[100,50,200])],25,[0,2])
 put(49,0,.6,{a:5*PI/180,m:.1});put(8,.82,.25,{}, {periods:10,scale62:.68});link(2,1)
}
{
 const {put}=make('11-03',3,5,[12],'Giao thoa ánh sáng Young','Đo khoảng vân trên màn phóng đại theo milimét.','Tăng khoảng cách hai khe thì khoảng vân tăng hay giảm?','1 Chọn bước sóng laser.|2 Đặt khoảng cách hai khe và khoảng cách đến màn.|3 Đo từ vân sáng thứ nhất đến thứ sáu trên thước. Chia độ dài đó cho 5.','Với góc nhỏ, hiệu đường đi gần bằng ax/D. Khoảng vân i = λD/a. Sáu vân sáng liên tiếp tạo năm khoảng.','λ (nm)|a (mm)|D (m)|5i (mm)','mm',.03,[v('Bước sóng (nm)','wave',[600,480,540,700]),v('Khoảng khe (mm)','gap',[.5,.4,1]),v('Cách màn (m)','distance',[2,1,3])],1,[2,3])
 put(70,-1,0,{wave:6e-7},{scale62:.54});put(77,0,0,{gap:.0005,l:1.25});put(78,2,0,{l:1.4});put(1,1,-.86,{l:2},{scale62:.5})
}
{
 const {put}=make('11-04',2,5,[13],'Sóng dừng trên dây','Xác định bước sóng từ các nút đứng yên của dây 1 m.','Có bao nhiêu bụng khi tăng tần số gấp đôi?','1 Chọn tần số riêng, tốc độ sóng là 10 m/s.|1 Bật đường bao, quan sát các điểm luôn bất động.|2 Dừng hình, đo khoảng nút liền nhau và nhân đôi.','Hai đầu là nút. Khoảng nút liền nhau bằng λ/2. Nút đứng yên ở mọi thời điểm, khác với một điểm đang đi qua cân bằng.','f (Hz)|Khoảng nút (m)|Bụng|Nút','m',.01,[v('Tần số (Hz)','freq',[10,5,15,20])],3,[0,1])
 put(57,0,.08,{l:1,c:10,f:10,amp:.043},{scale62:.45});put(1,0,-.13,{l:1},{scale62:.34})
}
{
 const {put}=make('11-05',2,5,[12],'Giao thoa sóng nước','Dùng đầu đo trên trung trực để so sánh biên độ hai nguồn.','Sau khi cả hai sóng tới, điểm giữa tăng cường hay triệt tiêu?','2 Chọn khoảng cách hai nguồn, f = 10 Hz, v = 0,5 m/s.|4 Chờ hai mặt sóng tới đầu đo nằm giữa hai nguồn.|3 Đổi pha, so sánh ảnh li độ và biên độ.','λ = v/f = 5 cm. Trên trung trực, đường đi bằng nhau. Đồng pha cho biên độ gấp đôi một nguồn, ngược pha triệt tiêu.','Δφ (°)|Khoảng cách (cm)|Li độ (mm)|Biên độ (mm)','',0,[v('Lệch pha (°)','phase',[0,180]),v('Khoảng cách (cm)','sep',[20,15,25])],2,[0,3],['Tăng cường','Triệt tiêu'])
 put(60,0,0,{l:.55});for(let x of [-.1,.1])put(61,x,0,{amp:.003,c:.5,f:10},{scale62:.035});put(10,0,0,{}, {scale62:.045})
}
for(let b of [true,false]){
 const {put,link}=make(b?'12-01':'12-02',5,6,[b?9:10],b?'Định luật Boyle':'Định luật Charles',b?'Khảo sát các trạng thái đẳng nhiệt ở 300 K.':'Đo thể tích khí khi áp suất tuyệt đối không đổi 100 kPa.',b?'Tìm tích pV của lượng khí đã cho.':'Tìm tỉ số V/T theo nhiệt độ tuyệt đối.','1 '+(b?'Kéo piston hoặc chọn thể tích.':'Đổi nhiệt độ của bộ điều nhiệt.')+'|2 Đọc áp suất tuyệt đối sau khi chạy.|3 '+(b?'Ghi p và V, vẽ p theo 1/V.':'Ghi V và T, vẽ V theo T.'),b?'pV = nRT không đổi khi giữ lượng khí và nhiệt độ. 1 kPa·L = 1 J.':'Ở áp suất không đổi, V/T = nR/p. Dùng kelvin, không chia cho nhiệt độ Celsius.',b?'V (L)|p (kPa)|T (K)':'T (K)|V (L)|p (kPa)',b?'J':'L/K',b?1:.00005,[b?v('Thể tích (L)','vol',[2,1.6,1.25,1,.8]):v('Nhiệt độ (K)','temp',[300,350,400,450])],1,[0,1])
 let V=b?.002:.001
 put(104,0,0,{V,rate:0,T:300,mol:1e5*V/(8.314462618*300),mode:b?1:2},{zoom:1.65});put(105,-1.46,.86,{range:3e5},{scale62:.72});put(106,1.55,-.7,{T:300},{scale62:.86});link(1,2);link(3,1)
}
{
 const {put}=make('12-03',6,7,[14],'Khảo sát từ trường','Đối chiếu hướng Bắc của kim với trường tổng hợp.','Dự đoán hướng đầu Bắc tại ba vị trí bên trái, phía trên và bên phải nam châm.','1 Chọn thanh hoặc chữ U. Dự đoán trước khi hiện trường.|2 Di chuyển la bàn đến ba mốc, ghi góc so với chiều sang phải.|1 Đảo cực hoặc thêm nam châm và so sánh.','Đầu Bắc theo vectơ tổng hợp. Mạt sắt cho hình dạng, không cho chiều. Trường khe U ở đây chỉ là gần đúng cục bộ. Khi trường gần 0, kim không có hướng xác định.','x (m)|y (m)|B (µT)|Góc (°)','',0,[{...v('Nam châm','u',[0,1]),labels:['Thanh','Chữ U']},{...v('Vị trí','point',[0,1,2]),labels:['Trái','Trên','Phải']},{...v('Cực','sign',[1,-1]),labels:['Ban đầu','Đảo cực']},{...v('Số nam châm','count',[1,2])},{...v('Hiển thị','layer',[0,1]),labels:['Mạt sắt','Đường sức']}],1,[0,2],['Sang phải','Lên','Sang trái','Xuống','Không xác định'])
 put(107,0,0,{M:-500});put(109,-1.65,0,{}, {scale62:.55})
}
{
 const {put,link}=make('12-04',6,7,[16],'Cảm ứng điện từ','Đo dòng điện cảm ứng khi nam châm đi qua một hành trình.','So sánh dấu dòng ở lượt tiến và lùi, cùng đoạn và cùng cực.','2 Kiểm tra mạch kín gồm cuộn 200 vòng và điện kế.|1 Chạy hoặc kéo nam châm dọc trục, giữ yên rồi rút ra.|3 So sánh đồ thị từ thông và dòng. Đảo cực hoặc đổi tốc độ.','e = −N ΔΦ/Δt. Dòng bằng e chia cho tổng điện trở hữu hạn của mạch. Đổi chiều chuyển động trên cùng đoạn làm đổi dấu. Mô hình thuần trở bỏ qua tự cảm.','t (s)|Φ (µWb)|I (mA)|Đỉnh |I| (mA)'.replace('|I|','I'),' ',0,[v('Tốc độ (m/s)','speed',[1,.5,2]),{...v('Cực','sign',[1,-1]),labels:['Ban đầu','Đảo cực']}],10,[0,2],['Đổi dấu','Cùng dấu'])
 put(107,-3,0,{M:-500},{scale62:.56});put(111,0,0,{N:200,R:6,A:.01},{scale62:.68});put(114,0,-1.45,{ri:4,res:.000001,range:.001},{scale62:.74});link(2,3);link(2,3,1,1)
}
{
 const {put,link,doc}=make('12-05',7,8,[23],'Phân rã phóng xạ ảo','Ước lượng chu kì bán rã từ số hạt mẹ còn lại.','Sau bao lâu số hạt mẹ giảm khoảng một nửa?','1 Quan sát mẫu, mỗi chấm đại diện nhiều hạt.|2 Ghi số hạt và số xung ở các mốc 10 giây.|1 Chạy lại để so sánh các lần với đường lí thuyết.','N trung bình = N₀·2^(−t/T). Ước lượng T = t ln 2 / ln(N₀/N). Số xung được ghi còn phụ thuộc hiệu suất. Một lần chạy ngẫu nhiên có thể khác kì vọng.','t (s)|N₀|N còn|Phân rã trong khoảng|Xung trong khoảng','s',.75,[v('Hiệu suất (%)','eff',[80,50,100]),v('Số hạt đầu','amount',[10000,5000,20000])],40,[0,2])
 put(119,-.75,0,{amount:10000,half:10});put(120,.75,0);link(1,2);doc.hidden=['1.half']
}
const quantities=['Độ cứng k','Tốc độ xe','Gia tốc rơi tự do','Thời gian rơi','Động năng sau va chạm','Điện trở R','Chu kì T','Khoảng vân i','Bước sóng λ','Giao thoa','Tích pV','Tỉ số V/T','Hướng gần nhất','Dấu dòng điện','Chu kì bán rã']
Object.values(data).forEach((d,i)=>d.quantity=quantities[i])
for(let d of Object.values(data))validate(d.scene)
writeFileSync('lab62/rules.json',JSON.stringify(rules))
writeFileSync('lab62/seeds.json',JSON.stringify(data,null,1))

